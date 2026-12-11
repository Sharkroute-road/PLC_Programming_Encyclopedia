# PART 3. 에지 검출 및 신호 처리

이 파트는 PART 1의 단일 주기 태스크 모델과 PART 2의 LD 접점·코일 읽기 방법을 사용한다. Raw는 현재 스캔에서 읽은 BOOL 입력이며 Prev는 직전 호출의 값이다. 모드값과 계수는 예제에 맞는 정수형을 사용한다. Count와 ChangeCount의 65,535 포화 예제는 해당 범위를 표현할 수 있는 형식을 가정한다. 예제에 쓰는 에지·타이머·카운터는 인스턴스를 각각 선언하고 같은 태스크에서 매 호출 실행한다. 함수 블록과 I/O 설정의 실제 컴파일 및 PLC 실행은 미실행이다.

## 이 파트에서 배우는 것

입력이 **지금 ON인가**와 **이번에 ON으로 바뀌었는가**는 다른 질문이다. 이 파트는 현재와 이전 샘플로 변화를 읽는 회로부터 시작해, 펄스의 폭을 조정하고, 버튼 클릭을 분류하고, 노이즈와 누락을 검출하는 방법을 다룬다.

타이밍 차트에서 한 칸은 하나의 관측 구간이다. 예제의 시간 숫자는 설명을 위한 설정값이다. LD에서 N1은 첫 네트워크이며, 여러 네트워크는 번호 순서대로 평가한다. 그림의 타이머에서 접점 경로는 블록의 **IN 값**을 나타낸다. IN이 거짓인 호출에도 인스턴스는 실행되어 타이머 자체의 리셋·지연 동작을 수행한다.

## 1. 변화가 일어난 스캔 찾기

### PLC-03-001 — 상승 에지 검출 (Rising Edge Detection)

#### 핵심 개념

센서가 계속 ON인 것과 이번에 처음 ON으로 바뀐 것은 다른 정보다. 상승 에지(0→1)는 직전 스캔에서 0이던 입력이 이번에 1로 관측될 때 발생한다. 컨베이어 센서가 제품에 가려진 동안 계속 1을 내더라도 집계 요청은 한 번만 만드는 데 쓸 수 있다.

#### 예제로 이해하기

입력 Raw를 0, 1, 1, 0으로 읽으면 Pulse는 0, 1, 0, 0이다. N1에서 비교를 끝낸 뒤 N2에서 Prev를 갱신한다. 기동 시 이미 감지된 제품을 세지 않으려면 최초 비교 전에 Prev를 현재 입력으로 초기화한다.

![스캔별 원신호와 직전 값, 상승 펄스](figures/rising-edge.svg)

**그림 1.** Raw가 0에서 1로 보이는 호출에서만 Pulse가 1이다. 이어서 Prev가 갱신된다.

<!-- 다음 페이지 -->
#### LD·ST 실습

![LD 001 상승 에지 검출의 회로](figures/ld-001.svg)

**LD 001.** N1은 Raw가 참이고 Prev가 거짓일 때만 Pulse를 켠다. 이어지는 N2가 이번 Raw를 다음 호출을 위해 저장한다.

**ST 예제**

```iecst
(* 먼저 이전 값과 비교하고 다음 스캔에 쓸 현재 값을 저장한다. *)
Pulse := Raw AND NOT Prev;
Prev := Raw;
```

| 호출 | Raw | 비교에 사용한 Prev | Pulse | 저장한 Prev |
| :-- | :--: | :--: | :--: | :--: |
| N | 0 | 0 | 0 | 0 |
| N+1 | 1 | 0 | 1 | 1 |
| N+2 | 1 | 1 | 0 | 1 |
| N+3 | 0 | 1 | 0 | 0 |

**기억할 점.** 기억값을 먼저 덮어쓰면 상승 에지가 사라진다.

### PLC-03-002 — 하강 에지 검출 (Falling Edge Detection)

#### 핵심 개념

하강 에지(1→0)는 입력이 꺼지는 순간을 한 번 검출한다. 제품이 센서를 가리기 시작한 순간이 아니라 통과를 마친 순간을 기록할 때 사용할 수 있다.

#### 예제로 이해하기

Raw가 1, 1, 0, 0이고 시작 전 Prev도 1이라면 Pulse는 0, 0, 1, 0이다. 세 번째 스캔에서만 이전 입력이 1이고 현재 입력이 0이다. 센서에 반전 배선이 적용돼 있다면 화면의 논리값 변화와 물리적 제품 이동을 먼저 대조한다.

#### LD·ST 실습

![LD 002 하강 에지 검출의 회로](figures/ld-002.svg)

**LD 002.** N1의 Prev A접점과 Raw B접점이 동시에 통과할 때만 Pulse가 1이다. N2는 현재 Raw를 저장한다.

**ST 예제**

```iecst
Pulse := Prev AND NOT Raw;
Prev := Raw;
```

**기억할 점.** 어떤 물리적 변화가 PLC에서 1→0을 만드는지 먼저 확인한다.

### PLC-03-003 — 양방향 에지 검출 (Both Edge Detection)

#### 핵심 개념

한 입력이 켜질 때와 꺼질 때를 모두 기록해야 할 수 있다. 상승과 하강을 개별 변수로 만들면 상태가 바뀌었다는 사실과 바뀐 방향을 함께 알 수 있다.

#### 예제로 이해하기

도어의 상태를 읽을 때, Prev=0이고 Raw=1이면 Rise만 켜진다. 다음 호출에서 Raw=0이 되면 Fall만 켜진다. 로깅에서는 두 조건을 OR한 Changed로 이벤트 하나를 만들고 Rise·Fall 값도 함께 남긴다.

![상승과 하강을 분리한 스캔별 파형](figures/both-edges.svg)

**그림 2.** 하강과 상승이 연속하면 두 호출 모두 Changed가 참일 수 있다.

<!-- 다음 페이지 -->
#### LD·ST 실습

![LD 003 양방향 에지 검출의 회로](figures/ld-003.svg)

**LD 003.** N1과 N2는 같은 Prev로 방향을 계산한다. N3이 Rise 또는 Fall을 모으고 N4에서만 Prev를 갱신한다.

**ST 예제**

```iecst
Rise := Raw AND NOT Prev;
Fall := Prev AND NOT Raw;
Changed := Rise OR Fall;
Prev := Raw;
```

**기억할 점.** 두 방향이 같은 과거 값과 현재 값을 비교하도록 기억값 쓰기 위치를 통일한다.

### PLC-03-004 — XOR 변화 검출 (XOR Change Detection)

#### 핵심 개념

XOR는 두 BOOL 값이 다를 때 참이다. 현재와 직전 입력을 XOR하면 0→1과 1→0을 식 하나로 장치의 상태 변화로 표시할 수 있다.

#### 예제로 이해하기

릴레이 표시를 0, 1, 0, 1로 연속 관측하면 Changed는 0, 1, 1, 1이다. 마지막 세 호출에서 매번 변화했으므로 플래그가 연속해서 참일 수 있다. Changed를 CTU의 새 상승 에지로 해석하면 일부 이벤트가 사라질 수 있다.

#### LD·ST 실습

![LD 004 XOR 변화 검출의 회로](figures/ld-004.svg)

**LD 004.** N1에는 Raw=1·Prev=0 경로와 Raw=0·Prev=1 경로가 병렬로 들어간다. 두 값이 같으면 두 경로가 모두 끊긴다.

**ST 예제**

```iecst
Changed := Raw XOR Prev;
Prev := Raw;
```

**기억할 점.** 연속 호출마다 값이 바뀌면 Changed는 연속으로 1일 수 있다.

### PLC-03-005 — 이전 상태 비교 (Previous State Comparison)

#### 핵심 개념

변화 감지는 BOOL뿐 아니라 숫자나 모드에도 쓸 수 있다. 현재 값을 직전 샘플과 비교해 다를 때만 화면 갱신이나 이력 기록을 요청한다.

#### 예제로 이해하기

모드값이 0, 0, 2, 2, 1이라면 기록할 변화는 0→2와 2→1이다. 비교한 직후 현재 값을 PrevMode에 복사한다. 모든 단계의 변화가 중요한 순차 데이터라면 PLC가 샘플링 사이에 생긴 중간값을 관측하지 못할 수 있음을 고려한다.

#### LD·ST 실습

![LD 005 이전 상태 비교의 회로](figures/ld-005.svg)

**LD 005.** N1의 비교 블록이 Mode와 PrevMode를 읽어 Changed를 계산한다. 이어지는 N2가 MOVE로 현재 모드를 저장한다.

**ST 예제**

```iecst
Changed := Mode <> PrevMode;
PrevMode := Mode;
```

**기억할 점.** 이전 값은 판단에 사용한 뒤 갱신하고, 다중 워드 값은 같은 시점의 복사본을 사용한다.

### PLC-03-006 — 한 스캔 원샷 펄스 (One-shot Pulse)

#### 핵심 개념

원샷은 조건이 새로 참이 되었을 때 일정한 길이의 사건 신호를 만드는 패턴이다. 이 항목의 원샷은 피드백 확인이나 집계 요청을 한 번만 수행하도록 한 태스크 호출 동안 참이 된다.

#### 예제로 이해하기

Start가 0, 1, 1, 1, 0일 때 R_TRIG의 Q는 0, 1, 0, 0, 0이다. 출력이 참인 실제 시간은 스케줄러의 호출 간격 영향을 받는다. 느린 태스크에 전달할 때는 별도의 요청 비트에 저장해 수신 확인까지 보존한다.

#### LD·ST 실습

![LD 006 한 스캔 원샷 펄스의 회로](figures/ld-006.svg)

**LD 006.** N1의 R_TRIG 인스턴스를 매 호출 실행한다. START가 유지돼도 상승을 관측한 한 호출에서만 Fire가 켜진다.

**ST 예제**

```iecst
StartEdge(CLK := Start);
Fire := StartEdge.Q;
```

**기억할 점.** 원샷의 한 스캔과 물리 출력의 고정 시간 펄스를 구분한다.

### PLC-03-007 — 상승 원샷 (One-shot Rising)

#### 핵심 개념

센서가 꺼짐에서 켜짐으로 바뀔 때 동작을 한 번 요청한다. 상승 에지를 만드는 블록을 호출하고 그 출력을 요청 또는 허가 조건과 조합한다.

#### 예제로 이해하기

에지가 발생한 호출에서 허가가 0이면 허가된 요청은 생성되지 않는다. 다음 호출에서 허가가 1이 되어도 버튼이 계속 눌려 있으면 새 에지는 없다. 늦게 허가된 요청까지 처리해야 한다면 별도로 대기 상태에 기록한다.

#### LD·ST 실습

![LD 007 상승 원샷의 회로](figures/ld-007.svg)

**LD 007.** N1은 Permit에 관계없이 버튼의 에지를 관측한다. N2는 그 스캔의 Rise와 Permit이 함께 참일 때만 Request를 켠다.

**ST 예제**

```iecst
RiseEdge(CLK := Button);
Request := RiseEdge.Q AND Permit;
```

**기억할 점.** 에지를 관측하는 위치와 사건을 받아들이는 위치를 나누면 허가 전후의 동작을 예측할 수 있다.

### PLC-03-008 — 하강 원샷 (One-shot Falling)

#### 핵심 개념

버튼을 놓았을 때나 신호가 끝났을 때 한 호출만 참이 되는 신호다. F_TRIG는 한 입력의 직전 값과 현재 값을 기억해 1→0을 검출하는 표준 계열 함수 블록이다.

#### 예제로 이해하기

버튼이 0, 1, 1, 0, 0으로 진행되면 안정된 초기 상태 이후 Release는 네 번째 호출에만 1이다. 시작 직후 입력이 0일 때 첫 펄스의 동작은 런타임과 초기값을 확인한다. 기동 사건을 무시한다면 초기 준비가 끝날 때까지 결과를 쓰지 않는다.

#### LD·ST 실습

![LD 008 하강 원샷의 회로](figures/ld-008.svg)

**LD 008.** N1의 F_TRIG는 버튼이 켜졌다 꺼지는 순간에 Fall을 만든다. N2는 초기화가 끝난 경우에만 Release를 전달한다.

**ST 예제**

```iecst
FallEdge(CLK := Button);
Release := FallEdge.Q AND Initialized;
```

**기억할 점.** 버튼을 누른 시점과 놓은 시점 중 어떤 사건을 사용할지 먼저 정한다.

## 2. 펄스 폭, 포착과 집계

### PLC-03-009 — 펄스 늘리기 (Pulse Stretching)

#### 핵심 개념

짧게 관측한 펄스를 후속 작업이 읽기 쉬운 길이로 늘린다. 일반적인 IEC TP의 출력은 상승 트리거 이후 설정된 시간 동안 참이며 입력이 먼저 꺼져도 그 폭을 계속 유지한다.

#### 예제로 이해하기

태스크가 10 ms마다 실행되고 한 호출의 Pulse만 관측했다고 하자. PT를 100 ms로 설정하면 TP가 출력 명령을 더 오래 유지한다. 이미 TP가 동작 중일 때 도착한 새 신호로 시간이 다시 늘어나는 방식이 필요한지 확인한다. 아래 예제는 일반적인 비재트리거형 TP다.

![짧은 입력을 늘리고 긴 입력을 줄인 파형](figures/pulse-width.svg)

**그림 3.** 위 두 행은 폭을 늘린 입력과 출력이고, 아래 두 행은 폭을 줄인 입력과 출력이다. 가로 단위는 ms다.

#### LD·ST 실습

![LD 009 펄스 늘리기의 회로](figures/ld-009.svg)

**LD 009.** N1은 Pulse를 TP의 IN에 연결하고 PT를 100 ms로 둔다. Q의 결과가 Stretched 코일에 반영된다.

**ST 예제**

```iecst
Stretch(IN := Pulse, PT := T#100ms);
Stretched := Stretch.Q;
```

**기억할 점.** 펄스 늘리기는 PLC가 먼저 관측한 사건에 적용하며, 물리적으로 놓친 입력을 복구하지 않는다.

### PLC-03-010 — 펄스 줄이기 (Pulse Shortening)

#### 핵심 개념

길게 켜지는 입력을 짧고 정해진 시간의 출력으로 바꿀 수 있다. TP는 입력이 계속 참이어도 설정한 시간이 지나면 출력 Q를 끈다.

#### 예제로 이해하기

시험 입력이 200 ms 동안 켜지고 필요한 출력 명령은 20 ms라고 하자. TP의 PT를 20 ms로 설정하면 첫 상승에서만 출력이 시작되고 입력이 계속 켜져 있어도 Q가 끝난다. 태스크와 I/O 갱신에 따라 물리 출력의 폭에 양자화와 지연이 생긴다.

#### LD·ST 실습

![LD 010 펄스 줄이기의 회로](figures/ld-010.svg)

**LD 010.** N1의 Raw 상승이 TP를 시작한다. Raw를 계속 1로 유지해도 설정 시간이 지나면 ShortOut이 꺼진다.

**ST 예제**

```iecst
Shorten(IN := Raw, PT := T#20ms);
ShortOut := Shorten.Q;
```

**기억할 점.** 설정 데이터의 PT와 실제 출력에서 측정한 폭을 함께 확인한다.

### PLC-03-011 — 짧은 펄스 포착 (Pulse Catching)

#### 핵심 개념

입력 펄스의 시작과 끝이 두 스캔 사이에 있으면 PLC 로직은 두 번 모두 0을 읽을 수 있다. 이를 잡으려면 입력 모듈의 펄스 포착, 고속 카운터 또는 이벤트 기능처럼 스캔 밖에서 변화를 기록하는 기능이 필요하다.

#### 예제로 이해하기

모듈이 짧은 펄스를 CaptureFlag에 보존한다고 하자. 일반 태스크는 플래그가 참일 때 Pending에 표시하고, 소비자가 처리할 준비가 되어야 AckRequest를 만든다. 실제 플래그 해제 절차와 그 사이 들어온 두 번째 펄스의 처리 방식은 모듈 문서에서 확인한다.

#### LD·ST 실습

![LD 011 짧은 펄스 포착의 회로](figures/ld-011.svg)

**LD 011.** N1은 모듈이 저장한 CaptureFlag를 읽는다. N2의 AckRequest는 모듈 방식에 맞는 확인·해제 절차에 전달한다.

**ST 예제**

```iecst
Pending := CaptureFlag;
AckRequest := Pending AND ConsumerReady;
```

| 관측 | 물리 펄스 | 주기 태스크의 일반 입력 | 포착 플래그 |
| :-- | :-- | :--: | :--: |
| 스캔 N | 아직 오지 않음 | 0 | 0 |
| N과 N+1 사이 | 켜졌다 꺼짐 | 읽지 않음 | 모듈이 1을 보존 |
| 스캔 N+1 | 꺼져 있음 | 0 | 1 |

**기억할 점.** PLC 내부의 상승 검출은 입력 모듈이 관측한 샘플에만 작동한다.

### PLC-03-012 — 펄스 래치 (Pulse Latching)

#### 핵심 개념

관측한 펄스를 상태로 저장해 수신 확인이 올 때까지 보존하는 방법이다. 예를 들어 빠른 태스크에서 제품 검출 펄스를 받으면 느린 화면 태스크가 읽고 확인할 때까지 Pending 비트를 유지한다.

#### 예제로 이해하기

첫 스캔에 Pulse=1이면 Pending이 켜진다. Pulse가 다시 0이 되어도 Pending 분기가 상태를 유지한다. Clear=1이면 이 예제의 리셋 우선 정책에 따라 꺼진다. 한 비트의 래치는 여러 건을 구분할 수 없으므로 횟수가 중요하면 카운터나 큐를 쓴다.

#### LD·ST 실습

![LD 012 펄스 래치의 회로](figures/ld-012.svg)

**LD 012.** Clear B접점은 두 분기보다 앞에 있다. Clear와 Pulse가 같은 호출에 들어오면 Pending은 0이다.

**ST 예제**

```iecst
Pending := NOT Clear AND (Pulse OR Pending);
```

**기억할 점.** 사건의 발생 여부만 저장할지, 발생 건수까지 보관할지 구분한다.

### PLC-03-013 — 펄스 건너뛰기 (Pulse Swallowing)

#### 핵심 개념

의도적으로 조건에 맞는 펄스만 다음 단계에 전달하는 패턴이다. 예를 들어 장치를 시험 모드로 전환한 동안에는 입력을 감시하되 생산 집계에는 반영하지 않을 수 있다.

#### 예제로 이해하기

스캔 N에서 Pulse와 Inhibit가 함께 1이면 전달 결과 Accept는 0이고 Suppressed는 1이다. 다음 스캔에 Inhibit가 풀렸어도 지난 사건을 자동 재전달하지 않는다. 재처리가 필요하면 이 패턴에 대기 저장을 추가하도록 요구사항을 바꿔야 한다.

#### LD·ST 실습

![LD 013 펄스 건너뛰기의 회로](figures/ld-013.svg)

**LD 013.** N1은 허용된 펄스만 통과시키고, N2는 억제 상태에서 들어온 펄스를 별도 신호로 남긴다.

**ST 예제**

```iecst
Accept := Pulse AND NOT Inhibit;
Suppressed := Pulse AND Inhibit;
```

**기억할 점.** 정상적으로 버린 펄스와 포착되지 않은 펄스를 진단에서 구별한다.

### PLC-03-014 — 펄스 계수 (Pulse Counting)

#### 핵심 개념

카운터는 입력 상승을 사건 하나로 해석해 누적한다. IEC 계열 CTU의 CU에 센서 수준을 연결하면 1을 오래 유지해도 한 번만 증가한다.

#### 예제로 이해하기

센서 Raw가 0, 1, 1, 0, 1로 들어오면 초기 0에서 CV는 0, 1, 1, 1, 2가 된다. Reset이 들어오면 카운터를 초기화한다. 설정값 PV와 실제 레지스터의 자료형·최대치에서 런타임이 어떤 동작을 하는지도 확인한다.

#### LD·ST 실습

![LD 014 펄스 계수의 회로](figures/ld-014.svg)

**LD 014.** N1의 CTU에 Raw, Reset, 목표 PV를 연결하고 CV를 읽는다. 빠른 입력은 카운터 기능이 있는 모듈로 옮길 수 있다.

**ST 예제**

```iecst
Counter(CU := Raw, R := Reset, PV := 100);
Count := Counter.CV;
```

**기억할 점.** CU는 연속한 참을 상승 한 번으로 본다. 샘플 사이에 놓친 펄스는 더하지 못한다.

### PLC-03-015 — 짧은 펄스 검출 (Short Pulse Detection)

#### 핵심 개념

입력이 꺼지는 시점에 이전 ON 구간이 설정 시간에 도달했는지 검사한다. 감지 자체가 목적이면 입력 모듈 포착을 쓴다. 이 예제의 목적은 샘플로 관측된 ON 구간을 짧음과 충분함으로 분류하는 것이다.

#### 예제로 이해하기

Raw가 몇 스캔 만에 0으로 내려가고, 이전 호출까지 켜져 있는 동안 OnTime.Q가 0이었다면 Short가 참이다. 하강을 본 호출에서 TON을 먼저 갱신하면 Q가 이미 0으로 리셋될 수 있으므로 이전 Q를 먼저 읽는다. 경계의 실제 폭은 태스크 시간만큼 차이가 날 수 있다.

![설정 시간보다 짧게 관측된 ON 구간과 긴 ON 구간](figures/short-classification.svg)

**그림 4.** 30 ms에 도달하기 전에 끝난 첫 번째 ON 구간만 Short를 낸다. 가로 단위는 ms다.

<!-- 다음 페이지 -->
#### LD·ST 실습

![LD 015 짧은 펄스 검출의 회로](figures/ld-015.svg)

**LD 015.** N1에서 TON의 이전 완료값을 읽는다. N2의 하강과 N4의 미완료를 조합해 Short를 만든다. N5에서만 Prev를 갱신한다.

**ST 예제**

```iecst
WasLong := OnTime.Q;
Fall := Prev AND NOT Raw;
OnTime(IN := Raw, PT := T#30ms);
Short := Fall AND NOT WasLong;
Prev := Raw;
```

**기억할 점.** 타이머를 리셋하는 호출에 이전 ON 구간의 완료 정보를 잃지 않게 한다.

## 3. 버튼을 누르는 패턴

### PLC-03-016 — 길게 누르기 검출 (Long Press Detection)

#### 핵심 개념

버튼이 일정 시간 이상 눌린 뒤에만 길게 누른 것으로 인정한다. TON은 IN이 연속해서 참인 시간이 PT에 도달할 때 Q를 켜므로 눌림 시간을 확인할 수 있다.

#### 예제로 이해하기

DebouncedButton을 1초 넘게 유지하면 Hold.Q가 켜진다. 버튼을 계속 눌러도 확인 동작은 한 번만 실행하도록 Hold.Q를 R_TRIG로 변환한다. 1초 전에 놓으면 Q와 LongPress 모두 생기지 않는다. 기계식 버튼이라면 먼저 안정된 버튼값을 만든다.

#### LD·ST 실습

![LD 016 길게 누르기 검출의 회로](figures/ld-016.svg)

**LD 016.** N1에서 눌림 시간을 확인하고, N2에서 타이머 완료의 첫 상승만 LongPress로 보낸다.

**ST 예제**

```iecst
Hold(IN := DebouncedButton, PT := T#1s);
LongEdge(CLK := Hold.Q);
LongPress := LongEdge.Q;
```

**기억할 점.** 길게 누르고 있는 상태와 시간이 처음 충족된 사건을 따로 쓴다.

### PLC-03-017 — 더블 클릭 검출 (Double Click Detection)

#### 핵심 개념

버튼의 두 번째 상승이 첫 번째 상승 뒤 정해진 시간 안에 오면 더블 클릭으로 인정한다. 이 예제의 클릭은 디바운스된 버튼의 눌림 에지다.

#### 예제로 이해하기

첫 클릭이 Armed를 켜면 다음 호출부터 TON이 300 ms 창을 센다. 창이 끝나기 전에 두 번째 클릭이 오면 DoubleClick이 한 스캔 참이고 창도 닫힌다. 타임아웃과 클릭이 같은 호출에 보이면 만료가 우선한다. 완료 신호가 관측되는 시점은 호출 주기에 좌우된다.

![첫 클릭의 시간 창과 두 번째 클릭](figures/double-click.svg)

**그림 5.** 첫 클릭이 창을 열고, 두 번째 클릭이 만료 전에 관측되어 DoubleClick을 만든다. 가로 단위는 ms다.

<!-- 다음 페이지 -->
#### LD·ST 실습

![LD 017 더블 클릭 검출의 회로](figures/ld-017.svg)

**LD 017.** N1에서 클릭을 잡고 N2가 이전 Armed로 창을 측정한다. N3에서 두 번째 클릭을 판단한 뒤 N4가 다음 Armed를 계산한다.

**ST 예제**

```iecst
Click(CLK := Button);
Window(IN := Armed, PT := T#300ms);
DoubleClick := Click.Q AND Armed AND NOT Window.Q;
Armed := NOT (Window.Q OR DoubleClick) AND
         (Armed OR Click.Q);
```

**기억할 점.** 시간 창의 시작뿐 아니라 끝 경계에서 어느 쪽을 우선하는지도 정한다.

### PLC-03-018 — 여러 번 클릭 집계 (Multi-click Detection)

#### 핵심 개념

첫 클릭으로 고정 시간 창을 열고, 열린 동안 들어온 클릭 수를 모아 창이 닫힐 때 결과를 한 번 보고한다. 두 번, 세 번처럼 개수가 다른 조작을 한 버튼에 배정할 수 있다.

#### 예제로 이해하기

첫 클릭을 포함해 500 ms 창 안에서 세 번 눌렀다면 완료 시 LastCount가 3이 된다. 여기서는 첫 클릭을 처리한 다음 호출부터 타이머가 동작하고, 만료와 겹친 클릭은 세지 않는다. Count는 255에서 포화하며 LastCount는 다음 창이 끝날 때까지 유지된다.

#### ST 예제

```iecst
Click(CLK := Button);
Window(IN := Active, PT := T#500ms);
Done := Active AND Window.Q;
IF Done THEN
    LastCount := Count;
    Count := 0;
ELSIF Click.Q AND (Count < 255) THEN
    Count := Count + 1;
END_IF;
Active := NOT Done AND (Active OR Click.Q);
```

**기억할 점.** 창이 닫힐 때 결과 복사, 계수 초기화, 동시 입력 처리 순서를 확인한다.

<!-- 다음 페이지 -->
#### LD 회로

![LD 018 여러 번 클릭 집계의 회로](figures/ld-018.svg)

**LD 018.** N3에서 만료를 판단한다. 완료면 N4가 Count를 복사한 뒤 N5가 0으로 지운다. 그 외에는 N6이 클릭 수를 더하고 N7이 다음 Active를 계산한다.

### PLC-03-019 — 버튼 토글 (Button Toggle)

#### 핵심 개념

버튼을 한 번 누를 때마다 저장한 상태를 반전한다. 눌린 수준으로 직접 반전하면 버튼을 누른 동안 매 스캔 상태가 바뀌므로 안정된 버튼의 상승 에지가 필요하다.

#### 예제로 이해하기

버튼 샘플이 0, 1, 1, 0, 1이라면 첫 눌림에서 Lamp가 1, 길게 누른 동안 1, 두 번째 눌림에서 0이 된다. 전원 투입 시 버튼이 이미 켜져 있을 때는 기동 정책에 따라 첫 펄스를 무시하거나 처리한다.

#### LD·ST 실습

![LD 019 버튼 토글의 회로](figures/ld-019.svg)

**LD 019.** N1에서 안정된 버튼의 새 상승을 PressPulse로 만들고, N2는 이전 Lamp와 PressPulse의 XOR 결과를 코일 하나에 쓴다.

**ST 예제**

```iecst
Press(CLK := DebouncedButton);
Lamp := Lamp XOR Press.Q;
```

**기억할 점.** 접점 바운스를 안정화한 뒤 한 번의 누름에 한 번만 토글한다.

## 4. 입력 안정화와 잡음 제거

### PLC-03-020 — 버튼 디바운스 (Button Debouncing)

#### 핵심 개념

기계식 버튼은 처음 닫히거나 열릴 때 여러 번 진동할 수 있다. ON과 OFF를 각각 일정 시간 연속해서 관측한 뒤에만 안정된 버튼값을 바꾸면 가짜 클릭을 줄일 수 있다.

#### 예제로 이해하기

버튼이 일시적으로 1이 되었다가 8 ms 만에 0으로 돌아온다면 20 ms ON 조건이 충족되지 않는다. 반대로 안정된 출력이 1이면 입력이 잠깐 0으로 떨어져도 20 ms OFF 조건을 채울 때까지 출력은 1이다. ON·OFF 응답이 달라야 하면 PT를 따로 설정한다.

![기계 접점의 반동을 평활한 버튼 신호](figures/debounce.svg)

**그림 6.** 연속 ON과 연속 OFF가 각각 기준 시간을 채워야 Button이 바뀐다. 가로 단위는 ms다.

<!-- 다음 페이지 -->
#### LD·ST 실습

![LD 020 버튼 디바운스의 회로](figures/ld-020.svg)

**LD 020.** N1의 A접점은 ON 확인용, N2의 B접점은 OFF 확인용이다. N3가 두 완료값으로 안정된 버튼 상태를 결정한다.

**ST 예제**

```iecst
HighTime(IN := Raw, PT := T#20ms);
LowTime(IN := NOT Raw, PT := T#20ms);
Button := NOT LowTime.Q AND (HighTime.Q OR Button);
```

**기억할 점.** 디바운스 시간은 잡음의 길이와 허용되는 버튼 응답 지연을 함께 고려해 정한다.

### PLC-03-021 — 하드웨어 디바운스 (Hardware Debounce)

#### 핵심 개념

입력 모듈의 필터나 외부 신호 조정 장치가 짧은 입력 흔들림을 제거한다. 일반 태스크는 이미 필터를 거친 채널값을 읽는다.

#### 예제로 이해하기

예를 들어 설정된 필터보다 짧은 스위치 반동이 입력 모듈을 통과하지 않으면 PLC는 버튼이 켜지는 장면을 한 번만 본다. 필터를 길게 잡으면 검출해야 할 짧은 펄스도 없어질 수 있다. 모듈에서 설정 가능한 폭, 상승·하강 지연, 포착 기능과 필터의 순서를 확인한다.

#### LD·ST 실습

![LD 021 하드웨어 디바운스의 회로](figures/ld-021.svg)

**LD 021.** N1은 장치의 필터가 적용된 채널을 읽는다. N2의 R_TRIG는 정제 후 PLC에 도착한 변화만 관측한다.

**ST 예제**

```iecst
Button := FilteredInput;
Press(CLK := Button);
Pressed := Press.Q;
```

**기억할 점.** 필터 시간과 검출하려는 가장 짧은 정상 신호를 함께 기록한다.

### PLC-03-022 — 소프트웨어 디바운스 (Software Debounce)

#### 핵심 개념

현재 입력이 바뀔 때마다 그 값을 후보로 저장한다. 후보가 설정된 시간 유지되면 결과를 그 값으로 바꾼다. 이 방식은 상승과 하강을 동일한 시간 조건으로 평가할 수 있다.

#### 예제로 이해하기

Raw가 0→1로 바뀌면 Changed가 1이고 안정 확인 타이머가 리셋된다. 이후 Raw가 1로 유지되면 타이머가 쌓인다. PT 전에 Raw가 다시 바뀌면 확인 시간이 다시 시작된다. 예제의 안정 시간은 첫 변화 다음 호출부터 센다.

#### LD·ST 실습

![LD 022 소프트웨어 디바운스의 회로](figures/ld-022.svg)

**LD 022.** N1은 입력 변경을 검출하고 N2가 후보를 기록한다. N3은 변경이 없는 동안만 TON을 동작시킨다. N4는 완료 시 후보를 쓰고, 완료 전에는 Debounced를 보존한다.

**ST 예제**

```iecst
Changed := Raw XOR Candidate;
Candidate := Raw;
Confirm(IN := NOT Changed, PT := T#25ms);
IF Confirm.Q THEN Debounced := Candidate; END_IF;
```

**기억할 점.** 후보를 먼저 덮어쓰면 변화 검출이 무력해지므로 비교한 뒤 저장한다.

### PLC-03-023 — ON 지연 디바운스 (ON Delay Debounce)

#### 핵심 개념

입력이 켜질 때만 일정 시간을 확인하고 꺼질 때는 바로 반영한다. 일시적으로 켜지는 신호를 거르면서 OFF 응답 지연을 줄이는 방법이다.

#### 예제로 이해하기

Raw가 10 ms만 켜졌다 꺼지면 30 ms TON의 Q는 끝내 참이 되지 않는다. Raw가 충분히 오래 켜졌다면 Q가 켜지고, 그 다음에 OFF가 관측되는 호출에서 곧바로 Q가 꺼진다. 예제의 즉시 반영은 PLC가 그 OFF를 읽은 호출을 뜻한다.

#### LD·ST 실습

![LD 023 ON 지연 디바운스의 회로](figures/ld-023.svg)

**LD 023.** N1의 TON을 Raw에 연결한다. Raw가 0으로 내려가면 완료 코일도 그 호출에서 0으로 갱신된다.

**ST 예제**

```iecst
OnFilter(IN := Raw, PT := T#30ms);
Filtered := OnFilter.Q;
```

**기억할 점.** 켜는 쪽에만 확인 시간을 적용한다.

### PLC-03-024 — OFF 지연 디바운스 (OFF Delay Debounce)

#### 핵심 개념

입력이 켜지면 바로 켜고, 입력이 꺼질 때만 일정 시간 지켜본다. 센서가 제품 표면의 작은 틈 때문에 잠깐 꺼질 때 ON 상태를 유지하는 데 쓸 수 있다.

#### 예제로 이해하기

Raw가 켜진 후 12 ms의 OFF 구간을 보였다고 하자. TOF가 40 ms로 설정되어 있다면 타이머가 만료하기 전에 Raw가 다시 1이 되어 출력은 계속 1이다. OFF가 40 ms 이상 유지되면 출력도 0이 된다.

#### LD·ST 실습

![LD 024 OFF 지연 디바운스의 회로](figures/ld-024.svg)

**LD 024.** N1의 TOF는 Raw가 참일 때 Q를 참으로 둔다. Raw가 거짓으로 전환되면 시간을 세고, PT가 지나도 거짓이면 Filtered를 끈다.

**ST 예제**

```iecst
OffFilter(IN := Raw, PT := T#40ms);
Filtered := OffFilter.Q;
```

**기억할 점.** OFF 지연은 실제 신호가 꺼지는 시각을 늦게 관측되게 하므로 지연 허용 범위를 확인한다.

### PLC-03-025 — 안정 상태 검출 (Stable State Detection)

#### 핵심 개념

입력이 바뀌지 않은 시간이 충분한지 Valid로 표현한다. 안정된 값이 0인지 1인지는 StateOut에서 따로 읽는다. 샘플링에서 같은 값이 반복된다는 의미이며 두 샘플 사이의 변화를 직접 측정하는 기법은 아니다.

#### 예제로 이해하기

시험 중 신호가 0으로 안정되면 Valid=1, StateOut=0이다. 그 다음 1로 바뀌면 Valid가 다시 0이고, 100 ms 동안 유지된 뒤 Valid=1, StateOut=1이 된다. 예제에서 Valid가 0인 동안 StateOut은 마지막 승인값을 유지한다.

<!-- 다음 페이지 -->
#### LD·ST 실습

![LD 025 안정 상태 검출의 회로](figures/ld-025.svg)

**LD 025.** N1에서 변화를 읽고 N2는 무변화 시간을 센다. N3은 Valid에 따라 StateOut을 새로 쓰거나 보존한다. N4에서 Prev를 갱신한다.

**ST 예제**

```iecst
Changed := Raw XOR Prev;
Hold(IN := NOT Changed, PT := T#100ms);
Valid := Hold.Q;
IF Valid THEN StateOut := Raw; END_IF;
Prev := Raw;
```

**기억할 점.** 값 자체와 그 값을 지금 사용해도 되는지를 별도 신호로 표현한다.

### PLC-03-026 — 순간 튐 필터링 (Glitch Filtering)

#### 핵심 개념

짧게 튀는 1을 지우고 일부 길이 이상의 입력만 전달한다. 이 실습은 시간 대신 연속 샘플 세 개가 1이어야 통과시키는 필터다.

#### 예제로 이해하기

Raw가 0, 1, 0으로 들어오면 세 샘플 조건을 채우지 못한다. 1이 세 호출 연속으로 관측된 시점부터 Filtered가 켜지고, 첫 0을 관측한 호출에 꺼진다. 주기가 10 ms면 세 샘플의 첫 번째와 세 번째 사이 간격은 20 ms이고, 물리 신호가 바뀐 시각과 첫 샘플의 위상은 별도다.

#### LD·ST 실습

![LD 026 순간 튐 필터링의 회로](figures/ld-026.svg)

**LD 026.** N1에서 현재와 두 과거 샘플을 검사한다. N2가 먼저 이전 Delay1을 읽고, N3에서만 Delay1에 현재 Raw를 저장한다.

**ST 예제**

```iecst
Filtered := Raw AND Delay1 AND Delay2;
Delay2 := Delay1;
Delay1 := Raw;
```

| 호출 | N | N+1 | N+2 | N+3 | N+4 | N+5 | N+6 |
| :-- | :--: | :--: | :--: | :--: | :--: | :--: | :--: |
| Raw | 0 | 1 | 0 | 1 | 1 | 1 | 0 |
| Filtered | 0 | 0 | 0 | 0 | 0 | 1 | 0 |

**기억할 점.** 샘플 개수로 정한 필터는 태스크 주기가 변하면 물리적인 검출 폭도 변한다.

## 5. 신호 이상과 전이 이력

### PLC-03-027 — 펄스 누락 검출 (Missing Pulse Detection)

#### 핵심 개념

규칙적으로 들어와야 하는 하트비트가 일정 시간 동안 보이지 않으면 누락을 표시한다. 감시 활성 조건을 두어 정상 정지나 초기 준비 중에 알람이 나는 것을 방지한다.

#### 예제로 이해하기

Pulse가 100 ms마다 한 번 오고 300 ms 동안 새 펄스가 없으면 누락으로 정했다고 하자. TON은 감시 중이고 Pulse가 없는 호출에서 시간을 센다. Pulse가 들어온 호출에는 IN이 0이 되어 다시 센다. 예제의 진단은 펄스가 다시 오면 자동으로 해제된다.

![펄스 간격이 허용 시간을 넘었을 때의 누락 표시](figures/heartbeat-gap.svg)

**그림 7.** 정상 감시 동안 펄스가 오지 않아 Missing이 켜지고, 다음 펄스에서 해제된다. 가로 단위는 ms다.

#### LD·ST 실습

![LD 027 펄스 누락 검출의 회로](figures/ld-027.svg)

**LD 027.** N1의 감시 A접점과 Pulse B접점이 둘 다 통과할 때만 TON이 누락 시간을 센다.

**ST 예제**

```iecst
Gap(IN := Monitoring AND NOT Pulse, PT := T#300ms);
Missing := Gap.Q;
```

**기억할 점.** 정상 펄스 간격에 통신·스캔 지연을 고려하고 감시가 시작되는 조건도 정한다.

### PLC-03-028 — ON 고착 검출 (Stuck ON Detection)

#### 핵심 개념

정상이라면 OFF가 되어야 하는 조건인데 입력이 계속 1일 때를 검출한다. 단순히 ON이 길다는 이유만으로 고착이라고 하면 정상 동작 중에도 경보가 생길 수 있다.

#### 예제로 이해하기

제품이 통과하고 경로가 비어 있어야 하는 조건 ExpectOff가 참인데 센서 Raw가 1이면 TON이 시간을 센다. 입력이 2초 이내에 꺼지거나 ExpectOff가 취소되면 시간이 리셋된다. 2초 동안 두 조건이 유지되면 StuckOn을 표시한다.

#### LD·ST 실습

![LD 028 ON 고착 검출의 회로](figures/ld-028.svg)

**LD 028.** N1에서 OFF가 기대되는 조건과 실제 ON을 직렬로 검사한다. 둘이 함께 참인 동안만 타이머가 진행된다.

**ST 예제**

```iecst
OnFault(IN := ExpectOff AND Raw, PT := T#2s);
StuckOn := OnFault.Q;
```

**기억할 점.** 고착을 판단하는 운전 조건과 허용 시간을 별도로 기록한다.

### PLC-03-029 — OFF 고착 검출 (Stuck OFF Detection)

#### 핵심 개념

장치가 동작해 센서가 켜져 있어야 하는데 입력이 계속 0일 때를 검출한다. 장치의 정상 이동 시간과 센서 래그가 끝날 때까지 기다리는 조건을 둔다.

#### 예제로 이해하기

예를 들어 검사 지그가 닫혔음을 확인하는 입력이 동작 요청 이후 2초 안에 들어와야 한다고 하자. ExpectOn이 켜진 뒤 Raw가 계속 꺼져 있으면 타이머가 만료된다. Raw가 먼저 들어오거나 동작 요청이 취소되면 타이머는 리셋된다.

#### LD·ST 실습

![LD 029 OFF 고착 검출의 회로](figures/ld-029.svg)

**LD 029.** N1의 ExpectOn 접점과 Raw B접점이 동시에 연결되면 TON이 진행된다. 시간이 채워지면 StuckOff가 켜진다.

**ST 예제**

```iecst
OffFault(IN := ExpectOn AND NOT Raw, PT := T#2s);
StuckOff := OffFault.Q;
```

**기억할 점.** 센서가 꺼져 있는 것과 켜져야 하는 운전 조건이 성립했다는 것을 구별한다.

### PLC-03-030 — 센서 채터링 검출 (Sensor Chattering Detection)

#### 핵심 개념

짧은 관측 창에서 켜짐과 꺼짐이 너무 자주 반복될 때 불안정한 신호로 표시한다. 관측 창과 전이 횟수 임계값을 검사하려는 공정 속도에 맞춘다.

#### 예제로 이해하기

예를 들어 1초 동안 양방향 전이가 6번 이상이면 채터링으로 기록한다. 외부에서 한 스캔짜리 WindowDone을 공급하면, 완료 스캔에서 이전 창의 Count를 먼저 읽어 결과를 내고 0으로 리셋한다. 같은 스캔에 발견된 전이는 새 창에 넣는다. Chatter는 다음 창 평가까지 유지된다.

#### ST 예제

```iecst
Changed := Raw XOR Prev;
IF WindowDone THEN
    Chatter := Count >= Limit;
    Count := 0;
END_IF;
IF Changed AND (Count < 65535) THEN
    Count := Count + 1;
END_IF;
Prev := Raw;
```

**기억할 점.** 창 마감과 전이가 동시에 생길 때 어느 창에 포함할지 정한다.

<!-- 다음 페이지 -->
#### LD 회로

![LD 030 센서 채터링 검출의 회로](figures/ld-030.svg)

**LD 030.** N1이 전이를 계산한다. N2·N3은 만료 때 Chatter를 갱신하고, N4가 계수를 0으로 만든다. N5는 이번 전이를 계수하고 N6이 Prev를 기록한다.

### PLC-03-031 — 센서 전이 계수 (Sensor Transition Counting)

#### 핵심 개념

입력 상승과 하강을 모두 사건으로 세는 방식이다. 변화가 매 스캔 일어나면 Changed가 연속 1일 수 있으므로, 이 예제는 Changed의 상승이 아니라 참인 호출마다 한 번씩 더한다.

#### 예제로 이해하기

예를 들어 0, 1, 0, 1을 관측하고 첫 값이 0이었던 것을 알고 있으면 전이는 세 번이다. ChangeCount가 최대값이면 더하지 않고 포화시킨다. Reset과 변화가 같은 호출에 오면 카운터만 0으로 만들고, Prev는 현재 값으로 맞춘다.

<!-- 다음 페이지 -->
#### LD·ST 실습

![LD 031 센서 전이 계수의 회로](figures/ld-031.svg)

**LD 031.** N1에서 양방향 전이를 표시한다. N2의 Reset이 우선이며, N3의 ADD는 Reset이 없는 Changed 호출마다 한 번씩 실행한다. N4에서 Prev를 보존한다.

**ST 예제**

```iecst
Changed := Raw XOR Prev;
IF Reset THEN
    ChangeCount := 0;
ELSIF Changed AND (ChangeCount < 65535) THEN
    ChangeCount := ChangeCount + 1;
END_IF;
Prev := Raw;
```

| 호출 | Raw | Prev | Changed | ChangeCount |
| :-- | :--: | :--: | :--: | :--: |
| N | 0 | 0 | 0 | 0 |
| N+1 | 1 | 0 | 1 | 1 |
| N+2 | 0 | 1 | 1 | 2 |
| N+3 | 1 | 0 | 1 | 3 |

**기억할 점.** 신호의 두 방향 전이를 모두 셀지, 한 방향만 셀지 구별한다.

## 제조사 문서 확인 지점

| 플랫폼 | 확인할 항목 |
| :-- | :-- |
| Schneider Electric Control Expert | R_TRIG·F_TRIG, TON·TOF·TP, 고속 입력과 펄스 포착을 지원하는 모듈 설정 |
| Siemens STEP 7 | 양·음의 에지 명령, IEC 타이머·카운터, S7-1200 입력 필터와 펄스 포착 |
| Rockwell Studio 5000 | ONS·OSR·OSF의 저장 비트와 초기화 동작, 타이머 명령 및 모듈 입력 필터 |
| CODESYS | Standard 라이브러리의 에지·타이머·카운터, 태스크 주기와 타이머 단위 |

프로그램에 적용하기 전에 개발 도구와 현장 모듈 버전에서 기동 상태, 시간 해상도, I/O 갱신 주기와 이벤트 유실 조건을 확인한다.

- IEC 61131-3, *Programmable controllers — Part 3: Programming languages*.
- Schneider Electric, *EcoStruxure Control Expert — Standard Block Library*, 33002519.
- Siemens, *SIMATIC S7-1200 Programmable Controller System Manual*, A5E02486680.
- Rockwell Automation, *Logix 5000 Controllers General Instructions Reference Manual*, 1756-RM003.
- CODESYS Standard Library, *R_TRIG*, *F_TRIG*, *TP*, *TON*, *TOF*, *CTU*.
