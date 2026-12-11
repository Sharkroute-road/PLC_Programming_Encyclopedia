# PART 5. 카운터 및 숫자 처리

이 파트는 단일 주기 태스크를 가정한다. Sensor 같은 물리 입력은 0에서 1로 바뀔 때 센다. Tick, Ready, Capture는 이번 호출에서 처리할 사건을 뜻한다. CTU, CTD, R_TRIG에는 각각 고유한 블록 인스턴스를 선언해 매 호출 실행한다. 실제 개발 도구의 컴파일과 PLC 실행은 미실행이다.

BIN과 BCD 예제에서 숫자 연산은 정수로, 비트 마스크와 시프트는 WORD로 처리한다. 작은 단위로 작성된 경계 예제 외에는 카운터, 시각 차이, 중간 덧셈을 담을 수 있는 폭을 확보한다. OEE는 실수형, 택트·시간 구간 번호는 정수형 연산을 가정한다. 설비 시스템에서 읽어오는 값은 일관된 스냅숏과 유효 상태를 함께 사용한다.

## 이 파트에서 배우는 것

처음에는 센서가 켜진 스캔과 새로 켜진 스캔을 구분한다. 그다음 값이 상한에 닿았을 때 유지하거나 순환시키는 방법을 익히고, 이진수·BCD·그레이 코드가 어떤 값을 표현하는지 비교한다.

고속 계수에서는 일반 태스크가 놓치기 쉬운 입력을 모듈에서 처리한다. 생산 집계는 계수된 숫자에 배치, 양품 여부, 시간 구간 같은 의미를 부여한다. 마지막 예제는 전원 복구 직후의 기준값과 센서 상태를 어떻게 준비하는지 다룬다.

## 1. 계수의 기본과 경계

### PLC-05-001 — 증가 카운터 (Up Counter)

#### 핵심 개념

센서가 0에서 1로 바뀌는 순간마다 값을 하나씩 올린다. IEC CTU의 CU는 상승을 받아들이고, R은 현재값을 초기화한다. PV는 목표값이며 Q는 목표에 도달했는지 나타낸다.

#### 예제로 이해하기

검사용 센서가 0, 1, 1, 0, 1로 관측되면 현재값 CV는 0, 1, 1, 1, 2가 된다. 제품이 센서를 가리고 있는 동안에는 새 상승이 없다. 목표 이후 CV의 범위와 포화 동작은 사용하는 블록에서 확인한다.

![센서 수준과 상승 사건, CTU 누계 비교](figures/up-counter.svg)

**그림 1.** 입력이 1로 유지된 호출에는 새 상승이 없으므로 현재값은 바뀌지 않는다.

#### LD·ST 실습

![LD 001 증가 카운터의 회로](figures/ld-001.svg)

**LD 001.** N1에서 Sensor를 CU에, Reset을 R에 연결한다. CV를 Count로 읽고 Q를 Reached로 사용한다.

**ST 예제**

```iecst
(* 센서가 새로 켜질 때만 계수한다. *)
C(CU := Sensor, R := Reset, PV := 5);
Count := C.CV;
Reached := C.Q;
```

**기억할 점.** 집계 기준은 현재 ON 상태가 아니라 관측된 0→1 변화다.

### PLC-05-002 — 감소 카운터 (Down Counter)

#### 핵심 개념

남은 작업량처럼 입력 사건마다 값을 하나씩 낮춘다. IEC CTD의 LD 핀은 PV를 현재값에 적재한다. 래더 언어를 뜻하는 LD와 카운터의 Load 입력은 문맥이 다르다.

#### 예제로 이해하기

처리 대상이 다섯 개라면 Load를 한 번 주어 CV를 5로 준비한다. 이후 CD의 상승마다 4, 3, 2, 1, 0으로 줄어든다. 구현에서 적재와 감소가 동시에 요청될 때의 우선순위와 0 이하 동작을 확인한다.

#### LD·ST 실습

![LD 002 감소 카운터의 회로](figures/ld-002.svg)

**LD 002.** N1의 LD 핀으로 목표 5를 적재한다. 이후 Pick의 새 상승은 CD에서 감소 사건으로 해석한다.

**ST 예제**

```iecst
C(CD := Pick, LD := Load, PV := 5);
Remaining := C.CV;
Empty := C.Q;
```

**기억할 점.** 적재하지 않은 초기 상태와 정상적으로 모두 처리한 0을 운전에서 구별한다.

### PLC-05-003 — 양방향 카운터 (Up/Down Counter)

#### 핵심 개념

입장과 퇴장처럼 두 입력이 한 카운터를 서로 반대 방향으로 바꾼다. 이 예제에서는 양쪽 에지가 같은 스캔에 있으면 상쇄하고, 결과는 0부터 20으로 제한한다.

#### 예제로 이해하기

현재 Count가 7일 때 입장 에지만 오면 8, 퇴장 에지만 오면 6이다. 양쪽 모두 참이면 7이다. Reset은 이 세 경우보다 우선한다. 표준 CTUD를 쓰는 경우에도 장비의 동시 입력 규칙이 예제와 일치하는지 확인한다.

| 초기 Count | UpPulse | DownPulse | Reset | 결과 |
| --: | :--: | :--: | :--: | --: |
| 7 | 1 | 0 | 0 | 8 |
| 7 | 0 | 1 | 0 | 6 |
| 7 | 1 | 1 | 0 | 7 |
| 7 | 1 | 0 | 1 | 0 |
| 20 | 1 | 0 | 0 | 20 |

<!-- 다음 페이지 -->
#### LD·ST 실습

![LD 003 양방향 카운터의 회로](figures/ld-003.svg)

**LD 003.** N1·N2에서 두 에지를 따로 얻는다. N3에서 리셋하고 N4·N5는 반대쪽 에지와 상·하한을 살핀다.

**ST 예제**

```iecst
Up(CLK := UpRaw);
Down(CLK := DownRaw);
IF Reset THEN
    Count := 0;
ELSIF Up.Q AND NOT Down.Q AND (Count < 20) THEN
    Count := Count + 1;
ELSIF Down.Q AND NOT Up.Q AND (Count > 0) THEN
    Count := Count - 1;
END_IF;
```

**기억할 점.** 동시 입력, 리셋, 범위 경계에서 각각 어떤 값이 남아야 하는지 정한다.

### PLC-05-004 — 포화 카운터 (Saturating Counter)

#### 핵심 개념

카운터가 상한이나 하한을 넘지 않고 경계에 머문다. 진행 표시나 크기가 고정된 저장 공간의 점유량처럼 범위를 벗어난 값에 의미가 없을 때 쓴다.

#### 예제로 이해하기

상한이 100이면 99에서 한 번 증가해 100이 된다. 이후 Tick이 몇 번 더 와도 100이다. 이 예제의 Clear는 포화 상태에서도 Count를 0으로 돌린다. Tick은 스캔마다 처리할 사건을 나타낸다.

#### LD·ST 실습

![LD 004 포화 카운터의 회로](figures/ld-004.svg)

**LD 004.** N1이 Clear를 처리한다. N2의 비교 접점은 Count가 100 아래일 때만 덧셈을 활성화한다.

**ST 예제**

```iecst
IF Clear THEN
    Count := 0;
ELSIF Tick AND (Count < 100) THEN
    Count := Count + 1;
END_IF;
```

**기억할 점.** 포화 상태에서 새로 들어온 사건을 기록할 필요가 있는지 별도로 정한다.

### PLC-05-005 — 순환 카운터 (Wrapping Counter)

#### 핵심 개념

값이 마지막 위치에 도달해 다음 사건이 들어오면 처음 위치로 돌아간다. 회전식 검사 순서처럼 동일한 번호가 주기적으로 다시 사용되는 경우에 맞다.

#### 예제로 이해하기

0부터 9까지 표시하면 8 다음은 9, 그다음은 0이다. Wrapped는 9에서 0으로 넘어가는 스캔에만 참이다. Clear로 값을 0으로 만드는 동작은 순환 사건으로 보고하지 않는다.

**상태 워드 실습.** Count는 8에서 시작한다. 카운터를 갱신한 뒤 이 예제 전용 StatusWord의 비트 2에 Wrapped를 기록한다. PLC-06-015에서 여러 상태를 같은 방식으로 한 워드에 묶는다.

| 스캔 | Tick | Clear | 갱신 후 Count | Wrapped | StatusWord |
| :-- | :--: | :--: | :--: | :--: | :--: |
| N | 1 | 0 | 9 | 0 | 0x0000 |
| N+1 | 1 | 0 | 0 | 1 | 0x0004 |
| N+2 | 1 | 0 | 1 | 0 | 0x0000 |
| N+3 | 1 | 1 | 0 | 0 | 0x0000 |

<!-- 다음 페이지 -->
#### LD·ST 실습

![LD 005 순환 카운터의 회로](figures/ld-005.svg)

**LD 005.** N1–N4에서 순환을 판정하고 Count를 갱신한다. N5에서 StatusWord를 비우고 N6에서 Wrapped가 참일 때 비트 2를 켠다.

**ST 예제**

```iecst
Wrapped := NOT Clear AND Tick AND (Count = 9);
IF Clear OR Wrapped THEN
    Count := 0;
ELSIF Tick THEN
    Count := Count + 1;
END_IF;
StatusWord := WORD#0;
IF Wrapped THEN StatusWord := WORD#16#0004; END_IF;
```

**기억할 점.** Count가 0이어도 순환이 발생했는지는 Wrapped 또는 StatusWord의 비트 2로 확인한다.

### PLC-05-006 — 모듈로 카운터 (Modulo Counter)

#### 핵심 개념

모듈로는 나눗셈의 나머지로 값을 범위 안에 넣는 방법이다. 0부터 M−1까지의 인덱스를 반복하면서 한 사건에서 여러 칸 이동할 수도 있다.

#### 예제로 이해하기

M=8이고 현재 Index=6일 때 Step=3을 더하면 합이 9이므로 나머지 1을 저장한다. 단순히 한계에서 0을 쓰는 회로와 달리 경계를 지나 더 이동해야 하는 거리도 보존한다.

#### LD·ST 실습

![LD 006 모듈로 카운터의 회로](figures/ld-006.svg)

**LD 006.** N1은 초기화한다. N2가 정수 합을 구하면 N3가 Modulus로 나눈 나머지를 저장한다.

**ST 예제**

```iecst
IF Reset THEN
    Index := 0;
ELSIF Tick THEN
    Index := (Index + Step) MOD Modulus;
END_IF;
```

**기억할 점.** Modulus는 양수로 두고, 합을 계산할 정수형의 범위를 먼저 확보한다.

## 2. 비트로 표현하는 상태

### PLC-05-007 — 링 카운터 (Ring Counter)

#### 핵심 개념

여러 비트 중 하나만 1인 원핫 상태를 순환시킨다. 이 예제는 WORD의 하위 4비트에 0001, 0010, 0100, 1000을 차례로 넣는다.

#### 예제로 이해하기

1000에서 다음 Tick이 들어오면 0001로 돌아간다. 0000처럼 1이 없는 값에서 시프트를 계속하면 원래 순서에 들어가지 못하므로 시작 때 0001을 적재한다. 네 비트를 각 검사 위치의 선택 신호로 읽을 수 있다.

![하나의 1이 네 비트에서 돌아가는 순서](figures/ring-states.svg)

**그림 2.** 원핫 상태는 네 개이며 네 번째 사건에서 다시 0001이 된다.

#### ST 예제

```iecst
Wrap := Bits = WORD#16#0008;
IF Reset THEN
    Bits := WORD#16#0001;
ELSIF Tick THEN
    IF Wrap THEN
        Bits := WORD#16#0001;
    ELSE
        Bits := SHL(Bits, 1);
    END_IF;
END_IF;
```

**기억할 점.** 원핫 상태가 깨졌을 때 재시작하기 전에 이상 원인과 출력 영향을 확인한다.

<!-- 다음 페이지 -->
#### LD 회로

![LD 007 링 카운터의 회로](figures/ld-007.svg)

**LD 007.** N1이 이전 Bits의 최상위 위치를 확인한다. N2·N3는 첫 상태를 쓰고, 그 외 유효 Tick에서는 N4가 한 비트 이동한다.

### PLC-05-008 — 존슨 카운터 (Johnson Counter)

#### 핵심 개념

마지막 비트를 반전해 첫 비트에 되먹인다. 초기 0000에서 네 자리 존슨 카운터는 순서대로 비트가 1로 채워진 후, 다시 한 자리씩 0으로 돌아간다.

#### 예제로 이해하기

예제의 순서는 0000→0001→0011→0111→1111→1110→1100→1000→0000이다. 시프트하기 전에 가장 높은 자리의 값을 확인해야 피드백이 올바르다.

![존슨 카운터가 0부터 각각의 비트를 채웠다가 비우는 순서](figures/johnson-states.svg)

**그림 3.** 0000에서 시작하면 여덟 개의 정상 상태를 거친 뒤 0000으로 돌아간다.

#### ST 예제

```iecst
Top := Bits AND WORD#16#0008;
IF Reset THEN
    Bits := WORD#0;
ELSIF Tick THEN
    Shifted := SHL(Bits, 1) AND WORD#16#000F;
    IF Top = WORD#0 THEN
        Bits := Shifted OR WORD#16#0001;
    ELSE
        Bits := Shifted;
    END_IF;
END_IF;
```

**기억할 점.** 비트가 N개라면 정상 시퀀스는 2N개 상태이며 초기화가 그 시퀀스의 시작점을 정한다.

<!-- 다음 페이지 -->
#### LD 회로

![LD 008 존슨 카운터의 회로](figures/ld-008.svg)

**LD 008.** N1에서 시프트 전 최상위 비트를 읽는다. N3·N4가 시프트와 4비트 마스크를 적용하고, N5·N6은 반전된 피드백을 합친다.

### PLC-05-009 — 이진 카운터 (Binary Counter)

#### 핵심 개념

자연수의 이진 표현을 한 사건씩 증가시키는 카운터다. 고정된 비트 폭만 쓰면 최대값에서 다음 값으로 넘어갈 때 하위 비트만 남는다.

#### 예제로 이해하기

3비트 예제로 011에서 1을 더하면 100이 된다. 111에 1을 더하면 넓은 WORD에서 1000이 되고, 마스크가 하위 세 자리인 000만 결과로 남긴다.

<!-- 다음 페이지 -->
#### LD·ST 실습

![LD 009 이진 카운터의 회로](figures/ld-009.svg)

**LD 009.** N1은 초기화한다. N2–N4에서 정수로 변환해 더한 뒤 WORD로 되돌리고 N5에서 하위 세 비트만 보존한다.

**ST 예제**

```iecst
IF Reset THEN
    Count := WORD#0;
ELSIF Tick THEN
    Sum := WORD_TO_UINT(Count) + UINT#1;
    Count := UINT_TO_WORD(Sum) AND WORD#16#0007;
END_IF;
```

**기억할 점.** 이진 카운터의 폭과 실제 변수의 저장 폭을 분리해 설계한다.

### PLC-05-010 — BCD 카운터 (BCD Counter)

#### 핵심 개념

BCD는 10진수 한 자리씩을 4비트에 담는다. 두 자리 표시에서는 상위 4비트가 십의 자리, 하위 4비트가 일의 자리다.

#### 예제로 이해하기

10진값 9 다음은 10이다. BCD 표현은 0x09에서 0x10으로 바뀌므로 BCD 값을 이진수처럼 1만 더하면 안 된다. 아래 예제는 10진값을 먼저 0–99 사이에서 증가시키고 자리를 나눈 뒤 BCD를 계산한다.

![십의 자리와 일의 자리를 별도 4비트에 담는 BCD](figures/bcd-digits.svg)

**그림 4.** 10진수 9에서 10으로 넘어갈 때 BCD는 0x09에서 0x10으로 바뀐다.

#### ST 예제

```iecst
IF Reset THEN
    Decimal := 0;
ELSIF Tick THEN
    Decimal := (Decimal + 1) MOD 100;
END_IF;
Tens := Decimal / 10;
Units := Decimal MOD 10;
Packed := Tens * 16 + Units;
```

**기억할 점.** 계산에 쓰는 10진값, 표시용 BCD 비트열, 화면의 표시 형식을 구분한다.

<!-- 다음 페이지 -->
#### LD 회로

![LD 010 BCD 카운터의 회로](figures/ld-010.svg)

**LD 010.** N1–N3에서 10진값을 갱신한다. N4·N5에서 십의 자리와 일의 자리를 뽑고 N6·N7에서 BCD를 조립한다.

### PLC-05-011 — 그레이 코드 카운터 (Gray Code Counter)

#### 핵심 개념

반사형 이진 그레이 코드는 순서가 하나 이동할 때 한 비트만 달라지게 인코딩한다. 카운터 자체는 이진값으로 진행시키고 표시용 코드만 변환한다.

#### 예제로 이해하기

3비트의 이진값 3은 Gray=010이고 이진값 4는 Gray=110이다. 이진 011→100에서는 세 비트가 바뀌지만 대응하는 Gray에서는 한 비트만 바뀐다. 물리 전달에서 타이밍이나 잡음 문제까지 제거되지는 않는다.

![3비트 이진값과 그레이 코드 비교](figures/gray-sequence.svg)

**그림 5.** 이진 011→100은 세 비트가 바뀌지만 대응하는 Gray 010→110은 한 비트만 바뀐다.

#### ST 예제

```iecst
IF Reset THEN
    Bin := 0;
ELSIF Tick THEN
    Bin := (Bin + 1) MOD 8;
END_IF;
BinWord := UINT_TO_WORD(Bin);
Gray := BinWord XOR SHR(BinWord, 1);
```

**기억할 점.** 그레이 코드는 전송·표시용이며 연산은 변환 전 이진값으로 수행한다.

<!-- 다음 페이지 -->
#### LD 회로

![LD 011 그레이 코드 카운터의 회로](figures/ld-011.svg)

**LD 011.** N1–N3은 정수 카운터다. N4가 WORD로 변환하고 N5의 시프트 결과를 N6에서 원래 비트열과 XOR한다.

## 3. 고속 계수와 수의 범위

### PLC-05-012 — 고속 카운터 (High Speed Counter)

#### 핵심 개념

고속 카운터(HSC)는 PLC의 일반 스캔보다 짧은 센서 펄스를 전용 모듈이나 하드웨어 기능에서 센다. 일반 태스크에서는 모듈의 누적값을 읽고 느린 로직을 수행한다.

#### 예제로 이해하기

스캔 사이에 모듈 카운트가 98에서 102로 올라왔다면 네 펄스를 이미 처리한 것이다. 목표 100 이상을 검사하면 다음 스캔에서 목표 통과를 알 수 있다. 정확히 카운트 100에 맞춰 출력을 바꿔야 할 때에는 모듈의 비교 출력과 반응 시간을 확인한다.

#### LD·ST 실습

![LD 012 고속 카운터의 회로](figures/ld-012.svg)

**LD 012.** N1은 모듈의 읽기 값을 Snapshot에 복사한다. N2는 데이터가 유효하고 Snapshot이 Target 이상일 때 목표를 알린다.

**ST 예제**

```iecst
Snapshot := HscCount;
Reached := SampleValid AND (Snapshot >= Target);
```

**기억할 점.** 모듈의 펄스 최대 속도, 입력 필터, 스냅숏 갱신 주기를 현장에서 확인한다.

### PLC-05-013 — 직교 엔코더 계수 (Quadrature Encoder Counting)

#### 핵심 개념

두 신호 A와 B가 어느 순서로 바뀌는지 보면 회전 방향을 구할 수 있다. 예제의 정방향 상태 순서는 00→01→11→10→00이다. 반대 순서는 역방향이다. 00에서 11로 직접 관측되는 것처럼 두 비트가 동시에 달라진 전이는 중간 상태를 놓쳤거나 신호가 잘못됐는지 확인한다.

#### 예제로 이해하기

실제 엔코더 신호는 모듈의 직교 계수 모드에서 처리한다. 프로그램은 모듈이 계산한 일관된 위치를 두 번 읽어 이전 위치보다 늘었는지 줄었는지 표시한다. 아래 예제는 유효한 연속 샘플 안에서 위치의 재설정이나 범위 순환이 없다고 가정한다.

![A와 B의 위상차가 만드는 직교 상태 순서](figures/quadrature.svg)

**그림 6.** 예제의 정방향 순서에서는 B가 먼저 바뀐다. 장비의 실제 방향 정의는 모듈 설정과 맞춰 확인한다.

<!-- 다음 페이지 -->
#### LD·ST 실습

![LD 013 직교 엔코더 계수의 회로](figures/ld-013.svg)

**LD 013.** N1·N2에서 같은 현재·이전 위치로 방향을 판단한다. N3은 유효하면 위치를 복사하고 N4는 다음 비교의 유효 상태를 저장한다.

**ST 예제**

```iecst
Forward := Valid AND PrevValid AND (Position > Previous);
Reverse := Valid AND PrevValid AND (Position < Previous);
IF Valid THEN Previous := Position; END_IF;
PrevValid := Valid;
```

**기억할 점.** 모듈의 방향 정의와 1배·2배·4배 계수 설정을 먼저 맞춘다.

### PLC-05-014 — 카운터 오버플로 검출 (Counter Overflow Detection)

#### 핵심 개념

현재값에 증가량을 더하면 최대값을 넘는지 계산 전에 확인한다. 미리 남은 공간을 구하면, 결과가 이미 저장 폭을 넘어 순환해 버린 뒤 추측하는 일을 피할 수 있다.

#### 예제로 이해하기

최대값 255에서 현재값 250이면 여유는 5다. 증가량 5는 정상적으로 255를 만들고, 증가량 6은 Overflow를 켜면서 255에 고정한다. 이 예제에서는 Count가 0–255이고 Step은 음수가 아니다.

<!-- 다음 페이지 -->
#### LD·ST 실습

![LD 014 카운터 오버플로 검출의 회로](figures/ld-014.svg)

**LD 014.** N1에서 남은 범위를 구하고 N2가 증가량을 비교한다. N3·N4는 포화와 정상 덧셈을 서로 배타적으로 적용한다.

**ST 예제**

```iecst
Room := 255 - Count;
Overflow := AddEvent AND (Step > Room);
IF Overflow THEN
    Count := 255;
ELSIF AddEvent THEN
    Count := Count + Step;
END_IF;
```

| Count | Step | Room | Overflow | 갱신값 |
| --: | --: | --: | :--: | --: |
| 250 | 5 | 5 | 0 | 255 |
| 250 | 6 | 5 | 1 | 255 |

**기억할 점.** 상한에 도달하는 것과 상한을 초과하려는 요청을 구분한다.

### PLC-05-015 — 카운터 언더플로 검출 (Counter Underflow Detection)

#### 핵심 개념

감소량을 적용하기 전에 남은 값이 충분한지 확인한다. 음수를 표현하지 못하는 형식에서 0 이하 연산은 큰 양수로 순환하거나 런타임 오류가 날 수 있다.

#### 예제로 이해하기

Count=2에서 감소량 2는 정상적으로 0이 된다. 감소량 3은 Underflow를 켜고 이 예제에선 0에 고정한다. Step은 음수가 아니며, 합당한 재고 부족 처리 정책은 별도로 결정한다.

#### LD·ST 실습

![LD 015 카운터 언더플로 검출의 회로](figures/ld-015.svg)

**LD 015.** N1에서 현재값과 감소량을 비교한다. N2는 0으로 포화하고, 해당하지 않는 정상 요청만 N3에서 뺀다.

**ST 예제**

```iecst
Underflow := SubEvent AND (Step > Count);
IF Underflow THEN
    Count := 0;
ELSIF SubEvent THEN
    Count := Count - Step;
END_IF;
```

**기억할 점.** 감소량이 현재값과 같은 경우는 정상적으로 0에 도달한 사례다.

### PLC-05-016 — 카운터 롤오버 보정 (Counter Rollover Compensation)

#### 핵심 개념

앞으로만 세는 고정 폭 누적 카운터를 주기적으로 읽을 때, 이전보다 작아진 정상 샘플은 한 번의 순환으로 해석할 수 있다. 16비트 카운터의 전체 범위는 65,536이다.

#### 예제로 이해하기

이전값 65,530에서 현재값 4를 읽으면 0까지 6, 이후 4를 더해 증가량은 10이다. 샘플 사이 실제 증가량이 전체 범위보다 작아야 한다. Reset은 측정 기준을 초기화하며, 첫 유효 샘플은 계수하지 않고 기준으로 저장한다.

![65,535에서 0으로 넘어가는 16비트 카운터의 값](figures/rollover.svg)

**그림 7.** 65,530에서 4로 바뀐 유효한 전진 샘플의 증가량은 10이다.

#### ST 예제

```iecst
Delta := 0;
Wrapped := SampleValid AND Initialized AND NOT Reset
           AND (Raw < Previous);
IF SampleValid AND Initialized AND NOT Reset THEN
    IF Wrapped THEN
        Delta := (65536 - Previous) + Raw;
    ELSE
        Delta := Raw - Previous;
    END_IF;
END_IF;
IF Reset THEN
    Initialized := FALSE;
ELSIF SampleValid THEN
    Previous := Raw;
    Initialized := TRUE;
END_IF;
```

<!-- 다음 페이지 -->
#### LD 회로

![LD 016 카운터 롤오버 보정의 회로](figures/ld-016.svg)

**LD 016.** N1–N6에서 두 경로의 증가량을 계산한다. N7–N9에서는 다음 기준을 준비한다. Reset과 유효 샘플이 함께 오면 기준을 지우는 쪽이 우선한다.

**기억할 점.** 감소 계수나 장비 리셋은 정상적인 정방향 순환과 다른 사건으로 처리한다.

## 4. 생산 집계와 성과 지표

### PLC-05-017 — 배치 카운터 (Batch Counter)

#### 핵심 개념

제품을 정해진 수량만큼 처리할 때마다 배치 완료를 한 번 알리고 다음 배치의 계수를 시작한다. 목표에 도달시킨 마지막 제품은 완료된 배치에 포함된다.

#### 예제로 이해하기

Target=3이면 제품 사건 네 번의 카운트는 1, 2, 0, 1이다. 세 번째 사건에서 BatchDone만 한 스캔 켜진다. Target은 1 이상이며 배치가 비어 있을 때만 변경한다.

<!-- 다음 페이지 -->
#### LD·ST 실습

![LD 017 배치 카운터의 회로](figures/ld-017.svg)

**LD 017.** N1이 마지막 제품을 판단할 값 Target−1을 계산한다. N2에서 배치 완료를 만들고 N3–N5에서 초기화 또는 증가를 수행한다.

**ST 예제**

```iecst
BatchDone := NOT Clear AND Tick AND (Count = Target - 1);
IF Clear OR BatchDone THEN
    Count := 0;
ELSIF Tick THEN
    Count := Count + 1;
END_IF;
```

| 사건 | 1번째 | 2번째 | 3번째 | 4번째 |
| :-- | :--: | :--: | :--: | :--: |
| Count | 1 | 2 | 0 | 1 |
| BatchDone | 0 | 0 | 1 | 0 |

**기억할 점.** 다음 배치로 넘어가는 순간 Count가 0이므로 완료 신호와 현재 배치 수량을 별도로 읽는다.

### PLC-05-018 — 생산 카운터 (Production Counter)

#### 핵심 개념

검사가 끝난 제품마다 총수량, 양품, 불량을 한 번만 갱신한다. Ready 사건은 제품 결과가 확정되고 다시 처리되지 않도록 만든 한 스캔 신호다.

#### 예제로 이해하기

양품, 불량, 양품의 순서로 세 건이 들어오면 총 3, 양품 2, 불량 1이다. 검사되지 않은 제품을 따로 집계하려면 별도 상태가 필요하다. 전원 복구 이후 같은 제품이 다시 보고될 수 있다면 제품 식별자나 상위 장치의 확인 절차를 함께 설계한다.

#### LD·ST 실습

![LD 018 생산 카운터의 회로](figures/ld-018.svg)

**LD 018.** N1은 완료된 모든 제품을 더한다. N2와 N3는 동일한 결과 플래그로 양품과 불량을 배타적으로 갱신한다.

**ST 예제**

```iecst
IF Ready THEN
    Total := Total + 1;
    IF IsReject THEN
        Reject := Reject + 1;
    ELSE
        Good := Good + 1;
    END_IF;
END_IF;
```

**기억할 점.** 분류가 확정된 사건에서만 갱신하면 Total=Good+Reject 조건을 대조할 수 있다.

### PLC-05-019 — 택트 타임 비교 (Takt Time Counter)

#### 핵심 개념

택트 타임은 가용 생산 시간을 요구 수량으로 나눈 목표 생산 간격이다. 실제 측정한 사이클 시간은 별도 값이며 택트 타임과 비교할 수 있다.

#### 예제로 이해하기

가용 시간 28,800,000 ms에 필요 수량 240이면 목표는 한 개당 120,000 ms다. 실제 한 사이클이 130,000 ms라면 목표보다 느리다. Demand가 0이면 비교를 유효하게 만들지 않는다.

#### LD·ST 실습

![LD 019 택트 타임 비교의 회로](figures/ld-019.svg)

**LD 019.** N1에서 분모와 가용 시간을 검증한다. N2·N3가 목표값을 확정하고 N4가 비교 결과를 표시한다.

**ST 예제**

```iecst
Valid := (Demand > 0) AND (AvailableMs > 0);
IF Valid THEN
    TaktMs := AvailableMs / Demand;
ELSE
    TaktMs := 0;
END_IF;
Behind := Valid AND (CycleMs > TaktMs);
```

**기억할 점.** 택트는 생산 요구에서 나온 목표이고, 사이클 시간은 실제로 측정한 간격이다.

### PLC-05-020 — 설비 종합 효율 계산 (OEE Counter)

#### 핵심 개념

OEE는 가동률, 성능률, 양품률을 곱한 값이다. 같은 기간의 PlannedMs, RunMs, 사이클 표준 IdealMs, Total, Good을 사용해야 각 축이 같은 생산 구간을 설명한다.

#### 예제로 이해하기

계획 10,000 ms에 실제 가동 8,000 ms, 표준 100 ms로 총 60개와 양품 54개를 만들었다고 하자. 가동률 80%, 성능률 75%, 양품률 90%의 곱은 54%다. 예제 입력과 결과는 실수형이며, 계산된 비율은 0–1 단위를 사용한다.

![가동률·성능률·양품률을 곱하는 OEE 예시](figures/oee-components.svg)

**그림 8.** 같은 생산 구간의 세 비율을 사용하면 예제 OEE는 54%다.

#### ST 예제

```iecst
(* 같은 집계 구간의 값인지 확인한 후 유효 분모를 검사한다. *)
Valid := (PlannedMs > 0.0) AND (RunMs > 0.0)
         AND (Total > 0.0) AND (IdealMs > 0.0)
         AND (RunMs <= PlannedMs) AND (Good >= 0.0)
         AND (Good <= Total);
IF Valid THEN
    Availability := RunMs / PlannedMs;
    Performance := (IdealMs * Total) / RunMs;
    Quality := Good / Total;
    Oee := Availability * Performance * Quality;
ELSE
    Oee := 0.0;
END_IF;
```

**기억할 점.** 계산된 성능률이 100%를 넘으면 기준 사이클이나 집계 구간을 점검한다.

<!-- 다음 페이지 -->
#### LD 회로

![LD 020 설비 종합 효율 계산의 회로](figures/ld-020.svg)

**LD 020.** N1–N3에서 입력을 검사하고, N4–N9에서 비율과 OEE를 계산한다. N10은 무효 입력에서 Oee를 0으로 만든다. 각 비율은 최근 유효값을 유지하므로 Valid를 함께 읽는다.

### PLC-05-021 — 불량 카운터 (Reject Counter)

#### 핵심 개념

불량 결과가 확정된 제품만 센다. 센서가 오래 감지되거나 검사 결과 비트가 유지돼도 같은 제품을 여러 번 세지 않도록 완료 사건을 입력으로 사용한다.

#### 예제로 이해하기

IsReject가 계속 1인 상태에서 새 ResultPulse가 두 번 오면 서로 다른 두 건을 더한다. 한 건을 처리한 후에도 IsReject의 높은 수준만 남는다면 추가로 세지 않는다. Clear가 들어온 호출에는 초기화가 우선한다.

#### LD·ST 실습

![LD 021 불량 카운터의 회로](figures/ld-021.svg)

**LD 021.** N1에서 불량 누계를 리셋한다. N2는 새 결과가 불량이고 Clear가 아닐 때 한 번 증가시킨다.

**ST 예제**

```iecst
IF Clear THEN
    Reject := 0;
ELSIF ResultPulse AND IsReject THEN
    Reject := Reject + 1;
END_IF;
```

**기억할 점.** 어느 시점에 제품의 불량 판정을 확정하고 중복 결과를 막는지 기록한다.

### PLC-05-022 — 사이클 카운터 (Cycle Counter)

#### 핵심 개념

시작한 동작이 정상 끝까지 완료됐을 때만 작업 사이클로 센다. 시작이나 중간 단계가 반복되더라도 종료가 한 번 인정되도록 대기 상태를 보존한다.

#### 예제로 이해하기

Start로 Armed를 켜고 Finish로 완료한다. Start 없이 Finish가 오거나 Abort가 겹치면 카운트하지 않는다. 이미 완료한 뒤 반복된 Finish도 무시한다. Reset은 Count와 Armed를 함께 초기화한다.

<!-- 다음 페이지 -->
#### LD·ST 실습

![LD 022 사이클 카운터의 회로](figures/ld-022.svg)

**LD 022.** N1에서 기존 Armed로 완료를 판단한다. N2·N3은 계수를 정하고 N4는 다음 호출의 Armed를 갱신한다.

**ST 예제**

```iecst
Done := Armed AND Finish AND NOT Abort AND NOT Reset;
IF Reset THEN
    Count := 0;
ELSIF Done THEN
    Count := Count + 1;
END_IF;
Armed := NOT (Reset OR Abort OR Done) AND (Armed OR Start);
```

**기억할 점.** 완료 여부는 이전에 받아들인 시작과 정상 종료가 한 쌍을 이룰 때 확정한다.

## 5. 증분·구간 집계와 복구

### PLC-05-023 — 이동 합계 (Running Total)

#### 핵심 개념

최근 고정 개수의 샘플을 더하는 이동 합계를 이전 합계로부터 갱신한다. 가장 오래된 값을 빼고 새 값을 더하면 버퍼 전체를 매번 합산할 필요가 없다.

#### 예제로 이해하기

버퍼가 [4, 7, 3, 6]이고 다음 덮어쓸 위치가 0이면 합은 20이다. 그 위치에 새 값 5를 넣을 때 20−4+5=21을 얻는다. 초기에는 History[0..3], Total, Index를 모두 0으로 준비하며, 처음 네 건 전까지는 아직 적게 채워진 구간의 합이다.

<!-- 다음 페이지 -->
#### LD·ST 실습

![LD 023 이동 합계의 회로](figures/ld-023.svg)

**LD 023.** N1에서 오래된 값을 빼고 N2에서 새 값을 더한다. N3가 버퍼를 갱신한 뒤 N4·N5가 다음 인덱스로 이동한다.

**ST 예제**

```iecst
IF Sample THEN
    Total := Total - History[Index] + NewValue;
    History[Index] := NewValue;
    Index := (Index + 1) MOD 4;
END_IF;
```

**기억할 점.** 기존 버퍼 값을 읽기 전에 덮어쓰면 빠져야 할 과거 값이 사라진다.

### PLC-05-024 — 부호 있는 델타 계산 (Delta Calculation)

#### 핵심 개념

두 값의 차이를 계산하면 얼마나 증가하거나 감소했는지 알 수 있다. 방향이 필요한 경우 부호 있는 자료형을 선택하고 중간 차이가 들어올 폭을 확보한다.

#### 예제로 이해하기

위치값이 500에서 470으로 바뀌면 Delta는 −30이다. 첫 Capture에는 이전 기준이 없으므로 유효 델타를 내지 않는다. 측정 세션이 바뀌면 기존 값과 차분하지 않고 새로운 기준만 저장한다.

<!-- 다음 페이지 -->
#### LD·ST 실습

![LD 024 부호 있는 델타 계산의 회로](figures/ld-024.svg)

**LD 024.** N1에서 비교 유효성을 만든 뒤 N2·N3이 차이 또는 0을 쓴다. N4·N5는 Capture에서만 기준을 갱신한다.

**ST 예제**

```iecst
Valid := Capture AND Initialized AND SameRun;
IF Valid THEN
    Delta := Current - Previous;
ELSE
    Delta := 0;
END_IF;
IF Capture THEN
    Previous := Current;
    Initialized := TRUE;
END_IF;
```

**기억할 점.** 차분의 부호와 데이터가 같은 세션에서 들어왔는지를 확인한다.

### PLC-05-025 — 누적값 차분 계산 (Difference of Cumulative Totals)

#### 핵심 개념

장비가 계속 증가하는 생산 누계를 내보내면 연속된 두 스냅숏의 차이를 해당 구간의 생산량으로 사용한다. 새 장비 세션이나 누계 리셋을 생산으로 해석하지 않도록 누계 시작 조건을 기록한다.

#### 예제로 이해하기

이전 1200에서 새 값 1220이면 구간 생산량은 20이다. 새 값이 4이고 외부 장치가 초기화됐다면 기준을 4로 다시 잡고, 해당 구간에는 유효하지 않다고 표시한다. 정방향 순환이 보장된 하드웨어 카운터에는 016의 보정을 사용한다.

<!-- 다음 페이지 -->
#### LD·ST 실습

![LD 025 누적값 차분 계산의 회로](figures/ld-025.svg)

**LD 025.** N1에서 누계의 세션과 증가 방향을 확인한다. N2·N3이 생산량을 계산하고 N4·N5가 다음 기준을 기록한다.

**ST 예제**

```iecst
Valid := SnapshotTick AND Initialized AND SameRun
         AND (CurrentTotal >= PreviousTotal);
IF Valid THEN
    Amount := CurrentTotal - PreviousTotal;
ELSE
    Amount := 0;
END_IF;
IF SnapshotTick THEN
    PreviousTotal := CurrentTotal;
    Initialized := TRUE;
END_IF;
```

**기억할 점.** 같은 총합에서 나온 두 값의 차이만 생산량으로 인정한다.

### PLC-05-026 — 생산량 시간대별 집계 (Hourly Production Counts)

#### 핵심 개념

운전 기준 시각을 일정한 길이로 나누고, 끝난 구간의 수량을 구간 번호와 함께 내보낸다. 예제는 3,600,000 ms의 기준 구간을 사용한다. 현지 시각의 정각을 기준으로 삼으려면 별도로 시차와 시각 변경 정책을 정의한다.

#### 예제로 이해하기

구간 경계에서 제품이 완료되면 이전 구간을 먼저 보고하고 새 구간에 완료 제품을 더한다. 여러 구간을 건너뛰면 예제는 마지막으로 열려 있던 구간만 보고한다. 누락 구간을 0으로 채워야 한다면 상위 집계에서 그 규칙을 적용한다.

![시간 구간 경계에서 이전 수량을 보고하는 순서](figures/hourly-buckets.svg)

**그림 9.** 구간 2의 8개를 보고하고 경계 스캔에서 완료된 한 개는 구간 3에 넣는다.

#### ST 예제

```iecst
Bucket := ClockMs / 3600000;
ReportReady := Initialized AND (Bucket <> ActiveBucket);
IF ReportReady THEN
    ReportCount := HourCount;
    ReportBucket := ActiveBucket;
    HourCount := 0;
END_IF;
ActiveBucket := Bucket;
Initialized := TRUE;
IF UnitTick THEN HourCount := HourCount + 1; END_IF;
```

**기억할 점.** 보고용 스냅숏과 현재 집계값을 분리하고 느린 소비자에는 보고를 별도로 보존한다.

<!-- 다음 페이지 -->
#### LD 회로

![LD 026 생산량 시간대별 집계의 회로](figures/ld-026.svg)

**LD 026.** N1·N2에서 구간 변경을 찾아 N3–N5가 지난 구간을 내보낸다. N6·N7은 새 구간을 저장하고 N8은 이번 사건을 새 구간에 포함한다.

### PLC-05-027 — 다중 카운터 최적화 (Multiple-Counter Scanning)

#### 핵심 개념

같은 카운터 로직을 여러 채널에서 반복하되 이전 입력과 카운터 상태는 채널마다 따로 저장한다. 코드 패턴을 공유해도 다른 채널의 데이터가 서로 섞이지 않도록 배열 인덱스를 일치시킨다.

#### 예제로 이해하기

두 채널 센서가 같은 스캔에 함께 상승하면 두 Count가 각각 증가한다. 채널 0을 리셋해도 채널 1은 영향을 받지 않는다. 리셋 스캔에도 현재 입력을 저장하므로 유지 상태가 새로운 상승으로 바뀌지 않는다.

<!-- 다음 페이지 -->
#### LD·ST 실습

![LD 027 다중 카운터 최적화의 회로](figures/ld-027.svg)

**LD 027.** N1–N3은 채널 0, N4–N6은 채널 1을 처리한다. 입력·이전 값·수량의 인덱스를 묶어서 대조한다.

**ST 예제**

```iecst
FOR I := 0 TO 1 DO
    IF Reset[I] THEN
        Count[I] := 0;
    ELSIF Raw[I] AND NOT Prev[I] THEN
        Count[I] := Count[I] + 1;
    END_IF;
    Prev[I] := Raw[I];
END_FOR;
```

**기억할 점.** 반복 실행 시간은 채널 수와 함께 늘어난다. 고속 입력은 모듈 계수 기능에 맡길지 검토한다.

### PLC-05-028 — 카운터 초기화 및 전원 복구 (Counter Startup and Power Recovery)

#### 핵심 개념

기동 때 계수값을 복구할지 초기화할지 정하고, 현재 센서 상태를 이전 값으로 먼저 저장한다. 카운터를 복구하는 정책과 센서의 첫 에지를 무시하는 정책을 따로 확인한다.

#### 예제로 이해하기

SavedCount=700이고 RetainValid가 1이면 첫 스캔에서 Count를 700으로 복구한다. 센서가 이미 1이어도 이 호출에는 계수하지 않는다. 다음 호출 이후 정상적인 0→1만 추가한다. RetainValid는 저장값 범위와 형식 등을 별도로 검증한 결과다.

<!-- 다음 페이지 -->
#### LD·ST 실습

![LD 028 카운터 초기화 및 전원 복구의 회로](figures/ld-028.svg)

**LD 028.** N1·N2에서 복구 또는 0 초기화를 선택한다. N3은 첫 스캔 이후에만 에지 계수를 하고, N4는 현재 Raw를 기준으로 저장한다.

**ST 예제**

```iecst
IF FirstScan THEN
    IF RetainValid THEN
        Count := SavedCount;
    ELSE
        Count := 0;
    END_IF;
ELSIF Raw AND NOT Prev THEN
    Count := Count + 1;
END_IF;
Prev := Raw;
```

| 호출 | Raw | 처리 | Count |
| :-- | :--: | :-- | --: |
| 첫 스캔 | 1 | 700 복구, Prev=1 | 700 |
| 다음 호출 | 1 | 새 에지 없음 | 700 |
| 세 번째 호출 | 0 | Prev=0 | 700 |
| 네 번째 호출 | 1 | 새 상승 계수 | 701 |

**기억할 점.** 보존 저장 시점과 재기동 시 제품 중복 처리 여부도 별도로 검증한다.

## 제조사 문서 확인 지점

| 플랫폼 | 확인할 항목 |
| :-- | :-- |
| Schneider Electric Control Expert | CTU·CTD·CTUD 블록 동작, 고속 카운터 모듈의 샘플 갱신과 순환 플래그 |
| Siemens STEP 7 | IEC 카운터의 자료형과 초기화, S7-1200 고속 카운터의 입력 모드 |
| Rockwell Studio 5000 | CTU·CTD의 ACC·PRE와 OV·UN 표시, RES 적용 범위와 고속 계수 모듈 |
| CODESYS | Standard 라이브러리 카운터, 부호 있는 변환, 보존 변수 설정 |

예제의 모듈 태그는 장비에 따라 매핑해야 한다. 실행 전에 카운터의 최대/최소, 동시 계수·리셋 처리, 고속 카운터의 방향과 순환 상태, 보존 데이터의 초기 상태를 확인한다.

- IEC 61131-3, *Programmable controllers — Part 3: Programming languages*.
- Schneider Electric, *EcoStruxure Control Expert — Standard Block Library*, 33002519.
- Siemens, *SIMATIC S7-1200 Programmable Controller System Manual*, A5E02486680.
- Rockwell Automation, *Logix 5000 Controllers General Instructions Reference Manual*, 1756-RM003.
- CODESYS Standard Library, *CTU*, *CTD*, *CTUD*.
