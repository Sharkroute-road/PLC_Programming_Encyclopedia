# PART 6. 비트 연산 및 비트 조작

이 파트는 BOOL과 WORD를 구분해 읽는다. BOOL 연산은 한 조건을 평가하고 비트열 연산은 각 자리에서 독립적으로 동작한다. 비트 번호는 최하위부터 0이다. 0x 표기는 그림의 16진 표시이며 ST에서는 WORD#16# 형식으로 폭을 나타낸다. 예제에서 특별히 다른 폭을 명시하지 않으면 WORD는 16비트다.

## 내용 요약

장비에서 받은 상태 워드에 0x0006이 보이면 어느 조건이 새로 켜졌을까? 먼저 각 자리의 의미를 확인하고, 마스크로 필요한 값을 분리해 지난 스캔과 비교한다. 이 파트는 기본 접점의 진리표에서 시작해 시프트, 비트 탐색, 상태 워드 진단, 부호와 BCD 변환으로 이어진다.

LD 그림에서 산술·비트 블록의 이름과 입출력 연결은 개념을 보여 준다. 현장에 적용하기 전에 제조사 도구에서 명령명, WORD 폭, 반복 인덱스와 변환 동작을 확인한다. 예제는 참조 모델과 스캔 사례로 검토했으며, 실제 PLC에서의 컴파일과 실행은 미실행이다.

## 1. 논리 연산과 접점

### PLC-06-001 — 논리곱 (AND)

#### 핵심 개념

검사기에서 부품이 있고 검사 허가도 켜져야 표시등이 켜진다. AND는 모든 조건이 동시에 참일 때만 참이다. LD에서는 두 A접점을 직렬로 놓는다.

#### 적용 예

Presence가 1이어도 Permit이 0이면 Output은 0이다. WORD끼리 AND하면 각 비트 자리가 독립적으로 계산된다. 예를 들어 1100 AND 1010은 1000이다.

![AND OR XOR의 네 가지 입력 조합](figures/truth-table.svg)

**그림 1.** 두 입력이 모두 참인 11 조합을 비교하면 AND와 OR는 참이고 XOR는 거짓이다.

#### LD·ST 예제

![LD 001 논리곱의 회로](figures/ld-001.svg)

**LD 001.** N1의 두 접점이 모두 닫혀야 일반 코일 Output이 켜진다.

**ST 예제**

```iecst
(* 같은 스캔에서 복사한 조건 두 개를 검사한다. *)
Output := Presence AND Permit;
```

**기억할 점.** BOOL에서는 조건을, WORD에서는 각 비트의 공통 1을 골라낸다.

### PLC-06-002 — 논리합 (OR)

#### 핵심 개념

운전 화면의 두 독립된 조건 중 하나라도 들어오면 요청을 표시해야 할 때 OR를 사용한다. LD에서는 두 A접점을 병렬로 놓는다.

#### 적용 예

A만 1이거나 B만 1일 때, 그리고 둘 다 1일 때 출력이 1이다. WORD 연산에서도 각 자리에서 어느 쪽이든 1이면 결과는 1이다.

#### LD·ST 예제

![LD 002 논리합의 회로](figures/ld-002.svg)

**LD 002.** N1의 두 병렬 경로 중 하나만 이어져도 Request가 켜진다.

**ST 예제**

```iecst
(* 자동과 수동의 요청을 한 신호로 합친다. *)
Request := AutoReq OR ManualReq;
```

**기억할 점.** OR는 두 조건이 함께 참일 때도 참이다.

### PLC-06-003 — 배타적 논리합 (XOR)

#### 핵심 개념

두 모드 입력이 서로 다를 때만 경로를 허가하려면 XOR를 사용한다. 두 상태 중 하나만 참인지 나타낼 수 있다.

#### 적용 예

A=1, B=0이면 출력이 1이다. A=B=1이면 출력은 0이다. 두 비트열의 XOR는 어떤 자리가 달라졌는지를 그대로 표시한다.

#### LD·ST 예제

![LD 003 배타적 논리합의 회로](figures/ld-003.svg)

**LD 003.** N1 위쪽 가지는 A와 NOT B, 아래쪽 가지는 NOT A와 B다.

**ST 예제**

```iecst
(* 두 선택값이 서로 다른 경우를 표시한다. *)
OnlyOne := A XOR B;
```

**기억할 점.** XOR는 OR와 달리 두 입력이 모두 참인 조합을 제외한다.

### PLC-06-004 — 논리 부정 (NOT)

#### 핵심 개념

센서가 없을 때 표시를 켜려면 BOOL 입력을 반대로 사용한다. LD의 B접점은 연결한 변수가 거짓일 때 통과한다.

#### 적용 예

Presence가 0이면 Absent는 1이다. 이 판단은 프로그램에서 읽은 논리값을 기준으로 한다. WORD에 NOT을 적용하면 선택된 자료형 폭 전체가 반전된다.

#### LD·ST 예제

![LD 004 논리 부정의 회로](figures/ld-004.svg)

**LD 004.** N1의 B접점은 Presence가 거짓인 경우에만 닫힌다.

**ST 예제**

```iecst
(* 감지 상태를 반대로 읽는다. *)
Absent := NOT Presence;
```

**기억할 점.** 논리 B접점과 센서의 물리적인 정상 폐접점을 따로 읽는다.

### PLC-06-005 — 부정 논리곱 (NAND)

#### 핵심 개념

두 확인 센서가 모두 켜져야 “준비 미완료”가 해제된다고 하자. NAND는 두 센서가 모두 참일 때만 거짓이다.

#### 적용 예

드모르간 법칙으로 NOT (A AND B)는 NOT A OR NOT B와 같다. 그래서 LD에서는 두 B접점을 병렬로 배치할 수 있다.

#### LD·ST 예제

![LD 005 부정 논리곱의 회로](figures/ld-005.svg)

**LD 005.** N1에서 A 또는 B가 0이면 해당 B접점 분기가 이어진다.

**ST 예제**

```iecst
(* 확인 센서 하나라도 0이면 미완료다. *)
Missing := NOT (A AND B);
```

**기억할 점.** 모두 참인 경우에만 결과가 0이다.

### PLC-06-006 — 부정 논리합 (NOR)

#### 핵심 개념

두 입력에 요청이 모두 없을 때 대기 상태를 표시하려면 NOR를 쓴다. 둘 중 어느 요청이라도 들어오면 대기를 종료한다.

#### 적용 예

NOT (A OR B)는 NOT A AND NOT B와 같다. A=0, B=1일 때 B접점 하나가 열려 Idle이 꺼진다.

#### LD·ST 예제

![LD 006 부정 논리합의 회로](figures/ld-006.svg)

**LD 006.** N1의 두 B접점이 직렬로 이어져 둘 다 0일 때만 코일이 켜진다.

**ST 예제**

```iecst
(* 요청 단서가 하나도 없을 때 대기 상태다. *)
Idle := NOT (A OR B);
```

**기억할 점.** NOR는 입력이 모두 거짓일 때만 참이다.

### PLC-06-007 — 배타적 논리합의 부정 (XNOR)

#### 핵심 개념

두 상태가 같은 경우만 일치 표시를 켠다. XNOR는 XOR 결과를 반전한 연산이므로 00과 11에서 참이다.

#### 적용 예

복제된 센서 A와 B가 둘 다 꺼져 있으면 Match는 1이다. 이것을 장비 준비 완료로 해석하려면 값이 같다는 사실 외에 별도 운전 조건이 필요할 수 있다.

#### LD·ST 예제

![LD 007 배타적 논리합의 부정의 회로](figures/ld-007.svg)

**LD 007.** N1 위쪽 가지는 둘 다 1, 아래쪽 가지는 둘 다 0을 검사한다.

**ST 예제**

```iecst
(* 일치 여부는 두 입력이 모두 OFF인 경우도 포함한다. *)
Match := NOT (A XOR B);
```

**기억할 점.** 일치 여부와 실제 상태 값은 다른 정보다.

## 2. 마스크와 여러 비트의 조립

### PLC-06-008 — 비트 마스킹 (Bit Masking)

#### 핵심 개념

상태 워드 중 관심 있는 위치만 읽으려면 그 위치가 1인 마스크를 AND한다. 결과에서 마스크가 0인 자리는 모두 지워진다.

#### 적용 예

Status=0x00B6에 Mask=0x000F를 적용하면 0x0006이다. 선택한 비트들은 여전히 원래 자리다. 필드 번호의 시작을 0으로 옮기려면 필요에 따라 추가로 오른쪽 시프트한다.

#### LD·ST 예제

![LD 008 비트 마스킹의 회로](figures/ld-008.svg)

**LD 008.** N1에서 AND 블록의 두 입력에 Status와 0x000F를 연결한다.

**ST 예제**

```iecst
(* 하위 네 자리만 유지한다. *)
Selected := Status AND WORD#16#000F;
```

**기억할 점.** 마스크는 원본을 바꾸지 않고 결과에 남길 위치를 고른다.

### PLC-06-009 — 비트 켜기 (Bit Set)

#### 핵심 개념

지정한 비트를 켜되 나머지 상태를 보존하려면 OR를 쓴다. 마스크의 1인 자리만 결과를 강제로 참으로 만든다.

#### 적용 예

Flags=0x0001에서 비트 3을 설정하면 0x0009가 된다. 같은 비트를 다시 설정해도 값은 그대로다. 플래그 워드를 여러 네트워크가 쓰면 업데이트 순서를 명시해야 한다.

#### LD·ST 예제

![LD 009 비트 켜기의 회로](figures/ld-009.svg)

**LD 009.** N1의 OR 블록은 기존 Flags와 비트 3 마스크를 합쳐 Flags에 다시 쓴다.

**ST 예제**

```iecst
(* 비트 3만 1로 설정한다. *)
Flags := Flags OR WORD#16#0008;
```

**기억할 점.** 변경할 자리의 마스크는 1, 유지할 자리의 마스크는 0이다.

### PLC-06-010 — 비트 지우기 (Bit Clear)

#### 핵심 개념

지정한 비트를 끄려면 해당 비트만 0인 보존 마스크를 AND한다. 기존에 알고 있는 제거 마스크를 NOT해서 보존 마스크를 만들 수 있다.

#### 적용 예

Flags=0x000D에서 0x0004 위치를 지우면 0x0009가 된다. 제거 마스크를 그냥 AND하면 오히려 지우려던 자리만 남으므로 두 마스크를 혼동하지 않는다.

#### LD·ST 예제

![LD 010 비트 지우기의 회로](figures/ld-010.svg)

**LD 010.** N1이 제거 마스크를 반전하고 N2가 기존 Flags에 보존 마스크를 적용한다.

**ST 예제**

```iecst
(* 제거 마스크를 반전해 보존 마스크로 바꾼다. *)
Keep := NOT WORD#16#0004;
Flags := Flags AND Keep;
```

**기억할 점.** NOT의 결과 폭은 Flags와 같은 WORD로 맞춘다.

### PLC-06-011 — 비트 뒤집기 (Bit Toggle)

#### 핵심 개념

마스크의 1인 비트만 반전하려면 XOR를 쓴다. 0인 자리는 기존 상태를 그대로 통과한다.

#### 적용 예

Flags=0x000D에 0x0004를 적용하면 0x0009다. 한 번 더 수행하면 0x000D가 된다. 버튼을 누른 동안 매 스캔 수행하면 여러 번 반전되므로 한 번만 처리할 사건으로 제한한다.

#### LD·ST 예제

![LD 011 비트 뒤집기의 회로](figures/ld-011.svg)

**LD 011.** N1의 Pulse 접점이 닫힐 때만 XOR 블록이 활성화된다.

**ST 예제**

```iecst
(* Pulse는 이번 호출에서 한 번 처리할 토글 사건이다. *)
IF Pulse THEN
    Flags := Flags XOR WORD#16#0004;
END_IF;
```

**기억할 점.** 토글은 같은 명령을 반복 실행하면 결과가 달라진다.

### PLC-06-012 — 비트 검사 (Bit Test)

#### 핵심 개념

특정 위치가 1인지 확인하려면 해당 비트만 남긴 뒤 결과가 0인지 비교한다. 마스크에 여러 비트가 있다면 이 방식은 그중 하나라도 참인지를 검사한다.

#### 적용 예

Status=0x000C에서 비트 2 마스크 0x0004를 적용하면 0x0004가 남아 Present가 1이다. 0x0008만 켜진 값에서는 결과가 0이다.

#### LD·ST 예제

![LD 012 비트 검사의 회로](figures/ld-012.svg)

**LD 012.** N1이 WORD를 마스킹하고 N2에서 0과의 비교 결과를 코일로 보낸다.

**ST 예제**

```iecst
(* 비트 2만 분리한 뒤 BOOL로 판정한다. *)
Masked := Status AND WORD#16#0004;
Present := Masked <> WORD#0;
```

**기억할 점.** 검사 결과의 형식은 BOOL이며 비트 위치를 유지하려면 마스크 결과를 사용한다.

### PLC-06-013 — 비트 필드 추출 (Bit Field Extraction)

#### 핵심 개념

연속한 여러 비트가 하나의 숫자를 나타낼 때 필드 전체를 분리해 일반 값으로 읽는다. 시작 자리만큼 오른쪽으로 이동하고 필요한 폭만 남긴다.

#### 적용 예

0x00B6의 비트 4–6을 읽으면, 오른쪽으로 네 칸 이동한 0x000B에서 0x0007을 AND해 3을 얻는다. 입력 상위 비트가 이동해 따라오더라도 마스크가 나머지를 지운다.

#### LD·ST 예제

![LD 013 비트 필드 추출의 회로](figures/ld-013.svg)

**LD 013.** N1은 비트 4를 위치 0으로 옮기고, N2는 하위 3비트를 남긴다.

**ST 예제**

```iecst
(* 비트 4–6을 0–7 범위의 값으로 옮긴다. *)
Shifted := SHR(Raw, 4);
Field := Shifted AND WORD#16#0007;
```

**기억할 점.** 필드의 시작 위치, 비트 폭, 부호 유무를 함께 기록한다.

### PLC-06-014 — 비트 필드 삽입 (Bit Field Insertion)

#### 핵심 개념

기존 워드 일부를 바꾸려면 목적 필드를 먼저 지우고 새 값을 제자리로 옮긴 뒤 OR한다. 새 값이 허용된 필드 폭을 넘으면 주변 비트로 번지지 않게 먼저 제한한다.

#### 적용 예

원본 0x00B6의 비트 4–6에 5를 쓰면 0x00D6이 된다. 비트 7과 하위 네 비트는 그대로 남는다. 기존 필드의 1을 0으로 바꿀 수 있어야 하므로 OR만으로는 충분하지 않다.

![비트 필드를 지운 뒤 새 값을 삽입하는 예](figures/field-insertion.svg)

**그림 2.** 새 값 5를 원래 필드의 시작 위치인 비트 4로 옮겨 끼운다.

<!-- 다음 페이지 -->
#### LD·ST 예제

![LD 014 비트 필드 삽입의 회로](figures/ld-014.svg)

**LD 014.** N1이 원래 필드를 지운다. N2·N3이 새 값을 제한해 이동하고 N4에서 합친다.

**ST 예제**

```iecst
(* 기존 필드와 새 값에 각각 폭 제한을 적용한다. *)
Base := Raw AND WORD#16#FF8F;
Value3 := NewValue AND WORD#16#0007;
Placed := SHL(Value3, 4);
Result := Base OR Placed;
```

**기억할 점.** 지울 필드 마스크와 삽입 값 마스크의 기준 위치가 서로 다름을 확인한다.

### PLC-06-015 — 비트 패킹 (Bit Packing)

#### 핵심 개념

여러 BOOL이나 작은 필드를 하나의 워드에 넣어 저장하거나 전송할 수 있다. 각 신호의 위치를 미리 정하고 사용하지 않는 자리를 0으로 준비한다.

#### 적용 예

예제에서 Ready는 비트 0, Busy는 비트 1, Fault는 비트 2다. Ready와 Fault만 참이면 0x0005가 된다. 각 신호를 끄는 경우에도 새 패킷에 이전 비트가 남지 않도록 시작값은 0으로 둔다.

#### LD·ST 예제

![LD 015 비트 패킹의 회로](figures/ld-015.svg)

**LD 015.** N1에서 워드를 0으로 준비한다. N2–N4가 각 BOOL의 A접점으로 해당 위치를 설정한다.

**ST 예제**

```iecst
Packed := WORD#0;
IF Ready THEN Packed := Packed OR WORD#16#0001; END_IF;
IF Busy THEN Packed := Packed OR WORD#16#0002; END_IF;
IF Fault THEN Packed := Packed OR WORD#16#0004; END_IF;
```

**기억할 점.** 송신기와 수신기가 같은 비트 번호표를 사용해야 한다. PLC-05-005는 비트 2를 사용해 카운터의 순환과 초기화를 구분한다.

### PLC-06-016 — 비트 언패킹 (Bit Unpacking)

#### 핵심 개념

전송된 워드에서 관심 있는 비트를 각각 읽어 이름이 있는 BOOL로 바꾼다. 프로그램 전체에서 숫자 마스크를 반복해서 사용하는 대신 한곳에서 변환할 수 있다.

#### 적용 예

Packed=0x0005에서는 Ready=1, Busy=0, Fault=1이다. 읽기 중에 워드가 바뀌면 서로 다른 시점의 상태가 섞일 수 있으므로 같은 스캔에 확보한 복사본을 사용한다.

<!-- 다음 페이지 -->
#### LD·ST 예제

![LD 016 비트 언패킹의 회로](figures/ld-016.svg)

**LD 016.** N1–N6은 각 마스크를 적용하고 결과가 0이 아닌지를 모두 같은 워드에서 확인한다.

**ST 예제**

```iecst
Ready := (Packed AND WORD#16#0001) <> WORD#0;
Busy := (Packed AND WORD#16#0002) <> WORD#0;
Fault := (Packed AND WORD#16#0004) <> WORD#0;
```

**기억할 점.** 패킹과 언패킹은 같은 스냅숏과 위치 정의를 사용해야 한다.

### PLC-06-017 — BOOL 배열을 WORD로 (BOOL Array to WORD)

#### 핵심 개념

배열 인덱스를 비트 번호로 대응시키면 여러 입력을 반복문으로 묶을 수 있다. 16개의 BOOL은 WORD 한 개의 0–15번 비트에 대응한다.

#### 적용 예

예제는 읽기 쉬운 두 채널만 보여 준다. Signals[0]=0, Signals[1]=1이면 결과는 0x0002다. 나중에 16개로 늘리면 인덱스 15를 넘어 시프트하지 않는지 점검한다.

#### LD·ST 예제

![LD 017 BOOL 배열을 WORD로의 회로](figures/ld-017.svg)

**LD 017.** N1에서 0을 쓰고 N2·N3은 반복문 두 호출에 해당하는 마스크를 펼쳐 그린다.

**ST 예제**

```iecst
Packed := WORD#0;
FOR I := 0 TO 1 DO
    IF Signals[I] THEN
        Packed := Packed OR SHL(WORD#1, I);
    END_IF;
END_FOR;
```

**기억할 점.** 비트 0과 배열의 첫 원소가 대응하는지 수신측과 확인한다.

### PLC-06-018 — WORD를 BOOL 배열로 (WORD to BOOL Array)

#### 핵심 개념

시프트한 1을 마스크로 쓰면 WORD의 각 자리를 배열 원소로 옮길 수 있다. 원본 워드는 그대로 보존하면서 상태 표시를 만들 수 있다.

#### 적용 예

Packed=0x0002를 두 채널로 펼치면 Signals[0]=0, Signals[1]=1이다. 결과 배열에 이번 값으로 매번 대입해야 원본이 0으로 바뀌었을 때 이전 값도 사라진다.

#### LD·ST 예제

![LD 018 WORD를 BOOL 배열로의 회로](figures/ld-018.svg)

**LD 018.** N1–N4는 두 채널의 AND와 비교를 펼쳐 놓은 것이다.

**ST 예제**

```iecst
FOR I := 0 TO 1 DO
    Signals[I] := (Packed AND SHL(WORD#1, I)) <> WORD#0;
END_FOR;
```

**기억할 점.** 배열 범위 밖 비트가 사용 중이라면 그대로 무시할지 오류로 처리할지 정의한다.

### PLC-06-019 — 비트열 자료형 폭 처리 (BYTE / WORD / DWORD / LWORD)

#### 핵심 개념

일반적으로 BYTE, WORD, DWORD, LWORD는 각각 8, 16, 32, 64비트 비트열을 뜻한다. 같은 0x80이라도 자료형에 따라 최상위 비트인지 여부가 달라진다.

#### 적용 예

예제에서는 BYTE 0x80을 WORD로 넓혀 0x0080을 얻고, 기존 BYTE의 비트 7을 검사한다. DWORD의 비트 31이나 LWORD의 비트 63을 다룰 때는 해당 폭의 상수와 블록을 사용한다.

#### LD·ST 예제

![LD 019 비트열 자료형 폭 처리의 회로](figures/ld-019.svg)

**LD 019.** N1에서 폭을 넓히고 N2·N3에서 원래 BYTE의 최상위 비트를 검사한다.

**ST 예제**

```iecst
(* 비트열의 폭을 확장해도 원래의 비트 7은 같은 위치다. *)
Wide := BYTE_TO_WORD(Small);
Masked := Wide AND WORD#16#0080;
HighInByte := Masked <> WORD#0;
```

**기억할 점.** 폭, 리터럴 자료형, 시프트 범위를 함께 확인한다.

## 3. 시프트·회전과 바이트 순서

### PLC-06-020 — 왼쪽 시프트 (SHL)

#### 핵심 개념

비트들을 지정된 칸 수만큼 왼쪽으로 밀고 오른쪽 빈자리에 0을 채운다. 자료형 폭을 벗어난 비트는 결과에서 사라진다.

#### 적용 예

WORD 값 0x8001을 한 칸 왼쪽으로 옮기면 0x0002가 된다. 앞의 1이 잘리므로 값이 범위를 벗어나는 경우 산술적인 두 배와 결과가 달라진다.

#### LD·ST 예제

![LD 020 왼쪽 시프트의 회로](figures/ld-020.svg)

**LD 020.** N1의 SHL에 Raw와 이동량 1을 전달하고 Result를 읽는다.

**ST 예제**

```iecst
(* WORD 폭으로 한 칸 이동한다. *)
Result := SHL(Raw, 1);
```

**기억할 점.** 값을 잃으면 안 되는 계산은 왼쪽으로 사라지는 비트를 먼저 확인한다.

### PLC-06-021 — 오른쪽 시프트 (SHR)

#### 핵심 개념

비트열을 오른쪽으로 옮기고 왼쪽 빈자리를 0으로 채운다. 필드 추출이나 하위 자리 제거에 쓸 수 있다.

#### 적용 예

WORD 0x8001을 오른쪽으로 한 칸 옮기면 0x4000이다. 부호 비트를 유지해야 하는 산술 시프트에는 일반 SHR만 쓰면 결과가 달라진다.

#### LD·ST 예제

![LD 021 오른쪽 시프트의 회로](figures/ld-021.svg)

**LD 021.** N1의 SHR에 WORD와 이동량 1을 넣는다.

**ST 예제**

```iecst
(* 이 연산은 부호를 해석하지 않는 WORD 시프트다. *)
Result := SHR(Raw, 1);
```

**기억할 점.** 오른쪽 끝에서 잘린 비트는 SHR 결과에 남지 않는다.

### PLC-06-022 — 왼쪽 회전 (ROL)

#### 핵심 개념

왼쪽 끝에서 빠져나간 비트를 오른쪽 끝으로 되돌린다. 시프트와 달리 자료형 내부의 1의 개수는 유지된다.

#### 적용 예

WORD에서 0x8001을 한 칸 왼쪽으로 회전하면 0x0003이다. 상위 비트가 하위로 돌아왔기 때문이다.

![같은 16비트 입력에서 SHL과 ROL의 차이](figures/shift-and-rotate.svg)

**그림 3.** SHL의 출력은 0x0002, ROL의 출력은 0x0003이다.

#### LD·ST 예제

![LD 022 왼쪽 회전의 회로](figures/ld-022.svg)

**LD 022.** N1에서 ROL 블록을 호출한다. 맨 왼쪽 비트는 사라지지 않고 위치 0에 들어간다.

**ST 예제**

```iecst
(* WORD 16비트 전체를 회전한다. *)
Rotated := ROL(Raw, 1);
```

**기억할 점.** DWORD에서 같은 숫자를 돌리면 경계가 달라지므로 입력 폭을 먼저 고정한다.

### PLC-06-023 — 오른쪽 회전 (ROR)

#### 핵심 개념

오른쪽 끝에서 빠져나간 비트를 최상위 자리로 되돌린다. 표현 폭의 처음과 끝을 연결한 순환 상태를 구성할 수 있다.

#### 적용 예

WORD에서 0x0003을 오른쪽으로 한 칸 회전하면 0x8001이다. 같은 폭에서 앞선 ROL을 한 칸 되돌린 결과다.

#### LD·ST 예제

![LD 023 오른쪽 회전의 회로](figures/ld-023.svg)

**LD 023.** N1의 ROR 결과를 Rotated에 쓴다.

**ST 예제**

```iecst
(* 위치 0의 1은 WORD의 위치 15로 이동한다. *)
Rotated := ROR(Raw, 1);
```

**기억할 점.** 작은 논리 영역 안에서만 회전해야 하면 그 영역의 폭을 별도로 구현한다.

### PLC-06-024 — 산술 시프트 (Arithmetic Shift)

#### 핵심 개념

부호 있는 값의 오른쪽 이동에서 최상위 부호 비트를 유지한다. 이 예제는 16비트 패턴을 오른쪽으로 옮긴 후 원래 부호 비트를 되돌린다.

#### 적용 예

0xFFFC는 16비트 2의 보수로 −4이고, 한 칸 산술 시프트하면 0xFFFE로 −2다. 일반 SHR만 하면 0x7FFE로 양수의 패턴이 된다.

#### LD·ST 예제

![LD 024 산술 시프트의 회로](figures/ld-024.svg)

**LD 024.** N1이 부호 비트를 분리하고 N2가 논리 시프트를 수행한다. N3에서 부호를 복원한다.

**ST 예제**

```iecst
(* 이동 결과의 최상위 자리에 기존 부호 비트를 복원한다. *)
Sign := Raw AND WORD#16#8000;
Moved := SHR(Raw, 1);
Result := Moved OR Sign;
```

**기억할 점.** 여러 칸을 옮기려면 밀려난 상위 칸 모두에 부호를 채워야 한다.

### PLC-06-025 — 논리 시프트 (Logical Shift)

#### 핵심 개념

빈자리를 0으로 채우는 이동이다. 부호 있는 값의 크기 계산이 아니라 패턴 위치를 바꾸는 데 적합하다.

#### 적용 예

WORD 0xF000을 네 칸 오른쪽으로 옮기면 0x0F00이다. 가장 높은 자리를 읽던 부호나 플래그는 보존되지 않으므로 먼저 필요한 메타데이터를 분리한다.

#### LD·ST 예제

![LD 025 논리 시프트의 회로](figures/ld-025.svg)

**LD 025.** N1은 네 칸을 이동시키며 상위 네 자리는 0으로 채운다.

**ST 예제**

```iecst
Result := SHR(Raw, 4);
```

**기억할 점.** 비트 추출에 사용한 시프트와 부호 유지가 필요한 시프트를 구분한다.

### PLC-06-026 — 지정 폭 비트 회전 (Bit Rotation)

#### 핵심 개념

실제 자료형의 일부만 회전할 때는 ROL의 경계가 원하는 폭과 다른지 확인한다. 아래는 WORD의 하위 4비트만 사용해 왼쪽으로 한 칸 회전하는 예다.

#### 적용 예

하위 4비트 1001은 0011이 된다. 비트 3을 하위 자리로 가져온 뒤, 왼쪽으로 이동한 나머지 부분에서는 폭을 넘은 비트를 지운다.

<!-- 다음 페이지 -->
#### LD·ST 예제

![LD 026 지정 폭 비트 회전의 회로](figures/ld-026.svg)

**LD 026.** N1–N2가 회전 영역과 반환 비트를 분리한다. N3–N5는 이동 결과를 제한해 반환 비트와 합친다.

**ST 예제**

```iecst
Low4 := Raw AND WORD#16#000F;
Carry := SHR(Low4, 3);
Moved := SHL(Low4, 1) AND WORD#16#000F;
Result := Moved OR Carry;
```

**기억할 점.** 논리적인 회전 폭과 저장 자료형 폭을 같다고 가정하지 않는다.

### PLC-06-027 — 비트 순서 반전 (Bit Reversal)

#### 핵심 개념

워드 또는 지정된 필드 내에서 비트 번호를 역순으로 배열한다. 비트 값을 반전하는 NOT과 달리 0과 1의 개수는 그대로다.

#### 적용 예

4비트에서 1100의 순서를 뒤집으면 0011이다. 네 자리만 대상으로 정했다면 비트 4 이상의 원본 값은 이번 결과에 포함되지 않는다.

#### ST 예제

```iecst
Result := WORD#0;
FOR I := 0 TO 3 DO
    IF (Raw AND SHL(WORD#1, I)) <> WORD#0 THEN
        Result := Result OR SHL(WORD#1, 3-I);
    END_IF;
END_FOR;
```

**기억할 점.** 순서를 바꾸는 영역의 폭을 송수신기 사이에 명시한다.

<!-- 다음 페이지 -->
#### LD 회로

![LD 027 비트 순서 반전의 회로](figures/ld-027.svg)

**LD 027.** N1에서 결과를 0으로 준비하고 N2–N9가 각 비트를 검사해 대칭 위치에 설정한다.

### PLC-06-028 — 바이트 교환 (Byte Swapping)

#### 핵심 개념

16비트 WORD의 상위와 하위 바이트를 맞바꾼다. 네트워크나 다른 장비가 같은 숫자를 서로 다른 바이트 순서로 표현할 때 사용한다.

#### 적용 예

0x1234를 바꾸면 0x3412다. 하위 바이트는 왼쪽으로 여덟 칸, 상위 바이트는 오른쪽으로 여덟 칸 옮긴 뒤 겹치지 않는 자리를 합친다.

#### LD·ST 예제

![LD 028 바이트 교환의 회로](figures/ld-028.svg)

**LD 028.** N1·N2가 WORD의 각 바이트를 반대쪽으로 옮기고 N3가 합친다.

**ST 예제**

```iecst
LeftPart := SHL(Raw, 8);
RightPart := SHR(Raw, 8);
Swapped := LeftPart OR RightPart;
```

**기억할 점.** 교환을 두 번 하면 원래 값으로 돌아오는지 확인한다.

### PLC-06-029 — 워드 교환 (Word Swapping)

#### 핵심 개념

32비트 값이 두 개의 16비트 레지스터로 전달될 때 레지스터 순서를 맞바꾼다. 워드 안의 바이트 순서는 그대로 유지한다.

#### 적용 예

DWORD 0x11223344를 두 워드로 보면 0x1122와 0x3344다. 교환한 값은 0x33441122다. 같은 장비라도 32비트 값의 두 레지스터 순서와 각 레지스터 내부 바이트 순서는 별도 설정일 수 있다.

#### LD·ST 예제

![LD 029 워드 교환의 회로](figures/ld-029.svg)

**LD 029.** N1·N2는 DWORD 폭에서 두 레지스터 위치를 서로 바꾸고 N3가 합친다.

**ST 예제**

```iecst
LeftPart := SHL(Raw, 16);
RightPart := SHR(Raw, 16);
Swapped := LeftPart OR RightPart;
```

**기억할 점.** WORD가 입력이 되면 시프트 폭에 맞는 결과를 얻을 수 없으므로 DWORD로 계산한다.

### PLC-06-030 — 엔디언 변환 (Endianness Conversion)

#### 핵심 개념

연속한 바이트가 다중 바이트 수를 어떤 순서로 나타내는지 정의한다. 이 예제에서는 먼저 받은 바이트가 상위 자리인 16비트 빅엔디언 필드를 조립한다.

#### 적용 예

배열 첫 원소가 0x12, 둘째가 0x34라면 결과는 0x1234다. 리틀엔디언 필드라면 어느 바이트를 왼쪽으로 옮길지가 바뀐다. PLC의 메모리 자체 순서보다 프레임에서 관측한 바이트와 프로토콜 명세를 기준으로 정한다.

![빅엔디언 프레임의 BYTE를 WORD로 조립](figures/byte-order.svg)

**그림 4.** 먼저 받은 0x12가 상위 바이트이고 다음 0x34가 하위 바이트다.

<!-- 다음 페이지 -->
#### LD·ST 예제

![LD 030 엔디언 변환의 회로](figures/ld-030.svg)

**LD 030.** N1·N2는 두 BYTE를 WORD로 넓힌다. N3이 첫 바이트를 상위에 두고 N4가 두 자리를 합친다.

**ST 예제**

```iecst
High := BYTE_TO_WORD(Byte0);
Low := BYTE_TO_WORD(Byte1);
Shifted := SHL(High, 8);
Decoded := Shifted OR Low;
```

**기억할 점.** 0x1234처럼 자리 차이가 눈에 보이는 테스트 벡터로 변환을 확인한다.

## 4. 켜진 비트를 세고 찾기

### PLC-06-031 — 켜진 비트 수 계산 (Population Count)

#### 핵심 개념

한 워드에 들어 있는 1의 개수를 센다. 여러 진단 채널 중 활성인 개수가 필요한 경우 각 채널의 위치를 하나씩 확인해 누적한다.

#### 적용 예

예제는 하위 네 자리만 검사한다. 0x000D는 1101이므로 개수는 3이다. WORD 전체로 확대할 때는 반복 범위를 0–15로 바꾼다.

#### ST 예제

```iecst
Count := 0;
FOR I := 0 TO 3 DO
    IF (Bits AND SHL(WORD#1, I)) <> WORD#0 THEN
        Count := Count + 1;
    END_IF;
END_FOR;
```

**기억할 점.** 정해진 네 자리를 모두 확인하므로 입력 패턴에 따라 반복 횟수가 바뀌지 않는다.

<!-- 다음 페이지 -->
#### LD 회로

![LD 031 켜진 비트 수 계산의 회로](figures/ld-031.svg)

**LD 031.** N1에서 초기화한다. 뒤 네 쌍의 네트워크는 각 비트의 마스크와 조건부 덧셈을 펼쳐 놓은 것이다.

### PLC-06-032 — 해밍 무게 (Hamming Weight)

#### 핵심 개념

같은 폭으로 표현한 비트열에서 1인 자리의 개수다. 구현은 population count와 같고, 여기서는 동시에 켜진 상태 비트의 수를 경보 해석에 이용한다.

#### 적용 예

네 입력의 1001은 무게가 2다. 값이 2라는 뜻이 아니라 서로 다른 두 위치가 켜졌다는 뜻이다. 어느 입력이 켜졌는지는 원본 워드나 마스크를 같이 봐야 한다.

#### ST 예제

```iecst
Weight := 0;
FOR I := 0 TO 3 DO
    IF (Bits AND SHL(WORD#1, I)) <> WORD#0 THEN
        Weight := Weight + 1;
    END_IF;
END_FOR;
```

**기억할 점.** 해밍 무게는 위치 정보 없이 켜진 개수만 나타낸다.

<!-- 다음 페이지 -->
#### LD 회로

![LD 032 해밍 무게의 회로](figures/ld-032.svg)

**LD 032.** 하위 4비트를 차례로 확인하고 참인 자리에만 Weight를 1씩 더한다.

### PLC-06-033 — 해밍 거리 (Hamming Distance)

#### 핵심 개념

같은 폭의 두 비트열에서 서로 다른 위치의 개수다. 먼저 XOR로 변화 비트를 만들고, 결과의 1 개수를 센다.

#### 적용 예

1101과 1000의 XOR는 0101이므로 하위 네 비트의 거리는 2다. 숫자 두 개의 차를 빼는 연산과는 목적과 결과가 다르다.

![XOR 결과에서 서로 다른 위치의 개수 계산](figures/hamming-distance.svg)

**그림 5.** XOR 결과에 1이 두 개이므로 해밍 거리는 2다.

#### ST 예제

```iecst
Different := A XOR B;
Distance := 0;
FOR I := 0 TO 3 DO
    IF (Different AND SHL(WORD#1, I)) <> WORD#0 THEN
        Distance := Distance + 1;
    END_IF;
END_FOR;
```

**기억할 점.** 비교 전에 두 입력을 같은 폭과 같은 시점으로 맞춘다.

<!-- 다음 페이지 -->
#### LD 회로

![LD 033 해밍 거리의 회로](figures/ld-033.svg)

**LD 033.** N1에서 달라진 위치를 표시하고 N2 이후에서 그 마스크의 하위 네 비트를 센다.

### PLC-06-034 — 최하위 비트를 지워 세기 (Brian Kernighan's Algorithm)

#### 핵심 개념

0이 아닌 정수 x에 대해 x AND (x−1)은 가장 낮은 1 하나를 지운다. 이 연산을 남은 값이 0이 될 때까지 반복하면 반복 횟수가 원래 1의 개수다.

#### 적용 예

0x000D는 0x000C, 0x0008, 0 순으로 바뀌므로 세 번이다. 아래 예제는 Start에서 값을 복사한 뒤 한 스캔에 한 비트를 처리한다. 새 Start가 들어오면 집계를 다시 시작한다.

#### ST 예제

```iecst
IF Start THEN
    Work := Bits;
    Count := 0;
ELSIF Work <> WORD#0 THEN
    Previous := UINT_TO_WORD(WORD_TO_UINT(Work) - UINT#1);
    Work := Work AND Previous;
    Count := Count + 1;
END_IF;
Done := Work = WORD#0;
```

**기억할 점.** 0에서 감산하지 않도록 확인한 후 가장 낮은 1을 지운다.

<!-- 다음 페이지 -->
#### LD 회로

![LD 034 최하위 비트를 지워 세기의 회로](figures/ld-034.svg)

**LD 034.** Start가 우선이다. Step을 새 Work가 쓰이기 전에 확보하고, 그 조건으로 감산과 누계를 한 번씩 수행한다.

### PLC-06-035 — 첫 번째 켜진 비트 찾기 (Find First Set Bit)

#### 핵심 개념

낮은 번호부터 검사해 처음 1인 위치에서 끝낸다. 반환 규약을 미리 정하면 비트 0이 켜진 것과 입력이 전부 0인 것을 구별할 수 있다.

#### 적용 예

하위 4비트 1010의 첫 위치는 1이다. 값이 0이면 이 예제는 Index에 −1을 넣는다. 마스크가 아니라 위치 번호가 결과다.

#### ST 예제

```iecst
Index := -1;
FOR I := 0 TO 3 DO
    IF (Bits AND SHL(WORD#1, I)) <> WORD#0 THEN
        Index := I;
        EXIT;
    END_IF;
END_FOR;
```

**기억할 점.** 첫 비트 번호를 0부터 셀지 1부터 셀지 계약에 포함한다.

<!-- 다음 페이지 -->
#### LD 회로

![LD 035 첫 번째 켜진 비트 찾기의 회로](figures/ld-035.svg)

**LD 035.** Index를 −1로 시작하고 0부터 3까지 검사한다. 이미 번호를 기록했다면 이후에는 덮어쓰지 않는다.

### PLC-06-036 — 마지막 켜진 비트 찾기 (Find Last Set Bit)

#### 핵심 개념

범위 안에서 가장 번호가 큰 1을 찾는다. 낮은 번호부터 훑으면서 참인 위치를 계속 기록하면 마지막으로 기록한 위치가 결과다.

#### 적용 예

하위 4비트 1010의 마지막 위치는 3이다. 입력이 0이면 어떤 갱신도 없어 Index는 −1로 남는다.

#### ST 예제

```iecst
Index := -1;
FOR I := 0 TO 3 DO
    IF (Bits AND SHL(WORD#1, I)) <> WORD#0 THEN
        Index := I;
    END_IF;
END_FOR;
```

**기억할 점.** 비교 범위를 벗어난 상위 비트를 일부러 무시했는지 확인한다.

<!-- 다음 페이지 -->
#### LD 회로

![LD 036 마지막 켜진 비트 찾기의 회로](figures/ld-036.svg)

**LD 036.** 낮은 자리부터 검사하며 참인 위치로 Index를 갱신한다. 높은 1이 낮은 1의 번호를 덮어쓴다.

### PLC-06-037 — 최하위 1 비트 분리 (Least Significant Bit Isolation)

#### 핵심 개념

가장 낮은 1만 켜진 마스크를 만든다. x−1을 반전한 값과 원본 x를 AND하면 낮은 위치의 1만 남는다.

#### 적용 예

0x002C에서 가장 낮게 켜진 위치는 비트 2여서 결과는 0x0004다. 0은 별도로 처리해 감산의 언더플로를 방지한다.

<!-- 다음 페이지 -->
#### LD·ST 예제

![LD 037 최하위 1 비트 분리의 회로](figures/ld-037.svg)

**LD 037.** 0이 아닌 경우에만 폭을 유지한 감산과 NOT을 수행한다. 마지막 AND가 최하위 1을 남긴다.

**ST 예제**

```iecst
IF Bits <> WORD#0 THEN
    MinusOne := UINT_TO_WORD(WORD_TO_UINT(Bits) - UINT#1);
    One := Bits AND NOT MinusOne;
ELSE
    One := WORD#0;
END_IF;
```

**기억할 점.** 결과 0x0004는 위치 번호 2와 값의 표현이 다르다.

### PLC-06-038 — 최상위 비트 검사 (Most Significant Bit Detection)

#### 핵심 개념

정해진 자료형 폭에서 가장 높은 자리 자체가 1인지 검사한다. 비어 있지 않은 워드의 최고 활성 위치를 찾는 문제와는 반환 규약이 다르다.

#### 적용 예

WORD는 비트 15가 최상위다. 0x8001은 HighBit가 참이지만, 0x4000은 활성 비트가 있어도 비트 15는 0이다. 16비트 부호를 판정하는 데도 이 마스크를 쓸 수 있다.

#### LD·ST 예제

![LD 038 최상위 비트 검사의 회로](figures/ld-038.svg)

**LD 038.** N1에서 비트 15만 남기고 N2가 BOOL로 검사한다.

**ST 예제**

```iecst
High := Bits AND WORD#16#8000;
HighBit := High <> WORD#0;
```

**기억할 점.** BYTE, WORD, DWORD를 바꾸면 최상위 마스크도 함께 바뀐다.

### PLC-06-039 — 최하위 1 비트 지우기 (Lowest Set Bit Clearing)

#### 핵심 개념

입력의 1 중 가장 낮은 자리 한 개를 끈다. 원본과 원본에서 1을 뺀 패턴이 공통으로 갖는 비트만 보존하면 된다.

#### 적용 예

0x002C의 하위 활성 자리를 지우면 0x0028이다. 가장 낮은 1 아래의 비트들은 감산 때문에 뒤집히지만 원본과 AND하는 과정에서 제거된다.

<!-- 다음 페이지 -->
#### LD·ST 예제

![LD 039 최하위 1 비트 지우기의 회로](figures/ld-039.svg)

**LD 039.** 0을 검사한 뒤 감산 결과를 원본과 AND한다. 0인 경우에는 0을 그대로 쓴다.

**ST 예제**

```iecst
IF Bits <> WORD#0 THEN
    MinusOne := UINT_TO_WORD(WORD_TO_UINT(Bits) - UINT#1);
    Cleared := Bits AND MinusOne;
ELSE
    Cleared := WORD#0;
END_IF;
```

**기억할 점.** 입력에 켜진 비트가 있으면 결과의 1 개수는 정확히 하나 줄어든다.

### PLC-06-040 — 2의 거듭제곱 판정 (Power of Two Detection)

#### 핵심 개념

부호 없는 정수에서 2의 거듭제곱은 1인 비트가 정확히 하나인 경우다. 최하위 1을 한 번 지웠을 때 0이 되는지 검사할 수 있다.

#### 적용 예

0x0008은 참이고 0x000C는 거짓이다. 값 0도 1인 비트가 없으므로 먼저 제외해야 한다.

<!-- 다음 페이지 -->
#### LD·ST 예제

![LD 040 2의 거듭제곱 판정의 회로](figures/ld-040.svg)

**LD 040.** 0 입력을 감산 경로에서 제외하고, 남은 비트가 없을 때만 IsPower 코일을 참으로 만든다.

**ST 예제**

```iecst
IsPower := FALSE;
IF Bits <> WORD#0 THEN
    MinusOne := UINT_TO_WORD(WORD_TO_UINT(Bits) - UINT#1);
    Remaining := Bits AND MinusOne;
    IsPower := Remaining = WORD#0;
END_IF;
```

**기억할 점.** 0을 제외하는 조건이 없으면 잘못 참으로 판정될 수 있다.

### PLC-06-041 — 정방향 비트 스캔 (Bit Scan Forward)

#### 핵심 개념

낮은 비트 번호부터 앞쪽으로 검색한다. 이 예제에서는 Found를 따로 내보내 유효하지 않은 Index를 장비 번호로 쓰는 실수를 막는다.

#### 적용 예

하위 4비트가 1010인 경우 Found=1이고 Index=1이다. 입력이 전부 0이면 Found=0이다. 마지막까지 Index의 초기값 −1을 보존한다.

#### ST 예제

```iecst
Index := -1;
FOR I := 0 TO 3 DO
    IF (Bits AND SHL(WORD#1, I)) <> WORD#0 THEN
        Index := I;
        EXIT;
    END_IF;
END_FOR;
Found := Index >= 0;
```

**기억할 점.** 제조사 전용 스캔 명령의 제로 입력 동작과 번호 기준을 확인한다.

<!-- 다음 페이지 -->
#### LD 회로

![LD 041 정방향 비트 스캔의 회로](figures/ld-041.svg)

**LD 041.** 0부터 3까지 검사하되 먼저 기록한 번호는 보존한다. 마지막 비교가 Found를 만든다.

### PLC-06-042 — 역방향 비트 스캔 (Bit Scan Reverse)

#### 핵심 개념

큰 비트 번호에서 낮은 번호로 검사한다. 높은 번호를 우선하는 표시나 진단에 사용할 수 있다.

#### 적용 예

하위 4비트가 1010이면 먼저 비트 3을 찾아 바로 끝난다. 원래 워드가 0이면 유효 결과가 없다. LD는 네 단계를 높은 번호부터 펼쳐 놓는다.

#### ST 예제

```iecst
Index := -1;
FOR I := 3 TO 0 BY -1 DO
    IF (Bits AND SHL(WORD#1, I)) <> WORD#0 THEN
        Index := I;
        EXIT;
    END_IF;
END_FOR;
Found := Index >= 0;
```

**기억할 점.** 최고 우선순위 위치 하나와 실제 켜진 전체 마스크를 구별한다.

<!-- 다음 페이지 -->
#### LD 회로

![LD 042 역방향 비트 스캔의 회로](figures/ld-042.svg)

**LD 042.** 비트 3부터 조사하고 이미 번호를 찾았다면 뒤 네트워크는 새 위치를 쓰지 않는다. 마지막에 Found를 판정한다.

## 5. 상태 워드·마스크·알람

### PLC-06-043 — 비트 단위 변경 검출 (Bitwise Change Detection)

#### 핵심 개념

두 샘플의 XOR로 변경된 위치를 기록한다. 모든 비트를 하나씩 순회하지 않아도 변경 위치를 워드 하나로 얻는다.

#### 적용 예

OldWord=0x0005, CurrentWord=0x0006이면 Changed=0x0003이다. 비트 0은 꺼졌고 비트 1은 켜졌다. 구체적인 방향은 현재값과 이전값을 함께 보면 알 수 있다.

#### LD·ST 예제

![LD 043 비트 단위 변경 검출의 회로](figures/ld-043.svg)

**LD 043.** N1에서 비교하고 N2가 이번 샘플을 다음 호출의 이전 값으로 저장한다.

**ST 예제**

```iecst
(* 기준값은 비교가 끝난 뒤 갱신한다. *)
Changed := CurrentWord XOR OldWord;
OldWord := CurrentWord;
```

**기억할 점.** 변경 워드는 에지 개수가 아니라 바뀐 위치의 집합이다.

### PLC-06-044 — 다중 신호 일괄 상승 에지 (Packed Rising Edges)

#### 핵심 개념

워드의 각 자리에서 현재가 1이고 이전이 0인 위치만 고른다. BOOL 상승 에지 식을 WORD 폭 전체에 한 번 적용하는 방식이다.

#### 적용 예

이전 0x0005에서 현재 0x0006으로 바뀌면 상승 위치는 비트 1이므로 Rising=0x0002다. 전원 투입 직후의 ON을 새 사건으로 보지 않으려면 비교 전에 이전 워드를 초기화한다.

#### LD·ST 예제

![LD 044 다중 신호 일괄 상승 에지의 회로](figures/ld-044.svg)

**LD 044.** N1은 전에 꺼져 있던 자리를 표시하고 N2가 현재 ON과 겹치는 위치를 남긴다.

**ST 예제**

```iecst
OldOff := NOT OldWord;
Rising := CurrentWord AND OldOff;
OldWord := CurrentWord;
```

**기억할 점.** 같은 샘플에서 하강도 계산한다면 기준 워드 저장을 두 계산 뒤로 미룬다.

### PLC-06-045 — 다중 신호 일괄 하강 에지 (Packed Falling Edges)

#### 핵심 개념

이전에 1이고 현재 0이 된 위치만 남긴다. 일괄 상승 식과 달리 현재 워드를 부정하고 이전 워드를 그대로 쓴다.

#### 적용 예

이전 0x0005와 현재 0x0006에서 Falling=0x0001이다. 비교를 수행한 다음 현재 워드를 저장한다.

#### LD·ST 예제

![LD 045 다중 신호 일괄 하강 에지의 회로](figures/ld-045.svg)

**LD 045.** N1에서 현재 OFF 위치를 만든다. N2는 이전 ON과 겹치는 자리만 하강으로 기록한다.

**ST 예제**

```iecst
NowOff := NOT CurrentWord;
Falling := OldWord AND NowOff;
OldWord := CurrentWord;
```

**기억할 점.** 입력의 논리 극성과 현장에서 관심 있는 물리 변화가 같은 방향인지 확인한다.

### PLC-06-046 — 다중 신호 상태 변경 분류 (Packed State Change Classification)

#### 핵심 개념

상승, 하강, 모든 변경을 같은 두 샘플에서 분류한다. 상태 화면은 변경 마스크를, 이력 기록은 상승·하강을 별도로 사용할 수 있다.

#### 적용 예

이전 0x0005에서 현재 0x0006으로 변하면 상승 0x0002, 하강 0x0001, 전체 변경 0x0003이다. 상승과 하강은 같은 자리에 동시에 나타나지 않는다.

![같은 샘플에서 상승과 하강의 비트 위치](figures/packed-transitions.svg)

**그림 6.** 이전과 현재 값을 바탕으로 비트 1 상승과 비트 0 하강을 분리한다.

<!-- 다음 페이지 -->
#### LD·ST 예제

![LD 046 다중 신호 상태 변경 분류의 회로](figures/ld-046.svg)

**LD 046.** N1이 변경 위치를 얻고 N2·N3이 현재·이전 상태로 방향을 분류한다. N4에서만 기준값을 갱신한다.

**ST 예제**

```iecst
Changed := CurrentWord XOR OldWord;
Rising := Changed AND CurrentWord;
Falling := Changed AND OldWord;
OldWord := CurrentWord;
```

**기억할 점.** Rising OR Falling은 Changed와 같고 Rising AND Falling은 0이다.

### PLC-06-047 — 빠진 비트 검출 (Missing Bit Detection)

#### 핵심 개념

필수 마스크에 있는 1 중 현재 상태에서 없는 자리를 찾는다. 성공 여부만 검사하는 것보다 어떤 조건이 빠졌는지 바로 표시할 수 있다.

#### 적용 예

Required=0x0007, Status=0x0005이면 빠진 위치는 비트 1이며 결과는 0x0002다. 필수 마스크에 속하지 않는 자리에는 1이 남지 않는다.

#### LD·ST 예제

![LD 047 빠진 비트 검출의 회로](figures/ld-047.svg)

**LD 047.** N1이 OFF 상태를 비트 1로 표시하고 N2가 그중 필수 위치만 남긴다.

**ST 예제**

```iecst
NotReady := NOT Status;
Missing := Required AND NotReady;
```

**기억할 점.** 빠진 항목의 이름은 필수 마스크와 같은 비트 번호표를 참조한다.

### PLC-06-048 — 필수 비트 마스크 (Required Bit Mask)

#### 핵심 개념

필수로 지정된 모든 조건이 참일 때만 준비 완료로 본다. Status AND Required 결과가 Required와 같으면 필수 비트들이 전부 켜져 있다.

#### 적용 예

Status=0x000D와 Required=0x0005에서는 결과가 참이다. Status의 추가 비트들은 허용된다. 이 예제에서는 필수 마스크 0은 잘못된 설정으로 보고 준비를 허가하지 않는다.

#### LD·ST 예제

![LD 048 필수 비트 마스크의 회로](figures/ld-048.svg)

**LD 048.** N1이 필수 비트를 분리하고 N2는 비어 있지 않은 마스크와 일치 여부를 검사한다.

**ST 예제**

```iecst
Selected := Status AND Required;
Ready := (Required <> WORD#0) AND (Selected = Required);
```

**기억할 점.** 마스크 0을 전체 허용으로 해석할지 설정 오류로 처리할지 정한다.

### PLC-06-049 — 금지 비트 마스크 (Forbidden Bit Mask)

#### 핵심 개념

금지된 상태가 하나라도 올라오면 막는다. 현재 워드와 금지 마스크의 AND가 0이 아니면 두 집합에 겹치는 상태가 있다.

#### 적용 예

Status의 비트 3이 켜져 있고 Forbidden=0x0008이면 Blocked가 참이다. 나머지 비트가 켜졌는데 금지 마스크에 없으면 이 검사에는 영향을 주지 않는다.

#### LD·ST 예제

![LD 049 금지 비트 마스크의 회로](figures/ld-049.svg)

**LD 049.** N1은 겹치는 비트를 구하고 N2가 금지 조건을 BOOL로 바꾼다.

**ST 예제**

```iecst
Conflict := Status AND Forbidden;
Blocked := Conflict <> WORD#0;
```

**기억할 점.** 금지 여부와 실제 걸린 비트들을 모두 진단에 남길 수 있다.

### PLC-06-050 — 동적 인터록 마스크 (Dynamic Interlock Mask)

#### 핵심 개념

운전 모드에 따라 필수 조건이 달라질 수 있다. 모드로 사용할 마스크를 정한 뒤 같은 스냅숏의 상태를 검사한다. 아래는 정상 제어용 허가 예제다.

#### 적용 예

수동에서는 비트 0만 필요하고 자동에서는 비트 0·1이 모두 필요하다고 하자. 넣어 둔 모드값이 유효하지 않으면 Permit이 켜지지 않는다. 안전 기능은 해당 시스템의 독립적인 요구에 따라 검증한다.

#### LD·ST 예제

![LD 050 동적 인터록 마스크의 회로](figures/ld-050.svg)

**LD 050.** N1·N2에서 모드별 마스크를 쓰고 N3·N4가 확보한 상태 워드를 검사한다.

**ST 예제**

```iecst
IF AutoMode THEN
    Required := WORD#16#0003;
ELSE
    Required := WORD#16#0001;
END_IF;
Selected := Status AND Required;
Permit := ModeValid AND (Selected = Required);
```

**기억할 점.** 모드 변경이 발생한 호출에서도 상태와 모드의 스냅숏이 일관되어야 한다.

### PLC-06-051 — 상태 워드 해석 (Status Word Decoding)

#### 핵심 개념

통신으로 받은 상태 워드를 이름이 있는 BOOL과 필드로 변환한다. 예제 장치의 비트 0은 운전, 비트 1은 고장, 비트 4–5는 모드 코드다.

#### 적용 예

Status=0x0023이라면 Running과 Fault가 모두 참이고 ModeCode=2다. 어떤 조합을 장비가 보고할 수 있는지는 프로토콜의 상태표를 따른다.

<!-- 다음 페이지 -->
#### LD·ST 예제

![LD 051 상태 워드 해석의 회로](figures/ld-051.svg)

**LD 051.** N1–N4로 BOOL을 얻고 N5·N6으로 모드 필드를 분리한다.

**ST 예제**

```iecst
Running := (Status AND WORD#16#0001) <> WORD#0;
Fault := (Status AND WORD#16#0002) <> WORD#0;
ModeCode := SHR(Status, 4) AND WORD#16#0003;
```

**기억할 점.** 매뉴얼의 비트 번호가 0부터 시작하는지 통신 정의와 대조한다.

### PLC-06-052 — 제어 워드 구성 (Control Word Encoding)

#### 핵심 개념

화면이나 상태 머신의 명령을 비트 번호표에 따라 하나의 제어 워드로 계산한다. 모든 필드를 하나의 결과로 계산하면 이전 명령이 쓰지 않는 자리에 남는 일을 피할 수 있다.

#### 적용 예

StartCmd가 비트 0, AckCmd가 비트 2이고 ModeCode는 비트 4–5라고 정의한다. ModeCode=2, StartCmd=1이면 Ctrl=0x0021이고 AckCmd까지 1이면 0x0025다.

#### LD·ST 예제

![LD 052 제어 워드 구성의 회로](figures/ld-052.svg)

**LD 052.** N1·N2가 모드 필드로 제어 워드를 새로 쓰고 N3·N4는 허용된 명령 비트를 붙인다.

**ST 예제**

```iecst
Mode2 := ModeCode AND WORD#16#0003;
Ctrl := SHL(Mode2, 4);
IF StartCmd THEN Ctrl := Ctrl OR WORD#16#0001; END_IF;
IF AckCmd THEN Ctrl := Ctrl OR WORD#16#0004; END_IF;
```

**기억할 점.** 명령이 펄스인지 유지값인지와 워드 전체의 쓰기 책임을 정의한다.

### PLC-06-053 — 알람 워드 관리 (Alarm Word Management)

#### 핵심 개념

이번에 관측한 알람을 저장해 운영자가 읽을 때까지 보존할 수 있다. 예제는 ClearMask에 지정된 저장 알람을 끄고, 같은 호출에 활성인 알람은 다시 나타나는 정책이다.

#### 적용 예

이전 알람이 0x0003이고 ClearMask=0x0001, NewActive=0x0004라면 다음 Stored는 0x0006이다. 해제한 비트 0이 여전히 활성이라면 NewActive에 들어 있어 다시 켜진다.

#### LD·ST 예제

![LD 053 알람 워드 관리의 회로](figures/ld-053.svg)

**LD 053.** N1·N2로 저장값 일부를 해제하고 N3에서 현재 활성 알람을 다시 합친다.

**ST 예제**

```iecst
Keep := NOT ClearMask;
Cleared := Stored AND Keep;
Stored := Cleared OR NewActive;
```

**기억할 점.** 현재 고장 상태, 저장 이력, 운영자 확인을 의미에 맞게 따로 구분한다.

### PLC-06-054 — 비트 플래그 관리 (Bit Flag Management)

#### 핵심 개념

여러 단계를 표시하는 워드에 세트와 클리어 요청을 합친다. 이 예제는 같은 비트가 동시에 세트·클리어된 호출에는 클리어가 우선이다.

#### 적용 예

Flags=0x0001, SetMask=0x0006, ClearMask=0x0002이면 0x0005가 된다. 세트만 적용하면 비트 1도 올라가지만 마지막에 지정 위치를 지운다.

#### LD·ST 예제

![LD 054 비트 플래그 관리의 회로](figures/ld-054.svg)

**LD 054.** N1에서 세트 요청을 반영하고 N2·N3에서 클리어 정책까지 확정한다.

**ST 예제**

```iecst
Requested := Flags OR SetMask;
Keep := NOT ClearMask;
Flags := Requested AND Keep;
```

**기억할 점.** 플래그의 공유 갱신은 한 태스크가 담당하도록 설계한다.

### PLC-06-055 — 비트 집합 (Bitset)

#### 핵심 개념

요소 번호를 비트 위치로 표현하는 집합이다. OR는 합집합, AND는 교집합을 뜻한다. NOT을 사용하면 폭에 해당하는 전체 영역의 여집합을 얻는다.

#### 적용 예

선택 장비 A가 {0,2}, 사용 가능한 장비 B가 {1,2}라면 워드는 0x0005와 0x0006이다. 교집합은 비트 2만 남은 0x0004, 합집합은 0x0007이다.

#### LD·ST 예제

![LD 055 비트 집합의 회로](figures/ld-055.svg)

**LD 055.** N1은 두 집합의 공통 장비를 고르고 N2는 어느 집합에든 속한 장비를 합친다.

**ST 예제**

```iecst
Common := Selected AND Available;
Either := Selected OR Available;
```

**기억할 점.** 번호와 의미의 대응표를 바꾸면 송신측·수신측과 화면을 함께 갱신한다.

## 6. 부호와 숫자 인코딩

### PLC-06-056 — 부호 있는 값과 없는 값 변환 (Signed / Unsigned Conversion)

#### 핵심 개념

같은 16비트 패턴이라도 부호 없는 수와 2의 보수 부호 있는 수는 해석이 다르다. 이 예제는 16비트 WORD를 폭이 더 넓은 수로 바꾼 뒤 부호 규칙을 명시적으로 적용한다.

#### 적용 예

Raw=0xFFFF이면 부호 없는 값은 65,535다. 16비트 부호 있는 값으로 읽으면 65,536을 빼서 −1이 된다. 0x7FFF는 부호 비트가 없으므로 32,767로 남는다.

<!-- 다음 페이지 -->
#### LD·ST 예제

![LD 056 부호 있는 값과 없는 값 변환의 회로](figures/ld-056.svg)

**LD 056.** N1·N2는 16비트 전 범위를 보존할 수 있는 폭으로 변환한다. N3 이후에만 부호 규칙을 적용한다.

**ST 예제**

```iecst
Unsigned := WORD_TO_UDINT(Raw);
Wide := UDINT_TO_DINT(Unsigned);
IF Wide >= DINT#32768 THEN
    SignedValue := Wide - DINT#65536;
ELSE
    SignedValue := Wide;
END_IF;
```

**기억할 점.** 통신 사양의 부호와 폭을 먼저 해석하고 범위가 좁은 형식으로 바로 변환하지 않는다.

### PLC-06-057 — 2의 보수 인코딩 (Two's Complement)

#### 핵심 개념

16비트 2의 보수 패턴에서 음수는 값에 65,536을 더한 비트열로 나타낼 수 있다. 이 예제의 Value는 −32,768부터 32,767 범위의 DINT다.

#### 적용 예

−2를 인코딩하면 65,534에 해당하는 0xFFFE다. 2는 0x0002다. 범위 밖 입력을 받는 도구에서는 인코딩 전에 저장이나 오류 처리 정책을 정한다.

#### LD·ST 예제

![LD 057 2의 보수 인코딩의 회로](figures/ld-057.svg)

**LD 057.** N1이 음수를 판정하고 N2·N3이 양수 범위의 패턴 숫자를 만든다. N4에서 WORD로 옮긴다.

**ST 예제**

```iecst
IF Value < 0 THEN
    Encoded := Value + DINT#65536;
ELSE
    Encoded := Value;
END_IF;
Bits := DINT_TO_WORD(Encoded);
```

**기억할 점.** 정수의 값을 유지하는 변환과 같은 비트열로 보존하는 변환의 목적이 다르다.

### PLC-06-058 — 부호 확장 (Sign Extension)

#### 핵심 개념

더 넓은 폭에서도 2의 보수 표현을 유지하려면 더해진 상위 자리를 기존 부호 비트로 채운다. 아래 예제는 8비트 부호 있는 패턴을 16비트로 넓힌다.

#### 적용 예

0xF0은 8비트에서 −16이며, 16비트에서 같은 −16은 0xFFF0이다. 0x70은 최상위 비트가 0이라 0x0070으로만 넓히면 된다.

![부호 확장과 0 확장의 16비트 출력 차이](figures/sign-extension.svg)

**그림 7.** 원래 값의 부호를 보존하려면 상위 8비트에 기존 부호를 채운다.

<!-- 다음 페이지 -->
#### LD·ST 예제

![LD 058 부호 확장의 회로](figures/ld-058.svg)

**LD 058.** N1은 원본을 보존해 폭을 넓힌다. N2·N3에서 기존 부호를 확인한 경우에만 상위 바이트를 1로 채운다.

**ST 예제**

```iecst
Wide := BYTE_TO_WORD(Raw);
SignBit := Raw AND BYTE#16#80;
IF SignBit <> BYTE#0 THEN
    Wide := Wide OR WORD#16#FF00;
END_IF;
```

**기억할 점.** 확장할 기존 부호 자리와 결과 폭을 매뉴얼에 기록한다.

### PLC-06-059 — 0으로 확장 (Zero Extension)

#### 핵심 개념

부호 없는 비트열의 폭을 넓힐 때 새 상위 비트를 0으로 둔다. 기존 하위 비트의 위치와 값은 그대로다.

#### 적용 예

BYTE 0xF0을 WORD로 확장하면 0x00F0으로 240이다. 부호 확장한 0xFFF0과는 다르므로 수신 프레임의 정의를 확인한다.

#### LD·ST 예제

![LD 059 0으로 확장의 회로](figures/ld-059.svg)

**LD 059.** N1의 형 변환이 8비트 패턴을 WORD의 하위에 옮긴다.

**ST 예제**

```iecst
(* Raw는 부호 없는 8비트 패턴이다. *)
Wide := BYTE_TO_WORD(Raw);
```

**기억할 점.** 결과의 상위가 0인지 확인할 수 있는 값 0x80이나 0xF0으로 시험한다.

### PLC-06-060 — 그레이 코드 인코딩·디코딩 (Gray Code Encoding / Decoding)

#### 핵심 개념

부호 없는 이진수를 한 자리 오른쪽으로 옮긴 뒤 원래 값과 XOR하면 반사형 그레이 코드를 얻는다. 폭이 4비트일 때는 단계적으로 오른쪽 이동한 값을 XOR해 다시 이진수로 돌릴 수 있다.

#### 적용 예

이진 0x000B는 1011이고 Gray는 1110이다. 디코딩에서는 먼저 Gray와 Gray를 한 칸 옮긴 값을 XOR하고, 그 결과의 두 칸 이동값을 다시 XOR하면 1011이 된다.

<!-- 다음 페이지 -->
#### LD·ST 예제

![LD 060 그레이 코드 인코딩·디코딩의 회로](figures/ld-060.svg)

**LD 060.** N1·N2가 인코딩한다. N3–N6이 1칸과 2칸의 두 단계를 거쳐 디코딩한다.

**ST 예제**

```iecst
(* Bin은 하위 4비트에 들어 있는 WORD다. *)
Gray := Bin XOR SHR(Bin, 1);
Stage := Gray XOR SHR(Gray, 1);
Decoded := Stage XOR SHR(Stage, 2);
```

**기억할 점.** 폭을 늘리면 보정 단계가 추가된다. 16비트라면 1, 2, 4, 8칸 단계를 검증한다.

### PLC-06-061 — BCD 인코딩·디코딩 (BCD Encoding / Decoding)

#### 핵심 개념

BCD는 각 10진 자리를 4비트에 저장한다. 두 자리 인코딩은 십의 자리와 일의 자리를 따로 구하고, 디코딩은 두 자리 모두 0–9인 경우에만 값을 인정한다.

#### 적용 예

10진 42를 인코딩하면 0x42다. 예제의 Dec는 0–99의 UINT다. 디코딩 입력 RawBcd는 DINT이며, 유효한 두 자리 BCD에는 0–255 범위와 각 자리 0–9 조건을 적용한다. 0x42는 42가 되고, 0x4A와 −16은 Valid가 거짓이며 Decoded는 0이 된다.

![유효한 BCD와 범위를 벗어난 자리 비교](figures/bcd-roundtrip.svg)

**그림 8.** 하위 자리 A는 10을 나타내므로 BCD 한 자리의 범위를 벗어난다.

#### ST 예제

```iecst
Tens := Dec / 10;
Units := Dec MOD 10;
Encoded := Tens * 16 + Units;
High := RawBcd / 16;
Low := RawBcd MOD 16;
Valid := (RawBcd >= 0) AND (RawBcd < 256)
         AND (High < 10) AND (Low < 10);
IF Valid THEN
    Decoded := High * 10 + Low;
ELSE
    Decoded := 0;
END_IF;
```

**기억할 점.** 무효 BCD의 출력 0과 유효한 값 0을 Valid로 구별한다.

<!-- 다음 페이지 -->
#### LD 회로

![LD 061 BCD 인코딩·디코딩의 회로](figures/ld-061.svg)

**LD 061.** N1–N4는 숫자를 두 자리로 분리해 패킹한다. N5–N10은 입력 BCD를 검사하고 유효할 때만 10진값을 계산한다.

## 제조사 문서 확인 지점

| 플랫폼 | 확인할 항목 |
| :-- | :-- |
| Schneider Electric Control Expert | 비트열 AND·OR·XOR, 시프트·회전 블록 이름과 파라미터, WORD와 수치형 변환 |
| Siemens STEP 7 | 논리 워드 연산, SHL·SHR·ROL·ROR, 데이터 블록의 바이트 순서 |
| Rockwell Studio 5000 | 비트 접근과 워드 연산, 마스크 명령, 데이터형과 태그의 저장 폭 |
| CODESYS | IEC 비트열 연산, 시프트·회전, 16진 리터럴 및 형 변환 |

PLC 카탈로그의 지원 여부는 사용하는 CPU와 개발 도구 버전으로 확인한다. 통신 값은 장치의 프로토콜 문서에서 바이트·워드 순서, 부호, 플래그 정의를 대조한다.

- IEC 61131-3, *Programmable controllers — Part 3: Programming languages*.
- Schneider Electric, *EcoStruxure Control Expert — Standard Block Library*, 33002519.
- Siemens, *SIMATIC S7-1200 Programmable Controller System Manual*, A5E02486680.
- Rockwell Automation, *Logix 5000 Controllers General Instructions Reference Manual*, 1756-RM003.
- CODESYS Development System 도움말의 Bitstring Operators와 Type Conversion Operators.
