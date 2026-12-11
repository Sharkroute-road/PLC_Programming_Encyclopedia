# PART 8. 배열, 데이터 구조 및 메모리 관리

이 파트는 하나의 소유 태스크가 데이터를 순서대로 읽고 쓰는 예제를 다룬다. 인덱스는 해당 배열 선언에 따른 원소 번호다. 배열과 구조체 변수는 예제 형식과 범위에 맞춰 선언하고, 각 예제의 상태와 저장 위치는 초기값을 준비한다. 저장 내용이 유효한지 알려주는 신호를 값 자체와 함께 읽는다.

## 이 파트에서 배우는 것

채널 번호가 배열 범위를 벗어나면 어디에서 읽기를 막아야 할까? 먼저 배열과 주소 지정의 경계를 확인하고, 한 칸씩 값을 옮기는 시프트와 시작 인덱스만 바꾸는 링 버퍼를 비교한다. 뒤쪽에서는 큐의 수락·거절, 버퍼의 소유권, 키 검색, 초기화 분할까지 다룬다.

LD 그림의 네트워크는 위에서 아래로 실행한다. 긴 알고리즘은 완전한 ST 함수 블록 본체와 호출부를 함께 보여 준다. 함수 블록 인스턴스와 VAR_IN_OUT 변수는 호출 태스크에서 선언한다. 제조사별 배열 인덱스 MOVE 및 구조체 복사 문법은 사용하는 도구에서 확인한다. 자료구조 동작은 참조 모델로 검토했으며, 실제 PLC 컴파일과 실행은 미실행이다.

## 1. 배열과 주소 지정

### PLC-08-001 — 배열 인덱싱 (Array Indexing)

#### 핵심 개념

채널 번호로 여러 센서의 값을 같은 코드에서 선택할 수 있다. 배열은 같은 형식의 원소를 모아 두며, 선언의 시작 번호와 끝 번호가 접근 범위를 정한다.

#### 예제로 이해하기

Sensors[0..3]에서 Channel=2이면 세 번째 원소를 읽는다. Channel=4이면 배열을 읽지 않고 Valid를 끈다. 0부터 시작하는 번호와 화면에 표시하는 1부터 시작하는 채널 번호를 함께 쓰면 변환 위치를 한 곳에 둔다.

![채널 번호를 배열의 원소 번호로 연결](figures/array-index.svg)

**그림 1.** Channel=2일 때 센서값 235를 읽고 범위를 벗어난 4는 접근 전에 거절한다.

<!-- 다음 페이지 -->
#### LD·ST 실습

![LD 001 배열 인덱싱의 회로](figures/ld-001.svg)

**LD 001.** N1에서 채널의 하한과 상한을 검사한다. N2는 유효할 때만 배열을 읽고 N3은 무효 상태의 표시값을 쓴다.

**ST 예제**

```iecst
Valid := (Channel >= 0) AND (Channel <= 3);
IF Valid THEN
    Value := Sensors[Channel];
ELSE
    Value := 0;
END_IF;
```

**기억할 점.** 인덱스 검사와 배열 접근을 별도 네트워크로 두면 범위 밖 주소로 데이터를 읽지 않는지 확인하기 쉽다.

### PLC-08-002 — 다차원 배열 (Multidimensional Array)

#### 핵심 개념

팔레트의 행과 열처럼 두 좌표를 함께 사용하는 데이터에는 다차원 배열이 알맞다. 각 축의 범위와 좌표 순서를 따로 정한다.

#### 예제로 이해하기

Cells는 ARRAY[0..1, 0..2] OF DINT이다. Row=1과 Col=2이면 두 번째 행의 세 번째 칸을 읽는다. 행이 유효해도 열이 3이면 접근하지 않는다.

<!-- 다음 페이지 -->
#### LD·ST 실습

![LD 002 다차원 배열의 회로](figures/ld-002.svg)

**LD 002.** N1·N2가 각 축을 확인한다. N3은 두 좌표가 모두 유효한지 판단하고 N4·N5가 출력값을 정한다.

**ST 예제**

```iecst
RowOK := (Row >= 0) AND (Row <= 1);
ColOK := (Col >= 0) AND (Col <= 2);
Valid := RowOK AND ColOK;
IF Valid THEN Value := Cells[Row, Col];
ELSE Value := 0;
END_IF;
```

**기억할 점.** 두 축을 바꿔도 문법 오류 없이 다른 값을 읽을 수 있으므로 1행 2열처럼 비대칭 주소를 시험한다.

### PLC-08-003 — 구조체와 사용자 정의 형식 (Structure / DDT / UDT)

#### 핵심 개념

온도값과 유효 플래그처럼 함께 읽는 데이터를 하나의 이름 있는 형식으로 묶는다. 개발 도구에 따라 STRUCT, DDT, UDT처럼 부르는 이름이나 선언 위치가 다르다.

#### 예제로 이해하기

Channel.Value에는 235, Channel.Valid에는 TRUE를 기록해 23.5도와 그 상태를 같은 레코드로 표현한다. 다른 태스크가 읽는 공유 레코드라면 두 필드의 갱신 자체가 자동으로 원자적이라고 가정하지 않는다.

#### LD·ST 실습

![LD 003 구조체와 사용자 정의 형식의 회로](figures/ld-003.svg)

**LD 003.** N1의 MOVE는 값 필드에 쓰고 N2는 유효 여부 필드를 갱신한다.

**ST 예제**

```iecst
TYPE TChannel :
STRUCT
    Value : DINT;
    Valid : BOOL;
END_STRUCT
END_TYPE

(* Channel은 TChannel 형식의 인스턴스다. *)
Channel.Value := Raw;
Channel.Valid := InRange;
```

**기억할 점.** 형식에는 단위와 유효 조건을 문서화하고, 통신 패킹은 내부 구조체 배치와 별도로 정의한다.

### PLC-08-004 — 구조체 배열 (Array of Structures)

#### 핵심 개념

모터나 센서 한 대의 데이터가 여러 필드로 구성될 때 각 장비를 한 배열 원소로 묶을 수 있다. 장비 번호가 정해지면 그 레코드 안의 필요한 필드에 접근한다.

#### 예제로 이해하기

Channels는 ARRAY[0..3] OF TChannel이다. 세 번째 장비의 Value가 42일 때, Index=2이고 레코드가 유효하면 Valid는 TRUE, Value는 42다. Index=4이거나 레코드가 무효이면 Valid는 FALSE, Value는 0이다.

<!-- 다음 페이지 -->
#### LD·ST 실습

![LD 004 구조체 배열의 회로](figures/ld-004.svg)

**LD 004.** N1이 인덱스 범위를 검사한다. N2는 Valid를 FALSE로 초기화하고 N3은 인덱스가 유효할 때 레코드의 Valid를 읽는다. N4는 Value를 0으로 초기화하고 N5는 유효 레코드의 값을 읽는다.

**ST 예제**

```iecst
InBounds := (Index >= 0) AND (Index <= 3);
Valid := FALSE;
Value := 0;
IF InBounds THEN
    Valid := Channels[Index].Valid;
    IF Valid THEN Value := Channels[Index].Value; END_IF;
END_IF;
```

**기억할 점.** 레코드 전체를 전달하는 경우에도 배열 인덱스와 레코드 자체 유효성을 따로 검증한다.

### PLC-08-005 — 배열로 구성한 구조체 (Structure of Arrays)

#### 핵심 개념

채널별 레코드를 펼치는 대신 Value 배열과 Valid 배열을 각각 두고 묶을 수 있다. 같은 필드에서 여러 채널을 연산하는 코드에 적합하다.

#### 예제로 이해하기

Values[1]과 Flags[1]은 둘 다 같은 채널의 데이터다. 인덱스 변경이나 정렬이 필요하면 두 배열에 동일한 순서를 적용한다. 시험에서는 채널 1에만 값과 상태를 쓰고 다른 채널이 유지되는지 확인한다.

#### LD·ST 실습

![LD 005 배열로 구성한 구조체의 회로](figures/ld-005.svg)

**LD 005.** N1에서 범위를 검사한다. N2와 N3은 같은 Write 조건과 같은 Index를 사용한다.

**ST 예제**

```iecst
InBounds := (Index >= 0) AND (Index <= 3);
IF Write AND InBounds THEN
    Values[Index] := Raw;
    Flags[Index] := RawValid;
END_IF;
```

**기억할 점.** 필드별 배열을 분리할 때는 서로 대응하는 인덱스와 갱신 시점을 계약으로 둔다.

### PLC-08-006 — 포인터와 참조 (Pointer / Reference)

#### 핵심 개념

PLC의 참조 또는 VAR_IN_OUT을 사용하면 실제 변수를 복사하지 않고 함수에 연결할 수 있다. 이 예제는 타입이 지정된 VAR_IN_OUT만 사용하며 런타임의 임의 메모리 주소를 직접 계산하지 않는다.

#### 예제로 이해하기

한 스캔의 Pulse에서 채널 카운터를 넘기면 함수가 같은 저장 위치를 1 증가시킨다. 100 이상이면 갱신하지 않고 False를 반환한다. 같은 저장 위치에 대한 쓰기 책임은 호출 태스크에 둔다.

#### LD·ST 실습

![LD 006 포인터와 참조의 회로](figures/ld-006.svg)

**LD 006.** N1은 Changed를 호출 전 0으로 둔다. N2가 Pulse에서 ST 함수에 실제 LocalCounter를 연결하고 성공 여부를 받는다.

**ST 예제**

```iecst
FUNCTION IncrementBounded : BOOL
VAR_IN_OUT Counter : DINT; END_VAR
IncrementBounded := Counter < 100;
IF IncrementBounded THEN Counter := Counter + 1; END_IF;
END_FUNCTION

(* 호출부 *)
Changed := FALSE;
IF Pulse THEN
    Changed := IncrementBounded(Counter := LocalCounter);
END_IF;
```

**기억할 점.** 참조가 가리키는 변수의 형식과 저장 수명이 유지되어야 한다. 참조별 문법은 개발 도구에서 확인한다.

### PLC-08-007 — 인덱스 주소 지정 (Indexed Addressing)

#### 핵심 개념

기준 위치와 오프셋을 합해 연속 데이터에서 읽을 자리를 정한다. 배열 메모리의 바이트 주소 대신 원소 인덱스의 합으로 표현하면 형식 크기를 런타임이 처리할 수 있다.

#### 예제로 이해하기

Base=3이고 Offset=2면 Slots[5]를 읽는다. 두 입력을 0–7로 검사한 뒤 합도 배열 상한 7을 넘지 않는지 검사한다. 이 예제의 Slots는 ARRAY[0..7] OF DINT이다.

#### ST 예제

```iecst
InputsOK := (Base >= 0) AND (Base <= 7)
            AND (Offset >= 0) AND (Offset <= 7);
Candidate := 0;
IF InputsOK THEN Candidate := Base + Offset; END_IF;
Valid := InputsOK AND (Candidate <= 7);
IF Valid THEN Value := Slots[Candidate];
ELSE Value := 0;
END_IF;
```

**기억할 점.** 원소 단위와 바이트 단위를 섞으면 다른 위치를 읽을 수 있다.

<!-- 다음 페이지 -->
#### LD 회로

![LD 007 인덱스 주소 지정의 회로](figures/ld-007.svg)

**LD 007.** N1·N2에서 입력을 확인하고 N3이 두 조건을 합친다. N4·N5가 위치를 계산하며, N6–N8에서 합의 범위와 실제 접근을 분리한다.

### PLC-08-008 — 간접 주소 지정 (Indirect Addressing)

#### 핵심 개념

먼저 매핑 테이블을 읽고, 그 값이 가리키는 실제 위치로 한 번 더 접근한다. 화면의 채널 번호와 장비의 내부 주소 순서를 다르게 유지할 때 유용하다.

#### 예제로 이해하기

Map[0..3]에서 논리 채널 1이 실제 위치 3으로 설정되어 있으면 Values[3]을 사용한다. Map에 −1 또는 4가 들어가면 두 번째 접근을 거절한다.

<!-- 다음 페이지 -->
#### LD·ST 실습

![LD 008 간접 주소 지정의 회로](figures/ld-008.svg)

**LD 008.** N1은 첫 인덱스를 확인한다. N2·N3에서 잘못된 매핑을 기본값으로 두고 읽으며, N4–N6은 두 번째 주소의 유효성을 검사한 후 값에 접근한다.

**ST 예제**

```iecst
LogicalOK := (Channel >= 0) AND (Channel <= 3);
Physical := -1;
IF LogicalOK THEN Physical := Map[Channel]; END_IF;
Valid := LogicalOK AND (Physical >= 0) AND (Physical <= 3);
IF Valid THEN Value := Values[Physical];
ELSE Value := 0;
END_IF;
```

**기억할 점.** 매핑 테이블과 실제 데이터 배열에서 각각 별도의 범위 검사가 필요하다.

### PLC-08-009 — 동적 인덱싱 (Dynamic Indexing)

#### 핵심 개념

운전 입력에 따라 접근 대상 인덱스를 실행 중에 바꿀 수 있다. 같은 스캔에서 확정한 인덱스를 이후 모든 접근에 사용한다.

#### 예제로 이해하기

Auto가 TRUE면 AutoIndex, FALSE면 ManualIndex를 사용한다. 모드 선택 이후 Index가 0–3인지 확인한다. 모드가 바뀌더라도 범위 밖 채널을 대체 채널로 조용히 바꾸지 않는다.

<!-- 다음 페이지 -->
#### LD·ST 실습

![LD 009 동적 인덱싱의 회로](figures/ld-009.svg)

**LD 009.** N1·N2가 Index를 한 번 확정한다. N3에서 검사한 뒤 N4·N5가 결과를 만든다.

**ST 예제**

```iecst
IF Auto THEN Index := AutoIndex;
ELSE Index := ManualIndex;
END_IF;
Valid := (Index >= 0) AND (Index <= 3);
IF Valid THEN Value := Values[Index];
ELSE Value := 0;
END_IF;
```

**기억할 점.** 채널 선택 정책과 배열 범위 검사를 별도 단계로 유지한다.

### PLC-08-010 — 배열 범위 검사 (Bounds Checking)

#### 핵심 개념

배열 인덱스는 반드시 0부터 시작하지 않는다. 선언이 ARRAY[-2..2]이면 −2와 2는 유효하고 −3과 3은 범위 밖이다.

#### 예제로 이해하기

범위 밖 입력을 임의로 제한해 읽으면 잘못 들어온 채널 번호를 정상값처럼 보이게 할 수 있다. 예제는 Valid를 끄고 0을 보고하여 잘못된 접근 자체를 하지 않는다.

| Index | −3 | −2 | 2 | 3 |
| :-- | :--: | :--: | :--: | :--: |
| Valid | 0 | 1 | 1 | 0 |

#### LD·ST 실습

![LD 010 배열 범위 검사의 회로](figures/ld-010.svg)

**LD 010.** N1에서 선언의 하한과 상한을 그대로 적용한 뒤 N2가 유효할 때만 읽는다. N3은 무효 표시값을 쓴다.

**ST 예제**

```iecst
Valid := (Index >= -2) AND (Index <= 2);
IF Valid THEN Value := OffsetTable[Index];
ELSE Value := 0;
END_IF;
```

**기억할 점.** 배열의 첫 원소, 마지막 원소, 양 끝에서 한 칸 벗어난 값으로 시험한다.

## 2. 이동·순서·버퍼

### PLC-08-011 — 시프트 레지스터 (Shift Register)

#### 핵심 개념

한 칸씩 움직이는 운반 위치의 제품을 배열로 추적할 수 있다. 이동이 확정될 때마다 이전에 있던 값을 다음 위치로 옮긴다.

#### 예제로 이해하기

[11, 22, 33, 44]에서 새 ID 55가 들어오면 [55, 11, 22, 33]이다. 낮은 인덱스부터 덮어쓰면 새 값 하나가 뒤의 칸까지 복제되므로 높은 칸부터 옮긴다.

![높은 인덱스에서 낮은 인덱스 순으로 옮기는 시프트](figures/array-shift.svg)

**그림 2.** 마지막 슬롯부터 복사하므로 55가 0번에 들어와도 이전 값 11을 잃지 않는다.

<!-- 다음 페이지 -->
#### LD·ST 실습

![LD 011 시프트 레지스터의 회로](figures/ld-011.svg)

**LD 011.** N1이 마지막 칸을 먼저 기록한다. N2·N3이 내려온 뒤 N4가 새 값을 0번 칸에 넣는다.

**ST 예제**

```iecst
IF Step THEN
    FOR I := 3 TO 1 BY -1 DO
        Slots[I] := Slots[I - 1];
    END_FOR;
    Slots[0] := Incoming;
END_IF;
```

**기억할 점.** 스텝 신호가 계속 참인 경우 재이동하지 않도록 실제 이동마다 한 스캔 사건을 만든다.

### PLC-08-012 — 비트 시프트 레지스터 (Bit Shift Register)

#### 핵심 개념

각 위치가 제품의 존재 여부처럼 1비트만 필요하면 WORD를 이동시키고 하위에 새 비트를 넣을 수 있다.

#### 예제로 이해하기

하위 4비트가 0101일 때 새 센서 TRUE와 함께 왼쪽으로 옮기면 1011이 된다. 예제의 물리 위치는 비트 0–3이므로 폭 밖 비트는 지운다.

#### LD·ST 실습

![LD 012 비트 시프트 레지스터의 회로](figures/ld-012.svg)

**LD 012.** N1·N2가 이동 후 네 자리만 남긴다. N3은 같은 Step에서 센서가 참일 때 들어오는 비트를 설정한다.

**ST 예제**

```iecst
IF Step THEN
    Bits := SHL(Bits, 1) AND WORD#16#000F;
    IF Sensor THEN Bits := Bits OR WORD#1; END_IF;
END_IF;
```

**기억할 점.** 비트 방향과 물리적인 진행 방향을 함께 그려 두면 배선 순서를 확인하기 쉽다.

### PLC-08-013 — 워드 시프트 레지스터 (WORD Shift Register)

#### 핵심 개념

ID 대신 여러 플래그가 들어 있는 WORD 한 개를 위치마다 옮길 수 있다. 자리 이동과 워드 내부 비트 이동은 다른 연산이다.

#### 예제로 이해하기

History[0..2]가 [0x0003, 0x0010, 0xA000]일 때 새 값 0x0020이 들어오면 [0x0020, 0x0003, 0x0010]이 된다. 마지막에서 나오는 워드는 이동 전에 보존한다.

#### LD·ST 실습

![LD 013 워드 시프트 레지스터의 회로](figures/ld-013.svg)

**LD 013.** N1이 마지막 워드를 보존하고 N2–N4는 각 플래그 묶음을 그대로 옮긴다.

**ST 예제**

```iecst
IF Step THEN
    Dropped := History[2];
    History[2] := History[1];
    History[1] := History[0];
    History[0] := NewWord;
END_IF;
```

**기억할 점.** Dropped는 갱신을 일으킨 Step과 함께 읽어 한 항목을 되풀이해 해석하지 않는다.

### PLC-08-014 — 선입선출 (FIFO)

#### 핵심 개념

먼저 들어간 항목을 먼저 꺼낸다. 버퍼 전체를 이동시키는 대신 읽기 위치와 쓰기 위치를 따로 두고, 개수로 빈 상태와 가득 찬 상태를 구분할 수 있다.

#### 예제로 이해하기

4칸 버퍼가 가득 찼을 때 Pop과 Push가 함께 들어오면 먼저 기존 항목 하나를 꺼내고 그 자리에 새 항목을 추가한다. 빈 상태에서 두 요청이 오면 Pop은 실패하고 새 항목만 저장한다. Reset은 두 요청보다 우선한다.

![버퍼가 꽉 찬 상태에서 Pop과 Push가 함께 발생](figures/fifo-order.svg)

**그림 3.** 가장 오래된 10을 먼저 반환하고 빈 자리에 새 항목 50을 넣는다.

#### LD 회로

![LD 014 선입선출의 회로](figures/ld-014.svg)

**LD 014.** N1은 FbFifo4 인스턴스를 매 스캔 호출한다. 같은 스캔의 요청은 ST 본체에 정의한 Pop 우선 정책을 따른다.

<!-- 다음 페이지 -->
#### ST와 스캔 결과

```iecst
FUNCTION_BLOCK FbFifo4
VAR_INPUT Push : BOOL; Pop : BOOL; Reset : BOOL;
    Item : DINT; END_VAR
VAR_OUTPUT Value : DINT; Pushed : BOOL; Popped : BOOL;
    Count : INT := 0; END_VAR
VAR Data : ARRAY[0..3] OF DINT;
    ReadAt : INT := 0; WriteAt : INT := 0; END_VAR
Pushed := FALSE;
Popped := FALSE;
IF Reset THEN
    Count := 0; ReadAt := 0; WriteAt := 0;
    Value := 0;
ELSE
    IF Pop AND (Count > 0) THEN
        Value := Data[ReadAt];
        ReadAt := (ReadAt + 1) MOD 4;
        Count := Count - 1;
        Popped := TRUE;
    END_IF;
    IF Push AND (Count < 4) THEN
        Data[WriteAt] := Item;
        WriteAt := (WriteAt + 1) MOD 4;
        Count := Count + 1;
        Pushed := TRUE;
    END_IF;
END_IF;
END_FUNCTION_BLOCK
```

호출 프로그램의 변수 선언부에 `Queue : FbFifo4`를 두고 스캔 본문에서 호출한다.

```iecst
Queue(Push := Push, Pop := Pop, Reset := Reset, Item := Item);
```

**기억할 점.** Value는 Popped가 참인 호출에서만 새 항목이다. Count의 초기화는 버퍼 내용을 물리적으로 지울 필요가 없다.

### PLC-08-015 — 후입선출 (LIFO)

#### 핵심 개념

나중에 저장한 항목을 먼저 꺼내는 순서다. Count는 들어 있는 개수이며 마지막 항목은 Count−1에 있다.

#### 예제로 이해하기

스택 [7, 9]에서 Pop하면 9가 나오고 Count는 1이다. 이 예제는 Pop과 Push가 동시에 참이면 Pop만 검토하며, 비어 있을 때도 같은 호출의 Push를 실행하지 않는다.

| 시작 배열 | Pop | Push | 결과 | 반환값 |
| :-- | :--: | :--: | :-- | :-- |
| [7, 9] | 1 | 1 | [7] | 9 |
| [] | 1 | 1 | [] | 없음 |
| [7] | 0 | 1 | [7, 10] | 없음 |

#### LD 회로

![LD 015 후입선출의 회로](figures/ld-015.svg)

**LD 015.** N1·N2가 갱신 전 개수로 요청을 결정한다. N3·N4는 Pop, N5·N6은 Push를 수행한다.

<!-- 다음 페이지 -->
#### ST와 스캔 결과

```iecst
PopOK := Pop AND (Count > 0);
PushOK := NOT Pop AND Push AND (Count < 4);
IF PopOK THEN
    Count := Count - 1;
    Value := Items[Count];
ELSIF PushOK THEN
    Items[Count] := Item;
    Count := Count + 1;
END_IF;
```

**기억할 점.** 같은 호출의 두 요청에서 우선순위를 정하고 PopOK 없이 이전 Value를 사용하지 않는다.

### PLC-08-016 — 스택과 맨 위 읽기 (Stack)

#### 핵심 개념

스택은 LIFO 순서를 사용하며 Push, Pop, Peek 같은 연산으로 다룬다. Peek은 맨 위 데이터를 읽고 개수를 유지한다.

#### 예제로 이해하기

Items에 7, 9가 차 있으면 Peek은 9를 반환하고 Count는 2 그대로다. 아무 항목도 없으면 PeekOK는 0이다. 015의 Push·Pop과 같은 스캔에 연결할 경우 Peek이 그 전인지 후인지 정한다.

#### LD·ST 실습

![LD 016 스택과 맨 위 읽기의 회로](figures/ld-016.svg)

**LD 016.** N1에서 읽기 가능 여부를 확인한다. N2·N3은 맨 위 인덱스를 계산해 값을 읽고 Count에는 쓰지 않는다.

**ST 예제**

```iecst
PeekOK := Peek AND (Count > 0);
IF PeekOK THEN
    Index := Count - 1;
    Top := Items[Index];
END_IF;
```

**기억할 점.** 읽는 것과 제거하는 것을 별도 요청으로 구별한다.

### PLC-08-017 — 큐와 수락 신호 (Queue)

#### 핵심 개념

큐는 작업 요청을 생산자와 소비자 사이에서 기다리게 한다. 계수와 수락 결과를 관찰하면 처리하지 못한 요청을 성공으로 오해하지 않는다.

#### 예제로 이해하기

호출 프로그램에 `Jobs : FbFifo4`를 선언한다. Pending이 4일 때 Offer만 들어오면 Enqueued는 0이다. 소비가 같은 호출에 먼저 성공하면 새 요청도 받을 수 있다. Offer는 작업 한 건당 한 스캔만 참으로 둔다.

#### LD·ST 실습

![LD 017 큐와 수락 신호의 회로](figures/ld-017.svg)

**LD 017.** N1의 Jobs는 PLC-08-014에서 정의한 FbFifo4의 독립 인스턴스다. 소비자는 Dequeued가 참일 때만 NextJob을 새 작업으로 읽는다.

**ST 예제**

```iecst
Jobs(Push := Offer, Pop := Take, Reset := Reset,
     Item := JobId);
Pending := Jobs.Count;
Enqueued := Jobs.Pushed;
Dequeued := Jobs.Popped;
NextJob := Jobs.Value;
```

**기억할 점.** 큐가 가득 찼을 때 다시 요청할지, 거절을 보고할지 생산자에서 결정한다.

### PLC-08-018 — 인덱스가 순환하는 링 버퍼 (Ring Buffer)

#### 핵심 개념

같은 배열을 원형으로 해석하면 끝에서 처음으로 돌아갈 때 데이터를 복사할 필요가 없다. 본 예제는 시작 위치 기준으로 논리 위치를 실제 위치로 바꾸는 읽기 연산이다.

#### 예제로 이해하기

4칸 배열에서 Head=2이고 Offset=1이면 인덱스는 (2+1) MOD 4=3이다. Offset=2이면 인덱스는 0이다. Count는 0–4로 유지되는 유효 원소 개수다.

#### LD·ST 실습

![LD 018 인덱스가 순환하는 링 버퍼의 회로](figures/ld-018.svg)

**LD 018.** N1에서 Head, Offset, Count의 관계를 검사한다. N2·N3이 실제 위치를 계산한 후 N4에서 읽는다.

**ST 예제**

```iecst
Valid := (Head >= 0) AND (Head <= 3)
         AND (Offset >= 0) AND (Offset < Count);
IF Valid THEN
    Index := (Head + Offset) MOD 4;
    Value := Buffer[Index];
END_IF;
```

**기억할 점.** Ring Buffer와 Circular Buffer는 같은 뜻으로 쓰이기도 한다. 쓰기와 포화 정책을 이름보다 먼저 확인한다.

### PLC-08-019 — 덮어쓰는 순환 버퍼 (Circular Buffer)

#### 핵심 개념

최근 N개만 필요할 때 꽉 찬 버퍼의 가장 오래된 항목에 새 항목을 덮어쓸 수 있다. 다음 쓰기 위치를 한 칸 회전시키면 항상 가장 오래된 위치를 구할 수 있다.

#### 예제로 이해하기

NextWrite와 Count는 0에서 시작한다. 4칸 버퍼에 [10,20,30,40,50]을 넣으면 논리적으로 20,30,40,50이 남고 OldestIndex는 1이다. Count는 4에서 더 자라지 않는다.

#### ST 예제

```iecst
IF Sample THEN
    Buffer[NextWrite] := Value;
    NextWrite := (NextWrite + 1) MOD 4;
    IF Count < 4 THEN Count := Count + 1; END_IF;
END_IF;
Nonempty := Count > 0;
IF Count = 4 THEN OldestIndex := NextWrite;
ELSE OldestIndex := 0;
END_IF;
```

**기억할 점.** 유실을 허용하는 이력 버퍼와 유실을 보고하는 작업 큐를 목적에 맞게 구분한다.

<!-- 다음 페이지 -->
#### LD 회로

![LD 019 덮어쓰는 순환 버퍼의 회로](figures/ld-019.svg)

**LD 019.** N1–N3이 기록 후 쓰기 위치를 돌리고 N4가 Count를 포화시킨다. N5–N7은 유효 여부와 가장 오래된 위치를 계산한다.

### PLC-08-020 — 더블 버퍼 (Double Buffer)

#### 핵심 개념

읽는 데이터와 준비 중인 데이터를 두 저장 위치로 나눈다. 새 프레임이 완성된 후에만 어떤 위치를 보여 줄지 바꾼다.

#### 예제로 이해하기

초기 Active=0이며 Banks의 첫 슬롯에는 유효한 초기값을 둔다. 새 값은 Banks[1]에 저장하고 마지막에 Active를 1로 바꾼다. 이 예제의 Frame과 Banks 원소는 같은 형식이며, 모든 연산은 한 태스크에서 순차 실행한다.

<!-- 다음 페이지 -->
#### LD·ST 실습

![LD 020 더블 버퍼의 회로](figures/ld-020.svg)

**LD 020.** N1은 읽기 위치와 반대쪽을 지정한다. N2·N3에서 프레임 쓰기가 끝난 뒤 Active를 바꾸고 N4가 공개된 값을 읽는다.

**ST 예제**

```iecst
WriteBank := 1 - Active;
IF Publish THEN
    Banks[WriteBank] := Frame;
    Active := WriteBank;
END_IF;
View := Banks[Active];
```

**기억할 점.** 서로 다른 태스크를 사용할 때는 소유권과 동시 접근 규칙을 별도로 정한다.

### PLC-08-021 — 트리플 버퍼 (Triple Buffer)

#### 핵심 개념

읽기 전용 Front, 준비된 Pending, 쓸 수 있는 Back 세 위치로 나누면 독자가 보는 값을 보존하면서 최신 준비 프레임을 교체할 수 있다. 이 예제의 논리는 한 태스크에서 실행된다.

#### 예제로 이해하기

초기 Front=0, Back=1, Pending=−1이다. 두 번 Publish하고 나서 Acquire하면 두 번째 프레임을 받는다. 첫 프레임은 아직 소비되지 않았으므로 최신값 정책에 따라 교체된다.

![Front, Back, Pending이 번갈아 맡는 저장 위치](figures/triple-roles.svg)

**그림 4.** 독자는 기존 Front만 읽는다. 두 번째 Publish를 인수하면 가장 최근 프레임 20을 읽는다.

**호출 프로그램.** 변수 선언부에 `Frames : FbTriple3`를 두고 스캔 본문에서 호출한다. 같은 스캔에서 Publish와 Acquire가 모두 참이면 방금 공개한 Frame을 View에서 읽는다.

```iecst
Frames(Publish := Publish, Acquire := Acquire, Frame := Frame);
```

<!-- 다음 페이지 -->
#### LD·ST 실습

![LD 021 트리플 버퍼의 회로](figures/ld-021.svg)

**LD 021.** N1은 FbTriple3의 Frames 인스턴스를 호출한다. 함수 블록에서 Publish를 Acquire보다 먼저 처리한다.

**ST 함수 블록 정의**

```iecst
FUNCTION_BLOCK FbTriple3
VAR_INPUT Publish : BOOL; Acquire : BOOL; Frame : DINT; END_VAR
VAR_OUTPUT View : DINT; END_VAR
VAR Slots : ARRAY[0..2] OF DINT;
    Front : INT := 0; Back : INT := 1;
    Pending : INT := -1; FreeNext : INT; END_VAR
IF Publish THEN
    Slots[Back] := Frame;
    IF Pending >= 0 THEN FreeNext := Pending;
    ELSE FreeNext := 3 - Front - Back;
    END_IF;
    Pending := Back;
    Back := FreeNext;
END_IF;
IF Acquire AND (Pending >= 0) THEN
    Front := Pending;
    Pending := -1;
END_IF;
View := Slots[Front];
END_FUNCTION_BLOCK
```

**기억할 점.** 최신 스냅숏을 교체하는 방식이므로 모든 프레임을 처리해야 하는 용도에는 FIFO를 사용한다.

### PLC-08-022 — 핑퐁 버퍼 (Ping-pong Buffer)

#### 핵심 개념

두 저장 위치를 번갈아 채우고 읽는다. 한 블록의 채우기가 끝났을 때 소비자에게 위치를 넘기고, 다음 블록은 반대쪽 위치에서 준비한다.

#### 예제로 이해하기

FillBank=0인 블록을 공개하면 ReadyBank=0이 되고 FillBank는 1이 된다. 블록 1도 준비됐지만 소비자가 아직 Ack를 주지 않았다면 두 번째 공개는 기다린다. 생산자는 BlockDone을 Accepted까지 유지하고, 완료한 위치를 덮어쓰지 않는다.

| 요청 | ReadyBank | FillBank | Accepted |
| :-- | :--: | :--: | :--: |
| 첫 공개 | 0 | 1 | 1 |
| 다음 블록 완료, Ack 없음 | 0 | 1 | 0 |
| 소비자 Ack와 완료 유지 | 1 | 0 | 1 |

#### LD 회로

![LD 022 핑퐁 버퍼의 회로](figures/ld-022.svg)

**LD 022.** N1이 기존 인수 확인을 처리한다. N2에서 공개 수락을 확정하고 N3–N5는 이전 FillBank를 소비자에게 넘긴 뒤 반대쪽을 준비한다.

<!-- 다음 페이지 -->
#### ST와 스캔 결과

```iecst
IF Ack THEN Ready := FALSE; END_IF;
Accepted := BlockDone AND NOT Ready;
IF Accepted THEN
    ReadyBank := FillBank;
    FillBank := 1 - FillBank;
    Ready := TRUE;
END_IF;
```

**기억할 점.** 블록의 준비 완료와 소비자의 읽기 완료를 서로 다른 신호로 관리한다.

## 3. 윈도와 저장 공간 관리

### PLC-08-023 — 개수 기준 슬라이딩 윈도 (Sliding Window)

#### 핵심 개념

최근 고정 개수의 샘플에서 조건을 만족한 건수만 계산할 수 있다. 버퍼에서 나가는 값을 먼저 빼고 새 값을 더한다.

#### 예제로 이해하기

4칸의 [1,0,1,1]에서 가장 오래된 1을 빼고 새 0을 넣으면 건수는 3에서 2로 줄어든다. Flag에는 0 또는 1만 넣으며, History와 Hits는 처음 0이다.

<!-- 다음 페이지 -->
#### LD·ST 실습

![LD 023 개수 기준 슬라이딩 윈도의 회로](figures/ld-023.svg)

**LD 023.** N1은 옛 값을 빼고 N2는 새 값을 더한다. N3에서 같은 슬롯을 덮은 뒤 N4·N5에서 위치를 회전한다.

**ST 예제**

```iecst
IF Sample THEN
    Hits := Hits - History[Head] + Flag;
    History[Head] := Flag;
    Head := (Head + 1) MOD 4;
END_IF;
```

**기억할 점.** 최근 개수를 뜻하는 창과 경과 시간을 기준으로 하는 창의 포함 규칙은 서로 다르다.

### PLC-08-024 — 시간 기준 이동 윈도 (Moving Window)

#### 핵심 개념

이 예제는 스캔 수와 무관하게 최근 일정 시간에 발생한 사건을 남긴다. 입력 시각은 같은 단조 시계에서 오며, 저장된 가장 오래된 사건부터 만료 여부를 검사한다.

#### 예제로 이해하기

WindowMs=1000일 때 NowMs=1800이면 시각 800은 유지되고 799는 제거된다. 4칸이 여전히 가득 찼다면 새 사건을 넣지 않고 Dropped를 켠다. 이 범위는 시계가 순환하지 않는 세션이다.

![만료 시간 경계에서 유지와 제거를 구분](figures/time-window.svg)

**그림 5.** NowMs가 1800이면 정확히 1000 ms가 지난 시각 800은 창에 남는다.

#### LD 회로

![LD 024 시간 기준 이동 윈도의 회로](figures/ld-024.svg)

**LD 024.** N1은 FB_TIMEWINDOW4를 매 스캔 호출해 먼저 만료를 처리한다. Event가 없더라도 LiveCount는 줄어들 수 있다.

<!-- 다음 페이지 -->
#### ST와 스캔 결과

```iecst
FUNCTION_BLOCK FbTimeWindow4
VAR_INPUT NowMs : ULINT; WindowMs : ULINT; Event : BOOL; END_VAR
VAR_OUTPUT LiveCount : INT; Dropped : BOOL; END_VAR
VAR Stamp : ARRAY[0..3] OF ULINT;
    Head : INT; Tail : INT; I : INT; END_VAR
Dropped := FALSE;
FOR I := 1 TO 4 DO
    IF LiveCount = 0 THEN EXIT; END_IF;
    IF NowMs - Stamp[Head] <= WindowMs THEN EXIT; END_IF;
    Head := (Head + 1) MOD 4;
    LiveCount := LiveCount - 1;
END_FOR;
IF Event THEN
    IF LiveCount < 4 THEN
        Stamp[Tail] := NowMs;
        Tail := (Tail + 1) MOD 4;
        LiveCount := LiveCount + 1;
    ELSE
        Dropped := TRUE;
    END_IF;
END_IF;
END_FUNCTION_BLOCK

(* 호출부 *)
Window(NowMs := NowMs, WindowMs := WindowMs, Event := Event);
```

**기억할 점.** 시계 재설정이나 순환을 지원하려면 새 세션으로 초기화하거나 검증된 경과 시간 계산을 사용한다.

### PLC-08-025 — 조회 테이블 (Lookup Table)

#### 핵심 개념

작은 정수 키에 대응하는 값을 배열에 저장하면 여러 분기를 같은 조회 경로로 바꿀 수 있다. 이 예제는 등급 번호를 고정된 표시 점수에 대응시킨다.

#### 예제로 이해하기

Table=[10,25,40,80]에서 Mode=2의 점수는 40이다. 표가 정의하지 않은 Mode=4는 Valid=0이다. 연속값 보간은 PART 7의 별도 기법이다.

#### LD·ST 실습

![LD 025 조회 테이블의 회로](figures/ld-025.svg)

**LD 025.** N1은 키 범위를 확인한다. N2의 MOVE는 검사를 통과한 경우에만 Table을 읽고 N3은 무효값을 처리한다.

**ST 예제**

```iecst
Valid := (Mode >= 0) AND (Mode <= 3);
IF Valid THEN Score := Table[Mode];
ELSE Score := 0;
END_IF;
```

**기억할 점.** 키의 시작 번호와 표를 바꿨을 때의 버전 정책을 명시한다.

### PLC-08-026 — 빈 슬롯 찾기 (Free Slot Search)

#### 핵심 개념

사용 여부 배열에서 처음으로 비어 있는 위치를 찾는다. 탐색과 실제 할당을 구분하면 빈 자리 조회가 다른 데이터를 변경하지 않는다.

#### 예제로 이해하기

Used=[TRUE,FALSE,FALSE,TRUE]이면 Id=1이다. 전부 참이면 Id는 −1로 남고 Found는 거짓이다. 다음 요청도 같은 태스크에서 처리해 찾은 자리를 사용 표시하기 전에 다른 요청이 중복 선택하지 않도록 한다.

<!-- 다음 페이지 -->
#### LD·ST 실습

![LD 026 빈 슬롯 찾기의 회로](figures/ld-026.svg)

**LD 026.** N1에서 검색 실패값을 준비한다. N2–N5는 첫 빈 슬롯을 찾으면 다음 MOVE를 차단하고 N6에서 Found를 만든다.

**ST 예제**

```iecst
Id := -1;
FOR I := 0 TO 3 DO
    IF NOT Used[I] THEN
        Id := I;
        EXIT;
    END_IF;
END_FOR;
Found := Id >= 0;
```

**기억할 점.** 빈 슬롯을 찾았다는 사실은 그 슬롯을 이미 예약했다는 의미가 아니다.

### PLC-08-027 — 인덱스로 연결한 리스트 (Linked List)

#### 핵심 개념

노드마다 다음 노드의 인덱스를 저장하면 배열의 물리 위치를 옮기지 않고 순서를 바꿀 수 있다. Head는 첫 노드이고 −1은 끝을 뜻한다.

#### 예제로 이해하기

Head=2인 상태에서 예약한 FreeSlot=1을 앞에 삽입하면 Next[1]=2, Head=1이다. 사용 중인 노드를 재삽입하면 순환이 생길 수 있어 이 예제는 예약 여부와 범위를 확인한다.

#### LD·ST 실습

![LD 027 인덱스로 연결한 리스트의 회로](figures/ld-027.svg)

**LD 027.** N1이 예약과 범위를 검증한다. N2·N3에서 새 노드를 채운 후 N4가 Head를 갱신한다.

**ST 예제**

```iecst
Accepted := Insert AND Reserved
            AND (FreeSlot >= 0) AND (FreeSlot <= 3);
IF Accepted THEN
    Value[FreeSlot] := Item;
    Next[FreeSlot] := Head;
    Head := FreeSlot;
END_IF;
```

**기억할 점.** 순회 시 −1, 잘못된 인덱스, 최대 방문 수를 검사한다.

### PLC-08-028 — 정적 메모리 풀 (Static Memory Pool)

#### 핵심 개념

크기가 고정된 슬롯과 사용 상태를 준비해 메모리를 예측 가능한 범위에서 할당한다. 해제와 할당의 순서를 정하면 둘이 같은 호출에 들어와도 결과를 설명할 수 있다.

#### 예제로 이해하기

아래 예제는 4칸을 사용한다. ReleaseId가 유효하면 먼저 해제하고, Allocate가 참이면 처음 빈 칸을 즉시 사용 표시한다. AllocatedId가 −1이면 요청을 수락하지 못한 것이다.

#### LD 회로

![LD 028 정적 메모리 풀의 회로](figures/ld-028.svg)

**LD 028.** N1은 FB_POOL4 인스턴스를 호출한다. 내부에서 해제를 먼저 수행하고 저장이 끝난 슬롯만 사용 중으로 바꾼다.

<!-- 다음 페이지 -->
#### ST와 스캔 결과

```iecst
FUNCTION_BLOCK FbPool4
VAR_INPUT Allocate : BOOL; Release : BOOL; ReleaseId : INT;
    Item : DINT; END_VAR
VAR_OUTPUT AllocatedId : INT; END_VAR
VAR Used : ARRAY[0..3] OF BOOL; Data : ARRAY[0..3] OF DINT;
    I : INT; END_VAR
AllocatedId := -1;
IF Release AND (ReleaseId >= 0) AND (ReleaseId <= 3) THEN
    Used[ReleaseId] := FALSE;
END_IF;
IF Allocate THEN
    FOR I := 0 TO 3 DO
        IF NOT Used[I] THEN
            Data[I] := Item;
            Used[I] := TRUE;
            AllocatedId := I;
            EXIT;
        END_IF;
    END_FOR;
END_IF;
END_FUNCTION_BLOCK

(* 호출부 *)
Pool(Allocate := Allocate, Release := Release,
     ReleaseId := ReleaseId, Item := Item);
```

**기억할 점.** 지연된 해제가 이미 재할당한 슬롯을 반납하지 않도록 호출자 소유권이나 세대 번호를 관리한다.

### PLC-08-029 — 비트맵 할당 (Bitmap Allocation)

#### 핵심 개념

슬롯의 사용 여부를 비트 열로 압축할 수 있다. 슬롯 번호에 해당하는 1비트만 검사하고 비어 있다면 그 비트를 켠다.

#### 예제로 이해하기

Used=0x0005이면 슬롯 0과 2가 사용 중이다. 슬롯 1을 요청하면 Granted가 참이며 Used는 0x0007이 된다. 슬롯 4는 유효한 범위 밖이라 시프트하지 않는다.

<!-- 다음 페이지 -->
#### LD·ST 실습

![LD 029 비트맵 할당의 회로](figures/ld-029.svg)

**LD 029.** N1은 인덱스 범위를 확인한다. N2–N5에서 해당 비트를 만들고 빈 상태를 검사한 뒤 N6이 예약 비트만 설정한다.

**ST 예제**

```iecst
CanTest := Request AND (Slot >= 0) AND (Slot <= 3);
Granted := FALSE;
IF CanTest THEN
    Mask := SHL(WORD#1, Slot);
    Granted := (Used AND Mask) = WORD#0;
    IF Granted THEN Used := Used OR Mask; END_IF;
END_IF;
```

**기억할 점.** 비트맵을 읽고 수정하는 네트워크는 한 소유 태스크가 처리한다.

### PLC-08-030 — 희소 배열 (Sparse Array)

#### 핵심 개념

가능한 키의 폭이 크고 실제 값이 몇 개뿐이면 사용한 키와 값의 쌍만 저장할 수 있다. 배열의 단순 키 접근 대신 제한된 범위를 검색한다.

#### 예제로 이해하기

설정된 키가 11, 100, 250이라면 큰 연속 배열을 모두 할당할 필요가 없다. Count는 0–4이고 같은 키는 중복되지 않는다고 가정한다. 일치하지 않으면 Found는 거짓이다.

<!-- 다음 페이지 -->
#### LD·ST 실습

![LD 030 희소 배열의 회로](figures/ld-030.svg)

**LD 030.** N1의 FB_SPARSE4는 앞의 Count개에서만 키를 찾는다. Found만 보고 응답 0의 유효 여부를 판단한다.

**ST 예제**

```iecst
FUNCTION_BLOCK FbSparse4
VAR_INPUT Key : DINT; Count : INT;
    Keys : ARRAY[0..3] OF DINT;
    Values : ARRAY[0..3] OF DINT; END_VAR
VAR_OUTPUT Found : BOOL; Value : DINT; END_VAR
VAR I : INT; END_VAR
Found := FALSE;
Value := 0;
FOR I := 0 TO 3 DO
    IF I >= Count THEN EXIT; END_IF;
    IF Keys[I] = Key THEN
        Value := Values[I];
        Found := TRUE;
        EXIT;
    END_IF;
END_FOR;
END_FUNCTION_BLOCK

(* 호출부 *)
Sparse(Key := Key, Count := Count, Keys := Keys, Values := Values);
```

**기억할 점.** 메모리 절약과 키 검색의 실행 시간 중 어느 쪽이 더 중요한지 비교한다.

## 4. 검색 구조와 현장 데이터

### PLC-08-031 — 체인 방식 해시 테이블 (Hash Table)

#### 핵심 개념

키를 버킷 번호로 변환하여 검색할 후보 범위를 줄인다. 서로 다른 키가 같은 버킷에 매핑될 수 있으므로, 버킷을 찾은 뒤에도 실제 키를 비교한다.

#### 예제로 이해하기

버킷을 Key MOD 4로 정하면 5와 9는 둘 다 버킷 1이다. 027의 인덱스 연결 리스트로 두 노드를 저장해 둘 다 찾을 수 있다. 잘못된 연결이나 순환으로 검색이 끝나지 않는 것을 막기 위해 최대 4개만 방문한다.

<!-- 다음 페이지 -->
#### LD·ST 실습

![LD 031 체인 방식 해시 테이블의 회로](figures/ld-031.svg)

**LD 031.** N1의 FB_HASH4는 해시 버킷 안의 체인만 검색한다. Heads의 빈 값과 체인의 끝은 −1로 초기화한다.

**ST 예제**

```iecst
FUNCTION_BLOCK FbHash4
VAR_INPUT Key : UINT; Heads : ARRAY[0..3] OF INT;
    NextNode : ARRAY[0..3] OF INT;
    Keys : ARRAY[0..3] OF UINT;
    Values : ARRAY[0..3] OF DINT; END_VAR
VAR_OUTPUT Found : BOOL; Value : DINT; END_VAR
VAR Node : INT; Hop : INT; END_VAR
Found := FALSE; Value := 0;
Node := Heads[Key MOD 4];
FOR Hop := 1 TO 4 DO
    IF (Node < 0) OR (Node > 3) THEN EXIT; END_IF;
    IF Keys[Node] = Key THEN
        Found := TRUE;
        Value := Values[Node];
        EXIT;
    END_IF;
    Node := NextNode[Node];
END_FOR;
END_FUNCTION_BLOCK

(* 호출부 *)
Hash(Key := Key, Heads := Heads, NextNode := NextNode,
     Keys := Keys, Values := Values);
```

**기억할 점.** 같은 해시값과 같은 원래 키를 구분하며, 배열로 만든 체인은 범위와 반복 한도로 보호한다.

### PLC-08-032 — 개방 주소법 (Open Addressing)

#### 핵심 개념

충돌한 키를 별도 리스트에 두지 않고 같은 테이블의 다른 위치에 저장할 수 있다. 삭제된 자리와 처음부터 빈 자리를 구분해야 검색이 잘못 종료되지 않는다.

#### 예제로 이해하기

상태 0은 처음부터 비었음, 1은 사용 중, 2는 삭제 표식으로 정의한다. 시작 위치가 삭제 표식이면 다음 자리도 확인한다. 처음부터 빈 0을 만나거나 4칸을 모두 확인하면 종료한다.

![삭제된 슬롯 뒤의 키를 찾는 개방 주소법](figures/probe-wrap.svg)

**그림 6.** 같은 해시 버킷에서 시작한 키 9는 1번의 삭제 표식을 지나 2번에서 발견된다.

<!-- 다음 페이지 -->
#### LD·ST 실습

![LD 032 개방 주소법의 회로](figures/ld-032.svg)

**LD 032.** N1은 FB_OPENFIND4를 호출한다. 삭제 표식에서는 검사 경로를 이어가고 완전히 빈 슬롯에서 멈춘다.

**ST 예제**

```iecst
FUNCTION_BLOCK FbOpenFind4
VAR_INPUT Key : UINT; State : ARRAY[0..3] OF INT;
    Keys : ARRAY[0..3] OF UINT; END_VAR
VAR_OUTPUT Index : INT; Found : BOOL; END_VAR
VAR I : INT; Probe : INT; END_VAR
Index := -1;
I := UINT_TO_INT(Key MOD 4);
FOR Probe := 1 TO 4 DO
    IF State[I] = 0 THEN EXIT; END_IF;
    IF (State[I] = 1) AND (Keys[I] = Key) THEN
        Index := I;
        EXIT;
    END_IF;
    I := (I + 1) MOD 4;
END_FOR;
Found := Index >= 0;
END_FUNCTION_BLOCK

(* 호출부 *)
Find(Key := Key, State := State, Keys := Keys);
```

**기억할 점.** 삭제 정책은 삽입과 검색 모두에 반영한다. 하나만 고치면 이미 저장한 키를 놓칠 수 있다.

### PLC-08-033 — 선형 탐사 (Linear Probing)

#### 핵심 개념

충돌이 발생할 때마다 실제 위치를 한 칸씩 옮기는 개방 주소법의 한 형태다. 아래는 삭제 없이 쓰는 4칸 테이블의 삽입 예제다.

#### 예제로 이해하기

키 5와 9는 둘 다 1에서 시작한다. 위치 1에 키 5가 있으면 키 9는 2로 옮긴다. 같은 키를 다시 요청하면 기존 위치를 반환하고 레코드는 추가하지 않는다.

<!-- 다음 페이지 -->
#### LD·ST 실습

![LD 033 선형 탐사의 회로](figures/ld-033.svg)

**LD 033.** N1이 FB_PROBEINSERT4를 호출한다. 각 후보를 한 칸씩 확인하며 테이블이 가득 차도 4번 뒤에는 끝난다.

**ST 예제**

```iecst
FUNCTION_BLOCK FbProbeInsert4
VAR_INPUT Key : UINT; Insert : BOOL; END_VAR
VAR_OUTPUT Accepted : BOOL; Inserted : BOOL; Index : INT; END_VAR
VAR Used : ARRAY[0..3] OF BOOL; Keys : ARRAY[0..3] OF UINT;
    I : INT; Probe : INT; END_VAR
Accepted := FALSE; Inserted := FALSE; Index := -1;
IF Insert THEN
    I := UINT_TO_INT(Key MOD 4);
    FOR Probe := 1 TO 4 DO
        IF NOT Used[I] THEN
            Keys[I] := Key; Used[I] := TRUE;
            Accepted := TRUE; Inserted := TRUE; Index := I;
            EXIT;
        END_IF;
        IF Keys[I] = Key THEN
            Accepted := TRUE; Index := I;
            EXIT;
        END_IF;
        I := (I + 1) MOD 4;
    END_FOR;
END_IF;
END_FUNCTION_BLOCK

(* 호출부 *)
Table(Key := Key, Insert := Insert);
```

**기억할 점.** Accepted와 Inserted를 구분하면 기존 키를 조회한 것과 새로 추가한 것을 알 수 있다.

### PLC-08-034 — 직접 주소 테이블 (Direct Address Table)

#### 핵심 개념

키 범위가 작고 조밀할 때 키를 그대로 인덱스로 사용한다. 계산된 해시나 탐사 없이 접근하지만 전체 키 범위만큼 저장 공간이 필요하다.

#### 예제로 이해하기

0–7번 채널에서 Key=3은 Data[3]을 뜻한다. 범위 검사 후 Present[3]을 보고 현재 저장된 값이 있는지도 확인한다.

| Key | 범위 안 | Present | Found | Value |
| :-- | :--: | :--: | :--: | :-- |
| 3 | 1 | 1 | 1 | Data[3] |
| 5 | 1 | 0 | 0 | 0 |
| 8 | 0 | 읽지 않음 | 0 | 0 |

<!-- 다음 페이지 -->
#### LD·ST 실습

![LD 034 직접 주소 테이블의 회로](figures/ld-034.svg)

**LD 034.** N1이 배열 범위를 검사하고 N2·N3에서 Present를 확인한다. N4·N5는 존재하는 항목의 값만 전달한다.

**ST 예제**

```iecst
InBounds := (Key >= 0) AND (Key <= 7);
Found := FALSE;
IF InBounds THEN Found := Present[Key]; END_IF;
IF Found THEN Value := Data[Key]; ELSE Value := 0; END_IF;
```

**기억할 점.** 키 범위가 커지고 사용 비율이 낮다면 희소 배열이나 해시 테이블과 비교한다.

### PLC-08-035 — 우선순위 큐 (Priority Queue)

#### 핵심 개념

도착 순서가 아니라 중요도에 따라 다음 항목을 선택한다. 중요도가 같을 때 먼저 들어온 것을 고르려면 순번도 보존한다.

#### 예제로 이해하기

아래 예제는 4칸 중 숫자가 가장 작은 우선순위를 선택하고, 같은 우선순위에서는 작은 Seq를 우선한다. Seq는 비교 구간에서 순환하지 않는 증가 순번이다. Take에서 선택한 슬롯만 제거한다.

#### LD 회로

![LD 035 우선순위 큐의 회로](figures/ld-035.svg)

**LD 035.** N1은 FB_PRIORITY4를 호출한다. LD와 ST는 같은 Used 배열을 VAR_IN_OUT으로 전달하며 Take에서만 선택 슬롯을 해제한다.

<!-- 다음 페이지 -->
#### ST와 스캔 결과

```iecst
FUNCTION_BLOCK FbPriority4
VAR_INPUT Take : BOOL; Priority : ARRAY[0..3] OF INT;
    Seq : ARRAY[0..3] OF UDINT; END_VAR
VAR_IN_OUT Used : ARRAY[0..3] OF BOOL; END_VAR
VAR_OUTPUT Chosen : INT; Taken : BOOL; END_VAR
VAR I : INT; END_VAR
Chosen := -1;
Taken := FALSE;
FOR I := 0 TO 3 DO
    IF Used[I] THEN
        IF Chosen < 0 THEN
            Chosen := I;
        ELSE
            IF (Priority[I] < Priority[Chosen]) OR
               ((Priority[I] = Priority[Chosen]) AND
                (Seq[I] < Seq[Chosen])) THEN
                Chosen := I;
            END_IF;
        END_IF;
    END_IF;
END_FOR;
IF Take AND (Chosen >= 0) THEN
    Used[Chosen] := FALSE;
    Taken := TRUE;
END_IF;
END_FUNCTION_BLOCK

(* 호출부 *)
Pick(Take := Take, Priority := Priority, Seq := Seq, Used := Used);
```

**기억할 점.** 우선순위 방향과 동률에서의 순서를 접수 시점에 문서화한다.

### PLC-08-036 — 이진 최소 힙 (Binary Heap)

#### 핵심 개념

배열 첫 칸을 뿌리로 보고 각 부모가 자식보다 작거나 같게 유지하면 최소값을 빠르게 읽을 수 있다. 새 값을 끝에 넣고 해당 가지의 부모와만 비교하며 끌어올린다.

#### 예제로 이해하기

이미 [4,7,9]가 들어 있으면 2를 추가한 뒤 [2,4,9,7]이 된다. 배열 전체가 오름차순으로 정렬될 필요는 없다. 예제는 4칸 힙의 삽입만 다룬다.

![이진 최소 힙에 값 2를 삽입해 끌어올리는 과정](figures/heap-insert.svg)

**그림 7.** 인덱스 3에서 시작한 2가 부모와 두 번 바뀌어 뿌리로 올라간다.

<!-- 다음 페이지 -->
#### LD·ST 실습

![LD 036 이진 최소 힙의 회로](figures/ld-036.svg)

**LD 036.** N1은 FB_HEAPPUSH4를 호출한다. Count가 4면 삽입을 거절하고, 수락한 경우에만 새 가지의 부모와 비교한다.

**ST 예제**

```iecst
FUNCTION_BLOCK FbHeapPush4
VAR_INPUT Push : BOOL; Item : DINT; END_VAR
VAR_IN_OUT Heap : ARRAY[0..3] OF DINT; Count : INT; END_VAR
VAR_OUTPUT Accepted : BOOL; END_VAR
VAR Child : INT; Parent : INT; Temp : DINT; END_VAR
Accepted := Push AND (Count >= 0) AND (Count < 4);
IF Accepted THEN
    Child := Count;
    Heap[Child] := Item;
    Count := Count + 1;
    WHILE Child > 0 DO
        Parent := (Child - 1) / 2;
        IF Heap[Parent] <= Heap[Child] THEN EXIT; END_IF;
        Temp := Heap[Parent];
        Heap[Parent] := Heap[Child];
        Heap[Child] := Temp;
        Child := Parent;
    END_WHILE;
END_IF;
END_FUNCTION_BLOCK

(* 호출부 *)
PushSmall(Push := Push, Item := Item, Heap := Heap, Count := Count);
```

**기억할 점.** 초기 힙 조건을 만족하는지 확인한다. 최솟값 제거에는 내려보내기 연산이 따로 필요하다.

### PLC-08-037 — 레시피 테이블 (Recipe Table)

#### 핵심 개념

제품이나 시험 모드별 설정 몇 개를 하나의 레코드로 보존하고 요청이 있을 때 유효한 레코드만 활성화한다. 일부분이 무효면 이전 활성값을 유지한다.

#### 예제로 이해하기

RecipeId가 0–2이고 선택한 Version=1, Target이 10–100이면 수락한다. 적용하려는 한 레코드를 먼저 Draft에 복사해 같은 값을 검사한 뒤 Active에 반영한다.

#### LD 회로

![LD 037 레시피 테이블의 회로](figures/ld-037.svg)

**LD 037.** N1에서 요청 번호를 확인한다. N2에서 후보를 복사하고 N3에서 버전과 범위를 확인한 다음 N4가 활성 레코드를 바꾼다.

<!-- 다음 페이지 -->
#### ST와 스캔 결과

```iecst
TYPE TRecipe :
STRUCT
    Version : INT;
    Target : DINT;
END_STRUCT
END_TYPE

(* Recipes, Draft, Active는 TRecipe를 사용한다. *)
InBounds := Request AND (RecipeId >= 0) AND (RecipeId <= 2);
Applied := FALSE;
IF InBounds THEN
    Draft := Recipes[RecipeId];
    IF (Draft.Version = 1) AND (Draft.Target >= 10)
       AND (Draft.Target <= 100) THEN
        Active := Draft;
        Applied := TRUE;
    END_IF;
END_IF;
```

**기억할 점.** 레시피의 버전, 단위, 범위 검사를 통과한 경우에만 전체 레코드를 반영한다.

### PLC-08-038 — 이벤트 큐 (Event Queue)

#### 핵심 개념

한 스캔에 관측한 사건을 시간 정보와 함께 보존하면 느린 소비자도 발생 순서를 복원할 수 있다. 코드와 시간은 같은 슬롯에 속하는 한 쌍이다.

#### 예제로 이해하기

4칸 버퍼가 가득 찬 동안 NewEvent가 들어오면 새 사건을 버리고 Dropped를 보고한다. 같은 스캔에서 Consume이 먼저 성공하면 빈 자리에 새 사건을 받아들인다.

#### LD 회로

![LD 038 이벤트 큐의 회로](figures/ld-038.svg)

**LD 038.** N1은 FB_EVENTS4 인스턴스에 사건 번호와 같은 시각을 전달한다. 출력의 코드와 시각은 Delivered가 참인 호출에 함께 읽는다.

<!-- 다음 페이지 -->
#### ST와 스캔 결과

```iecst
FUNCTION_BLOCK FbEvents4
VAR_INPUT NewEvent : BOOL; Consume : BOOL;
    Code : DINT; Stamp : ULINT; END_VAR
VAR_OUTPUT Delivered : BOOL; Dropped : BOOL;
    OutCode : DINT; OutStamp : ULINT; Count : INT; END_VAR
VAR Codes : ARRAY[0..3] OF DINT;
    Stamps : ARRAY[0..3] OF ULINT;
    Head : INT; Tail : INT; END_VAR
Delivered := FALSE; Dropped := FALSE;
IF Consume AND (Count > 0) THEN
    OutCode := Codes[Head]; OutStamp := Stamps[Head];
    Head := (Head + 1) MOD 4;
    Count := Count - 1; Delivered := TRUE;
END_IF;
IF NewEvent THEN
    IF Count < 4 THEN
        Codes[Tail] := Code; Stamps[Tail] := Stamp;
        Tail := (Tail + 1) MOD 4;
        Count := Count + 1;
    ELSE
        Dropped := TRUE;
    END_IF;
END_IF;
END_FUNCTION_BLOCK

(* 호출부 *)
Events(NewEvent := NewEvent, Consume := Consume,
       Code := Code, Stamp := Stamp);
```

**기억할 점.** 같은 스캔에 서로 다른 사건을 하나의 NewEvent로 합치면 각각의 순서를 보존할 수 없다.

### PLC-08-039 — 메시지 큐 (Message Queue)

#### 핵심 개념

메시지 본문을 안정된 슬롯에 먼저 저장한 뒤 핸들만 큐에 넣을 수 있다. 생산자와 소비자가 데이터를 덮어쓰지 않도록 핸들의 소유권을 함께 관리한다.

#### 예제로 이해하기

PLC-08-014의 FIFO로 DINT 핸들을 전달한다. 생산자는 Handle을 Accepted까지 유지하고 수락 후에는 Offer를 한 스캔 이상 끈다. 큐가 가득 차면 생산자가 슬롯을 계속 소유한다. 같은 요청을 기다리거나 취소하고 슬롯을 반납할 수 있다.

| 상태 | 신호와 슬롯 책임 |
| :-- | :-- |
| Accepted | 생산자에서 큐로 소유권이 넘어간다. |
| Delivered | 소비자가 본문을 다 읽은 뒤 슬롯을 반납한다. |
| Reset 중 ReturnPending | Reset을 요청한 프로그램이 같은 스캔에 OutHandle을 풀에 반납한다. |

Reset은 ResetDone까지 유지한다. 그동안 새 Offer와 소비자 전달을 막고 큐 소유 슬롯을 스캔당 하나씩 회수한다. 이미 인수한 슬롯은 소비자가, 미수락 슬롯은 생산자가 관리한다.

#### ST 예제

호출 프로그램에 `Handles : FbFifo4`와 스캔 사이에 유지할 `OfferAccepted : BOOL := FALSE`를 선언한다.

```iecst
PushReady := Offer AND NOT OfferAccepted AND NOT Reset;
PopRequest := Take OR Reset;
Handles(Push := PushReady, Pop := PopRequest,
        Reset := FALSE, Item := Handle);
Accepted := Handles.Pushed;
OfferAccepted := Offer AND (OfferAccepted OR Accepted);
Delivered := Handles.Popped AND NOT Reset;
ReturnPending := Handles.Popped AND Reset;
OutHandle := Handles.Value;
ResetDone := Reset AND (Handles.Count = 0) AND NOT ReturnPending;
```

<!-- 다음 페이지 -->
#### LD 회로

![LD 039 메시지 큐의 회로](figures/ld-039.svg)

**LD 039.** N1·N2는 삽입과 인출을 요청하고 N3이 FIFO를 호출한다. N4는 Offer가 유지되는 동안 재수락을 막는다. N5·N6은 전달과 회수 중 하나를 선택하고 N7은 마지막 반납 스캔 다음에 완료를 알린다.

**재현해 보기.** 큐에 7, 9가 남은 상태에서 Reset을 켜면 첫 두 스캔에 각각 핸들 7, 9를 반납한다. 세 번째 스캔에 ResetDone이 참이 된다.

**기억할 점.** Delivered 또는 ReturnPending이 참일 때만 OutHandle을 읽는다. ResetDone은 큐 소유 슬롯의 회수가 끝났음을 뜻한다.

### PLC-08-040 — 데이터 중복 검출 (Duplicate Data Detection)

#### 핵심 개념

같은 데이터가 재전송되면 이미 처리한 항목을 다시 세지 않게 해야 한다. 최근에 본 ID만 기억하는 작은 창으로 제한하면 메모리 사용량을 고정할 수 있다.

#### 예제로 이해하기

최근 집합에 42가 이미 있어 같은 ID 42가 다시 오면 Duplicate를 참으로 둔다. 새 ID는 덮어쓸 위치에 추가한다. 최근 4개의 서로 다른 ID에서 밀려난 항목은 이후 다시 수락할 수 있다.

<!-- 다음 페이지 -->
#### LD·ST 실습

![LD 040 데이터 중복 검출의 회로](figures/ld-040.svg)

**LD 040.** N1의 FB_DEDUP4가 유효 슬롯에서만 ID를 검사한다. 신규 ID만 등록하고 Accepted로 표시한다.

**ST 예제**

```iecst
FUNCTION_BLOCK FbDedup4
VAR_INPUT Arrived : BOOL; Id : UDINT; END_VAR
VAR_OUTPUT Accepted : BOOL; Duplicate : BOOL; END_VAR
VAR Seen : ARRAY[0..3] OF UDINT; Used : ARRAY[0..3] OF BOOL;
    NextWrite : INT; I : INT; END_VAR
Duplicate := FALSE; Accepted := FALSE;
IF Arrived THEN
    FOR I := 0 TO 3 DO
        IF Used[I] AND (Seen[I] = Id) THEN
            Duplicate := TRUE;
            EXIT;
        END_IF;
    END_FOR;
    IF NOT Duplicate THEN
        Seen[NextWrite] := Id;
        Used[NextWrite] := TRUE;
        NextWrite := (NextWrite + 1) MOD 4;
        Accepted := TRUE;
    END_IF;
END_IF;
END_FUNCTION_BLOCK

(* 호출부 *)
Dedup(Arrived := Arrived, Id := Id);
```

**기억할 점.** 장비가 재부팅하여 ID를 다시 0부터 쓰면 세션 번호나 초기화 정책을 같이 둔다.

### PLC-08-041 — 배열 데이터 압축 (Array Data Compression)

#### 핵심 개념

같은 값이 연달아 나타나는 배열은 값과 반복 길이의 쌍으로 줄여 표현할 수 있다. 이 방식은 연속 구간이 많은 경우에 알맞다.

#### 예제로 이해하기

[7,7,7,2]는 (7,3),(2,1) 두 쌍으로 표현한다. 전부 다른 값이면 네 쌍이 되어 오히려 크기가 늘 수 있다. 쌍을 담는 배열의 최대 길이는 입력과 같은 네 칸으로 준비한다.

![반복되는 배열 값을 값과 구간 길이로 표현](figures/rle.svg)

**그림 8.** [7,7,7,2]는 (7,3), (2,1) 두 쌍으로 줄어든다.

<!-- 다음 페이지 -->
#### LD·ST 실습

![LD 041 배열 데이터 압축의 회로](figures/ld-041.svg)

**LD 041.** N1은 FB_RLE4에 4개 원소의 스냅숏을 전달한다. 결과 배열은 Runs 앞의 원소만 유효하다.

**ST 예제**

```iecst
FUNCTION_BLOCK FbRle4
VAR_INPUT Data : ARRAY[0..3] OF DINT; END_VAR
VAR_OUTPUT Values : ARRAY[0..3] OF DINT;
    Lengths : ARRAY[0..3] OF INT; Runs : INT; END_VAR
VAR I : INT; END_VAR
Runs := 1;
Values[0] := Data[0]; Lengths[0] := 1;
FOR I := 1 TO 3 DO
    IF Data[I] = Values[Runs - 1] THEN
        Lengths[Runs - 1] := Lengths[Runs - 1] + 1;
    ELSE
        Values[Runs] := Data[I];
        Lengths[Runs] := 1;
        Runs := Runs + 1;
    END_IF;
END_FOR;
END_FUNCTION_BLOCK

(* 호출부 *)
Rle(Data := Data);
```

**기억할 점.** 값만 저장하지 말고 반복 길이와 유효한 쌍의 개수를 함께 전달한다.

### PLC-08-042 — 배열 전체 이동 방지 (Avoiding Full Array Shifts)

#### 핵심 개념

최신 데이터를 배열 첫 위치처럼 보이게 하려면 논리적인 시작점만 바꿀 수 있다. 매 스텝에서 모든 뒤쪽 원소를 복사할 필요가 없다.

#### 예제로 이해하기

4칸에서 Origin=0이고 물리 위치의 값이 [10,20,30,40]이면 추가 후 Origin=3이다. 물리 위치 3에 50을 쓰면 논리적으로 [50,10,20,30]이다. 두 번째 값은 10이다.

<!-- 다음 페이지 -->
#### LD·ST 실습

![LD 042 배열 전체 이동 방지의 회로](figures/ld-042.svg)

**LD 042.** N1·N2는 시작 위치를 한 칸 뒤로 돌린다. N3이 새 위치 한 곳만 쓰고 N4–N6은 논리적 두 번째 값에 접근한다.

**ST 예제**

```iecst
IF Insert THEN
    Origin := (Origin + 3) MOD 4;
    Data[Origin] := NewValue;
END_IF;
SecondAt := (Origin + 1) MOD 4;
Second := Data[SecondAt];
```

**기억할 점.** 모든 소비자가 논리 위치를 같은 규칙으로 변환해야 한다.

### PLC-08-043 — 인덱스 기반 제품 추적 (Indexed Product Tracking)

#### 핵심 개념

물리 단계가 진행될 때마다 추적 배열의 논리적 시작점을 이동한다. 실제 스테이션 번호에 오프셋을 더해 그 위치의 제품 ID를 읽는다.

#### 예제로 이해하기

이 예제는 4개의 위치를 추적하고 빈 자리는 −1이다. Step마다 원점을 회전해 입구 위치에 새 제품 또는 −1을 기록한다. Station=2일 때는 이동을 반영한 다음 그 스테이션의 ID를 읽는다.

![논리 스테이션 번호와 실제 배열 위치의 관계](figures/tracking-origin.svg)

**그림 9.** 새 제품 50을 넣어도 이전 ID를 전부 복사하지 않는다. 시작 위치를 회전해 읽는 번호를 바꾼다.

#### ST 예제

```iecst
IF Step THEN
    Origin := (Origin + 3) MOD 4;
    IF Incoming THEN Track[Origin] := NewId;
    ELSE Track[Origin] := -1; END_IF;
END_IF;
Physical := (Origin + 2) MOD 4;
AtStation2 := Track[Physical];
Present := AtStation2 <> -1;
```

**기억할 점.** Step은 실제 이송 완료와 한 번씩 대응해야 한다. 이송을 놓친 경우에는 재동기화가 필요하다.

<!-- 다음 페이지 -->
#### LD 회로

![LD 043 인덱스 기반 제품 추적의 회로](figures/ld-043.svg)

**LD 043.** N1·N2가 원점을 옮기고 N3·N4가 제품 또는 빈 값을 기록한다. N5–N8이 위치 2를 읽어 제품 유무를 판단한다.

### PLC-08-044 — 대용량 배열 초기화 최적화 (Chunked Array Initialization)

#### 핵심 개념

큰 배열을 한 스캔에서 모두 지우면 태스크 실행 시간이 늘어난다. 일정 개수씩 초기화하고 완료 플래그가 켜질 때부터 읽기와 쓰기를 허용한다.

#### 예제로 이해하기

8칸을 스캔당 두 칸씩 지우면 4번에 끝난다. InitRequest는 한 스캔 요청이며, 바쁜 상태에서 다시 들어오면 처음부터 재시작한다. Ready가 켜지기 전에는 부분적으로 지워진 배열을 읽지 않는다.

![한 번의 스캔에서 두 칸씩 지우는 초기화](figures/chunked-clear.svg)

**그림 10.** 마지막 스캔에서 6번과 7번이 초기화된 다음 Ready가 켜진다.

<!-- 다음 페이지 -->
#### LD·ST 실습

![LD 044 대용량 배열 초기화 최적화의 회로](figures/ld-044.svg)

**LD 044.** N1은 FB_CLEAR8을 매 스캔 호출한다. 초기화 작업은 한 스캔에 최대 두 원소로 제한되며 준비 상태는 Ready로 전달한다.

**ST 예제**

```iecst
FUNCTION_BLOCK FbClear8
VAR_INPUT InitRequest : BOOL; END_VAR
VAR_IN_OUT Data : ARRAY[0..7] OF DINT; END_VAR
VAR_OUTPUT Ready : BOOL; Busy : BOOL; END_VAR
VAR Cursor : INT; I : INT; END_VAR
IF InitRequest THEN
    Cursor := 0; Ready := FALSE; Busy := TRUE;
END_IF;
FOR I := 1 TO 2 DO
    IF NOT Busy THEN EXIT; END_IF;
    Data[Cursor] := 0;
    Cursor := Cursor + 1;
    IF Cursor = 8 THEN
        Busy := FALSE;
        Ready := TRUE;
    END_IF;
END_FOR;
END_FUNCTION_BLOCK

(* 호출부 *)
ClearBlock(InitRequest := InitRequest, Data := Data);
```

**기억할 점.** 분할 크기는 실제 PLC 처리 시간과 초기화 완료 요구를 함께 확인해 선택한다.

## 제조사 문서 확인 지점

| 플랫폼 | 확인할 항목 |
| :-- | :-- |
| Schneider Electric Control Expert | ARRAY, DDT 필드, 변수 인덱스, LD의 MOVE 지원 형식 |
| Siemens STEP 7 | ARRAY·STRUCT·UDT, 인덱스 접근, 최적화 데이터 블록과 복사 명령 |
| Rockwell Studio 5000 | 배열·UDT·간접 주소 지정, COP/CPS, FIFO/LIFO 명령의 처리 순서 |
| CODESYS | 배열 선언과 범위, VAR_IN_OUT의 전달 규칙, 구조체 및 함수 블록 인스턴스 |

공유 메모리의 가시성, 복사 단위, 참조 유효성은 대상 CPU와 런타임에서 확인한다. 구조체의 편집상 순서와 외부 통신의 바이트 배치는 별도로 관리한다.

- IEC 61131-3, *Programmable controllers — Part 3: Programming languages*.
- Schneider Electric, *EcoStruxure Control Expert — Program Languages and Structure*.
- Siemens, *SIMATIC S7-1200 Programmable Controller System Manual* 및 *Programming Guideline for S7-1200/S7-1500*.
- Rockwell Automation, *Logix 5000 Controllers General Instructions Reference Manual*, 1756-RM003.
- CODESYS Development System 도움말의 ARRAY, STRUCT 및 VAR_IN_OUT 항목.
