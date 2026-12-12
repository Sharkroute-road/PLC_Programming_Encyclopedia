# PART 11. 인터록, 고장 및 상태 감시

검사대에서 제품이 멈췄다. 이송 요청은 켜져 있지만 준비 신호가 꺼져 있다. 잠시 뒤 화면에는 여러 경보가 뜬다. 운전을 막은 조건, 가장 먼저 관측한 변화, 지금도 남아 있는 이상을 구분해 보자.

## 이 파트에서 배우는 것

앞부분에서는 운전을 시작할 조건과 운전 중에도 지켜야 할 조건을 나눈다. 이어서 한 번의 고장이 여러 알람으로 번질 때 어떤 정보를 보존할지 살핀다. 뒷부분에서는 명령과 실제 응답을 시간축에 나란히 놓고 복구 가능 여부를 판단한다.

각 ST 함수 블록은 독립된 실습이다. LD는 위에서 아래로 실행한다. 접점 회로와 ST가 함께 있으면 둘 중 하나를 시험한다. 블록 그림은 같은 이름의 입력을 연결하고 아래쪽 청록색 출력을 읽는 방식이다. 예를 들어 001은 Demo(Start := Start, Ready := Ready, Stock := Stock)을 호출하고 Demo.Accept를 읽는다.

새 인스턴스를 100 ms마다 한 번 호출한다. 별도 지정이 없는 수치와 비트는 0에서 시작하고 내부 변수와 출력은 스캔 사이에 유지된다. 펄스는 한 스캔 동안만 참이다. TON은 입력이 처음 참인 시각부터 시간을 재며 거짓이면 초기화된다. 예시 시간은 실습용이다.

모든 출력은 모의 검사대의 논리 신호다. 인명 보호용 안전 기능은 별도 안전 설계와 검증이 필요하다. 스캔 결과는 참조 모델로 확인했으며 제조사 도구 컴파일과 실제 PLC 실행은 수행하지 않았다.

## 1. 운전 허가와 인터록

### PLC-11-001 — 시작 허가 조건 (Permissive Logic)

#### 핵심 개념

시작 버튼을 눌러도 자재가 없으면 검사를 시작할 수 없다. 이처럼 시작 요청을 받아들일 때 필요한 조건을 퍼미시브라고 한다.

#### 예제로 이해하기

Start는 한 스캔 펄스다. 검사 준비 Ready와 자재 감지 Stock이 모두 참인 순간에만 Accept를 보낸다. 이후의 운전 상태는 별도 순서 제어기가 기억한다.

![같은 요청, 다른 시작 조건](figures/scan-001.svg)

**그림 1.** 같은 요청, 다른 시작 조건

#### LD 회로

![LD 001 시작 허가 조건의 회로](figures/ld-001.svg)

**LD 001.** 세 접점이 모두 닫혀야 요청이 통과한다.

ST 실습에서는 `Demo : FbMon001`를 선언한다. 호출 후 출력은 Demo의 해당 필드에서 읽는다.

<!-- 다음 페이지 -->
#### ST와 스캔 결과

```iecst
FUNCTION_BLOCK FbMon001
VAR_INPUT Start, Ready, Stock : BOOL; END_VAR
VAR_OUTPUT Accept : BOOL; END_VAR
Accept := Start AND Ready AND Stock;
END_FUNCTION_BLOCK
```

**따라 해 보기.** Stock을 켜 둔다. 준비 전에 한 번 누르고 준비 후에 다시 누르면 두 번째 요청만 통과한다.

**기억할 점.** Start 대신 손으로 누르는 버튼의 현재 값을 계속 연결하면 어떻게 될까? 버튼을 누른 채로 준비가 끝나면 새로 누르지 않아도 Accept가 켜진다. 한 번 누른 사건만 전달하려면 PART 3의 상승 에지 검출을 사용한다.

### PLC-11-002 — 운전 중 인터록 (Interlock Logic)

#### 핵심 개념

이송을 시작한 뒤에도 상자가 걸리면 이송 허가를 거둬야 한다. 계속 지켜야 하는 조건은 운전 중 매 스캔 검사한다.

#### 예제로 이해하기

Request는 유지되는 이송 요청이다. 막힘 감지 Jam이 참이 되는 순간 Allow가 꺼진다. 요청이 남으면 막힘 해소와 함께 다시 켜지는 회로다.

**따라 해 보기.** Request를 유지하고 Jam을 0→1→0으로 바꾼다. Allow는 1→0→1이다. 자동 재개를 금지하려면 041의 복구 허가와 새 시작 절차를 추가한다.

#### LD·ST 실습

![LD 002 운전 중 인터록의 회로](figures/ld-002.svg)

**LD 002.** 막힘 신호가 참이면 부접점이 열린다.

ST 실습에서는 `Demo : FbMon002`를 선언한다. 호출 후 출력은 Demo의 해당 필드에서 읽는다.

**ST 예제**

```iecst
FUNCTION_BLOCK FbMon002
VAR_INPUT Request, Jam : BOOL; END_VAR
VAR_OUTPUT Allow : BOOL; END_VAR
Allow := Request AND NOT Jam;
END_FUNCTION_BLOCK
```

### PLC-11-003 — 상호 인터록 (Mutual Interlock)

#### 핵심 개념

분류대가 한 번에 한 방향만 선택해야 한다면 반대 요청이 없는지 함께 확인한다. 양쪽이 함께 들어오면 결정을 보류하는 정책이다.

#### 예제로 이해하기

왼쪽과 오른쪽 모두 상대편 요청을 검사한다. 앞에서 계산한 출력을 뒤에서 읽지 않으므로 네트워크 순서가 승자를 결정하지 않는다.

**따라 해 보기.** 두 요청을 모두 켜면 출력은 둘 다 0이다. 왼쪽만 끄면 GoRight가 1이 된다.

#### LD·ST 실습

![LD 003 상호 인터록의 회로](figures/ld-003.svg)

**LD 003.** 양쪽 모두 상대 요청을 부접점으로 확인한다.

ST 실습에서는 `Demo : FbMon003`를 선언한다. 호출 후 출력은 Demo의 해당 필드에서 읽는다.

**ST 예제**

```iecst
FUNCTION_BLOCK FbMon003
VAR_INPUT LeftReq, RightReq : BOOL; END_VAR
VAR_OUTPUT GoLeft, GoRight : BOOL; END_VAR
GoLeft := LeftReq AND NOT RightReq;
GoRight := RightReq AND NOT LeftReq;
END_FUNCTION_BLOCK
```

### PLC-11-004 — 교차 인터록 (Cross Interlock)

#### 핵심 개념

요청이 끝나도 장치가 공유 구간에서 빠져나오기까지는 시간이 걸린다. 다른 쪽의 실제 점유 신호를 교차해서 확인한다.

#### 예제로 이해하기

A가 진입하려면 B의 요청도 점유도 없어야 한다. B도 반대로 확인한다. 두 요청이 겹치면 모두 보류한다. 여기서는 점유값이 최신이라고 가정한다.

**따라 해 보기.** ReqA만 켜고 BusyB를 한 스캔 더 유지한다. GrantA가 켜지는 시점은 BusyB가 꺼진 스캔이다.

#### LD·ST 실습

![LD 004 교차 인터록의 회로](figures/ld-004.svg)

**LD 004.** 상대 장치의 실제 사용 신호도 확인한다.

ST 실습에서는 `Demo : FbMon004`를 선언한다. 호출 후 출력은 Demo의 해당 필드에서 읽는다.

**ST 예제**

```iecst
FUNCTION_BLOCK FbMon004
VAR_INPUT ReqA, ReqB, BusyA, BusyB : BOOL; END_VAR
VAR_OUTPUT GrantA, GrantB : BOOL; END_VAR
GrantA := ReqA AND NOT ReqB AND NOT BusyB;
GrantB := ReqB AND NOT ReqA AND NOT BusyA;
END_FUNCTION_BLOCK
```

### PLC-11-005 — 구역별 인터록 (Zone Interlock)

#### 핵심 개념

컨베이어 인계 지점에서는 다음 구역이 비었다는 정보가 필요하다. 통신이 끊기면 마지막으로 읽은 빈 구역 표시가 그대로 남을 수 있다.

#### 예제로 이해하기

제품이 출구에 있고 수신 구역이 비어 있으며 정보가 유효할 때만 인계를 허용한다. 여러 송신기가 한 구역을 쓴다면 예약도 필요하다.

**따라 해 보기.** AtExit와 FreeZone을 켠 채 LinkOK를 끈다. 빈 구역 표시가 남아 있어도 Transfer는 0이다.

#### LD·ST 실습

![LD 005 구역별 인터록의 회로](figures/ld-005.svg)

**LD 005.** 인계 구역의 세 조건을 직렬로 읽는다.

ST 실습에서는 `Demo : FbMon005`를 선언한다. 호출 후 출력은 Demo의 해당 필드에서 읽는다.

**ST 예제**

```iecst
FUNCTION_BLOCK FbMon005
VAR_INPUT AtExit, FreeZone, LinkOK : BOOL; END_VAR
VAR_OUTPUT Transfer : BOOL; END_VAR
Transfer := AtExit AND FreeZone AND LinkOK;
END_FUNCTION_BLOCK
```

### PLC-11-006 — 우선순위 인터록 (Priority Interlock)

#### 핵심 개념

두 검사 요청을 동시에 받았을 때 하나를 먼저 처리하도록 순서를 정할 수 있다. 여기서는 비어 있는 검사대가 다음 작업을 고르는 순간을 본다.

#### 예제로 이해하기

A에 먼저 선택권을 준다. B는 A 요청이 없을 때만 선택된다. 실행 중인 작업은 별도 상태 변수에 저장해야 도중에 선택이 바뀌지 않는다.

**따라 해 보기.** 둘 다 켜면 A만 선택된다. A가 계속 요청하면 B가 계속 기다린다. 대기 시간을 제한하려면 순번을 바꾸는 정책을 검토한다.

#### LD·ST 실습

![LD 006 우선순위 인터록의 회로](figures/ld-006.svg)

**LD 006.** 두 번째 줄에만 A의 부접점이 있다.

ST 실습에서는 `Demo : FbMon006`를 선언한다. 호출 후 출력은 Demo의 해당 필드에서 읽는다.

**ST 예제**

```iecst
FUNCTION_BLOCK FbMon006
VAR_INPUT ReqA, ReqB : BOOL; END_VAR
VAR_OUTPUT GrantA, GrantB : BOOL; END_VAR
GrantA := ReqA;
GrantB := ReqB AND NOT ReqA;
END_FUNCTION_BLOCK
```

### PLC-11-007 — 조건에 따른 인터록 마스크 (Dynamic Interlock Mask)

#### 핵심 개념

제품에 따라 라벨 부착 공정을 쓰기도 하고 생략하기도 한다. 어떤 검사 결과를 허가 계산에 포함할지 레시피로 결정한다.

#### 예제로 이해하기

공통 준비 조건 BaseOK는 항상 검사한다. 작업 시작 전에 확정한 UseLabel이 참인 제품만 LabelOK가 필요하다. 적용 범위는 품질 검사 옵션에 한정한다.

**따라 해 보기.** BaseOK=1, LabelOK=0에서 UseLabel을 0과 1로 각각 시험하면 Permit은 1과 0이다. BaseOK=0이면 두 경우 모두 0이다.

#### LD·ST 실습

![LD 007 조건에 따른 인터록 마스크의 회로](figures/ld-007.svg)

**LD 007.** 공통 조건은 직렬로, 라벨 검사 조건은 병렬로 놓는다.

ST 실습에서는 `Demo : FbMon007`를 선언한다. 호출 후 출력은 Demo의 해당 필드에서 읽는다.

**ST 예제**

```iecst
FUNCTION_BLOCK FbMon007
VAR_INPUT BaseOK, UseLabel, LabelOK : BOOL; END_VAR
VAR_OUTPUT Permit : BOOL; END_VAR
Permit := BaseOK AND (NOT UseLabel OR LabelOK);
END_FUNCTION_BLOCK
```

### PLC-11-008 — 공통 인터록 (Global Interlock)

#### 핵심 개념

한 공급 장치가 여러 검사대에 자재를 나눠 주는 경우 공급 상태 하나가 여러 요청에 영향을 준다.

#### 예제로 이해하기

공급 가능 여부를 한 곳에서 계산한 뒤 A와 B가 같은 값을 읽는다. 화면에서도 공통 원인을 따로 보여 주면 두 검사대를 각각 조사하는 시간을 줄일 수 있다.

**따라 해 보기.** 두 요청을 켜고 SupplyOK를 1에서 0으로 바꾸면 같은 호출에서 두 허가가 함께 꺼진다.

#### LD·ST 실습

![LD 008 공통 인터록의 회로](figures/ld-008.svg)

**LD 008.** 서로 다른 요청이 같은 공급 조건을 공유한다.

ST 실습에서는 `Demo : FbMon008`를 선언한다. 호출 후 출력은 Demo의 해당 필드에서 읽는다.

**ST 예제**

```iecst
FUNCTION_BLOCK FbMon008
VAR_INPUT SupplyOK, ReqA, ReqB : BOOL; END_VAR
VAR_OUTPUT AllowA, AllowB : BOOL; END_VAR
AllowA := SupplyOK AND ReqA;
AllowB := SupplyOK AND ReqB;
END_FUNCTION_BLOCK
```

### PLC-11-009 — 개별 인터록 (Local Interlock)

#### 핵심 개념

독립된 두 포장대 중 한 곳만 막혔다면 그곳의 조건을 개별적으로 처리한다. 두 곳이 공유하는 조건도 빠뜨리지 않는다.

#### 예제로 이해하기

CommonOK는 두 포장대에 모두 필요하다. JamA는 A에만, JamB는 B에만 적용한다. 한쪽 정지가 다른 쪽에 영향을 주는 구조라면 구역 간 조건을 추가한다.

**따라 해 보기.** 공통 조건이 참일 때 JamA만 켜면 A=0, B=1이다. 이어서 CommonOK를 끄면 둘 다 0이다.

#### LD·ST 실습

![LD 009 개별 인터록의 회로](figures/ld-009.svg)

**LD 009.** A의 막힘 접점은 B의 경로에 없다.

ST 실습에서는 `Demo : FbMon009`를 선언한다. 호출 후 출력은 Demo의 해당 필드에서 읽는다.

**ST 예제**

```iecst
FUNCTION_BLOCK FbMon009
VAR_INPUT CommonOK, JamA, JamB : BOOL; END_VAR
VAR_OUTPUT AllowA, AllowB : BOOL; END_VAR
AllowA := CommonOK AND NOT JamA;
AllowB := CommonOK AND NOT JamB;
END_FUNCTION_BLOCK
```

## 2. 최초 고장과 알람 관리

### PLC-11-010 — 최초 고장 판별 (First-Out Detection)

#### 핵심 개념

공압이 떨어진 뒤 실린더가 늦어지면 화면에 두 경보가 남는다. 먼저 관측한 항목을 고정해 두면 조사할 출발점을 찾기 쉽다.

#### 예제로 이해하기

0은 기록 없음, 1은 공압 저하, 2는 지연이다. 처음부터 둘 다 참이면 코드 순서에 따라 1을 선택한다. 스캔 안에서 실제로 무엇이 먼저였는지는 알 수 없다.

![두 원인이 시간차를 두고 발생할 때](figures/scan-010.svg)

**그림 2.** 두 원인이 시간차를 두고 발생할 때

#### LD 회로

![LD 010 최초 고장 판별의 회로](figures/ld-010.svg)

**LD 010.** N1은 FbMon010의 Demo 인스턴스를 매 스캔 호출한다.

ST 실습에서는 `Demo : FbMon010`를 선언한다. 호출 후 출력은 Demo의 해당 필드에서 읽는다.

<!-- 다음 페이지 -->
#### ST와 스캔 결과

```iecst
FUNCTION_BLOCK FbMon010
VAR_INPUT AirLow, Late, Clear : BOOL; END_VAR
VAR_OUTPUT FirstId : INT; END_VAR
IF Clear AND NOT AirLow AND NOT Late THEN
    FirstId := 0;
ELSIF FirstId = 0 THEN
    IF AirLow THEN FirstId := 1;
    ELSIF Late THEN FirstId := 2;
    END_IF;
END_IF;
END_FUNCTION_BLOCK
```

**따라 해 보기.** 지연부터 발생시키고 공압을 낮추면 2가 유지된다. 둘 다 해소된 뒤 Clear 펄스를 보내면 0으로 돌아간다.

**기억할 점.** 같은 입력을 012의 마스크에도 넣어 본다. 공압 저하와 지연이 첫 호출에 함께 들어오면 FirstId는 1이고 마스크는 3이다. 대표 번호와 함께 원인 목록을 보관하면 조사에 도움이 된다.

### PLC-11-011 — 최초 고장 정보 저장 (First Fault Capture)

#### 핵심 개념

고장 번호만으로는 당시 작업을 알기 어렵다. 최초 경보가 들어온 스캔에 제품 번호와 공정 단계를 함께 복사한다.

#### 예제로 이해하기

Code는 0이 정상이고 양수는 고장이다. Saved가 참이 되면 입력값이 바뀌어도 복사본을 덮어쓰지 않는다. Clear는 정상일 때 기록을 무효화한다.

**따라 해 보기.** 제품 72의 단계 3에서 코드 5를 넣는다. 다음 호출에 제품을 73으로 바꿔도 LotAt는 72다. 해제 후에는 Saved를 먼저 읽는다.

#### LD·ST 실습

![LD 011 최초 고장 정보 저장의 회로](figures/ld-011.svg)

**LD 011.** N1은 FbMon011의 Demo 인스턴스를 매 스캔 호출한다.

ST 실습에서는 `Demo : FbMon011`를 선언한다. 호출 후 출력은 Demo의 해당 필드에서 읽는다.

**ST 예제**

```iecst
FUNCTION_BLOCK FbMon011
VAR_INPUT Code, Lot, Phase : INT; Clear : BOOL; END_VAR
VAR_OUTPUT Saved : BOOL; IdAt, LotAt, StepAt : INT; END_VAR
IF NOT Saved AND (Code > 0) THEN
    IdAt := Code;
    LotAt := Lot;
    StepAt := Phase;
    Saved := TRUE;
ELSIF Clear AND (Code = 0) THEN
    Saved := FALSE;
END_IF;
END_FUNCTION_BLOCK
```

### PLC-11-012 — 최초 고장 비트 마스크 (First Fault Bitmask)

#### 핵심 개념

같은 스캔에 관측한 원인을 전부 남기려면 각 원인에 비트 하나씩을 배정한다. 한 번호만 선택하면서 사라지던 정보가 남는다.

#### 예제로 이해하기

비트 0은 공급 부족, 비트 1은 검사 지연이다. 둘 다 켜진 입력은 이진수 11, 즉 십진수 3이다. 이미 묶인 WORD를 통째로 저장한다.

**따라 해 보기.** 입력 마스크를 3→2→0으로 바꾸면 First는 계속 3이다. 0에서 Clear를 주면 기록이 지워진다.

#### LD·ST 실습

![LD 012 최초 고장 비트 마스크의 회로](figures/ld-012.svg)

**LD 012.** N1은 FbMon012의 Demo 인스턴스를 매 스캔 호출한다.

ST 실습에서는 `Demo : FbMon012`를 선언한다. 호출 후 출력은 Demo의 해당 필드에서 읽는다.

**ST 예제**

```iecst
FUNCTION_BLOCK FbMon012
VAR_INPUT ActiveMask : WORD; Clear : BOOL; END_VAR
VAR_OUTPUT First : WORD; END_VAR
IF ActiveMask = WORD#16#0000 THEN
    IF Clear THEN First := WORD#16#0000; END_IF;
ELSIF First = WORD#16#0000 THEN
    First := ActiveMask;
END_IF;
END_FUNCTION_BLOCK
```

### PLC-11-013 — 마지막 고장 검출 (Last Fault Detection)

#### 핵심 개념

가장 최근에 새로 발생한 항목을 찾으려면 이전 스캔과 비교한다. 계속 켜져 있던 신호를 매번 기록하면 새 사건이 가려진다.

#### 예제로 이해하기

A와 B의 이전 값을 따로 저장한다. 동시에 상승하면 B를 대표로 선택한다. 처음 호출할 때 이미 켜진 입력도 발생으로 처리한다.

**따라 해 보기.** A를 켠 뒤 B를 켜면 LastId는 1→2다. B가 꺼져도 2다. A를 끈 다음 다시 켜야 1로 바뀐다.

#### LD·ST 실습

![LD 013 마지막 고장 검출의 회로](figures/ld-013.svg)

**LD 013.** N1은 FbMon013의 Demo 인스턴스를 매 스캔 호출한다.

ST 실습에서는 `Demo : FbMon013`를 선언한다. 호출 후 출력은 Demo의 해당 필드에서 읽는다.

**ST 예제**

```iecst
FUNCTION_BLOCK FbMon013
VAR_INPUT A, B : BOOL; END_VAR
VAR_OUTPUT LastId : INT; END_VAR
VAR PrevA, PrevB : BOOL; END_VAR
IF B AND NOT PrevB THEN
    LastId := 2;
ELSIF A AND NOT PrevA THEN
    LastId := 1;
END_IF;
PrevA := A;
PrevB := B;
END_FUNCTION_BLOCK
```

### PLC-11-014 — 알람 유지 (Alarm Latching)

#### 핵심 개념

센서 이상이 한 스캔 만에 사라지면 화면 갱신 전에 놓치기 쉽다. 발생한 사실을 출력에 기억하면 나중에 확인할 수 있다.

#### 예제로 이해하기

현재 이상이 있거나, 지난 기록이 있고 해제 요청이 없으면 Latched를 켠다. Fault와 Clear가 겹치면 이상을 우선한다.

**따라 해 보기.** Fault를 한 번만 켜고 끈다. Latched는 1이다. 정상 상태에서 Clear를 한 번 주면 0이 된다.

#### LD·ST 실습

![LD 014 알람 유지의 회로](figures/ld-014.svg)

**LD 014.** 이전 코일의 값과 현재 이상을 병렬로 읽는다.

ST 실습에서는 `Demo : FbMon014`를 선언한다. 호출 후 출력은 Demo의 해당 필드에서 읽는다.

**ST 예제**

```iecst
FUNCTION_BLOCK FbMon014
VAR_INPUT Fault, Clear : BOOL; END_VAR
VAR_OUTPUT Latched : BOOL; END_VAR
Latched := Fault OR (Latched AND NOT Clear);
END_FUNCTION_BLOCK
```

### PLC-11-015 — 알람 확인 (Alarm Acknowledgement)

#### 핵심 개념

작업자가 알람을 보았다는 사실과 설비 상태가 정상으로 돌아왔다는 사실은 서로 다른 정보다. 여기서는 현재 활성 알람의 미확인 표시를 관리한다.

#### 예제로 이해하기

새로 발생한 스캔에는 Ack 펄스가 함께 들어와도 미확인으로 둔다. 이후 확인하면 Unseen만 내려가고 원신호 Fault는 유지된다.

![발생과 확인, 복귀와 재발](figures/scan-015.svg)

**그림 3.** 발생과 확인, 복귀와 재발

#### LD 회로

![LD 015 알람 확인의 회로](figures/ld-015.svg)

**LD 015.** N1은 FbMon015의 Demo 인스턴스를 매 스캔 호출한다.

ST 실습에서는 `Demo : FbMon015`를 선언한다. 호출 후 출력은 Demo의 해당 필드에서 읽는다.

<!-- 다음 페이지 -->
#### ST와 스캔 결과

```iecst
FUNCTION_BLOCK FbMon015
VAR_INPUT Fault, Ack : BOOL; END_VAR
VAR_OUTPUT Unseen : BOOL; END_VAR
VAR Prev : BOOL; END_VAR
IF NOT Fault THEN
    Unseen := FALSE;
ELSIF NOT Prev THEN
    Unseen := TRUE;
ELSIF Ack THEN
    Unseen := FALSE;
END_IF;
Prev := Fault;
END_FUNCTION_BLOCK
```

**따라 해 보기.** 발생과 동시에 Ack를 주면 Unseen=1이다. 다음 확인 펄스에서 0이 된다. 복귀 후 다시 발생하면 새로 확인해야 한다.

**기억할 점.** Fault를 한 번만 켰다가 확인하기 전에 끄면 Unseen도 꺼진다. 짧은 이상도 작업자가 볼 때까지 남겨야 하는 화면이라면 014의 유지 기록을 함께 표시한다.

### PLC-11-016 — 알람 리셋 (Alarm Reset)

#### 핵심 개념

이상 신호가 잠깐 사라져도 측정값이 안정되기까지 시간이 걸릴 수 있다. 복귀 조건이 확인된 뒤 들어온 리셋만 받아들인다.

#### 예제로 이해하기

Stable은 정상 상태가 충분히 지속되었다는 별도 판정이다. 기존 기록은 Stable과 Reset 펄스가 함께 들어와야 지워진다.

**따라 해 보기.** Fault를 켰다가 끈다. Stable=0에서 Reset을 누르면 Held=1이다. Stable=1이 된 뒤 다시 누르면 Held=0이다.

#### LD·ST 실습

![LD 016 알람 리셋의 회로](figures/ld-016.svg)

**LD 016.** 복귀 확인이 없으면 기존 기록을 유지한다.

ST 실습에서는 `Demo : FbMon016`를 선언한다. 호출 후 출력은 Demo의 해당 필드에서 읽는다.

**ST 예제**

```iecst
FUNCTION_BLOCK FbMon016
VAR_INPUT Fault, Stable, Reset : BOOL; END_VAR
VAR_OUTPUT Held : BOOL; END_VAR
Held := Fault OR (Held AND (NOT Reset OR NOT Stable));
END_FUNCTION_BLOCK
```

### PLC-11-017 — 알람 그룹화 (Alarm Grouping)

#### 핵심 개념

화면 첫 줄에는 문제가 있는 공정을 표시하고 상세 화면에서는 개별 원인을 보여 줄 수 있다.

#### 예제로 이해하기

상자 걸림과 자재 부족을 공급 그룹 Feed로 묶는다. 그 결과와 인쇄 오류를 다시 묶어 AnyAlarm을 만든다. 원래 입력들은 상세 조회용으로 남긴다.

**따라 해 보기.** Jam과 PrintErr를 함께 켰다가 Jam만 끈다. Feed는 0으로 바뀌지만 AnyAlarm은 1이다.

#### LD·ST 실습

![LD 017 알람 그룹화의 회로](figures/ld-017.svg)

**LD 017.** 두 원인을 묶은 뒤 다음 줄에서 전체를 묶는다.

ST 실습에서는 `Demo : FbMon017`를 선언한다. 호출 후 출력은 Demo의 해당 필드에서 읽는다.

**ST 예제**

```iecst
FUNCTION_BLOCK FbMon017
VAR_INPUT Jam, NoBox, PrintErr : BOOL; END_VAR
VAR_OUTPUT Feed, AnyAlarm : BOOL; END_VAR
Feed := Jam OR NoBox;
AnyAlarm := Feed OR PrintErr;
END_FUNCTION_BLOCK
```

### PLC-11-018 — 운전 상태에 따른 알람 억제 (Alarm Suppression)

#### 핵심 개념

펌프 정지 중에는 유량이 낮아도 자연스럽다. 이런 상태에서 경보를 반복하면 운전 중에 꼭 봐야 할 경보를 찾기 어렵다.

#### 예제로 이해하기

Raw에는 저유량 판정을 계속 남기고 운전 명령이 있을 때만 표시한다. 기동 직후 유량이 올라오는 시간은 별도로 고려한다.

**따라 해 보기.** LowFlow를 켜 두고 RunCmd를 0→1로 바꾼다. Raw는 계속 1이며 Show만 0→1이 된다.

#### LD·ST 실습

![LD 018 운전 상태에 따른 알람 억제의 회로](figures/ld-018.svg)

**LD 018.** 진단 비트와 화면 표시 경로를 나눈다.

ST 실습에서는 `Demo : FbMon018`를 선언한다. 호출 후 출력은 Demo의 해당 필드에서 읽는다.

**ST 예제**

```iecst
FUNCTION_BLOCK FbMon018
VAR_INPUT LowFlow, RunCmd : BOOL; END_VAR
VAR_OUTPUT Raw, Show : BOOL; END_VAR
Raw := LowFlow;
Show := Raw AND RunCmd;
END_FUNCTION_BLOCK
```

### PLC-11-019 — 알람 표시 일시 보류 (Alarm Shelving)

#### 핵심 개념

작업자가 정해진 시간 동안 특정 안내 알람의 표시를 미루는 기능이다. 운전 조건이 자동으로 결정하는 018과 달리 보류 요청이 필요하다.

#### 예제로 이해하기

Shelf 펄스가 들어오면 5초 동안 표시를 미룬다. 보류 중에 다시 눌러도 연장되지 않는다. 취소가 우선이며 타이머가 초기화되기 전에 재등록하지 않는다.

**따라 해 보기.** Fault를 유지하고 0초에 Shelf를 준다. 4.9초에는 Show=0, 5초에는 1이다. 보류 중인 항목과 만료 시간은 화면에 따로 표시한다.

#### LD·ST 실습

![LD 019 알람 표시 일시 보류의 회로](figures/ld-019.svg)

**LD 019.** N1은 FbMon019의 Demo 인스턴스를 매 스캔 호출한다.

ST 실습에서는 `Demo : FbMon019`를 선언한다. 호출 후 출력은 Demo의 해당 필드에서 읽는다.

**ST 예제**

```iecst
FUNCTION_BLOCK FbMon019
VAR_INPUT Fault, Shelf, Cancel : BOOL; END_VAR
VAR_OUTPUT Hidden, Show : BOOL; END_VAR
VAR Delay : TON; END_VAR
IF Cancel THEN
    Hidden := FALSE;
ELSIF Shelf AND NOT Delay.Q THEN
    Hidden := TRUE;
END_IF;
Delay(IN := Hidden, PT := T#5s);
IF Delay.Q THEN Hidden := FALSE; END_IF;
Show := Fault AND NOT Hidden;
END_FUNCTION_BLOCK
```

### PLC-11-020 — 알람 폭주 감지 (Alarm Flood Detection)

#### 핵심 개념

짧은 시간에 새 경보가 몰리면 개별 알람 외에 발생 빈도도 보여 준다. 계속 켜진 알람 수와 새로 발생한 건수는 다르다.

#### 예제로 이해하기

10회 호출을 한 구간으로 삼아 세 건부터 Flood를 켠다. Event는 호출당 최대 한 건의 발생 펄스다. 여러 건이 한꺼번에 들어오면 건수 입력으로 확장한다.

![고정 구간 경계의 영향](figures/scan-020.svg)

**그림 4.** 고정 구간 경계의 영향

#### LD 회로

![LD 020 알람 폭주 감지의 회로](figures/ld-020.svg)

**LD 020.** N1은 FbMon020의 Demo 인스턴스를 매 스캔 호출한다.

ST 실습에서는 `Demo : FbMon020`를 선언한다. 호출 후 출력은 Demo의 해당 필드에서 읽는다.

<!-- 다음 페이지 -->
#### ST와 스캔 결과

```iecst
FUNCTION_BLOCK FbMon020
VAR_INPUT Event : BOOL; END_VAR
VAR_OUTPUT Hits : INT; Flood : BOOL; END_VAR
VAR Samples : INT; END_VAR
IF Samples = 10 THEN
    Samples := 0;
    Hits := 0;
END_IF;
Samples := Samples + 1;
IF Event THEN Hits := Hits + 1; END_IF;
Flood := Hits >= 3;
END_FUNCTION_BLOCK
```

**따라 해 보기.** 첫 세 호출에 각각 한 건을 주면 세 번째부터 열 번째까지 Flood가 켜진다. 열한 번째에 새 구간을 시작한다. 그림처럼 경계를 걸치는 폭주는 놓칠 수 있다.

**기억할 점.** 시험 기록에 호출 번호를 적고 8, 9, 11회에 입력하던 사건을 7, 8, 9회로 옮겨 본다. 발생 건수는 같지만 두 번째 시험에서는 9회에 경보가 생긴다. 경계에 민감하면 최근 10회만 담는 순환 배열이 유리하다.

### PLC-11-021 — 알람 우선순위 (Alarm Priority)

#### 핵심 개념

화면 상단에 어떤 알람을 먼저 보여 줄지 정한다. 대응할 시간이 얼마나 남았는지, 늦으면 어떤 영향이 생기는지 함께 검토한다.

#### 예제로 이해하기

실습에서는 검사 정지 3, 자재 부족 2, 정비 안내 1로 정한다. 가장 높은 등급만 대표 표시하고 나머지 원인 비트는 상세 화면에 남긴다.

**따라 해 보기.** 세 신호가 모두 참이면 Rank=3이다. StopFault를 끄면 2, Shortage까지 끄면 1로 바뀐다.

#### LD·ST 실습

![LD 021 알람 우선순위의 회로](figures/ld-021.svg)

**LD 021.** N1은 FbMon021의 Demo 인스턴스를 매 스캔 호출한다.

ST 실습에서는 `Demo : FbMon021`를 선언한다. 호출 후 출력은 Demo의 해당 필드에서 읽는다.

**ST 예제**

```iecst
FUNCTION_BLOCK FbMon021
VAR_INPUT StopFault, Shortage, Notice : BOOL; END_VAR
VAR_OUTPUT Rank : INT; END_VAR
IF StopFault THEN Rank := 3;
ELSIF Shortage THEN Rank := 2;
ELSIF Notice THEN Rank := 1;
ELSE Rank := 0;
END_IF;
END_FUNCTION_BLOCK
```

## 3. 원인 추적과 사건 기록

### PLC-11-022 — 연쇄 고장 구분 (Fault Cascading)

#### 핵심 개념

공압 부족 하나로 여러 실린더가 늦어질 수 있다. 공급 계통의 이상이 함께 있는지 표시하면 하위 장치부터 분해하는 일을 줄일 수 있다.

#### 예제로 이해하기

지연 Slow와 저압 AirLow가 동시에 보이면 Related로 분류한다. 이 분류만으로 공압이 실제 원인이라고 확정할 수는 없다.

**따라 해 보기.** 두 신호를 켠 뒤 저압만 해소한다. 지연이 남아 있다면 Related=0, Separate=1이 되어 개별 점검 대상으로 바뀐다.

#### LD·ST 실습

![LD 022 연쇄 고장 구분의 회로](figures/ld-022.svg)

**LD 022.** 공급과 하위 증상을 함께 읽어 별도 표시한다.

ST 실습에서는 `Demo : FbMon022`를 선언한다. 호출 후 출력은 Demo의 해당 필드에서 읽는다.

**ST 예제**

```iecst
FUNCTION_BLOCK FbMon022
VAR_INPUT AirLow, Slow : BOOL; END_VAR
VAR_OUTPUT Related, Separate : BOOL; END_VAR
Related := AirLow AND Slow;
Separate := NOT AirLow AND Slow;
END_FUNCTION_BLOCK
```

### PLC-11-023 — 근본 원인 후보 찾기 (Root Cause Detection)

#### 핵심 개념

두 이상이 함께 보일 때 선후 관계를 더 살펴본다. 예를 들어 이송 지연보다 먼저 공급 저하가 관측됐다면 공급 계통을 먼저 조사할 근거가 생긴다.

#### 예제로 이해하기

같은 작업 건에서 각각 처음 관측한 스캔 번호를 입력한다. 0은 미발생이다. 결과 1은 공급 선행, 2는 지연 선행, 3은 순서 미상이다.

**따라 해 보기.** SupplyAt=8, DelayAt=11이면 1이다. 둘 다 11이면 3이다. 한 건만 있으면 비교를 보류한다. 작업마다 번호를 새로 수집한다.

#### LD·ST 실습

![LD 023 근본 원인 후보 찾기의 회로](figures/ld-023.svg)

**LD 023.** N1은 FbMon023의 Demo 인스턴스를 매 스캔 호출한다.

ST 실습에서는 `Demo : FbMon023`를 선언한다. 호출 후 출력은 Demo의 해당 필드에서 읽는다.

**ST 예제**

```iecst
FUNCTION_BLOCK FbMon023
VAR_INPUT SupplyAt, DelayAt : INT; END_VAR
VAR_OUTPUT Candidate : INT; END_VAR
Candidate := 0;
IF (SupplyAt > 0) AND (DelayAt > 0) THEN
    IF SupplyAt < DelayAt THEN Candidate := 1;
    ELSIF DelayAt < SupplyAt THEN Candidate := 2;
    ELSE Candidate := 3;
    END_IF;
END_IF;
END_FUNCTION_BLOCK
```

### PLC-11-024 — 고장 순간의 상태 저장 (Fault Snapshot)

#### 핵심 개념

이상이 사라진 뒤 화면에 표시되는 전류와 속도는 문제가 생겼을 때의 값과 다를 수 있다. 발생 순간의 입력을 한 묶음으로 복사한다.

#### 예제로 이해하기

Fault가 상승한 호출에서 회전수와 전류를 저장한다. 전류의 단위는 mA다. 최초 건을 고정한 011과 달리 여기서는 매번 최신 발생 건으로 교체한다.

**따라 해 보기.** 1200 rpm에서 고장을 켠 뒤 0 rpm으로 바꿔도 RpmAt는 1200이다. 복귀 후 900 rpm에서 재발하면 900으로 갱신된다.

#### LD·ST 실습

![LD 024 고장 순간의 상태 저장의 회로](figures/ld-024.svg)

**LD 024.** N1은 FbMon024의 Demo 인스턴스를 매 스캔 호출한다.

ST 실습에서는 `Demo : FbMon024`를 선언한다. 호출 후 출력은 Demo의 해당 필드에서 읽는다.

**ST 예제**

```iecst
FUNCTION_BLOCK FbMon024
VAR_INPUT Fault : BOOL; Rpm, MilliAmp : INT; END_VAR
VAR_OUTPUT Valid : BOOL; RpmAt, MaAt : INT; END_VAR
VAR Prev : BOOL; END_VAR
IF Fault AND NOT Prev THEN
    RpmAt := Rpm;
    MaAt := MilliAmp;
    Valid := TRUE;
END_IF;
Prev := Fault;
END_FUNCTION_BLOCK
```

### PLC-11-025 — 고장 이력 순환 저장 (Fault History)

#### 핵심 개념

이력을 계속 추가하면 저장 공간이 모자란다. 일정한 크기의 배열을 돌려 쓰면 최근 몇 건을 남길 수 있다.

#### 예제로 이해하기

Push가 참인 호출마다 한 건을 쓴다. NextPos는 다음 쓰기 위치, Used는 유효한 건수다. 배열이 가득 차면 다음 쓰기 위치가 가장 오래된 항목을 가리킨다.

![네 칸에 다섯 건을 쓸 때](figures/scan-025.svg)

**그림 5.** 네 칸에 다섯 건을 쓸 때

#### LD 회로

![LD 025 고장 이력 순환 저장의 회로](figures/ld-025.svg)

**LD 025.** N1은 FbMon025의 Demo 인스턴스를 매 스캔 호출한다.

ST 실습에서는 `Demo : FbMon025`를 선언한다. 호출 후 출력은 Demo의 해당 필드에서 읽는다.

<!-- 다음 페이지 -->
#### ST와 스캔 결과

```iecst
FUNCTION_BLOCK FbMon025
VAR_INPUT Push : BOOL; Code : INT; END_VAR
VAR_OUTPUT History : ARRAY[0..3] OF INT; NextPos, Used : INT; END_VAR
IF Push THEN
    History[NextPos] := Code;
    NextPos := (NextPos + 1) MOD 4;
    IF Used < 4 THEN Used := Used + 1; END_IF;
END_IF;
END_FUNCTION_BLOCK
```

**따라 해 보기.** 11부터 15까지 넣으면 물리 배열은 15, 12, 13, 14다. 위치 1부터 순환해서 읽으면 시간순으로 12, 13, 14, 15가 된다.

**기억할 점.** 배열이 가득 차기 전에는 0번부터 Used개만 읽는다. 가득 찬 뒤에는 NextPos에 읽은 건수를 더한 값을 4로 나눈 나머지가 실제 위치다. NextPos가 3이면 3, 0, 1, 2 순서가 된다.

### PLC-11-026 — 고장 코드 조합 (Fault Code Encoding)

#### 핵심 개념

설비 번호와 고장 종류를 하나의 정수에 담으면 숫자 표시기에서도 발생 위치를 읽을 수 있다. 각 자리의 의미를 먼저 정한다.

#### 예제로 이해하기

앞자리는 1~99번 설비, 끝 두 자리는 1~99번 원인이다. 범위를 검사한 뒤 계산하므로 최댓값 9999가 INT 안에 들어온다. 0은 잘못된 입력을 뜻한다.

**따라 해 보기.** 설비 7과 원인 3이면 703이다. 100으로 정수 나눗셈을 하면 7, 나머지는 3이다. 원인이 100이면 Valid가 꺼진다.

#### LD·ST 실습

![LD 026 고장 코드 조합의 회로](figures/ld-026.svg)

**LD 026.** N1은 FbMon026의 Demo 인스턴스를 매 스캔 호출한다.

ST 실습에서는 `Demo : FbMon026`를 선언한다. 호출 후 출력은 Demo의 해당 필드에서 읽는다.

**ST 예제**

```iecst
FUNCTION_BLOCK FbMon026
VAR_INPUT UnitNo, Reason : INT; END_VAR
VAR_OUTPUT Valid : BOOL; Code : INT; END_VAR
Valid := (UnitNo >= 1) AND (UnitNo <= 99) AND
         (Reason >= 1) AND (Reason <= 99);
IF Valid THEN Code := UnitNo * 100 + Reason;
ELSE Code := 0;
END_IF;
END_FUNCTION_BLOCK
```

### PLC-11-027 — 사건 순서 기록 (Sequence of Events)

#### 핵심 개념

이벤트 기록에는 시각과 함께 같은 시각 안에서의 기록 순번이 필요하다. 같은 스캔의 두 변화도 각각 한 줄로 남겨 보자.

#### 예제로 이해하기

A와 B는 발생 펄스다. 한 호출에 최대 두 건을 배열에 넣고 Count만큼만 읽는다. Tick은 공통 시간값이다. 이 묶음을 다음 호출 전에 이력 저장기로 넘긴다.

![같은 시각에 남은 두 건](figures/scan-027.svg)

**그림 6.** 같은 시각에 남은 두 건

#### LD 회로

![LD 027 사건 순서 기록의 회로](figures/ld-027.svg)

**LD 027.** N1은 FbMon027의 Demo 인스턴스를 매 스캔 호출한다.

ST 실습에서는 `Demo : FbMon027`를 선언한다. 호출 후 출력은 Demo의 해당 필드에서 읽는다.

<!-- 다음 페이지 -->
#### ST와 스캔 결과

```iecst
FUNCTION_BLOCK FbMon027
VAR_INPUT A, B : BOOL; Tick : DINT; END_VAR
VAR_OUTPUT Count : INT; Ids : ARRAY[0..1] OF INT;
    Stamp : ARRAY[0..1] OF DINT; END_VAR
Count := 0;
IF A THEN
    Ids[0] := 1;
    Stamp[0] := Tick;
    Count := 1;
END_IF;
IF B THEN
    Ids[Count] := 2;
    Stamp[Count] := Tick;
    Count := Count + 1;
END_IF;
END_FUNCTION_BLOCK
```

**따라 해 보기.** Tick=57에서 둘 다 켜면 시각 57에 코드 1, 2 순으로 남는다. 이 순서는 프로그램의 기록 순서다. 실제 선후 관계가 필요하면 입력 모듈의 시각 기록 기능을 확인한다.

**기억할 점.** 두 건을 기록한 바로 다음 호출에 B만 넣어 본다. Count는 1이고 Ids[0]은 2다. Ids[1]에 남은 숫자까지 읽으면 지난 사건을 한 번 더 기록하는 오류가 생긴다.

## 4. 명령과 센서 진단

### PLC-11-028 — 명령과 피드백 대조 (Command / Feedback Monitoring)

#### 핵심 개념

출력 명령은 원하는 동작이고 피드백은 실제로 관측한 상태다. 어느 쪽이 먼저 켜져 있는지에 따라 점검할 곳이 달라진다.

#### 예제로 이해하기

명령만 있으면 Missing, 응답만 있으면 Extra를 켠다. 정상적인 가속과 감속 중에도 잠시 차이가 나므로 이 값은 시간 판정 전의 관찰값이다.

**따라 해 보기.** Cmd와 Fb를 순서대로 10→11→01→00으로 바꾼다. 응답 없음, 일치, 응답 잔류, 일치 순으로 나타난다.

#### LD·ST 실습

![LD 028 명령과 피드백 대조의 회로](figures/ld-028.svg)

**LD 028.** 명령만 있는 경우와 응답만 있는 경우를 나눈다.

ST 실습에서는 `Demo : FbMon028`를 선언한다. 호출 후 출력은 Demo의 해당 필드에서 읽는다.

**ST 예제**

```iecst
FUNCTION_BLOCK FbMon028
VAR_INPUT Cmd, Fb : BOOL; END_VAR
VAR_OUTPUT Missing, Extra : BOOL; END_VAR
Missing := Cmd AND NOT Fb;
Extra := NOT Cmd AND Fb;
END_FUNCTION_BLOCK
```

### PLC-11-029 — 모터 운전 응답 시간 초과 (Motor Feedback Timeout)

#### 핵심 개념

기동 명령이 들어온 순간에는 모터가 아직 가속 중일 수 있다. 명령이 있는데 운전 응답이 없는 시간이 설정 시간에 도달하는지 본다.

#### 예제로 이해하기

RunCmd가 참이고 Running이 거짓인 동안만 시간을 잰다. 운전 중에 응답이 사라진 경우에도 같은 감시가 다시 시작된다.

![응답이 오지 않는 경우](figures/scan-029.svg)

**그림 7.** 응답이 오지 않는 경우

#### LD 회로

![LD 029 모터 운전 응답 시간 초과의 회로](figures/ld-029.svg)

**LD 029.** 명령과 응답 부접점이 함께 닫힌 시간만 Delay가 잰다.

ST 실습에서는 `Demo : FbMon029`를 선언한다. 호출 후 출력은 Demo의 해당 필드에서 읽는다.

<!-- 다음 페이지 -->
#### ST와 스캔 결과

```iecst
FUNCTION_BLOCK FbMon029
VAR_INPUT RunCmd, Running : BOOL; END_VAR
VAR_OUTPUT Late : BOOL; END_VAR
VAR Delay : TON; END_VAR
Delay(IN := RunCmd AND NOT Running, PT := T#1s);
Late := Delay.Q;
END_FUNCTION_BLOCK
```

**따라 해 보기.** 0.9초에 응답이 들어오면 경보는 없다. 1초 시점에도 응답이 없으면 Late가 켜진다. 정확히 1초에 응답이 들어오면 입력이 거짓이므로 타이머가 초기화된다.

**기억할 점.** 1초를 넘긴 다음 응답이 들어오는 상황도 시험한다. Late는 다시 꺼진다. 운전 화면에서 지연이 있었던 사실까지 보려면 014의 Fault에 Late를 연결해 기록을 남긴다.

### PLC-11-030 — 실린더 도착 시간 초과 (Cylinder Position Timeout)

#### 핵심 개념

이동 중에는 출발 센서가 꺼지고 도착 센서도 아직 꺼져 있는 구간이 있다. 목표 위치를 정하고 허용 시간 안에 도착하는지 본다.

#### 예제로 이해하기

전진 요청 Extend가 유지되는 동안 전진 끝 AtEnd가 들어오기를 기다린다. 짧은 시작 펄스라면 먼저 단계 상태로 변환해야 한다.

**따라 해 보기.** 요청을 2초 유지하고 끝 신호를 비워 두면 Late=1이다. 1초에 요청을 취소하면 감시도 끝난다. 후진은 원점 센서와 별도 타이머로 검사한다.

#### LD·ST 실습

![LD 030 실린더 도착 시간 초과의 회로](figures/ld-030.svg)

**LD 030.** 도착 접점이 열리면 Delay의 누적 시간이 지워진다.

ST 실습에서는 `Demo : FbMon030`를 선언한다. 호출 후 출력은 Demo의 해당 필드에서 읽는다.

**ST 예제**

```iecst
FUNCTION_BLOCK FbMon030
VAR_INPUT Extend, AtEnd : BOOL; END_VAR
VAR_OUTPUT Late : BOOL; END_VAR
VAR Delay : TON; END_VAR
Delay(IN := Extend AND NOT AtEnd, PT := T#2s);
Late := Delay.Q;
END_FUNCTION_BLOCK
```

### PLC-11-031 — 센서 불일치 감지 (Sensor Discrepancy Detection)

#### 핵심 개념

같은 물체를 보는 두 센서도 설치 위치 때문에 잠깐 다르게 읽힐 수 있다. 차이가 연속해서 유지되는지 살핀다.

#### 예제로 이해하기

하나만 켜졌을 때 참이 되는 XOR로 차이를 찾는다. 결과가 1초 동안 유지되면 Mismatch를 표시한다. 이 정보만으로 어느 쪽이 잘못됐는지는 결정할 수 없다.

**따라 해 보기.** A=1, B=0을 유지한다. 0.8초에 둘이 같아지면 누적 시간이 지워진다. 두 센서가 함께 0에 고정되면 이 검사로는 찾지 못한다.

#### LD·ST 실습

![LD 031 센서 불일치 감지의 회로](figures/ld-031.svg)

**LD 031.** N1의 Diff는 두 신호가 다를 때만 켜지는 중간 비트다.

ST 실습에서는 `Demo : FbMon031`를 선언한다. 호출 후 출력은 Demo의 해당 필드에서 읽는다.

**ST 예제**

```iecst
FUNCTION_BLOCK FbMon031
VAR_INPUT A, B : BOOL; END_VAR
VAR_OUTPUT Mismatch : BOOL; END_VAR
VAR Delay : TON; END_VAR
Delay(IN := A XOR B, PT := T#1s);
Mismatch := Delay.Q;
END_FUNCTION_BLOCK
```

### PLC-11-032 — 측정값의 타당성 검사 (Sensor Plausibility Check)

#### 핵심 개념

측정 범위 안의 숫자라도 한 스캔 만에 너무 크게 변했다면 재확인이 필요하다. 수위의 범위와 변화량을 함께 본다.

#### 예제로 이해하기

수위는 0~1000 mm, 호출당 허용 변화는 50 mm다. 범위 안에 들어온 직전 표본과 비교한다. 범위를 벗어난 표본 다음에는 기준을 새로 잡는다.

**따라 해 보기.** 첫 표본 400, 다음 450은 정상이다. 501은 51 mm 차이로 이상이다. 501이 한 번 더 들어오면 변화량은 0이다.

#### LD·ST 실습

![LD 032 측정값의 타당성 검사의 회로](figures/ld-032.svg)

**LD 032.** N1은 FbMon032의 Demo 인스턴스를 매 스캔 호출한다.

ST 실습에서는 `Demo : FbMon032`를 선언한다. 호출 후 출력은 Demo의 해당 필드에서 읽는다.

**ST 예제**

```iecst
FUNCTION_BLOCK FbMon032
VAR_INPUT Level : INT; END_VAR
VAR_OUTPUT Bad : BOOL; END_VAR
VAR HavePrev : BOOL; Prev : INT; END_VAR
Bad := (Level < 0) OR (Level > 1000);
IF Bad THEN
    HavePrev := FALSE;
ELSE
    Bad := HavePrev AND (ABS(Level - Prev) > 50);
    Prev := Level;
    HavePrev := TRUE;
END_IF;
END_FUNCTION_BLOCK
```

### PLC-11-033 — 성립할 수 없는 상태 검출 (Impossible State Detection)

#### 핵심 개념

양쪽 끝의 검출 범위가 겹치지 않는 실린더라면 원점과 전진 끝에 동시에 있을 수 없다. 기구 조건을 먼저 확인하고 모순을 정의한다.

#### 예제로 이해하기

AtHome과 AtEnd가 함께 켜진 경우만 Invalid로 표시한다. 두 신호가 모두 꺼지는 구간은 이동 중에 자연스럽게 나타난다.

**따라 해 보기.** 입력을 10→00→01로 바꾸면 정상이다. 11에서만 Invalid가 켜진다. 00이 길어지면 030의 도착 시간도 확인한다.

#### LD·ST 실습

![LD 033 성립할 수 없는 상태 검출의 회로](figures/ld-033.svg)

**LD 033.** 두 끝 신호의 동시 입력을 검출한다.

ST 실습에서는 `Demo : FbMon033`를 선언한다. 호출 후 출력은 Demo의 해당 필드에서 읽는다.

**ST 예제**

```iecst
FUNCTION_BLOCK FbMon033
VAR_INPUT AtHome, AtEnd : BOOL; END_VAR
VAR_OUTPUT Invalid : BOOL; END_VAR
Invalid := AtHome AND AtEnd;
END_FUNCTION_BLOCK
```

### PLC-11-034 — 허용되지 않은 단계 전이 검출 (Invalid Transition Detection)

#### 핵심 개념

현재 단계 번호 하나만 보면 정상 범위여도 직전 단계에서 올 수 없는 경로일 수 있다. 순서 제어기 옆에서 이동 경로를 감시한다.

#### 예제로 이해하기

대기 0, 검사 1, 완료 2가 순환한다. 같은 단계에 머물거나 다음 단계로만 갈 수 있다. 직전 상태는 대기에서 시작한다. 매번 관측값을 저장해 위반이 일어난 구간을 표시한다.

![정상 순서와 건너뛰기](figures/scan-034.svg)

**그림 8.** 정상 순서와 건너뛰기

#### LD 회로

![LD 034 허용되지 않은 단계 전이 검출의 회로](figures/ld-034.svg)

**LD 034.** N1은 FbMon034의 Demo 인스턴스를 매 스캔 호출한다.

ST 실습에서는 `Demo : FbMon034`를 선언한다. 호출 후 출력은 Demo의 해당 필드에서 읽는다.

<!-- 다음 페이지 -->
#### ST와 스캔 결과

```iecst
FUNCTION_BLOCK FbMon034
VAR_INPUT Phase : INT; END_VAR
VAR_OUTPUT BadStep : BOOL; END_VAR
VAR Prev : INT; END_VAR
BadStep := (Phase < 0) OR (Phase > 2) OR
           (Prev < 0) OR (Prev > 2);
IF NOT BadStep THEN
    BadStep := (Phase <> Prev) AND (Phase <> ((Prev + 1) MOD 3));
END_IF;
Prev := Phase;
END_FUNCTION_BLOCK
```

**따라 해 보기.** 0→1→0에서 마지막 호출만 위반이다. 0→1→2→0은 모두 정상이다. 범위 밖의 번호는 반복되어도 오류로 본다.

**기억할 점.** 잘못된 번호 7을 관측한 뒤 정상 번호 0으로 돌아와도 한 번 더 경고가 난다. 이전 번호도 검사하기 때문이다. 다음 호출에도 0이면 두 번호가 모두 유효해져 경고가 사라진다.

### PLC-11-035 — 센서 고착 의심 감지 (Stuck Sensor Detection)

#### 핵심 개념

제품이 없는 동안 센서가 계속 꺼져 있는 것은 정상이다. 변화가 예상되는 작업 구간에 한해 값이 그대로인지 시간을 잰다.

#### 예제로 이해하기

Expect는 주기적으로 물체가 통과하는 구간에서만 켠다. 센서가 바뀌면 타이머가 초기화된다. 물류가 끊긴 경우에도 같은 현상이 생길 수 있다.

**따라 해 보기.** 초기 Sensor=0에서 Expect만 켠 채 2초가 지나면 Stuck이 켜진다. Sensor를 1로 바꾸면 즉시 꺼진다.

#### LD·ST 실습

![LD 035 센서 고착 의심 감지의 회로](figures/ld-035.svg)

**LD 035.** N1은 FbMon035의 Demo 인스턴스를 매 스캔 호출한다.

ST 실습에서는 `Demo : FbMon035`를 선언한다. 호출 후 출력은 Demo의 해당 필드에서 읽는다.

**ST 예제**

```iecst
FUNCTION_BLOCK FbMon035
VAR_INPUT Expect, Sensor : BOOL; END_VAR
VAR_OUTPUT Stuck : BOOL; END_VAR
VAR Prev : BOOL; Delay : TON; END_VAR
Delay(IN := Expect AND (Sensor = Prev), PT := T#2s);
Stuck := Delay.Q;
Prev := Sensor;
END_FUNCTION_BLOCK
```

### PLC-11-036 — 단선 진단 읽기 (Wire Break Detection)

#### 핵심 개념

아날로그 입력에서 숫자 0이 실제 측정값인지 배선 문제인지 구분하려면 값과 함께 채널 진단을 읽는다.

#### 예제로 이해하기

WireDiag는 단선 진단을 지원하고 해당 기능이 설정된 모듈에서 읽은 비트다. Quality는 데이터가 유효할 때 참이다. 정상 범위는 채널 설정과 제조사 문서에서 확인한다.

**따라 해 보기.** Quality=1이어도 WireDiag=1이면 Usable=0이다. 둘 다 0이면 값은 사용할 수 없지만 단선으로 단정할 근거도 없다.

#### LD·ST 실습

![LD 036 단선 진단 읽기의 회로](figures/ld-036.svg)

**LD 036.** 채널 진단과 유효성 조건을 각각 읽는다.

ST 실습에서는 `Demo : FbMon036`를 선언한다. 호출 후 출력은 Demo의 해당 필드에서 읽는다.

**ST 예제**

```iecst
FUNCTION_BLOCK FbMon036
VAR_INPUT WireDiag, Quality : BOOL; END_VAR
VAR_OUTPUT Broken, Usable : BOOL; END_VAR
Broken := WireDiag;
Usable := Quality AND NOT WireDiag;
END_FUNCTION_BLOCK
```

## 5. 통신 감시와 복구 시험

### PLC-11-037 — 워치독으로 작업 진행 감시 (Watchdog Monitoring)

#### 핵심 개념

처리 태스크가 매 작업을 마칠 때마다 완료 번호를 갱신하면 별도 감시 태스크에서 진행이 멈췄는지 확인할 수 있다.

#### 예제로 이해하기

감시 측이 받은 번호가 이전과 같으면 시간을 잰다. 감시 태스크 자체가 멈추면 이 코드도 실행되지 않는다. CPU의 태스크 실행 시간 감시는 별도로 확인한다.

**따라 해 보기.** DoneNo를 0으로 두고 2초가 지나면 Stalled=1이다. 1로 올리면 즉시 해제된다. 두 관측 사이에 번호가 한 바퀴 돌아 같은 값이 되지 않게 범위를 정한다.

#### LD·ST 실습

![LD 037 워치독으로 작업 진행 감시의 회로](figures/ld-037.svg)

**LD 037.** N1은 FbMon037의 Demo 인스턴스를 매 스캔 호출한다.

ST 실습에서는 `Demo : FbMon037`를 선언한다. 호출 후 출력은 Demo의 해당 필드에서 읽는다.

**ST 예제**

```iecst
FUNCTION_BLOCK FbMon037
VAR_INPUT DoneNo : DINT; END_VAR
VAR_OUTPUT Stalled : BOOL; END_VAR
VAR Prev : DINT; Delay : TON; END_VAR
Delay(IN := (DoneNo = Prev), PT := T#2s);
Stalled := Delay.Q;
Prev := DoneNo;
END_FUNCTION_BLOCK
```

### PLC-11-038 — 하트비트 변화 감시 (Heartbeat Monitoring)

#### 핵심 개념

상대 PLC가 주기적으로 뒤집어 보내는 한 비트를 하트비트라고 한다. 1이 계속 보인다는 사실만으로 상대가 동작 중이라고 판단하기 어렵다.

#### 예제로 이해하기

상대가 0.3초마다 값을 뒤집는다고 가정한다. 수신 측은 상승과 하강을 모두 변화로 인정한다. 감시 주기가 너무 길면 짝수 번의 변화를 놓칠 수 있다.

![신호가 높게 멈춘 경우](figures/scan-038.svg)

**그림 9.** 신호가 높게 멈춘 경우

#### LD 회로

![LD 038 하트비트 변화 감시의 회로](figures/ld-038.svg)

**LD 038.** N1에서 변화 여부를 먼저 구하고 N3에서 이전 값을 갱신한다.

ST 실습에서는 `Demo : FbMon038`를 선언한다. 호출 후 출력은 Demo의 해당 필드에서 읽는다.

<!-- 다음 페이지 -->
#### ST와 스캔 결과

```iecst
FUNCTION_BLOCK FbMon038
VAR_INPUT Beat : BOOL; END_VAR
VAR_OUTPUT Changed, Silent : BOOL; END_VAR
VAR Prev : BOOL; Delay : TON; END_VAR
Changed := Beat <> Prev;
Delay(IN := NOT Changed, PT := T#1s);
Silent := Delay.Q;
Prev := Beat;
END_FUNCTION_BLOCK
```

**따라 해 보기.** 0.1초에 Beat를 1로 바꾸고 유지한다. 다음 스캔부터 변화가 없으므로 1.2초에 Silent가 켜진다. 다시 0이 되면 꺼진다.

**기억할 점.** 상대의 송신 주기와 수신 태스크 주기를 구분해 적어 둔다. 한 비트가 두 번 바뀐 뒤에야 읽으면 처음과 똑같아 보인다. 그런 환경에서는 037처럼 증가하는 번호를 전달하는 방법을 비교한다.

### PLC-11-039 — 통신 두절과 오래된 데이터 (Communication Loss Detection)

#### 핵심 개념

연결 표시가 정상이어도 새 측정값이 도착하지 않을 수 있다. 처음으로 유효한 데이터를 받았는지와 최근까지 갱신됐는지를 모두 검사한다.

#### 예제로 이해하기

Fresh는 새 순번의 유효한 프레임을 받았을 때만 한 번 켠다. 연결이 끊기면 즉시 수신 이력을 무효화한다. 재연결 뒤에도 새 프레임이 필요하다.

**따라 해 보기.** Link만 켜면 Usable=0이다. Fresh가 들어오면 1이 된다. 이후 첫 미수신 호출부터 1초가 지나면 Lost가 켜지고 값은 무효가 된다.

#### LD·ST 실습

![LD 039 통신 두절과 오래된 데이터의 회로](figures/ld-039.svg)

**LD 039.** N1은 FbMon039의 Demo 인스턴스를 매 스캔 호출한다.

ST 실습에서는 `Demo : FbMon039`를 선언한다. 호출 후 출력은 Demo의 해당 필드에서 읽는다.

**ST 예제**

```iecst
FUNCTION_BLOCK FbMon039
VAR_INPUT Link, Fresh : BOOL; END_VAR
VAR_OUTPUT Lost, Usable : BOOL; END_VAR
VAR Seen : BOOL; Delay : TON; END_VAR
IF NOT Link THEN Seen := FALSE;
ELSIF Fresh THEN Seen := TRUE;
END_IF;
Delay(IN := Link AND NOT Fresh, PT := T#1s);
Lost := NOT Link OR Delay.Q;
Usable := Seen AND NOT Lost;
END_FUNCTION_BLOCK
```

### PLC-11-040 — 예비 계통으로 전환 감지 (Failover Detection)

#### 핵심 개념

예비 계통이 현재 선택돼 있다는 상태와 방금 주 계통에서 넘어왔다는 사건을 구분한다. 전환 횟수를 셀 때는 사건만 사용한다.

#### 예제로 이해하기

1은 주 계통, 2는 예비 계통이다. 유효한 두 관측이 연속된 경우에만 1→2를 인정한다. 관측이 끊긴 동안의 이동은 미확인으로 둔다.

**따라 해 보기.** 처음부터 2이면 Switched=0이다. 1→2→2를 차례로 넣으면 0→1→0이다. 전환 원인이 고장인지 수동 선택인지는 별도 진단에서 확인한다.

#### LD·ST 실습

![LD 040 예비 계통으로 전환 감지의 회로](figures/ld-040.svg)

**LD 040.** N1은 FbMon040의 Demo 인스턴스를 매 스캔 호출한다.

ST 실습에서는 `Demo : FbMon040`를 선언한다. 호출 후 출력은 Demo의 해당 필드에서 읽는다.

**ST 예제**

```iecst
FUNCTION_BLOCK FbMon040
VAR_INPUT Valid : BOOL; SourceId : INT; END_VAR
VAR_OUTPUT Switched : BOOL; END_VAR
VAR Prev : INT; END_VAR
Switched := Valid AND (Prev = 1) AND (SourceId = 2);
IF Valid THEN Prev := SourceId;
ELSE Prev := 0;
END_IF;
END_FUNCTION_BLOCK
```

### PLC-11-041 — 복구 허가 (Recovery Permission)

#### 핵심 개념

연결이 돌아왔더라도 상대 장치가 마지막으로 처리한 제품 번호가 다를 수 있다. 상태가 정상이고 양쪽 작업 정보가 일치한 뒤 확인을 받는다.

#### 예제로 이해하기

Healthy는 현재 정상, Synced는 작업 정보 일치다. 두 조건이 참인 동안 Confirm 펄스로 허가를 기억한다. 어느 하나라도 사라지면 새로 확인해야 한다.

![복구 허가와 운전 요청 분리](figures/scan-041.svg)

**그림 10.** 복구 허가와 운전 요청 분리

#### LD 회로

![LD 041 복구 허가의 회로](figures/ld-041.svg)

**LD 041.** 정상과 동기화가 유지될 때만 허가를 기억한다.

ST 실습에서는 `Demo : FbMon041`를 선언한다. 호출 후 출력은 Demo의 해당 필드에서 읽는다.

<!-- 다음 페이지 -->
#### ST와 스캔 결과

```iecst
FUNCTION_BLOCK FbMon041
VAR_INPUT Healthy, Synced, Confirm : BOOL; END_VAR
VAR_OUTPUT Permit : BOOL; END_VAR
Permit := Healthy AND Synced AND (Confirm OR Permit);
END_FUNCTION_BLOCK
```

**따라 해 보기.** Synced를 켜고 정상화한 뒤 확인한다. Permit=1에서 Synced를 한 번 끄면 허가가 사라진다. 다시 켜기만 해서는 허가가 돌아오지 않는다.

**기억할 점.** Confirm을 계속 참으로 두고 Synced를 껐다 켜 보자. 새 확인 없이도 허가가 돌아온다. 이 예제에서 Confirm을 버튼의 상승 에지로 만들어야 하는 이유다. 확인은 운전 시작 명령과 별도로 다룬다.

### PLC-11-042 — 모의 고장 주입 시험 (Fault Injection Testing)

#### 핵심 개념

고장 감시 로직이 예상 시점에 켜지고 다시 해제되는지 가상의 입력으로 시험한다. 실제 장치와 연결되지 않은 시뮬레이터에서만 쓰는 테스트 블록이다.

#### 예제로 이해하기

모의 명령과 응답을 모두 켠 뒤 Drop을 켜면 감시기에 전달되는 응답만 사라진다. 029와 같은 1초 조건으로 검사한다. Expected에는 시험자가 미리 정한 기대값을 넣는다.

**따라 해 보기.** 0초부터 응답을 가린다. 0.9초까지 Expected=0, 1초에 1, 1.1초에 가림을 풀며 0을 넣는다. 매번 Pass가 참인지 확인한다. 기대값을 한 번 반대로 주면 실패도 검출해야 한다.

#### LD·ST 실습

![LD 042 모의 고장 주입 시험의 회로](figures/ld-042.svg)

**LD 042.** N1은 FbMon042의 Demo 인스턴스를 매 스캔 호출한다.

ST 실습에서는 `Demo : FbMon042`를 선언한다. 호출 후 출력은 Demo의 해당 필드에서 읽는다.

**ST 예제**

```iecst
FUNCTION_BLOCK FbMon042
VAR_INPUT SimCmd, SimFb, Drop, Expected : BOOL; END_VAR
VAR_OUTPUT Observed, Late, Pass : BOOL; END_VAR
VAR Delay : TON; END_VAR
Observed := SimFb AND NOT Drop;
Delay(IN := SimCmd AND NOT Observed, PT := T#1s);
Late := Delay.Q;
Pass := (Late = Expected);
END_FUNCTION_BLOCK
```

## 제조사 문서 확인 지점

| 플랫폼 | 실습 전에 확인할 내용 |
| :-- | :-- |
| Schneider Electric M580 · Control Expert | MAST 주기, DFB 초기화, 모듈별 채널 진단과 시간 기록 지원 |
| Siemens SIMATIC STEP 7 | 인스턴스 DB의 유지 설정, 진단 버퍼와 모듈 진단 인터럽트 |
| Rockwell Studio 5000 | 주기 태스크, 연결 상태, 알람 확인과 복귀 처리 |
| CODESYS | TON의 시간 단위, 태스크 감시 한도, 재시작 시 변수 보존 |

같은 스캔에서 두 고장이 발생한 경우와 전원 재투입 때 이미 신호가 켜져 있는 경우를 구분해 시험한다. 시간 기록을 서로 비교하려면 장치의 시계 동기화 방식과 시각을 찍는 위치를 먼저 확인한다.

- IEC 61131-3, *Programmable controllers — Part 3: Programming languages*.
- IEC 62682, *Management of alarm systems for the process industries*.
- Schneider Electric, *EcoStruxure Control Expert — Program Languages and Structure*, 35006144.
- CODESYS Standard Library, *TON (FB)*, *R_TRIG (FB)*.
