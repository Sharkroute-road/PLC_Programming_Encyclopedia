# PART 10. 순차제어 및 상태 머신

하나의 주기 태스크가 입력을 읽고 각 블록을 위에서 아래로 실행한다고 가정한다. 예제의 장비 명령은 테스트 셀의 논리 요청이다. 모션과 비상정지 같은 안전 기능은 대상 장비의 안전 설계에서 별도로 검증한다. Start나 Recover처럼 한 스캔 펄스로 설명한 입력은 호출 프로그램에서 상승 에지로 만든다. Reset, Permit 같은 지속 조건은 매 스캔 읽는다.

## 이 파트에서 배우는 것

검사기의 준비 완료와 처리 완료 신호가 같은 스캔에 들어왔을 때 어느 단계까지 진행해야 할까? 단계 번호와 상태 머신의 기초부터 스캔당 전이, 병렬 작업의 합류, 중단과 복구를 순서대로 실습한다. 마지막에는 레시피·명령으로 절차를 실행하고 PackML, ISA-88, SFC·GRAFCET을 읽는 법을 살핀다.

ST 함수 블록은 예제별로 별도의 POU로 정의한다. 호출 프로그램의 Demo 인스턴스에 같은 이름의 입력을 연결한다. 예를 들어 PLC-10-001은 Demo(Start := Start, Ready := Ready, WorkDone := WorkDone)으로 호출한 뒤 Demo.Phase를 읽는다. LD는 네트워크를 위에서 아래로 읽는다. 연산이 짧은 예제는 전이와 출력을 회로에서 펼쳐 보고, 긴 예제는 ST에서 정의한 함수 블록을 호출한다.

예제마다 새 인스턴스로 시작하거나 설명에 맞춰 초기화한다. 상태 값은 인스턴스가 스캔 사이에 보존한다. 중단과 재시작에 필요한 완료·위치 값은 현재 요청에 대한 확인을 사용한다. 스캔 결과는 참조 모델에서 검토했으며 제조사 개발 도구 컴파일과 실제 PLC 실행은 미실행이다.

## 1. 순차제어와 상태 머신의 기본

### PLC-10-001 — 단계 순차제어 (Step Sequence)

#### 핵심 개념

순서가 있는 작업은 기다림, 준비, 처리처럼 완료 조건이 있는 단계로 나눈다. 현재 단계의 조건만 평가하면 다음 작업을 언제 시작할지 설명하기 쉽다.

#### 예제로 이해하기

테스트 셀은 0에서 기다리고, 10에서 준비 확인, 20에서 처리 완료를 기다린다. Start와 Ready가 함께 켜져도 첫 호출에는 10까지만 이동한다.

![조건이 모두 참이어도 한 번의 호출에는 현재 단계의 전이만 수행한다.](figures/sequence-scans.svg)

**그림 1.** 조건이 모두 참이어도 한 번의 호출에는 현재 단계의 전이만 수행한다.

**따라 해 보기.** Start=1, Ready=1, WorkDone=1을 유지하면 단계는 호출마다 0→10→20→0으로 변한다. 연속 운전을 막으려면 Start를 한 스캔 펄스로 전달한다.

#### LD 회로

![LD 001 단계 순차제어의 회로](figures/ld-001.svg)

**LD 001.** N1은 FbSeq001의 Demo 인스턴스를 매 스캔 호출한다.

**ST 인스턴스.** `Demo : FbSeq001`

<!-- 다음 페이지 -->
#### ST와 스캔 결과

```iecst
FUNCTION_BLOCK FbSeq001
VAR_INPUT Start, Ready, WorkDone : BOOL; END_VAR
VAR_OUTPUT Phase : INT := 0; END_VAR
CASE Phase OF
    0:  IF Start THEN Phase := 10; END_IF;
    10: IF Ready THEN Phase := 20; END_IF;
    20: IF WorkDone THEN Phase := 0; END_IF;
ELSE
    Phase := 0;
END_CASE;
END_FUNCTION_BLOCK
```

### PLC-10-002 — 단계 번호 기반 순차제어 (Numbered Step Sequence)

#### 핵심 개념

단계 번호를 10, 20처럼 띄워 두면 HMI에서 읽기 쉽고 중간 작업을 끼워 넣을 자리도 생긴다. 번호는 시간이나 우선순위를 뜻하지 않는다.

#### 예제로 이해하기

10에서 검사 요청을 유지하고, 결과가 도착하면 20으로 이동한다. 20에서 기록 완료를 받으면 90이 된다. 확인되지 않은 번호는 별도 Fault로 표시한다.

**따라 해 보기.** Phase가 10일 때 Checked와 Logged가 모두 참이면 이번 스캔 결과는 20이다. 다음 스캔에서 90이 된다.

#### LD·ST 실습

![LD 002 단계 번호 기반 순차제어의 회로](figures/ld-002.svg)

**LD 002.** N1은 FbSeq002의 Demo 인스턴스를 매 스캔 호출한다.

**ST 인스턴스.** `Demo : FbSeq002`

**ST 예제**

```iecst
FUNCTION_BLOCK FbSeq002
VAR_INPUT Checked, Logged : BOOL; END_VAR
VAR_OUTPUT Phase : INT := 10; Fault : BOOL; END_VAR
Fault := FALSE;
CASE Phase OF
    10: IF Checked THEN Phase := 20; END_IF;
    20: IF Logged THEN Phase := 90; END_IF;
    90: Phase := 90;
ELSE
    Fault := TRUE;
END_CASE;
END_FUNCTION_BLOCK
```

### PLC-10-003 — CASE 상태 머신 (CASE State Machine)

#### 핵심 개념

CASE는 현재 상태에 해당하는 한 분기만 선택한다. 분기 안에서 상태를 대입해도 같은 호출에서 CASE가 새 분기로 다시 들어가지 않는다.

#### 예제로 이해하기

0은 대기, 1은 검사, 2는 완료다. Reset을 먼저 검사하고, 검사 요청 출력은 스캔 마지막의 상태로 계산한다.

**따라 해 보기.** 상태 1에서 ResultReady와 Reset이 동시에 참이면 상태 0이 되고 Inspect는 꺼진다.

#### LD 회로

![LD 003 CASE 상태 머신의 회로](figures/ld-003.svg)

**LD 003.** N1은 FbSeq003의 Demo 인스턴스를 매 스캔 호출한다.

**ST 인스턴스.** `Demo : FbSeq003`

<!-- 다음 페이지 -->
#### ST와 스캔 결과

```iecst
FUNCTION_BLOCK FbSeq003
VAR_INPUT Start, ResultReady, Reset : BOOL; END_VAR
VAR_OUTPUT State : INT := 0; Inspect : BOOL; END_VAR
IF Reset THEN
    State := 0;
ELSE
    CASE State OF
        0: IF Start THEN State := 1; END_IF;
        1: IF ResultReady THEN State := 2; END_IF;
        2: State := 2;
    ELSE
        State := 0;
    END_CASE;
END_IF;
Inspect := State = 1;
END_FUNCTION_BLOCK
```

### PLC-10-004 — 유한 상태 머신 (Finite State Machine)

#### 핵심 개념

유한 상태 머신은 가능한 상태와 상태별 이벤트의 목적지를 미리 정한다. 처리할 규칙이 없는 이벤트를 받으면 현재 상태를 유지한다.

#### 예제로 이해하기

검증기는 Idle(0), Busy(1), Passed(2), Failed(3) 중 하나에 있다. Busy에서는 Broken을 Pass보다 먼저 판단한다. Reset은 결과를 비운다.

**따라 해 보기.** Busy에서 Pass와 Broken이 같이 들어오면 Failed다. Idle에서 Pass만 들어오면 Idle을 유지한다.

#### LD 회로

![LD 004 유한 상태 머신의 회로](figures/ld-004.svg)

**LD 004.** N1은 FbSeq004의 Demo 인스턴스를 매 스캔 호출한다.

**ST 인스턴스.** `Demo : FbSeq004`

<!-- 다음 페이지 -->
#### ST와 스캔 결과

```iecst
FUNCTION_BLOCK FbSeq004
VAR_INPUT Start, Pass, Broken, Reset : BOOL; END_VAR
VAR_OUTPUT State : INT := 0; END_VAR
IF Reset THEN State := 0; RETURN; END_IF;
CASE State OF
    0: IF Start THEN State := 1; END_IF;
    1:
        IF Broken THEN State := 3;
        ELSIF Pass THEN State := 2;
        END_IF;
    2,3: State := State;
ELSE
    State := 3;
END_CASE;
END_FUNCTION_BLOCK
```

### PLC-10-005 — 확장 상태 머신 (Extended State Machine)

#### 핵심 개념

확장 상태 머신은 상태와 함께 횟수나 측정값을 저장한다. 같은 검사 단계에서도 누적 결과를 전이 조건에 사용할 수 있다.

#### 예제로 이해하기

검사 단계 10에서 GoodPulse를 한 건씩 세고 세 건이면 완료 20이 된다. Idle에서 받은 펄스는 집계하지 않는다. Start와 GoodPulse는 한 스캔 요청이다.

**따라 해 보기.** 대기 중 시작한 다음 세 번의 GoodPulse를 주면 Count는 1, 2, 3이고 세 번째에 Phase가 20이다.

#### LD 회로

![LD 005 확장 상태 머신의 회로](figures/ld-005.svg)

**LD 005.** N1은 FbSeq005의 Demo 인스턴스를 매 스캔 호출한다.

**ST 인스턴스.** `Demo : FbSeq005`

<!-- 다음 페이지 -->
#### ST와 스캔 결과

```iecst
FUNCTION_BLOCK FbSeq005
VAR_INPUT Start, GoodPulse, Reset : BOOL; END_VAR
VAR_OUTPUT Phase : INT := 0; Count : INT := 0; END_VAR
IF Reset THEN Phase := 0; Count := 0; RETURN; END_IF;
CASE Phase OF
    0: IF Start THEN Count := 0; Phase := 10; END_IF;
    10:
        IF GoodPulse THEN
            Count := Count + 1;
            IF Count = 3 THEN Phase := 20; END_IF;
        END_IF;
    20: Phase := 20;
ELSE
    Phase := 0;
    Count := 0;
END_CASE;
END_FUNCTION_BLOCK
```

### PLC-10-006 — 계층 상태 머신 (Hierarchical State Machine)

#### 핵심 개념

상위 상태의 전이와 하위 상태의 전이를 따로 둔다. 중단처럼 실행 중의 모든 하위 상태에 적용되는 규칙은 상위 상태에 한 곳만 둔다.

#### 예제로 이해하기

상위 Run(1) 안에는 준비(10)와 확인(20)이 있다. Abort가 들어오면 준비든 확인이든 상위 Halted(2)로 이동하고 하위를 비운다. Reset이 대기로 복귀시킨다.

**따라 해 보기.** Run의 하위 10에서 Ready와 Abort가 같이 들어오면 Parent=2, Child=0이다.

#### LD 회로

![LD 006 계층 상태 머신의 회로](figures/ld-006.svg)

**LD 006.** N1은 FbSeq006의 Demo 인스턴스를 매 스캔 호출한다.

**ST 인스턴스.** `Demo : FbSeq006`

<!-- 다음 페이지 -->
#### ST와 스캔 결과

```iecst
FUNCTION_BLOCK FbSeq006
VAR_INPUT Start, Ready, Confirmed, Abort, Reset : BOOL; END_VAR
VAR_OUTPUT Parent : INT := 0; Child : INT := 0; END_VAR
IF Reset THEN Parent := 0; Child := 0; RETURN; END_IF;
CASE Parent OF
    0: IF Start THEN Parent := 1; Child := 10; END_IF;
    1:
        IF Abort THEN
            Parent := 2; Child := 0;
        ELSE
            CASE Child OF
                10: IF Ready THEN Child := 20; END_IF;
                20: IF Confirmed THEN Parent := 0; Child := 0; END_IF;
            ELSE
                Parent := 2; Child := 0;
            END_CASE;
        END_IF;
    2: Parent := 2;
ELSE
    Parent := 2; Child := 0;
END_CASE;
END_FUNCTION_BLOCK
```

### PLC-10-007 — 무어 상태 머신 (Moore Machine)

#### 핵심 개념

무어 출력은 저장된 상태로 결정된다. 입력은 다음 상태를 정할 때 사용한다. 예제의 출력은 현재 상태를 평가한 뒤, 상태를 확정하기 전에 계산한다.

#### 예제로 이해하기

State=0에서 Go를 읽은 첫 호출은 Lamp=0, 호출 끝 State=1이다. 다음 호출에 Lamp가 켜진다.

**따라 해 보기.** Go를 첫 호출에만 참으로 두어도 Lamp는 둘째 호출부터 켜진다. Done을 읽은 다음 호출에는 꺼진다.

#### LD 회로

![LD 007 무어 상태 머신의 회로](figures/ld-007.svg)

**LD 007.** N1은 스캔 시작 상태로 Lamp를 계산한다. N2·N3이 원래 상태에 맞춰 전이한다.

**ST 인스턴스.** `Demo : FbSeq007`

<!-- 다음 페이지 -->
#### ST와 스캔 결과

```iecst
FUNCTION_BLOCK FbSeq007
VAR_INPUT Go, Done : BOOL; END_VAR
VAR_OUTPUT State : INT := 0; Lamp : BOOL; END_VAR
Lamp := State = 1;
IF State = 0 THEN
    IF Go THEN State := 1; END_IF;
ELSIF (State = 1) AND Done THEN
    State := 0;
END_IF;
END_FUNCTION_BLOCK
```

### PLC-10-008 — 밀리 상태 머신 (Mealy Machine)

#### 핵심 개념

밀리 출력은 저장된 상태와 현재 입력을 함께 읽는다. 요청을 읽은 같은 호출에 수락 신호가 필요할 때 이 구조가 맞는다.

#### 예제로 이해하기

대기 중 Accept가 들어오면 Grant가 같은 호출에 켜지고 Busy가 저장된다. Busy가 된 뒤 Accept를 계속 켜도 Grant를 반복하지 않는다.

**따라 해 보기.** Accept를 켠 채 세 번 호출하면 Grant는 1, 0, 0이다. Release로 Busy가 풀리면 다음 호출에서 다시 수락할 수 있다.

#### LD 회로

![LD 008 밀리 상태 머신의 회로](figures/ld-008.svg)

**LD 008.** N1은 전이 전 Busy와 Accept로 Grant를 계산한다. N2·N3은 Busy를 갱신한다.

**ST 인스턴스.** `Demo : FbSeq008`

<!-- 다음 페이지 -->
#### ST와 스캔 결과

```iecst
FUNCTION_BLOCK FbSeq008
VAR_INPUT Accept, Release : BOOL; END_VAR
VAR_OUTPUT Busy : BOOL := FALSE; Grant : BOOL; END_VAR
Grant := NOT Busy AND Accept;
IF Busy THEN
    IF Release THEN Busy := FALSE; END_IF;
ELSIF Grant THEN
    Busy := TRUE;
END_IF;
END_FUNCTION_BLOCK
```

## 2. 상태 표현과 전이 조건

### PLC-10-009 — 원핫 상태 머신 (One-hot State Machine)

#### 핵심 개념

원핫은 상태마다 BOOL 하나를 두고 그중 하나만 참으로 유지한다. 활성 단계를 접점으로 바로 읽을 수 있다.

#### 예제로 이해하기

Idle, Load, Done 세 상태에서 전이 전의 조건을 먼저 계산한다. 세 신호가 모두 참이어도 시작 스캔에는 Idle에서 Load로만 간다.

**따라 해 보기.** Idle=1에서 Start·Loaded·Clear가 모두 참인 호출을 세 번 실행하면 Load, Done, Idle 순으로 각각 한 상태만 참이다.

#### LD·ST 실습

![LD 009 원핫 상태 머신의 회로](figures/ld-009.svg)

**LD 009.** N1은 FbSeq009의 Demo 인스턴스를 매 스캔 호출한다.

**ST 인스턴스.** `Demo : FbSeq009`

**ST 예제**

```iecst
FUNCTION_BLOCK FbSeq009
VAR_INPUT Start, Loaded, Clear : BOOL; END_VAR
VAR_OUTPUT Idle : BOOL := TRUE; Load, Finished : BOOL; END_VAR
VAR ToLoad, ToDone, ToIdle : BOOL; END_VAR
ToLoad := Idle AND Start;
ToDone := Load AND Loaded;
ToIdle := Finished AND Clear;
IF ToLoad THEN Idle := FALSE; Load := TRUE;
ELSIF ToDone THEN Load := FALSE; Finished := TRUE;
ELSIF ToIdle THEN Finished := FALSE; Idle := TRUE;
END_IF;
END_FUNCTION_BLOCK
```

### PLC-10-010 — 상태 비트 기반 순차제어 (Bit-based Sequence)

#### 핵심 개념

활성 상태를 워드 안의 한 비트로 저장할 수 있다. 이 예제는 0x0001 대기, 0x0002 준비, 0x0004 실행을 사용한다.

#### 예제로 이해하기

수치가 비트 조합으로 오염되면 상태를 대기로 돌리고 Invalid를 켠다. 0x0003은 서로 다른 상태 비트가 둘 켜진 잘못된 값이다.

**따라 해 보기.** 0x0001에서 Start=1은 0x0002로 이동한다. 저장값 0x0003은 Invalid=1과 0x0001로 복구된다.

#### LD·ST 실습

![LD 010 상태 비트 기반 순차제어의 회로](figures/ld-010.svg)

**LD 010.** N1은 FbSeq010의 Demo 인스턴스를 매 스캔 호출한다.

**ST 인스턴스.** `Demo : FbSeq010`

**ST 예제**

```iecst
FUNCTION_BLOCK FbSeq010
VAR_INPUT Start, Ready, Done : BOOL; END_VAR
VAR_OUTPUT ActiveWord : WORD := WORD#16#0001; Invalid : BOOL; END_VAR
Invalid := FALSE;
CASE ActiveWord OF
    WORD#16#0001: IF Start THEN ActiveWord := WORD#16#0002; END_IF;
    WORD#16#0002: IF Ready THEN ActiveWord := WORD#16#0004; END_IF;
    WORD#16#0004: IF Done THEN ActiveWord := WORD#16#0001; END_IF;
ELSE
    ActiveWord := WORD#16#0001;
    Invalid := TRUE;
END_CASE;
END_FUNCTION_BLOCK
```

### PLC-10-011 — 테이블 기반 상태 머신 (Table-driven State Machine)

#### 핵심 개념

현재 상태를 배열 주소로 사용하면 다음 상태를 데이터에서 읽을 수 있다. 상태가 연속 번호이고 상태마다 진행 조건이 하나인 경우 규칙을 짧게 관리할 수 있다.

#### 예제로 이해하기

0–2번 상태의 NextMap은 [1, 2, 0]이다. Advance가 참일 때 한 칸 읽는다. 주소와 목적지를 검사하고, 잘못된 목적지는 적용을 보류한다.

**따라 해 보기.** Phase=1, Advance=1이면 2가 된다. NextMap[1]을 7로 바꾸고 다시 시험하면 Phase=1, Invalid=1이다.

#### LD·ST 실습

![LD 011 테이블 기반 상태 머신의 회로](figures/ld-011.svg)

**LD 011.** N1은 FbSeq011의 Demo 인스턴스를 매 스캔 호출한다.

**ST 인스턴스.** `Demo : FbSeq011`

**ST 예제**

```iecst
FUNCTION_BLOCK FbSeq011
VAR_INPUT Advance : BOOL; NextMap : ARRAY[0..2] OF INT; END_VAR
VAR_OUTPUT Phase : INT := 0; Invalid : BOOL; END_VAR
VAR Destination : INT; END_VAR
Invalid := (Phase < 0) OR (Phase > 2);
IF Invalid OR NOT Advance THEN RETURN; END_IF;
Destination := NextMap[Phase];
Invalid := (Destination < 0) OR (Destination > 2);
IF NOT Invalid THEN Phase := Destination; END_IF;
END_FUNCTION_BLOCK
```

### PLC-10-012 — 전이 테이블 (Transition Table)

#### 핵심 개념

전이마다 출발 상태, 조건, 목적지를 한 행에 둔다. 한 상태에 여러 전이가 있으면 먼저 일치하는 행을 고르는 순서가 곧 우선순위다.

#### 예제로 이해하기

예제에서 조건 배열은 각 행의 감지 결과다. FromId=[0, 10, 10], ToId=[10, 90, 20]이며 마지막 두 행의 조건은 각각 실패와 성공이다.

![행 순서상 실패 전이가 성공 전이보다 먼저 선택된다.](figures/transition-table.svg)

**그림 2.** 행 순서상 실패 전이가 성공 전이보다 먼저 선택된다.

**따라 해 보기.** Phase=10에서 실패와 성공이 함께 참이면 두 번째 행을 골라 90으로 이동하고 SelectedRow=1이다.

#### LD 회로

![LD 012 전이 테이블의 회로](figures/ld-012.svg)

**LD 012.** N1은 FbSeq012의 Demo 인스턴스를 매 스캔 호출한다.

**ST 인스턴스.** `Demo : FbSeq012`

<!-- 다음 페이지 -->
#### ST와 스캔 결과

```iecst
FUNCTION_BLOCK FbSeq012
VAR_INPUT FromId, ToId : ARRAY[0..2] OF INT; Guard : ARRAY[0..2] OF BOOL;
    END_VAR
VAR_OUTPUT Phase : INT := 0; SelectedRow : INT; END_VAR
VAR Row : INT; END_VAR
SelectedRow := -1;
FOR Row := 0 TO 2 DO
    IF (Phase = FromId[Row]) AND Guard[Row] THEN
        SelectedRow := Row;
        Phase := ToId[Row];
        EXIT;
    END_IF;
END_FOR;
END_FUNCTION_BLOCK
```

### PLC-10-013 — 상태 전이 허가 조건 (State Transition Guard)

#### 핵심 개념

요청 신호에 장비 준비나 데이터 유효 조건을 곱해 실제로 전이할 시점을 제한한다. 전이가 막힌 호출은 원래 상태를 유지한다.

#### 예제로 이해하기

대기 0에서 Request, Ready, DataValid가 모두 참일 때만 검사 단계 10으로 이동한다. 이 예제는 대기 중의 요청을 저장하지 않는다.

**따라 해 보기.** Request=1이라도 DataValid=0이면 Phase=0, Moved=0이다. 요청을 유지하고 DataValid를 켜면 그 호출에 Moved=1이다.

#### LD·ST 실습

![LD 013 상태 전이 허가 조건의 회로](figures/ld-013.svg)

**LD 013.** N1이 요청과 허가를 한 번 판단하고 N2에서 단계 번호를 바꾼다.

**ST 인스턴스.** `Demo : FbSeq013`

**ST 예제**

```iecst
FUNCTION_BLOCK FbSeq013
VAR_INPUT Request, Ready, DataValid : BOOL; END_VAR
VAR_OUTPUT Phase : INT := 0; Moved : BOOL; END_VAR
Moved := (Phase = 0) AND Request AND Ready AND DataValid;
IF Moved THEN Phase := 10; END_IF;
END_FUNCTION_BLOCK
```

## 3. 단계 동작과 스캔 경계

### PLC-10-014 — 상태 진입 동작 (State Entry Action)

#### 핵심 개념

상태에 처음 들어올 때 한 번만 초기화한다. 상태가 계속 활성인 동안에는 그 상태 안에서 쌓은 값을 유지한다.

#### 예제로 이해하기

Phase가 처음 10으로 바뀐 호출에 Count를 0으로 만든다. 그 뒤 Phase=10에서 Tick이 오면 32767까지 센다. 진입과 Tick이 함께 오면 초기화가 우선한다.

**따라 해 보기.** 10에 들어갈 때 Tick=1이어도 Count=0이다. 다음 호출부터 Tick이 들어오면 Count가 1씩 증가한다.

#### LD·ST 실습

![LD 014 상태 진입 동작의 회로](figures/ld-014.svg)

**LD 014.** N1은 FbSeq014의 Demo 인스턴스를 매 스캔 호출한다.

**ST 인스턴스.** `Demo : FbSeq014`

**ST 예제**

```iecst
FUNCTION_BLOCK FbSeq014
VAR_INPUT Phase : INT; Tick : BOOL; END_VAR
VAR_OUTPUT Count : INT := 0; Entered : BOOL; END_VAR
VAR PrevPhase : INT := -1; END_VAR
Entered := (Phase = 10) AND (PrevPhase <> 10);
IF Entered THEN
    Count := 0;
ELSIF (Phase = 10) AND Tick AND (Count < 32767) THEN
    Count := Count + 1;
END_IF;
PrevPhase := Phase;
END_FUNCTION_BLOCK
```

### PLC-10-015 — 상태 이탈 동작 (State Exit Action)

#### 핵심 개념

상태를 벗어날 때 마지막 값을 보관하거나 작업 자원을 반납할 수 있다. 앞 호출의 상태와 이번 상태를 비교해 이탈을 한 번만 처리한다.

#### 예제로 이해하기

단계 10에서 다른 단계로 나갈 때 전달받은 FinalValue를 기록한다. 밖에서 계속 호출해도 기록 요청은 반복되지 않는다.

**따라 해 보기.** Phase가 10, 10, 20, 20으로 바뀌면 SavePulse는 0, 0, 1, 0이다. 20으로 바뀐 호출의 FinalValue를 저장한다.

#### LD 회로

![LD 015 상태 이탈 동작의 회로](figures/ld-015.svg)

**LD 015.** N1·N2에서 이탈과 저장을 처리한다. 마지막 N3이 이전 상태를 갱신한다.

**ST 인스턴스.** `Demo : FbSeq015`

<!-- 다음 페이지 -->
#### ST와 스캔 결과

```iecst
FUNCTION_BLOCK FbSeq015
VAR_INPUT Phase : INT; FinalValue : DINT; END_VAR
VAR_OUTPUT Saved : DINT; SavePulse : BOOL; END_VAR
VAR PrevPhase : INT := -1; END_VAR
SavePulse := (PrevPhase = 10) AND (Phase <> 10);
IF SavePulse THEN Saved := FinalValue; END_IF;
PrevPhase := Phase;
END_FUNCTION_BLOCK
```

### PLC-10-016 — 상태 유지 동작 (State Action)

#### 핵심 개념

상태가 유지되는 동안 매 스캔 실행하는 동작이다. 출력을 단계 번호에서 매번 계산하면 다른 단계에 남아 있는 출력 값을 줄일 수 있다.

#### 예제로 이해하기

검사 요청은 Phase=10이며 Enable이 참인 동안 유지된다. 상위 동작 허가가 꺼지거나 단계가 바뀌면 다음 평가에서 내려간다.

**따라 해 보기.** Phase가 0, 10, 10, 20이고 Enable을 참으로 두면 Request는 0, 1, 1, 0이다.

#### LD·ST 실습

![LD 016 상태 유지 동작의 회로](figures/ld-016.svg)

**LD 016.** N1에서 현재 단계와 허가 상태를 읽어 Request를 매번 계산한다.

**ST 인스턴스.** `Demo : FbSeq016`

**ST 예제**

```iecst
FUNCTION_BLOCK FbSeq016
VAR_INPUT Phase : INT; Enable : BOOL; END_VAR
VAR_OUTPUT Request : BOOL; END_VAR
Request := (Phase = 10) AND Enable;
END_FUNCTION_BLOCK
```

### PLC-10-017 — 단계 진입 펄스 (Step Entry Pulse)

#### 핵심 개념

단계가 활성으로 바뀐 첫 호출에 한 번만 참인 펄스를 만든다. 시작 알림이나 하위 절차의 요청을 연결할 수 있다.

#### 예제로 이해하기

목표 단계는 20이다. 예제의 PrevPhase는 −1로 시작하므로 초기 호출부터 20이면 진입으로 처리한다.

![진입 펄스는 20에 들어가는 호출에, 이탈 펄스는 20에서 나오는 호출에 각각 한 번 나온다.](figures/entry-exit.svg)

**그림 3.** 진입 펄스는 20에 들어가는 호출에, 이탈 펄스는 20에서 나오는 호출에 각각 한 번 나온다.

**따라 해 보기.** 호출별 Phase가 0, 20, 20, 10, 20이면 Entry는 0, 1, 0, 0, 1이다.

#### LD 회로

![LD 017 단계 진입 펄스의 회로](figures/ld-017.svg)

**LD 017.** N1이 상태를 비교하고 N2에서 다음 호출용 상태를 저장한다.

**ST 인스턴스.** `Demo : FbSeq017`

<!-- 다음 페이지 -->
#### ST와 스캔 결과

```iecst
FUNCTION_BLOCK FbSeq017
VAR_INPUT Phase : INT; END_VAR
VAR_OUTPUT Entry : BOOL; END_VAR
VAR PrevPhase : INT := -1; END_VAR
Entry := (Phase = 20) AND (PrevPhase <> 20);
PrevPhase := Phase;
END_FUNCTION_BLOCK
```

### PLC-10-018 — 단계 이탈 펄스 (Step Exit Pulse)

#### 핵심 개념

직전 호출에서 활성이고 지금은 비활성인 조건으로 이탈 펄스를 만든다. 다음 단계 번호가 달라도 같은 이탈 기준을 적용할 수 있다.

#### 예제로 이해하기

단계 20의 이탈만 감시한다. 기동 시 이전 상태를 −1로 초기화하므로 첫 호출을 이탈로 처리하지 않는다.

**따라 해 보기.** Phase가 0, 20, 20, 10, 20이면 Leaving은 0, 0, 0, 1, 0이다.

#### LD·ST 실습

![LD 018 단계 이탈 펄스의 회로](figures/ld-018.svg)

**LD 018.** N1은 이전에 20이고 현재는 20이 아닌 호출을 고른다. N2에서 상태를 저장한다.

**ST 인스턴스.** `Demo : FbSeq018`

**ST 예제**

```iecst
FUNCTION_BLOCK FbSeq018
VAR_INPUT Phase : INT; END_VAR
VAR_OUTPUT Leaving : BOOL; END_VAR
VAR PrevPhase : INT := -1; END_VAR
Leaving := (PrevPhase = 20) AND (Phase <> 20);
PrevPhase := Phase;
END_FUNCTION_BLOCK
```

### PLC-10-019 — 다음 단계 변수 패턴 (NextStep Pattern)

#### 핵심 개념

현재 상태를 읽어 다음 상태 후보만 계산한다. 다음 상태의 기본값은 현재 상태로 두고, 마지막에 한 곳에서 확정한다.

#### 예제로 이해하기

Start로 0→10, Ready로 10→20을 요청한다. 20에서는 Reset을 기다린다. Entered는 마지막에 현재 상태와 후보를 비교해 만든다.

**따라 해 보기.** Start와 Ready가 함께 켜진 첫 호출의 결과는 Phase=10이다. Entered는 상태가 바뀐 호출에만 켜진다.

#### LD 회로

![LD 019 다음 단계 변수 패턴의 회로](figures/ld-019.svg)

**LD 019.** N1은 FbSeq019의 Demo 인스턴스를 매 스캔 호출한다.

**ST 인스턴스.** `Demo : FbSeq019`

<!-- 다음 페이지 -->
#### ST와 스캔 결과

```iecst
FUNCTION_BLOCK FbSeq019
VAR_INPUT Start, Ready, Reset : BOOL; END_VAR
VAR_OUTPUT Phase : INT := 0; Entered : BOOL; END_VAR
VAR NextPhase : INT; END_VAR
NextPhase := Phase;
IF Reset THEN
    NextPhase := 0;
ELSE
    CASE Phase OF
        0: IF Start THEN NextPhase := 10; END_IF;
        10: IF Ready THEN NextPhase := 20; END_IF;
        20: NextPhase := 20;
    ELSE
        NextPhase := 0;
    END_CASE;
END_IF;
Entered := NextPhase <> Phase;
Phase := NextPhase;
END_FUNCTION_BLOCK
```

### PLC-10-020 — 이중 버퍼 상태 전이 (Double-buffered State Transition)

#### 핵심 개념

서로 상태를 참고하는 두 절차는 둘 다 이전 상태를 읽고, 후보를 모두 계산한 다음 확정한다. 한 쪽의 새 값을 같은 호출에서 먼저 사용하면 실행 순서에 따라 결과가 바뀐다.

#### 예제로 이해하기

A는 MakeA를 받아 준비된다. B는 이전 A가 참일 때 UseA의 요청을 받아 준비된다. A와 B의 새 값을 계산한 뒤 상태 두 개를 함께 갱신한다.

**따라 해 보기.** 초기 A=0, B=0에 MakeA=1, UseA=1이면 첫 호출 A=1, B=0이다. UseA가 다음 호출에도 참이면 B=1이다.

#### LD·ST 실습

![LD 020 이중 버퍼 상태 전이의 회로](figures/ld-020.svg)

**LD 020.** N1은 FbSeq020의 Demo 인스턴스를 매 스캔 호출한다.

**ST 인스턴스.** `Demo : FbSeq020`

**ST 예제**

```iecst
FUNCTION_BLOCK FbSeq020
VAR_INPUT MakeA, UseA, Reset : BOOL; END_VAR
VAR_OUTPUT A, B : BOOL; END_VAR
VAR NextA, NextB : BOOL; END_VAR
NextA := A OR MakeA;
NextB := B OR (A AND UseA);
IF Reset THEN NextA := FALSE; NextB := FALSE; END_IF;
A := NextA;
B := NextB;
END_FUNCTION_BLOCK
```

### PLC-10-021 — 스캔당 한 번 전이 (Single Transition per Scan)

#### 핵심 개념

위에서 아래로 실행되는 두 네트워크가 같은 단계 값을 바로 쓰면 다음 네트워크가 새 단계를 읽어 여러 전이를 할 수 있다. 스캔 시작의 단계 번호를 별도 변수에 복사하면 모두 같은 출발 상태를 본다.

#### 예제로 이해하기

가령 0→10 네트워크와 10→20 네트워크가 모두 Phase를 읽고 쓰면 Start와 Loaded가 동시에 참일 때 20까지 갈 수 있다. 두 전이 조건을 Before 기준으로 계산하면 첫 호출은 10에서 끝난다.

![같은 입력 조건에서 현재 Phase를 즉시 읽는 회로와 스캔 시작 번호를 읽는 회로의 차이.](figures/one-transition.svg)

**그림 4.** 같은 입력 조건에서 현재 Phase를 즉시 읽는 회로와 스캔 시작 번호를 읽는 회로의 차이.

**따라 해 보기.** Start, Loaded, WorkDone을 모두 참으로 둔다. 초기 0에서 호출 1은 10, 호출 2는 20, 호출 3은 0이다.

#### LD 회로

![LD 021 스캔당 한 번 전이의 회로](figures/ld-021.svg)

**LD 021.** N1이 스냅숏을 만들고 N2–N4는 Before를 읽는다. 한 호출에서 최대 한 조건만 통과한다.

<!-- 다음 페이지 -->
#### ST와 스캔 결과

```iecst
FUNCTION_BLOCK FbSeq021
VAR_INPUT Start, Loaded, WorkDone : BOOL; END_VAR
VAR_OUTPUT Phase : INT := 0; END_VAR
VAR Before : INT; END_VAR
Before := Phase;
IF (Before = 0) AND Start THEN Phase := 10; END_IF;
IF (Before = 10) AND Loaded THEN Phase := 20; END_IF;
IF (Before = 20) AND WorkDone THEN Phase := 0; END_IF;
END_FUNCTION_BLOCK
```

호출 프로그램에서 `Demo : FbSeq021`을 선언한다. 세 전이 조건을 바꿔 가며 Demo.Phase를 스캔마다 관찰한다.

## 4. 병렬 작업과 하위 절차

### PLC-10-022 — 병렬 순차제어 (Parallel Sequence)

#### 핵심 개념

독립된 두 작업은 각자의 상태를 따로 저장한다. 한 쪽이 기다리는 동안 다른 쪽은 계속 진행할 수 있다.

#### 예제로 이해하기

검사 A와 검사 B는 Idle(0), Work(10), Done(20)을 별도로 가진다. StartA와 StartB는 각 작업의 한 스캔 요청이다.

**따라 해 보기.** 두 작업을 함께 시작한 뒤 DoneA만 켜면 APhase=20, BPhase=10이다. Reset은 두 작업에 함께 적용된다.

#### LD·ST 실습

![LD 022 병렬 순차제어의 회로](figures/ld-022.svg)

**LD 022.** N1은 FbSeq022의 Demo 인스턴스를 매 스캔 호출한다.

**ST 인스턴스.** `Demo : FbSeq022`

**ST 예제**

```iecst
FUNCTION_BLOCK FbSeq022
VAR_INPUT StartA, StartB, DoneA, DoneB, Reset : BOOL; END_VAR
VAR_OUTPUT APhase, BPhase : INT := 0; END_VAR
IF Reset THEN APhase := 0; BPhase := 0; RETURN; END_IF;
CASE APhase OF
    0: IF StartA THEN APhase := 10; END_IF;
    10: IF DoneA THEN APhase := 20; END_IF;
END_CASE;
CASE BPhase OF
    0: IF StartB THEN BPhase := 10; END_IF;
    10: IF DoneB THEN BPhase := 20; END_IF;
END_CASE;
END_FUNCTION_BLOCK
```

### PLC-10-023 — 동기화 장벽 (Synchronization Barrier)

#### 핵심 개념

서로 다른 스캔에 들어온 완료 펄스를 각각 기억해 모두 모였을 때만 다음 단계에 진입할 수 있다.

#### 예제로 이해하기

A와 B의 펄스를 SeenA와 SeenB에 저장하고 둘 다 참일 때 AllArrived가 켜진다. 새 작업을 받기 전에 Reset을 한 스캔 넣는다.

**따라 해 보기.** 첫 호출 DoneA=1, 둘째 호출 DoneB=1이면 AllArrived는 둘째 호출에 켜진다. Reset과 완료가 같으면 Reset이 우선한다.

#### LD 회로

![LD 023 동기화 장벽의 회로](figures/ld-023.svg)

**LD 023.** N1·N2가 도착을 기억한다. N3은 이번 호출에서 갱신한 두 값을 읽는다.

**ST 인스턴스.** `Demo : FbSeq023`

<!-- 다음 페이지 -->
#### ST와 스캔 결과

```iecst
FUNCTION_BLOCK FbSeq023
VAR_INPUT DoneA, DoneB, Reset : BOOL; END_VAR
VAR_OUTPUT AllArrived : BOOL; END_VAR
VAR SeenA, SeenB : BOOL; END_VAR
SeenA := NOT Reset AND (SeenA OR DoneA);
SeenB := NOT Reset AND (SeenB OR DoneB);
AllArrived := SeenA AND SeenB;
END_FUNCTION_BLOCK
```

### PLC-10-024 — 분기와 합류 (Fork / Join)

#### 핵심 개념

공통 단계에서 여러 작업을 같은 시점에 시작하는 것이 분기다. 필요한 완료를 모두 받아 공통 절차로 돌아오는 것이 합류다.

#### 예제로 이해하기

Start에서 LaunchA와 LaunchB를 한 번 내고 Waiting을 켠다. 두 완료 펄스는 다음 호출부터 받는다. 이 예제는 하위 작업이 시작 호출에 완료하지 않는 계약을 쓴다.

![두 분기의 완료가 서로 다른 스캔에 와도 마지막 분기가 끝난 호출에서 합류한다.](figures/fork-join.svg)

**그림 5.** 두 분기의 완료가 서로 다른 스캔에 와도 마지막 분기가 끝난 호출에서 합류한다.

**따라 해 보기.** A 완료, B 완료 순으로 넣으면 Joined는 B 완료 호출에만 참이다. 새 Start는 Waiting이 끝난 뒤 한 스캔 펄스로 준다.

#### LD 회로

![LD 024 분기와 합류의 회로](figures/ld-024.svg)

**LD 024.** N1은 FbSeq024의 Demo 인스턴스를 매 스캔 호출한다.

**ST 인스턴스.** `Demo : FbSeq024`

<!-- 다음 페이지 -->
#### ST와 스캔 결과

```iecst
FUNCTION_BLOCK FbSeq024
VAR_INPUT Start, DoneA, DoneB, Reset : BOOL; END_VAR
VAR_OUTPUT LaunchA, LaunchB, Waiting, Joined : BOOL; END_VAR
VAR SeenA, SeenB : BOOL; END_VAR
LaunchA := FALSE;
LaunchB := FALSE;
Joined := FALSE;
IF Reset THEN Waiting := FALSE; RETURN; END_IF;
IF Waiting THEN
    SeenA := SeenA OR DoneA;
    SeenB := SeenB OR DoneB;
    IF SeenA AND SeenB THEN Joined := TRUE; Waiting := FALSE; END_IF;
ELSIF Start THEN
    SeenA := FALSE; SeenB := FALSE;
    LaunchA := TRUE; LaunchB := TRUE;
    Waiting := TRUE;
END_IF;
END_FUNCTION_BLOCK
```

### PLC-10-025 — 하위 시퀀스 호출 (Sub-sequence)

#### 핵심 개념

상위 시퀀스는 하위 작업을 요청하고 완료를 기다린다. 하위 작업은 필요한 단계를 내부에 두고 상위에는 시작과 완료 신호만 드러낸다.

#### 예제로 이해하기

상위는 Start에서 ChildStart를 한 호출 내고 10에서 기다린다. 하위는 ChildStart를 받아 작업을 시작하고, 자기 요청 건에 대한 ChildDone을 돌려준다.

**따라 해 보기.** 시작 호출에는 ChildStart=1, Complete=0이다. ChildDone을 받은 뒤 Phase=20, Complete=1이다. Reset 때 상·하위를 함께 초기화한다.

#### LD 회로

![LD 025 하위 시퀀스 호출의 회로](figures/ld-025.svg)

**LD 025.** N1은 FbSeq025의 Demo 인스턴스를 매 스캔 호출한다.

**ST 인스턴스.** `Demo : FbSeq025`

<!-- 다음 페이지 -->
#### ST와 스캔 결과

```iecst
FUNCTION_BLOCK FbSeq025
VAR_INPUT Start, ChildDone, Reset : BOOL; END_VAR
VAR_OUTPUT Phase : INT := 0; ChildStart, Complete : BOOL; END_VAR
ChildStart := FALSE;
IF Reset THEN
    Phase := 0;
ELSE
    CASE Phase OF
        0:
            IF Start THEN ChildStart := TRUE; Phase := 10; END_IF;
        10: IF ChildDone THEN Phase := 20; END_IF;
    END_CASE;
END_IF;
Complete := Phase = 20;
END_FUNCTION_BLOCK
```

### PLC-10-026 — 중첩 시퀀스 (Nested Sequence)

#### 핵심 개념

상위 절차가 작업 단위를 고르고, 하위 단계가 그 단위 안의 작업을 진행한다. 단위가 바뀔 때 하위 상태를 시작점으로 돌린다.

#### 예제로 이해하기

두 단위 A와 B에서 각각 준비 후 검사를 수행한다. UnitNo=1·2가 단위, LocalPhase=10·20이 준비와 검사다. Prepared와 Checked는 해당 단위의 신호를 연결한다.

**따라 해 보기.** A 검사가 끝나면 UnitNo=2, LocalPhase=10이다. A 완료 신호는 B 준비를 건너뛰게 하지 않는다.

#### LD 회로

![LD 026 중첩 시퀀스의 회로](figures/ld-026.svg)

**LD 026.** N1은 FbSeq026의 Demo 인스턴스를 매 스캔 호출한다.

**ST 인스턴스.** `Demo : FbSeq026`

<!-- 다음 페이지 -->
#### ST와 스캔 결과

```iecst
FUNCTION_BLOCK FbSeq026
VAR_INPUT Start, Prepared, Checked, Reset : BOOL; END_VAR
VAR_OUTPUT UnitNo : INT := 0; LocalPhase : INT := 0; Complete : BOOL; END_VAR
IF Reset THEN
    UnitNo := 0; LocalPhase := 0; Complete := FALSE;
    RETURN;
END_IF;
CASE UnitNo OF
    0: IF Start THEN UnitNo := 1; LocalPhase := 10; END_IF;
    1,2:
        CASE LocalPhase OF
            10: IF Prepared THEN LocalPhase := 20; END_IF;
            20:
                IF Checked THEN
                    IF UnitNo = 1 THEN UnitNo := 2; LocalPhase := 10;
                    ELSE UnitNo := 3; LocalPhase := 0;
                    END_IF;
                END_IF;
        END_CASE;
END_CASE;
Complete := UnitNo = 3;
END_FUNCTION_BLOCK
```

## 5. 중단과 복구

### PLC-10-027 — 단계 타임아웃 (Step Timeout)

#### 핵심 개념

한 단계가 제한 시간 안에 끝나는지 감시한다. 타이머는 단계가 비활성일 때도 호출해 다음 진입에 오래된 경과값이 남지 않게 한다.

#### 예제로 이해하기

준비 단계 10에 들어간 다음 호출부터 TON에 IN=1을 준다. 2초가 지나도 Ready가 없으면 90으로 이동한다. 같은 호출에 Ready와 타임아웃이 발생하면 Ready가 먼저다.

![타이머가 시작되는 호출과 단계가 처음 바뀐 호출을 구분한다.](figures/timeout-scans.svg)

**그림 6.** 타이머가 시작되는 호출과 단계가 처음 바뀐 호출을 구분한다.

**따라 해 보기.** 태스크가 100 ms이고 N에서 단계 10에 들어가면 타이머는 N+1부터 시작한다. 계속 기다리면 N+21에 Fault가 켜진다.

#### LD 회로

![LD 027 단계 타임아웃의 회로](figures/ld-027.svg)

**LD 027.** N1은 FbSeq027의 Demo 인스턴스를 매 스캔 호출한다.

**ST 인스턴스.** `Demo : FbSeq027`

<!-- 다음 페이지 -->
#### ST와 스캔 결과

```iecst
FUNCTION_BLOCK FbSeq027
VAR_INPUT Start, Ready, Reset : BOOL; END_VAR
VAR_OUTPUT Phase : INT := 0; Fault : BOOL; END_VAR
VAR Watch : TON; END_VAR
Watch(IN := (Phase = 10) AND NOT Reset, PT := T#2s);
IF Reset THEN
    Phase := 0;
ELSE
    CASE Phase OF
        0: IF Start THEN Phase := 10; END_IF;
        10:
            IF Ready THEN Phase := 20;
            ELSIF Watch.Q THEN Phase := 90;
            END_IF;
    END_CASE;
END_IF;
Fault := Phase = 90;
END_FUNCTION_BLOCK
```

### PLC-10-028 — 시퀀스 중단 (Sequence Abort)

#### 핵심 개념

중단 요청은 일반 진행보다 먼저 처리한다. 중단 상태는 명시적으로 해제할 때까지 보존한다.

#### 예제로 이해하기

Abort를 받으면 현재 작업 요청을 내리고 Aborted를 켠다. Clear는 Abort가 거짓일 때 중단을 해제한다. Start와 Clear는 서로 다른 스캔에 준다.

**따라 해 보기.** Start와 Abort를 같이 주면 Active=0, Aborted=1이다. Abort가 유지되면 Clear가 참이어도 중단 상태가 유지된다.

#### LD·ST 실습

![LD 028 시퀀스 중단의 회로](figures/ld-028.svg)

**LD 028.** N1은 FbSeq028의 Demo 인스턴스를 매 스캔 호출한다.

**ST 인스턴스.** `Demo : FbSeq028`

**ST 예제**

```iecst
FUNCTION_BLOCK FbSeq028
VAR_INPUT Start, Abort, Clear : BOOL; END_VAR
VAR_OUTPUT Active, Aborted : BOOL; END_VAR
IF Abort THEN
    Active := FALSE;
    Aborted := TRUE;
ELSIF Clear THEN
    Active := FALSE;
    Aborted := FALSE;
ELSIF Start AND NOT Aborted THEN
    Active := TRUE;
END_IF;
END_FUNCTION_BLOCK
```

### PLC-10-029 — 시퀀스 일시정지와 재개 (Sequence Pause / Resume)

#### 핵심 개념

일시정지 중에는 단계 번호를 유지하되 동작 요청을 잠시 내린다. Pause를 해제하면 같은 단계에서 다시 평가한다.

#### 예제로 이해하기

처리 단계 10에서 Pause가 참이면 RunRequest를 끈다. Done은 재개 때까지 보존되는 완료 플래그다. 예제는 공정 타이머의 재개를 별도로 다룬다.

**따라 해 보기.** 10에서 Pause=1이면 단계는 10, 요청은 0이다. Pause=0이고 Done=1이면 다음 단계 20으로 간다.

#### LD·ST 실습

![LD 029 시퀀스 일시정지와 재개의 회로](figures/ld-029.svg)

**LD 029.** N1은 FbSeq029의 Demo 인스턴스를 매 스캔 호출한다.

**ST 인스턴스.** `Demo : FbSeq029`

**ST 예제**

```iecst
FUNCTION_BLOCK FbSeq029
VAR_INPUT Start, Pause, Done, Reset : BOOL; END_VAR
VAR_OUTPUT Phase : INT := 0; RunRequest : BOOL; END_VAR
IF Reset THEN
    Phase := 0;
ELSIF NOT Pause THEN
    CASE Phase OF
        0: IF Start THEN Phase := 10; END_IF;
        10: IF Done THEN Phase := 20; END_IF;
    END_CASE;
END_IF;
RunRequest := (Phase = 10) AND NOT Pause;
END_FUNCTION_BLOCK
```

### PLC-10-030 — 시퀀스 리셋 (Sequence Reset)

#### 핵심 개념

리셋은 단계를 초기 상태로 되돌리고 같은 호출의 시작을 무시한다. 시작 버튼이 계속 켜져 있으면 리셋을 뗀 직후 재기동할 수 있으므로 버튼 해제를 먼저 확인한다.

#### 예제로 이해하기

Reset에서 대기 0으로 돌아가고 Armed를 끈다. Start가 한 호출 이상 거짓이면 다시 무장한다. 새 Start에서만 10으로 이동한다.

**따라 해 보기.** Reset 중 켜 둔 Start를 리셋 해제 후에도 유지하면 Phase=0이다. Start를 껐다 켜면 10으로 이동한다.

#### LD·ST 실습

![LD 030 시퀀스 리셋의 회로](figures/ld-030.svg)

**LD 030.** N1은 FbSeq030의 Demo 인스턴스를 매 스캔 호출한다.

**ST 인스턴스.** `Demo : FbSeq030`

**ST 예제**

```iecst
FUNCTION_BLOCK FbSeq030
VAR_INPUT Start, Reset : BOOL; END_VAR
VAR_OUTPUT Phase : INT := 0; Active : BOOL; END_VAR
VAR Armed : BOOL := FALSE; END_VAR
IF Reset THEN
    Phase := 0; Armed := FALSE;
ELSIF NOT Start THEN
    Armed := TRUE;
ELSIF Armed AND (Phase = 0) THEN
    Phase := 10; Armed := FALSE;
END_IF;
Active := Phase = 10;
END_FUNCTION_BLOCK
```

### PLC-10-031 — 시퀀스 롤백 (Sequence Rollback)

#### 핵심 개념

완료된 작업을 되돌릴 때에는 반대 동작을 수행한 결과를 확인한다. 이 예제는 테스트 셀의 논리 자원 예약을 취소해 대기 상태로 되돌린다.

#### 예제로 이해하기

10에서 예약을 사용한다. Undo를 받으면 보상 단계 80으로 들어가 ReleaseRequest를 켠다. 예약 서비스의 Released를 받으면 0으로 복귀한다.

**따라 해 보기.** Undo가 들어온 호출에 이미 Released가 참이어도 80으로만 이동한다. 다음 호출에서 같은 요청에 대한 Released가 확인되어야 대기로 간다.

#### LD·ST 실습

![LD 031 시퀀스 롤백의 회로](figures/ld-031.svg)

**LD 031.** N1은 FbSeq031의 Demo 인스턴스를 매 스캔 호출한다.

**ST 인스턴스.** `Demo : FbSeq031`

**ST 예제**

```iecst
FUNCTION_BLOCK FbSeq031
VAR_INPUT Start, Undo, Released : BOOL; END_VAR
VAR_OUTPUT Phase : INT := 0; ReleaseRequest : BOOL; END_VAR
CASE Phase OF
    0: IF Start THEN Phase := 10; END_IF;
    10: IF Undo THEN Phase := 80; END_IF;
    80: IF Released THEN Phase := 0; END_IF;
END_CASE;
ReleaseRequest := Phase = 80;
END_FUNCTION_BLOCK
```

### PLC-10-032 — 현재 단계 복구 (Step Recovery)

#### 핵심 개념

일시 고장 뒤 진행하던 단계로 돌아가려면 현장 상태와 작업 데이터가 아직 맞는지 확인한다. 만족하지 않으면 복구 승인을 기다린다.

#### 예제로 이해하기

검사 중 Fault가 들어오면 90에 머문다. Fault가 사라지고 데이터와 제품이 모두 확인된 뒤 Recover 펄스를 주면 검사 단계 10을 다시 준비한다. Recover와 Fault가 동시에 참이면 고장이 우선한다.

**따라 해 보기.** 90에서 Recover=1이고 DataOK=0이면 90을 유지한다. DataOK와 PartPresent가 모두 준비된 뒤 새 Recover를 주면 10이다.

#### LD 회로

![LD 032 현재 단계 복구의 회로](figures/ld-032.svg)

**LD 032.** N1은 FbSeq032의 Demo 인스턴스를 매 스캔 호출한다.

**ST 인스턴스.** `Demo : FbSeq032`

<!-- 다음 페이지 -->
#### ST와 스캔 결과

```iecst
FUNCTION_BLOCK FbSeq032
VAR_INPUT Start, Fault, Recover, DataOK, PartPresent : BOOL; END_VAR
VAR_OUTPUT Phase : INT := 0; CheckRequest : BOOL; END_VAR
IF Fault THEN
    Phase := 90;
ELSE
    CASE Phase OF
        0: IF Start THEN Phase := 10; END_IF;
        90:
            IF Recover AND DataOK AND PartPresent THEN Phase := 10; END_IF;
    END_CASE;
END_IF;
CheckRequest := Phase = 10;
END_FUNCTION_BLOCK
```

### PLC-10-033 — 중단된 사이클 복구 (Interrupted Cycle Recovery)

#### 핵심 개념

전원 복구 시에는 저장 기록과 현장 상태를 대조한다. 예제에서 SavedValid는 상위 프로그램이 기록의 무결성과 작업 번호를 확인한 결과다.

#### 예제로 이해하기

Startup 펄스에서 저장된 10·20만 복구 대기에 올린다. 확인 스캔에 Confirm과 FieldMatches가 함께 참이어야 저장 단계를 제안한다. 별도 시작 요청은 복구 판단 뒤 운전 프로그램에서 받는다.

![재기동에서 기록 확인과 운전 요청을 각각 별도 스캔으로 처리한다.](figures/recover-check.svg)

**그림 7.** 재기동에서 기록 확인과 운전 요청을 각각 별도 스캔으로 처리한다.

**따라 해 보기.** SavedState=20이어도 Startup 호출에는 RestorePulse=0이다. 기록이 유효하고 대조가 끝난 다음 승인 호출에서만 RestorePhase=20이 출력된다.

#### LD 회로

![LD 033 중단된 사이클 복구의 회로](figures/ld-033.svg)

**LD 033.** N1은 FbSeq033의 Demo 인스턴스를 매 스캔 호출한다.

**ST 인스턴스.** `Demo : FbSeq033`

<!-- 다음 페이지 -->
#### ST와 스캔 결과

```iecst
FUNCTION_BLOCK FbSeq033
VAR_INPUT Startup, SavedValid, Confirm, FieldMatches : BOOL;
    SavedState : INT; END_VAR
VAR_OUTPUT NeedsReview, RestorePulse : BOOL; RestorePhase : INT; END_VAR
VAR Candidate : INT; END_VAR
RestorePulse := FALSE;
IF Startup THEN
    NeedsReview := SavedValid AND ((SavedState = 10) OR (SavedState = 20));
    Candidate := SavedState;
    RestorePhase := 0;
ELSIF NeedsReview AND Confirm AND FieldMatches THEN
    RestorePhase := Candidate;
    RestorePulse := TRUE;
    NeedsReview := FALSE;
END_IF;
END_FUNCTION_BLOCK
```

### PLC-10-034 — 이전 단계에서 재시작 (Restart from Previous Step)

#### 핵심 개념

재작업할 수 있는 단계만 체크포인트로 남겨 둔다. 이전 번호를 자동으로 빼는 대신 실제로 통과했던 단계를 기록한다.

#### 예제로 이해하기

10에서 Advance가 오면 PrevAllowed에 10을 저장하고 20으로 간다. 20에서 Retry 펄스와 Verified가 함께 참일 때만 이전 10으로 돌아간다.

**따라 해 보기.** 20에서 Retry만 오면 20을 유지한다. Verified까지 확인한 호출에서 10으로 돌아간다.

#### LD 회로

![LD 034 이전 단계에서 재시작의 회로](figures/ld-034.svg)

**LD 034.** N1은 FbSeq034의 Demo 인스턴스를 매 스캔 호출한다.

**ST 인스턴스.** `Demo : FbSeq034`

<!-- 다음 페이지 -->
#### ST와 스캔 결과

```iecst
FUNCTION_BLOCK FbSeq034
VAR_INPUT Advance, Retry, Verified, Reset : BOOL; END_VAR
VAR_OUTPUT Phase : INT := 10; PrevAllowed : INT := 0; END_VAR
IF Reset THEN
    Phase := 10; PrevAllowed := 0;
ELSE
    CASE Phase OF
        10:
            IF Advance THEN PrevAllowed := 10; Phase := 20; END_IF;
        20:
            IF Retry AND Verified AND (PrevAllowed = 10) THEN
                Phase := PrevAllowed;
            END_IF;
    END_CASE;
END_IF;
END_FUNCTION_BLOCK
```

### PLC-10-035 — 확인된 기준 단계에서 재시작 (Restart from Safe Step)

#### 핵심 개념

고장 전 상태를 검증하기 어렵다면 잘 알려진 기준 상태로 복귀한다. 기준 상태에 도달한 확인과 새 시작을 서로 다른 호출에서 받는다.

#### 예제로 이해하기

Trip은 단계 90으로 보낸다. Ack와 AtBaseline이 함께 참이면 대기 0으로 복귀한다. 이후 상위가 새 Start 펄스를 줄 때만 10을 시작한다.

**따라 해 보기.** 90에서 Ack·AtBaseline·Start를 같은 스캔에 주어도 0까지만 간다. 그다음 새 Start 펄스가 필요하다.

#### LD·ST 실습

![LD 035 확인된 기준 단계에서 재시작의 회로](figures/ld-035.svg)

**LD 035.** N1은 FbSeq035의 Demo 인스턴스를 매 스캔 호출한다.

**ST 인스턴스.** `Demo : FbSeq035`

**ST 예제**

```iecst
FUNCTION_BLOCK FbSeq035
VAR_INPUT Start, Trip, Ack, AtBaseline : BOOL; END_VAR
VAR_OUTPUT Phase : INT := 0; END_VAR
IF Trip THEN
    Phase := 90;
ELSE
    CASE Phase OF
        0: IF Start THEN Phase := 10; END_IF;
        90: IF Ack AND AtBaseline THEN Phase := 0; END_IF;
    END_CASE;
END_IF;
END_FUNCTION_BLOCK
```

## 6. 운전 모드와 정지 방식

### PLC-10-036 — 자동·수동 모드 분리 (Auto / Manual Mode Separation)

#### 핵심 개념

자동 절차와 수동 조작은 각자의 요청을 만든다. 공통 출력의 작성자는 하나로 두고, 모드와 허가 조건으로 요청을 고른다.

#### 예제로 이해하기

AutoSelected와 ManualSelected가 동시에 참이면 둘 다 차단한다. 유효한 모드가 바뀐 호출에도 요청을 끈다. Stable은 앞 호출과 선택된 모드가 같음을 뜻한다.

**따라 해 보기.** 자동 요청이 켜져 있어도 수동으로 바꾼 첫 호출에 OutputReq=0이다. 수동 모드가 다음 호출까지 유지되고 Permit·ManualReq가 켜지면 출력이 참이다.

#### LD·ST 실습

![LD 036 자동·수동 모드 분리의 회로](figures/ld-036.svg)

**LD 036.** N1은 FbSeq036의 Demo 인스턴스를 매 스캔 호출한다.

**ST 인스턴스.** `Demo : FbSeq036`

**ST 예제**

```iecst
FUNCTION_BLOCK FbSeq036
VAR_INPUT AutoSelected, ManualSelected, AutoReq, ManualReq, Permit : BOOL;
    END_VAR
VAR_OUTPUT OutputReq, Stable : BOOL; END_VAR
VAR AutoMode, ManualMode, OldAuto, OldManual : BOOL; END_VAR
AutoMode := AutoSelected AND NOT ManualSelected;
ManualMode := ManualSelected AND NOT AutoSelected;
Stable := (AutoMode = OldAuto) AND (ManualMode = OldManual);
OutputReq := Permit AND Stable AND
             ((AutoMode AND AutoReq) OR (ManualMode AND ManualReq));
OldAuto := AutoMode;
OldManual := ManualMode;
END_FUNCTION_BLOCK
```

### PLC-10-037 — 원점 복귀 시퀀스 (Homing Sequence)

#### 핵심 개념

원점 복귀 요청은 기준 위치 탐색과 기준점 확인으로 나눈다. 이 예제는 축 제어에 전달할 SeekReq와 원점 확인 완료만 계산한다.

#### 예제로 이해하기

허가가 켜진 Start에서 기준 센서가 이미 켜져 있으면 확인 단계 20으로 간다. 센서가 꺼져 있으면 탐색 단계 10으로 간다. 20에서는 센서와 RefConfirmed를 함께 확인한다.

**따라 해 보기.** 탐색 중 Permit이 꺼지면 Phase=90, SeekReq=0이다. 그 뒤에는 Reset으로 대기 상태를 준비한다.

#### LD 회로

![LD 037 원점 복귀 시퀀스의 회로](figures/ld-037.svg)

**LD 037.** N1은 FbSeq037의 Demo 인스턴스를 매 스캔 호출한다.

**ST 인스턴스.** `Demo : FbSeq037`

<!-- 다음 페이지 -->
#### ST와 스캔 결과

```iecst
FUNCTION_BLOCK FbSeq037
VAR_INPUT Start, Permit, AtHome, RefConfirmed, Reset : BOOL; END_VAR
VAR_OUTPUT Phase : INT := 0; SeekReq, Referenced : BOOL; END_VAR
IF Reset THEN
    Phase := 0;
ELSIF ((Phase = 10) OR (Phase = 20)) AND NOT Permit THEN
    Phase := 90;
ELSE
    CASE Phase OF
        0:
            IF Start AND Permit THEN
                IF AtHome THEN Phase := 20; ELSE Phase := 10; END_IF;
            END_IF;
        10: IF AtHome THEN Phase := 20; END_IF;
        20: IF AtHome AND RefConfirmed THEN Phase := 30; END_IF;
    END_CASE;
END_IF;
SeekReq := (Phase = 10) AND Permit;
Referenced := Phase = 30;
END_FUNCTION_BLOCK
```

### PLC-10-038 — 드라이런 (Dry Run)

#### 핵심 개념

모의 입력으로 절차의 순서와 완료 조건을 시험한다. 시험 모드에서는 실제 동작 요청을 분리하고 모의 완료 신호를 사용한다.

#### 예제로 이해하기

Start에서 DrySelect를 저장해 이번 사이클 동안 모드를 고정한다. 처리 단계 10은 모의 사이클이면 SimDone, 실가동 사이클이면 RealDone을 기다린다.

**따라 해 보기.** DrySelect=1에서 시작한 뒤 선택 스위치를 내려도 LiveReq=0이다. SimDone으로 완료한다. 새 모드는 Reset 뒤 시작할 때 읽는다.

#### LD 회로

![LD 038 드라이런의 회로](figures/ld-038.svg)

**LD 038.** N1은 FbSeq038의 Demo 인스턴스를 매 스캔 호출한다.

**ST 인스턴스.** `Demo : FbSeq038`

<!-- 다음 페이지 -->
#### ST와 스캔 결과

```iecst
FUNCTION_BLOCK FbSeq038
VAR_INPUT Start, DrySelect, SimDone, RealDone, Reset : BOOL; END_VAR
VAR_OUTPUT Phase : INT := 0; DryCycle, LiveReq : BOOL; END_VAR
IF Reset THEN
    Phase := 0; DryCycle := FALSE;
ELSE
    CASE Phase OF
        0:
            IF Start THEN DryCycle := DrySelect; Phase := 10; END_IF;
        10:
            IF (DryCycle AND SimDone) OR (NOT DryCycle AND RealDone) THEN
                Phase := 20;
            END_IF;
    END_CASE;
END_IF;
LiveReq := (Phase = 10) AND NOT DryCycle;
END_FUNCTION_BLOCK
```

### PLC-10-039 — 한 단계씩 실행하는 모드 (Single Step Mode)

#### 핵심 개념

자동 전이 조건이 만족되어도 작업자가 준 진행 펄스가 있는 호출에서만 움직이도록 선택할 수 있다. 여러 조건을 한꺼번에 시험할 때 단계별 확인이 쉽다.

#### 예제로 이해하기

ConditionOK가 참인 호출을 후보로 삼는다. SingleMode에서는 NextPulse도 필요하다. 펄스가 조건보다 먼저 오면 저장하지 않는다.

**따라 해 보기.** SingleMode=1에서 조건만 참이면 단계는 유지된다. NextPulse를 한 번 주면 한 단계만 진행한다.

#### LD·ST 실습

![LD 039 한 단계씩 실행하는 모드의 회로](figures/ld-039.svg)

**LD 039.** N1은 FbSeq039의 Demo 인스턴스를 매 스캔 호출한다.

**ST 인스턴스.** `Demo : FbSeq039`

**ST 예제**

```iecst
FUNCTION_BLOCK FbSeq039
VAR_INPUT SingleMode, ConditionOK, NextPulse : BOOL; END_VAR
VAR_OUTPUT Phase : INT := 0; Moved : BOOL; END_VAR
Moved := ConditionOK AND (NOT SingleMode OR NextPulse);
IF Moved THEN
    CASE Phase OF
        0: Phase := 10;
        10: Phase := 20;
    ELSE
        Moved := FALSE;
    END_CASE;
END_IF;
END_FUNCTION_BLOCK
```

### PLC-10-040 — 사이클 종료 후 정지 (Cycle Stop)

#### 핵심 개념

정지 요청을 기억하고 진행 중인 사이클의 끝에서 새 사이클을 차단한다. 현재 사이클의 처리와 기록은 정상 순서로 마친다.

#### 예제로 이해하기

10은 처리, 20은 기록, 90은 정지 대기다. StopAtEnd를 한 번 받아도 StopPending을 유지한다. 기록 완료에서 정지 요청을 소비한다.

**따라 해 보기.** 10에서 StopAtEnd를 받은 뒤 WorkDone에서 20, Logged에서 90이다. StopAtEnd가 내려간 상태의 Resume가 대기로 돌린다.

#### LD 회로

![LD 040 사이클 종료 후 정지의 회로](figures/ld-040.svg)

**LD 040.** N1은 FbSeq040의 Demo 인스턴스를 매 스캔 호출한다.

**ST 인스턴스.** `Demo : FbSeq040`

<!-- 다음 페이지 -->
#### ST와 스캔 결과

```iecst
FUNCTION_BLOCK FbSeq040
VAR_INPUT Start, WorkDone, Logged, StopAtEnd, Resume : BOOL; END_VAR
VAR_OUTPUT Phase : INT := 0; StopPending, Stopped : BOOL; END_VAR
StopPending := StopPending OR StopAtEnd;
CASE Phase OF
    0:
        IF StopPending THEN Phase := 90; StopPending := FALSE;
        ELSIF Start THEN Phase := 10;
        END_IF;
    10: IF WorkDone THEN Phase := 20; END_IF;
    20:
        IF Logged THEN
            IF StopPending THEN Phase := 90; StopPending := FALSE;
            ELSE Phase := 0;
            END_IF;
        END_IF;
    90:
        IF Resume AND NOT StopAtEnd THEN Phase := 0; StopPending := FALSE; END_IF;
END_CASE;
Stopped := Phase = 90;
END_FUNCTION_BLOCK
```

### PLC-10-041 — 즉시 정지 요청 (Immediate Stop)

#### 핵심 개념

일반 제어에서 즉시 정지 요청을 읽은 호출에 운전 요청을 내릴 수 있다. 축 감속이나 정지 확인은 구동 장치의 상태를 별도로 읽는다.

#### 예제로 이해하기

StopNow는 Start나 AckStop보다 우선한다. 정지 사실은 Stopped에 기억한다. StopNow 해제 뒤 AckStop이 중단을 해제하고, 새 Start가 운전을 요청한다.

**따라 해 보기.** Start와 StopNow가 같은 호출에 참이면 RunReq=0, Stopped=1이다. 이 예제의 Stopped는 정지 요청이 걸렸음을 뜻한다.

#### LD·ST 실습

![LD 041 즉시 정지 요청의 회로](figures/ld-041.svg)

**LD 041.** N1은 FbSeq041의 Demo 인스턴스를 매 스캔 호출한다.

**ST 인스턴스.** `Demo : FbSeq041`

**ST 예제**

```iecst
FUNCTION_BLOCK FbSeq041
VAR_INPUT Start, StopNow, AckStop : BOOL; END_VAR
VAR_OUTPUT RunReq, Stopped : BOOL; END_VAR
IF StopNow THEN
    RunReq := FALSE; Stopped := TRUE;
ELSIF AckStop THEN
    RunReq := FALSE; Stopped := FALSE;
ELSIF Start AND NOT Stopped THEN
    RunReq := TRUE;
END_IF;
END_FUNCTION_BLOCK
```

### PLC-10-042 — 제어 정지 (Controlled Stop)

#### 핵심 개념

운전에서 정지로 이동할 때 제어된 감속 요청을 유지하고 정지 피드백을 기다린다. 감속 중에는 새 운전 요청을 받지 않는다.

#### 예제로 이해하기

10은 운전, 20은 감속, 90은 정지 확인 상태다. StopCmd는 10에서 감속으로 이동시킨다. Standstill을 받아야 90이 된다.

![정지 명령, 감속 요청, 정지 확인은 서로 다른 시점에 발생할 수 있다.](figures/controlled-stop.svg)

**그림 8.** 정지 명령, 감속 요청, 정지 확인은 서로 다른 시점에 발생할 수 있다.

**따라 해 보기.** StopCmd 호출에서 RunReq=0, RampReq=1이다. Standstill을 다음 호출에 읽으면 RampReq=0, Stopped=1이다.

#### LD 회로

![LD 042 제어 정지의 회로](figures/ld-042.svg)

**LD 042.** N1은 FbSeq042의 Demo 인스턴스를 매 스캔 호출한다.

**ST 인스턴스.** `Demo : FbSeq042`

<!-- 다음 페이지 -->
#### ST와 스캔 결과

```iecst
FUNCTION_BLOCK FbSeq042
VAR_INPUT Start, StopCmd, Standstill, Reset : BOOL; END_VAR
VAR_OUTPUT Phase : INT := 0; RunReq, RampReq, Stopped : BOOL; END_VAR
CASE Phase OF
    0: IF Start AND NOT StopCmd THEN Phase := 10; END_IF;
    10: IF StopCmd THEN Phase := 20; END_IF;
    20: IF Standstill THEN Phase := 90; END_IF;
    90: IF Reset AND Standstill THEN Phase := 0; END_IF;
END_CASE;
RunReq := Phase = 10;
RampReq := Phase = 20;
Stopped := Phase = 90;
END_FUNCTION_BLOCK
```

## 7. 레시피, 명령, 표준 모델

### PLC-10-043 — 레시피 기반 시퀀스 (Recipe-driven Sequence)

#### 핵심 개념

단계 번호 목록을 레시피로 받으면 순서가 다른 제품을 같은 실행기로 다룰 수 있다. 시작 때 활성 목록을 검사하고 작업 배열에 복사한다.

#### 예제로 이해하기

Plan[0..2]에는 10·20·30 중 필요한 번호를 담는다. Count는 사용할 앞쪽 원소 수다. 유효한 레시피를 시작하면 이번 실행에서 사용할 목록은 Snapshot에 고정된다.

**따라 해 보기.** Plan=[20, 10, 30], Count=2이면 Action은 20, 10 순이다. 완료 펄스는 활성 작업의 결과를 한 스캔만 준다. Count=0이면 Valid=0이다.

#### LD 회로

![LD 043 레시피 기반 시퀀스의 회로](figures/ld-043.svg)

**LD 043.** N1은 FbSeq043의 Demo 인스턴스를 매 스캔 호출한다.

**ST 인스턴스.** `Demo : FbSeq043`

<!-- 다음 페이지 -->
#### ST와 스캔 결과

```iecst
FUNCTION_BLOCK FbSeq043
VAR_INPUT Start, ActionDone, Reset : BOOL; Plan : ARRAY[0..2] OF INT;
    Count : INT; END_VAR
VAR_OUTPUT Busy, Done, Valid : BOOL; Action : INT; END_VAR
VAR Snapshot : ARRAY[0..2] OF INT; I, Code, Index, Length : INT; END_VAR
Done := FALSE;
IF Reset THEN Busy := FALSE; Valid := FALSE; Action := 0; RETURN; END_IF;
IF Busy THEN
    IF ActionDone THEN
        Index := Index + 1;
        IF Index = Length THEN
            Busy := FALSE; Done := TRUE; Action := 0;
        ELSE
            Action := Snapshot[Index];
        END_IF;
    END_IF;
ELSIF Start THEN
    Valid := (Count >= 1) AND (Count <= 3);
    IF NOT Valid THEN RETURN; END_IF;
    FOR I := 0 TO Count - 1 DO
        Code := Plan[I];
        IF (Code <> 10) AND (Code <> 20) AND (Code <> 30) THEN
            Valid := FALSE;
            RETURN;
        END_IF;
        Snapshot[I] := Code;
    END_FOR;
    Index := 0; Length := Count; Action := Snapshot[0];
    Busy := TRUE;
END_IF;
END_FUNCTION_BLOCK
```

### PLC-10-044 — 이벤트 기반 시퀀스 (Event-driven Sequence)

#### 핵심 개념

신호 수준을 계속 읽기보다 사건이 들어온 호출에만 전이한다. 이벤트 번호와 현재 상태가 맞아야 소비한다.

#### 예제로 이해하기

EventId=1은 작업 접수, 2는 처리 완료, 3은 결과 회수다. NewEvent가 참일 때만 EventId를 읽고, 전이가 선택되면 Consumed를 켠다.

**따라 해 보기.** 대기 0에서 이벤트 2는 Consumed=0이다. 이후 1, 2, 3을 각각 NewEvent와 함께 주면 상태가 10, 20, 0으로 이어진다.

#### LD·ST 실습

![LD 044 이벤트 기반 시퀀스의 회로](figures/ld-044.svg)

**LD 044.** N1은 FbSeq044의 Demo 인스턴스를 매 스캔 호출한다.

**ST 인스턴스.** `Demo : FbSeq044`

**ST 예제**

```iecst
FUNCTION_BLOCK FbSeq044
VAR_INPUT NewEvent : BOOL; EventId : INT; END_VAR
VAR_OUTPUT Phase : INT := 0; Consumed : BOOL; END_VAR
Consumed := FALSE;
IF NOT NewEvent THEN RETURN; END_IF;
CASE Phase OF
    0: IF EventId = 1 THEN Phase := 10; Consumed := TRUE; END_IF;
    10: IF EventId = 2 THEN Phase := 20; Consumed := TRUE; END_IF;
    20: IF EventId = 3 THEN Phase := 0; Consumed := TRUE; END_IF;
END_CASE;
END_FUNCTION_BLOCK
```

### PLC-10-045 — 명령 기반 시퀀스 (Command-driven Sequence)

#### 핵심 개념

호출자는 명령 번호와 유효 신호를 주고 실행기는 수락 또는 거절을 응답한다. 유효 신호를 유지해도 같은 요청에 한 번만 응답한다.

#### 예제로 이해하기

Cmd=1은 대기 중 허가가 있을 때 실행을 시작한다. Cmd=2는 실행을 해제한다. ValidCmd를 한 스캔 내리면 다음 명령을 받을 수 있다.

**따라 해 보기.** ValidCmd와 Cmd=1을 여러 번 유지하면 첫 호출에만 Accepted 또는 Rejected가 참이다. 허가가 생긴 뒤 다시 제출하려면 ValidCmd부터 내린다.

#### LD 회로

![LD 045 명령 기반 시퀀스의 회로](figures/ld-045.svg)

**LD 045.** N1은 FbSeq045의 Demo 인스턴스를 매 스캔 호출한다.

**ST 인스턴스.** `Demo : FbSeq045`

<!-- 다음 페이지 -->
#### ST와 스캔 결과

```iecst
FUNCTION_BLOCK FbSeq045
VAR_INPUT ValidCmd, Permit : BOOL; Cmd : INT; END_VAR
VAR_OUTPUT Running, Accepted, Rejected : BOOL; END_VAR
VAR Handled : BOOL; END_VAR
Accepted := FALSE;
Rejected := FALSE;
IF NOT ValidCmd THEN
    Handled := FALSE;
ELSIF NOT Handled THEN
    Handled := TRUE;
    IF (Cmd = 1) AND Permit AND NOT Running THEN
        Running := TRUE; Accepted := TRUE;
    ELSIF Cmd = 2 THEN
        Running := FALSE; Accepted := TRUE;
    ELSE
        Rejected := TRUE;
    END_IF;
END_IF;
END_FUNCTION_BLOCK
```

### PLC-10-046 — PackML 상태 모델 (PackML State Model)

#### 핵심 개념

PackML은 장비 간에 일관된 상태 이름과 명령 의미를 제공한다. 아래 예제는 Stopped, Resetting, Idle, Starting, Execute, Stopping의 여섯 상태를 실습한다.

#### 예제로 이해하기

Phase의 0·10·20·30·40·50은 이 실습 안에서만 쓰는 번호다. ResetCmd 후 ResetDone, StartCmd 후 StartDone을 받아 Execute에 진입한다.

![실습에서 쓰는 PackML 상태 이름과 주요 명령·완료 경로.](figures/packml-subset.svg)

**그림 9.** 실습에서 쓰는 PackML 상태 이름과 주요 명령·완료 경로.

**따라 해 보기.** Execute에서 StopCmd는 Stopping으로 이동한다. 그 호출에 StopDone이 이미 참이어도 Stopped는 다음 호출에만 확인한다.

#### LD 회로

![LD 046 PackML 상태 모델의 회로](figures/ld-046.svg)

**LD 046.** N1은 FbSeq046의 Demo 인스턴스를 매 스캔 호출한다.

**ST 인스턴스.** `Demo : FbSeq046`

<!-- 다음 페이지 -->
#### ST와 스캔 결과

```iecst
FUNCTION_BLOCK FbSeq046
VAR_INPUT ResetCmd, ResetDone, StartCmd, StartDone, StopCmd, StopDone : BOOL;
    END_VAR
VAR_OUTPUT Phase : INT := 0; InExecute : BOOL; END_VAR
IF StopCmd AND (Phase >= 10) AND (Phase <= 40) THEN
    Phase := 50;
ELSE
    CASE Phase OF
        0: IF ResetCmd AND NOT StopCmd THEN Phase := 10; END_IF;
        10: IF ResetDone THEN Phase := 20; END_IF;
        20: IF StartCmd THEN Phase := 30; END_IF;
        30: IF StartDone THEN Phase := 40; END_IF;
        50: IF StopDone THEN Phase := 0; END_IF;
    END_CASE;
END_IF;
InExecute := Phase = 40;
END_FUNCTION_BLOCK
```

### PLC-10-047 — ISA-88 상태와 절차 모델 (ISA-88 State and Procedural Model)

#### 핵심 개념

ISA-88의 절차 모델은 절차, 단위 절차, 운전, 단계로 작업을 나눈다. 상위 절차는 작업 순서를 정하고 장비 쪽은 구체적인 단계 동작을 제공한다.

#### 예제로 이해하기

단위 절차 하나에 충전과 혼합 운전(Operation)을 둔다. 각 운전은 장비 단계(Phase) 하나의 완료를 기다린다. Phase=10에서는 FillDone, 20에서는 MixDone을 읽는다.

**따라 해 보기.** BeginBatch·FillDone·MixDone이 동시에 참이어도 첫 호출은 충전 10이다. 같은 호출에 StopBatch를 받으면 정지 대기 90을 선택한다.

#### LD 회로

![LD 047 ISA-88 상태와 절차 모델의 회로](figures/ld-047.svg)

**LD 047.** N1은 FbSeq047의 Demo 인스턴스를 매 스캔 호출한다.

**ST 인스턴스.** `Demo : FbSeq047`

<!-- 다음 페이지 -->
#### ST와 스캔 결과

```iecst
FUNCTION_BLOCK FbSeq047
VAR_INPUT BeginBatch, FillDone, MixDone, StopBatch, Clear : BOOL; END_VAR
VAR_OUTPUT Phase : INT := 0; FillReq, MixReq : BOOL; END_VAR
IF StopBatch THEN
    Phase := 90;
ELSIF Clear THEN
    Phase := 0;
ELSE
    CASE Phase OF
        0: IF BeginBatch THEN Phase := 10; END_IF;
        10: IF FillDone THEN Phase := 20; END_IF;
        20: IF MixDone THEN Phase := 30; END_IF;
    END_CASE;
END_IF;
FillReq := Phase = 10;
MixReq := Phase = 20;
END_FUNCTION_BLOCK
```

### PLC-10-048 — SFC·GRAFCET 직렬 패턴 (SFC / GRAFCET Design Pattern)

#### 핵심 개념

단계는 작업을 담고, 단계 사이의 전이는 조건을 담는다. SFC나 GRAFCET을 읽을 때 현재 활성 단계와 그 단계에서 나가는 전이 조건을 구분한다.

#### 예제로 이해하기

이 실습은 대기, 준비, 완료가 이어지는 직렬 경로다. 대기에서 Start, 준비에서 Prepared, 완료에서 Ack가 참이면 다음 단계가 활성화된다.

![직렬 단계의 상태와 그 사이에서 평가하는 전이 조건.](figures/sfc-series.svg)

**그림 10.** 직렬 단계의 상태와 그 사이에서 평가하는 전이 조건.

**따라 해 보기.** Start·Prepared·Ack가 모두 참인 경우 세 번 호출하면 Preparing, Finished, Idle 순이다. 동시 분기나 전이의 실행 규칙은 사용하는 표준과 개발 도구에서 확인한다.

#### LD 회로

![LD 048 SFC·GRAFCET 직렬 패턴의 회로](figures/ld-048.svg)

**LD 048.** N1은 FbSeq048의 Demo 인스턴스를 매 스캔 호출한다.

**ST 인스턴스.** `Demo : FbSeq048`

<!-- 다음 페이지 -->
#### ST와 스캔 결과

```iecst
FUNCTION_BLOCK FbSeq048
VAR_INPUT Start, Prepared, Ack : BOOL; END_VAR
VAR_OUTPUT Idle, Preparing, Finished : BOOL; END_VAR
VAR ActivePhase : INT := 0; END_VAR
CASE ActivePhase OF
    0: IF Start THEN ActivePhase := 10; END_IF;
    10: IF Prepared THEN ActivePhase := 20; END_IF;
    20: IF Ack THEN ActivePhase := 0; END_IF;
END_CASE;
Idle := ActivePhase = 0;
Preparing := ActivePhase = 10;
Finished := ActivePhase = 20;
END_FUNCTION_BLOCK
```

## 제조사 문서 확인 지점

| 플랫폼 | 확인할 항목 |
| :-- | :-- |
| Schneider Electric Control Expert | MAST·FAST 태스크, DFB 인스턴스, SFC 섹션과 TON의 호출 방식 |
| Siemens SIMATIC STEP 7 | 순환 태스크, FB 인스턴스 데이터 및 초기값, GRAPH의 전이 실행 |
| Rockwell Studio 5000 | 태스크와 루틴의 호출 순서, SFC 액션과 완료, 타이머 상태 |
| CODESYS | CASE·SFC 동작, VAR_INPUT 배열 전달, 인스턴스 초기화와 TON 해상도 |

같은 스캔에 Start와 완료가 들어오는 경우, Abort와 Reset이 동시에 들어오는 경우, 이전 완료가 남은 상태에서 새 요청을 받는 경우를 따로 시험한다. 물리 I/O에서는 센서 반응 및 출력 갱신이 프로그램 호출과 서로 다른 시점에 발생할 수 있다.

- IEC 61131-3, *Programmable controllers — Part 3: Programming languages*.
- IEC 60848, *GRAFCET specification language for sequential function charts*.
- ANSI/ISA-88.00.01, *Batch Control Part 1: Models and Terminology*.
- ANSI/ISA-TR88.00.02, *Machine and Unit States*.
- Schneider Electric, *EcoStruxure Control Expert — Program Languages and Structure*, 35006144.
