# PART 4. 타이머 및 시간 제어 테크닉

이 파트는 단일 주기 태스크에서 조건을 읽고 타이머 블록을 매 호출 평가하는 모델을 사용한다. LD의 타이머 왼쪽 경로는 IN의 논리값을 뜻한다. IN이 0인 호출에도 블록은 실행된다. 타이머 인스턴스는 예제마다 따로 둔다. PT는 설정 시간, ET는 블록이 제공하는 경과 시간, Q는 타이머 결과다.

숫자 기반 예제는 같은 세션의 단조 시각을 밀리초 정수로 받는다. DeltaMs는 직전 호출부터 이번 호출까지의 측정된 간격이다. Credit은 직전과 이번 사이의 구간을 누적해야 하는지 알려 주는 입력이다. 나눗셈과 MOD의 PeriodMs는 양의 정수다. 032·033에서 다루는 좁은 자료형을 제외하고, 예제의 시각·시간값과 중간 합을 모두 담을 수 있는 정수형을 사용한다. 실제 PLC 컴파일과 실행은 미실행이다.

## 이 파트에서 배우는 것

**언제부터 시간을 재고, 무엇을 하면 초기화되는가**를 먼저 확인한다. TON·TOF·TP의 같은 입력을 비교하고, 이어서 시간을 유지하거나 다시 시작하는 방법, 반복 파형, 출력 공백, 타임아웃 감시를 다룬다.

타이밍 차트 한 칸은 관측 구간이다. 타이머의 PT와 실제 장치의 전환 시각은 태스크 호출 시점과 I/O 갱신에 따라 달라질 수 있다. LD 그림은 위에서 아래로 읽고, ST 코드와 함께 같은 입력을 대입해 본다.

## 1. 타이머 기본과 누적

### PLC-04-001 — 켜짐 지연 타이머 (TON)

#### 핵심 개념

입력이 계속 1인 시간이 설정값 PT에 도달하면 Q가 1이 된다. 스캔에서 읽은 입력값이 0으로 내려가면 비유지 TON의 Q와 경과 시간 ET가 초기화된다. INPUT이 잠깐 켜졌다 꺼질 때 결과가 필요하지 않은 경우에 맞는다.

#### 예제로 이해하기

준비 센서가 300 ms 연속 켜져야 검사 화면에 Ready를 표시한다고 하자. 200 ms에 꺼지면 다음 ON부터 새로 센다. 300 ms를 지나면 Q가 켜지고, 센서가 0으로 관측되는 호출에서 Q도 꺼진다.

![입력이 연속으로 유지된 뒤 TON의 출력이 켜지는 파형](figures/ton.svg)

**그림 1.** TON은 켜짐을 지연하고 센서의 꺼짐은 샘플링한 호출에 반영한다. 가로 단위는 ms다.

#### LD·ST 실습

![LD 001 켜짐 지연 타이머의 회로](figures/ld-001.svg)

**LD 001.** N1에서 Sensor를 TON의 IN에 연결한다. 입력이 거짓인 호출도 블록을 실행해야 Q와 ET가 초기화된다.

**ST 예제**

```iecst
(* 센서가 연속해서 켜진 시간만 센다. *)
OnDelay(IN := Sensor, PT := T#300ms);
Ready := OnDelay.Q;
```

**기억할 점.** TON의 PT는 입력이 연속해서 유지돼야 하는 시간이다.

### PLC-04-002 — 꺼짐 지연 타이머 (TOF)

#### 핵심 개념

IN이 1이 되면 Q가 켜진다. IN이 0으로 떨어진 뒤엔 Q를 곧바로 끄지 않고 PT만큼 유지한다. 지연 도중 입력이 다시 켜지면 만료를 취소한다.

#### 예제로 이해하기

감지 신호가 끊긴 뒤에도 시험 램프를 300 ms 유지한다고 하자. 100 ms 후 새 신호가 들어오면 램프는 그대로 켜져 있고, 다음 하강에서 새 지연이 시작된다. 지연은 PLC가 하강을 관측한 스캔부터 센다.

![입력이 끊긴 뒤 TOF의 출력이 300 ms 유지되는 파형](figures/tof.svg)

**그림 2.** TOF는 꺼짐을 지연하고 센서의 켜짐은 샘플링한 호출에 반영한다. 가로 단위는 ms다.

#### LD·ST 실습

![LD 002 꺼짐 지연 타이머의 회로](figures/ld-002.svg)

**LD 002.** N1에서 Sensor의 하강 이후 PT를 센다. 지연 동안 Lamp는 켜지고, 다시 상승하면 지연이 중단된다.

**ST 예제**

```iecst
OffDelay(IN := Sensor, PT := T#300ms);
Lamp := OffDelay.Q;
```

**기억할 점.** TOF의 지연 기준은 상승이 아니라 하강이다.

### PLC-04-003 — 펄스 타이머 (TP)

#### 핵심 개념

입력의 상승을 계기로 Q를 PT 동안 켜는 블록이다. 일반적인 IEC TP는 타이머가 동작 중일 때 들어오는 추가 상승으로 현재 펄스를 늘리지 않는다.

#### 예제로 이해하기

시험 버튼을 누르는 길이가 20 ms 또는 600 ms라도, 먼저 유효한 상승을 관측하면 300 ms의 출력 명령을 만든다. 입력이 계속 켜져 있어도 만료 후에는 출력이 꺼지며, 새 출력에는 다시 트리거가 필요하다.

![짧은 입력을 300 ms 출력으로 만든 TP 파형](figures/tp.svg)

**그림 3.** TP는 한 번의 상승으로 PT만큼 출력을 낸다. 가로 단위는 ms다.

#### LD·ST 실습

![LD 003 펄스 타이머의 회로](figures/ld-003.svg)

**LD 003.** N1의 Trigger가 TP를 시작한다. PT가 지나면 Trigger 상태와 무관하게 PulseOut을 끈다.

**ST 예제**

```iecst
PulseTimer(IN := Trigger, PT := T#300ms);
PulseOut := PulseTimer.Q;
```

**기억할 점.** 입력의 폭과 출력의 설정 폭을 구분해 타이밍 차트에서 확인한다.

### PLC-04-004 — 유지형 타이머 (Retentive Timer)

#### 핵심 개념

활성 조건이 끊어져도 이미 쌓인 시간을 보존하고, 다시 활성화되면 이어서 센다. 수집 중 일시 멈춤이 있는 검사처럼 누적 시간이 중요한 곳에서 일반 TON과 구별해 쓴다.

#### 예제로 이해하기

300 ms 목표에 180 ms가 이미 쌓였다면 일시 정지를 지나 다시 120 ms가 더해졌을 때 Done이 켜진다. 예제에서 Credit은 방금 끝난 관측 구간이 활성 상태였다는 표식이고, DeltaMs는 그 구간의 길이다.

<!-- 다음 페이지 -->
#### LD·ST 실습

![LD 004 유지형 타이머의 회로](figures/ld-004.svg)

**LD 004.** N1에서 초기화한다. N2·N3에서 활성 구간의 시간만 더하고 상한 300 ms로 제한한다. N4가 완료를 판단한다.

**ST 예제**

```iecst
IF Reset THEN
    ElapsedMs := 0;
ELSIF Credit AND (ElapsedMs < 300) THEN
    ElapsedMs := MIN(300, ElapsedMs + DeltaMs);
END_IF;
Done := ElapsedMs >= 300;
```

| 구간 | Reset | Credit | DeltaMs | ElapsedMs | Done |
| :-- | :--: | :--: | --: | --: | :--: |
| 첫 번째 활성 | 0 | 1 | 180 | 180 | 0 |
| 일시 중단 | 0 | 0 | 500 | 180 | 0 |
| 활성 재개 | 0 | 1 | 120 | 300 | 1 |
| 리셋 | 1 | 1 | 10 | 0 | 0 |

**기억할 점.** 활성 해제 시 저장값을 보존하는 동작과 전원 차단 후에도 변수가 유지되는 설정을 따로 확인한다.

### PLC-04-005 — 타이머 직렬 연결 (Timer Cascade)

#### 핵심 개념

첫 타이머의 완료를 다음 타이머의 입력에 연결하면 지연을 단계로 나눌 수 있다. 각 완료 신호를 별도로 볼 수 있어 어느 단계에서 기다리는지 찾기 쉽다.

#### 예제로 이해하기

준비 신호가 들어온 뒤 200 ms 동안 안정화하고, 이후 300 ms가 지나 알림을 켠다고 하자. 동일한 태스크에서 T1을 먼저 호출하고 T2를 호출하면, T1의 Q가 켜지는 호출에 T2가 시작한다. 준비 해제 시 두 비유지 TON이 순서대로 초기화된다.

#### LD·ST 실습

![LD 005 타이머 직렬 연결의 회로](figures/ld-005.svg)

**LD 005.** N1의 Ready를 N2의 IN에 넘긴다. 동일 태스크에서 N1이 앞에 있어야 N2가 새 완료값을 본다.

**ST 예제**

```iecst
Stage1(IN := Enable, PT := T#200ms);
Stage2(IN := Stage1.Q, PT := T#300ms);
Complete := Stage2.Q;
```

**기억할 점.** 누적 지연이 같더라도 중간 상태와 초기화 순서는 단계별로 확인한다.

### PLC-04-006 — 타이머 초기화 패턴 (Timer Reset Pattern)

#### 핵심 개념

일반 TON은 별도 리셋 핀 없이 IN이 0이면 초기화된다. 운전 조건과 리셋 요청을 한 식에 모아 타이머를 매 스캔 호출하면 초기화가 적용되는 호출을 확인할 수 있다.

#### 예제로 이해하기

Enable이 1인 상태에서 Reset을 한 호출 동안 1로 만들면 진행 중인 타이머가 리셋된다. 다음 호출에서 Reset이 풀리고 Enable이 유지되면 타이머가 처음부터 다시 시작한다.

#### LD·ST 실습

![LD 006 타이머 초기화 패턴의 회로](figures/ld-006.svg)

**LD 006.** N1의 Reset B접점이 열리면 IN이 0으로 전달된다. 블록 인스턴스 호출은 계속된다.

**ST 예제**

```iecst
Resettable(IN := Enable AND NOT Reset, PT := T#500ms);
Done := Resettable.Q;
```

**기억할 점.** 블록을 건너뛰는 것과 IN을 0으로 넣어 상태를 초기화하는 것은 동작이 다르다.

### PLC-04-007 — 시간 누적 (Timer Accumulation)

#### 핵심 개념

분리된 여러 활성 구간의 길이를 합산한다. 매 호출에서 단조 시각 차이로 얻은 DeltaMs에 활성 구간 표식 Credit을 적용한다. 한 번의 지연 완료가 아니라 총 활동량이 목적이다.

#### 예제로 이해하기

세 번의 검사 구간이 120, 80, 150 ms라면 결과는 350 ms다. 사이의 대기 시간은 Credit이 0이므로 더하지 않는다. 예제는 1,000,000 ms에서 포화한다.

#### LD·ST 실습

![LD 007 시간 누적의 회로](figures/ld-007.svg)

**LD 007.** N1은 Clear를 우선한다. Clear가 없고 활성 구간이면 N2가 합계를 만들고 N3가 상한을 적용한다.

**ST 예제**

```iecst
IF Clear THEN
    TotalMs := 0;
ELSIF Credit THEN
    TotalMs := MIN(1000000, TotalMs + DeltaMs);
END_IF;
```

**기억할 점.** 어느 시간 구간을 더하는지 먼저 정하고 자료형·포화 정책을 함께 둔다.

### PLC-04-008 — 타이머 일시 정지와 재개 (Timer Pause / Resume)

#### 핵심 개념

일시 정지 동안 쌓인 값을 보존하고, 재개 후 남은 시간만 더 센다. 앞선 구간의 길이를 누적하면 현재 스캔에서 바로 켜지거나 꺼지는 제어 요청과 경과 시간을 구분할 수 있다.

#### 예제로 이해하기

진행 중인 점검이 250 ms에서 멈췄다가 다시 시작되면 멈춘 동안은 250 ms로 남는다. 목표가 1,000 ms이면 이후 활성 구간을 750 ms 더 누적해야 완료된다. PrevRun은 직전 호출에서 확정한 운전 조건이다.

<!-- 다음 페이지 -->
#### LD·ST 실습

![LD 008 타이머 일시 정지와 재개의 회로](figures/ld-008.svg)

**LD 008.** N1은 초기화한다. N2·N3는 직전 운전 상태로 방금 끝난 구간을 더하고, N4는 다음 구간의 운전 조건을 기록한다. N5가 완료를 판단한다.

**ST 예제**

```iecst
IF Reset THEN
    AgeMs := 0;
ELSIF PrevRun THEN
    AgeMs := MIN(1000, AgeMs + DeltaMs);
END_IF;
PrevRun := Run AND NOT Pause AND NOT Reset;
Done := AgeMs >= 1000;
```

**기억할 점.** 일시 정지 명령을 읽은 호출까지의 시간과 그 다음 구간을 구분한다.

## 2. 재트리거와 반복 파형

### PLC-04-009 — 재트리거형 타이머 (Retriggerable Timer)

#### 핵심 개념

새 사건이 들어올 때마다 유지 종료 기준을 다시 시작한다. 일정 시간 동안 추가 이벤트가 없는지를 판단하거나, 마지막 검출 뒤에만 출력을 끄는 데 사용할 수 있다.

#### 예제로 이해하기

입력 사건이 첫 스캔에 발생하고 200 ms 뒤 다시 들어오면, 300 ms 기준의 종료 시각은 두 번째 사건 뒤로 밀린다. 이 예제는 사건 호출에서 TON을 리셋하고 다음 활성 호출부터 시간을 센다.

![두 번째 사건 이후 재트리거형과 TP의 종료 시점 비교](figures/retrigger.svg)

**그림 4.** 재트리거형은 두 번째 사건의 다음 활성 호출부터 시간을 다시 센다. 가로 단위는 ms다.

#### LD·ST 실습

![LD 009 재트리거형 타이머의 회로](figures/ld-009.svg)

**LD 009.** N1의 EventPulse B접점이 열리면 타이머가 리셋된다. N2는 사건을 다시 Active에 저장한다.

**ST 예제**

```iecst
WaitEnd(IN := Active AND NOT EventPulse, PT := T#300ms);
Active := NOT WaitEnd.Q AND (Active OR EventPulse);
```

**기억할 점.** 같은 스캔에 사건이 오면 재시작하며 실제 지연에는 호출 간격이 반영된다.

### PLC-04-010 — 비재트리거형 타이머 (Non-retriggerable Timer)

#### 핵심 개념

동작 중 들어온 트리거가 현재 펄스의 종료를 밀지 않는다. 일정한 길이로 표시를 한 번 켜는 데 적합하다.

#### 예제로 이해하기

300 ms 펄스 중 100 ms 시점에 또 상승이 들어와도 현재 출력은 첫 상승 기준으로 끝난다. 예제는 일반 TP 동작을 사용한다. 만료 경계와 정확히 겹친 입력의 처리까지 필요하면 런타임에서 시험한다.

#### LD·ST 실습

![LD 010 비재트리거형 타이머의 회로](figures/ld-010.svg)

**LD 010.** N1의 TP는 Event 상승을 받아 일정 폭을 만든다. 동작 중 이뤄지는 추가 상승은 새 폭으로 연결되지 않는다.

**ST 예제**

```iecst
Fixed(IN := Event, PT := T#300ms);
Active := Fixed.Q;
```

**기억할 점.** 중복 요청을 버리는 정책인지, 나중에 다시 처리해야 하는지 정한다.

### PLC-04-011 — 지연 펄스 (Delayed Pulse)

#### 핵심 개념

조건이 일정 기간 유지된 뒤 한 스캔만 참인 신호를 만든다. TON의 완료값은 조건이 유지되는 동안 계속 참이므로 그 상승을 별도로 검출한다.

#### 예제로 이해하기

센서가 400 ms 연속 켜지면 Delay.Q의 첫 상승에서 Fire가 한 번 나온다. 완료 스캔에 OFF를 읽으면 TON이 초기화되고 Fire는 나오지 않는다.

![TON의 완료 상승을 한 펄스로 만든 파형](figures/delayed-pulse.svg)

**그림 5.** Ready가 켜지는 첫 호출에만 Fire가 참이다. 가로 단위는 ms다.

#### LD·ST 실습

![LD 011 지연 펄스의 회로](figures/ld-011.svg)

**LD 011.** N1은 400 ms를 확인하고 N2가 Ready의 첫 상승을 잡는다.

**ST 예제**

```iecst
Delay(IN := Sensor, PT := T#400ms);
TargetEdge(CLK := Delay.Q);
Fire := TargetEdge.Q;
```

**기억할 점.** 지연이 끝났다는 상태와 프로그램에 건네는 한 번의 요청을 구분한다.

### PLC-04-012 — 주기적 펄스 발생기 (Periodic Pulse Generator)

#### 핵심 개념

단조 시각을 고정된 기간으로 나눈 구간 번호가 바뀔 때 펄스를 발생시킨다. 앞선 출력에서 다시 지연을 시작하는 방식보다 기준 시각이 밀리지 않는다.

#### 예제로 이해하기

PeriodMs가 100이면 NowMs가 95에서 103으로 옮겨가는 호출에 구간 번호가 0에서 1이 된다. 스캔이 크게 지연되어 여러 경계를 건너뛰면 예제는 펄스 하나만 내보낸다. 건수까지 필요하면 번호의 차이를 별도로 기록한다.

#### LD·ST 실습

![LD 012 주기적 펄스 발생기의 회로](figures/ld-012.svg)

**LD 012.** N1의 정수 나눗셈이 슬롯을 만든다. N2에서 바뀜을 확인하고 N3·N4에서 기억값을 갱신한다.

**ST 예제**

```iecst
Slot := NowMs / PeriodMs;
Pulse := Initialized AND (Slot <> PrevSlot);
PrevSlot := Slot;
Initialized := TRUE;
```

**기억할 점.** 분모는 양수로 두고, 누락된 경계를 여러 사건으로 복원할지 정한다.

### PLC-04-013 — 점멸 회로 (Flicker Circuit)

#### 핵심 개념

켜진 상태와 꺼진 상태를 번갈아 저장하고 두 타이머로 각 상태의 길이를 정한다. Run이 꺼지면 이 예제는 램프를 끄고 두 타이머를 초기 상태로 돌린다.

#### 예제로 이해하기

초기 Lamp=0이면 OffWait가 먼저 시간을 센다. 500 ms가 지나면 Lamp가 켜지고, 다음 호출부터 OnWait가 500 ms를 센다. 완료되면 다시 꺼진다. 전이 간격에 스캔 시간의 영향이 있음을 고려한다.

#### LD·ST 실습

![LD 013 점멸 회로의 회로](figures/ld-013.svg)

**LD 013.** N1·N2는 이전 Lamp 상태에 따라 하나씩 동작한다. N3의 코일이 다음 상태를 쓴다.

**ST 예제**

```iecst
OffWait(IN := Run AND NOT Lamp, PT := T#500ms);
OnWait(IN := Run AND Lamp, PT := T#500ms);
Lamp := Run AND NOT OnWait.Q AND (Lamp OR OffWait.Q);
```

**기억할 점.** 정지 후 램프와 타이머가 어떤 상태로 돌아가야 하는지 먼저 정한다.

### PLC-04-014 — 타이머 하나로 점멸 (Single-Timer Flicker)

#### 핵심 개념

TON의 완료값을 입력으로 되먹여, 완료 다음 호출에서 타이머를 초기화하고 주기를 반복한다. 완료가 한 호출 동안 참일 때 저장한 램프 상태를 반전한다.

#### 예제로 이해하기

점멸이 허용되면 타이머가 500 ms를 센 뒤 Lamp를 뒤집는다. 다음 호출에는 전에 Q가 참이었으므로 IN이 거짓이 되고, 그 다음 호출부터 새 지연이 시작된다. 따라서 실제 반전 간격에는 리셋과 스케줄 여유가 포함된다.

#### LD·ST 실습

![LD 014 타이머 하나로 점멸의 회로](figures/ld-014.svg)

**LD 014.** N1의 BeatDone B접점은 이전 호출의 Q를 읽는다. N2는 새 완료값과 Lamp를 XOR로 조합한다.

**ST 예제**

```iecst
Beat(IN := Run AND NOT Beat.Q, PT := T#500ms);
Lamp := Run AND (Lamp XOR Beat.Q);
```

**기억할 점.** 단일 TON의 자기 초기화는 리셋 호출을 포함하므로 절대 기준 주기와 차이가 난다.

### PLC-04-015 — 비대칭 점멸 회로 (Asymmetric Flicker)

#### 핵심 개념

켜지는 시간과 꺼지는 시간을 따로 주면 점멸 모양을 비대칭으로 만들 수 있다. 장치가 느린 맥박이나 짧은 경고 표시를 내는 경우에 맞다.

#### 예제로 이해하기

OFF 800 ms 뒤에 ON 200 ms로 설정하면 비교적 짧게 켜졌다 오래 꺼진다. 예제는 상태를 바꾼 다음 호출부터 다른 타이머를 시작하므로 실제 점유율에는 스캔 오차가 포함된다.

#### LD·ST 실습

![LD 015 비대칭 점멸 회로의 회로](figures/ld-015.svg)

**LD 015.** N1은 꺼짐 구간을 800 ms, N2는 켜짐 구간을 200 ms 센다. N3에서 출력의 다음 상태를 저장한다.

**ST 예제**

```iecst
OffHold(IN := Run AND NOT Lamp, PT := T#800ms);
OnHold(IN := Run AND Lamp, PT := T#200ms);
Lamp := Run AND NOT OnHold.Q AND (Lamp OR OffHold.Q);
```

**기억할 점.** 주기의 두 구간을 따로 측정해 실제 ON 비율을 확인한다.

## 3. 점유율과 펄스 분배

### PLC-04-016 — 점유율 발생기 (Duty Cycle Generator)

#### 핵심 개념

한 주기 동안 ON 상태인 시간의 비율을 점유율이라고 한다. 단조 시각을 주기로 나눈 나머지를 구하면 현재 주기의 위치를 알 수 있다.

#### 예제로 이해하기

PeriodMs=1,000이고 OnMs=250이면 주기의 처음 250 ms만 ON이다. Phase가 정확히 250인 호출에서는 꺼진다. OnMs=0과 OnMs=PeriodMs는 각각 계속 OFF와 계속 ON으로 동작한다.

#### LD·ST 실습

![LD 016 점유율 발생기의 회로](figures/ld-016.svg)

**LD 016.** N1이 주기 내 위치를 계산한다. N2의 비교 블록은 Phase가 OnMs보다 작을 때 Out을 켠다.

**ST 예제**

```iecst
Phase := NowMs MOD PeriodMs;
Out := Phase < OnMs;
```

| Phase | 0 ms | 249 ms | 250 ms | 999 ms |
| :-- | :--: | :--: | :--: | :--: |
| Out, OnMs=250 | 1 | 1 | 0 | 0 |

**기억할 점.** PeriodMs는 양수로 두고 OnMs는 0부터 주기까지의 범위에서 사용한다.

### PLC-04-017 — 펄스 폭 변조 (PWM)

#### 핵심 개념

주파수는 일정하게 두고 한 주기에서 ON인 시간만 바꾼다. 입력 점유율을 주기 경계에서만 적용하면 구간 중간에 명령이 바뀌어 출력이 한 주기에 두 번 켜지는 상황을 줄일 수 있다.

#### 예제로 이해하기

주기 100 ms에서 명령이 20 ms에서 70 ms로 바뀌면 지금 주기의 ON 길이는 20 ms로 끝내고 다음 주기부터 70 ms를 적용한다. 소프트웨어 출력의 최소 폭과 고정밀 주파수는 태스크 및 모듈 능력에 좌우된다.

![주기 중간에 도착한 폭 명령을 다음 주기부터 적용하는 파형](figures/pwm.svg)

**그림 6.** 첫 번째 주기의 ON 시간은 20 ms, 다음 주기의 ON 시간은 70 ms다.

#### ST 예제

```iecst
Slot := NowMs / PeriodMs;
Phase := NowMs MOD PeriodMs;
LoadDuty := NOT Initialized OR (Slot <> PrevSlot);
IF LoadDuty THEN
    OnMs := MIN(PeriodMs, DemandOnMs);
END_IF;
PwmOut := Phase < OnMs;
PrevSlot := Slot;
Initialized := TRUE;
```

**기억할 점.** 점유율을 받아들이는 시점과 물리 출력의 해상도를 함께 명시한다.

<!-- 다음 페이지 -->
#### LD 회로

![LD 017 펄스 폭 변조의 회로](figures/ld-017.svg)

**LD 017.** N1·N2에서 같은 시각으로 슬롯과 위상을 계산한다. N3·N4가 경계에서 명령을 확정한 뒤 N5가 출력을 비교한다.

### PLC-04-018 — 펄스 주파수 변조 (PFM)

#### 핵심 개념

펄스 한 번의 길이는 일정하게 두고 펄스 사이 간격을 바꾼다. 간격이 짧아지면 같은 시간 동안 펄스가 더 많이 나온다.

#### 예제로 이해하기

폭은 20 ms로 유지하면서 다음 펄스까지의 간격을 200 ms에서 400 ms로 바꾸면, 예제에서는 새 펄스를 발행하는 시점에 변경된 간격을 적용한다. PeriodMs는 펄스 폭보다 충분히 길고, TP가 펄스 사이에서 거짓인 IN을 관측해야 한다.

#### LD·ST 실습

![LD 018 펄스 주파수 변조의 회로](figures/ld-018.svg)

**LD 018.** N1에서 마감 시각을 비교한다. N2는 다음 마감을 저장하고 N3는 Due의 상승을 일정 폭의 출력으로 바꾼다.

**ST 예제**

```iecst
Due := NowMs >= NextAt;
IF Due THEN
    NextAt := NowMs + PeriodMs;
END_IF;
Width(IN := Due, PT := T#20ms);
PfmOut := Width.Q;
```

**기억할 점.** 주기가 스캔이나 펄스 폭에 가까워지면 누락이 발생할 수 있어 고속 출력 기능이 필요할 수 있다.

### PLC-04-019 — 펄스 밀도 변조 (Pulse Density Modulation)

#### 핵심 개념

슬롯마다 목표량을 오차 누계에 더한다. 누계가 기준 이상이면 이번 슬롯을 ON으로 표시하고 기준값을 빼 남은 오차를 다음 슬롯으로 넘긴다. 각 슬롯은 일정 길이의 출력 구간이다.

#### 예제로 이해하기

기준 10에 목표량 3이면 10슬롯 동안 3슬롯이 ON이다. 연속 ON인 슬롯은 물리 파형에서 붙어 보일 수 있다. 예제는 새 슬롯마다 한 번 호출하는 모델이며 Quota는 0부터 Scale 범위다.

![10슬롯 중 3슬롯에 펄스가 분배되는 파형](figures/pdm.svg)

**그림 7.** 4·7·10번째 슬롯의 누계는 각각 12, 11, 10이다. 기준과 같은 10도 ON이다.

<!-- 다음 페이지 -->
#### LD·ST 실습

![LD 019 펄스 밀도 변조의 회로](figures/ld-019.svg)

**LD 019.** N1이 누계를 계산하고 N2에서 기준 이상인 슬롯을 선택한다. N3은 ON일 때 기준값을 빼고, N4는 OFF일 때 누계를 그대로 저장한다.

**ST 예제**

```iecst
Sum := ErrAcc + Quota;
PulseSlot := Sum >= Scale;
IF PulseSlot THEN
    ErrAcc := Sum - Scale;
ELSE
    ErrAcc := Sum;
END_IF;
```

**기억할 점.** 같은 장기 평균이어도 ON 슬롯의 배치와 최대 연속 길이가 달라진다.

### PLC-04-020 — 버스트 제어 (Burst Control)

#### 핵심 개념

여러 고정 슬롯을 한 묶음으로 보고, 그중 일부를 연속해서 켠다. 주기 안에서 짧은 펄스를 잘게 나누는 대신 일정 구간을 묶어서 공급하는 방식이다.

#### 예제로 이해하기

교육용 표시에서 8슬롯 중 처음 3슬롯만 켠다고 하자. 슬롯 나머지가 0, 1, 2면 ON이고 3부터 7까지 OFF다. Slot은 외부에서 정의된 시간 경계에 맞춰 한 번씩 증가한다.

#### LD·ST 실습

![LD 020 버스트 제어의 회로](figures/ld-020.svg)

**LD 020.** N1이 현재 슬롯의 묶음 내 위치를 계산한다. N2는 처음 세 슬롯에서 BurstOn을 켠다.

**ST 예제**

```iecst
Index := Slot MOD 8;
BurstOn := Index < 3;
```

**기억할 점.** 버스트의 반복 구간과 연속 ON 구간을 따로 기록한다.

## 4. 유지 시간과 감시

### PLC-04-021 — 최소 ON 시간 (Minimum ON Time)

#### 핵심 개념

일반 운전 요청이 사라져도 출력이 켜진 후 일정 기간은 켜짐을 유지하는 패턴이다. 취소해야 하는 우선 조건을 공통 허가로 분리할 수 있다.

#### 예제로 이해하기

시험 표시가 켜진 뒤 500 ms 안에 Request가 취소되면 이전 RunCmd와 완료 전 조건이 출력을 유지한다. Permit이 0이면 즉시 명령이 꺼진다. 타이머는 RunCmd가 켜진 다음 호출부터 시간을 센다.

#### LD·ST 실습

![LD 021 최소 ON 시간의 회로](figures/ld-021.svg)

**LD 021.** N1이 이전 RunCmd의 ON 시간을 확인한다. N2의 Permit은 정상 요청과 유지 분기 모두에 적용된다.

**ST 예제**

```iecst
OnHold(IN := RunCmd, PT := T#500ms);
RunCmd := Permit AND (Request OR (RunCmd AND NOT OnHold.Q));
```

**기억할 점.** 최소 ON 조건이 작동하는 범위와 즉시 중단해야 하는 우선 조건을 정의한다.

### PLC-04-022 — 최소 OFF 시간 (Minimum OFF Time)

#### 핵심 개념

출력이 꺼진 뒤 일정 기간은 다시 켜지지 않도록 한다. 연속해서 들어오는 시작 요청 사이에 필요한 휴지 시간을 확보하는 용도다.

#### 예제로 이해하기

RunCmd가 꺼지면 OffHold가 다음 호출부터 시간을 센다. 500 ms 전에 Request가 다시 들어와도 RunCmd는 꺼져 있다. 이미 정상 ON이면 자기 상태가 허가 조건을 유지하고, Request나 Permit이 거짓이면 즉시 꺼진다.

#### LD·ST 실습

![LD 022 최소 OFF 시간의 회로](figures/ld-022.svg)

**LD 022.** N1은 꺼져 있는 동안만 시간을 센다. N2는 이미 켜졌거나 OFF 시간이 완료된 경우에만 요청을 통과시킨다.

**ST 예제**

```iecst
OffHold(IN := NOT RunCmd, PT := T#500ms);
RunCmd := Permit AND Request AND (RunCmd OR OffHold.Q);
```

**기억할 점.** 첫 기동 시에도 휴지 시간을 적용할지와 장치의 실제 정지 시점을 따로 확인한다.

### PLC-04-023 — 전환 공백 시간 (Dead Time)

#### 핵심 개념

한 명령이 꺼지고 다른 명령이 켜지기 전에 아무 명령도 없는 시간을 둔다. 이 실습은 A에서 B로 가는 방향의 명령 공백만 다룬다.

#### 예제로 이해하기

RequestA가 꺼지면 Gap이 100 ms를 센다. 그동안 RequestB가 참이어도 CmdB는 0이다. A가 다시 켜지는 호출에서는 Gap이 초기화되고 B도 꺼진다. 실제 장치의 공백이 필요하면 명령을 끈 시각 대신 확인된 OFF 피드백을 기준으로 삼는다.

![A가 꺼진 뒤 B가 켜지기까지의 100 ms 공백](figures/dead-time.svg)

**그림 8.** B 요청이 먼저 들어왔어도 A가 꺼진 뒤 100 ms 동안 B는 꺼져 있다. 가로 단위는 ms다.

<!-- 다음 페이지 -->
#### LD·ST 실습

![LD 023 전환 공백 시간의 회로](figures/ld-023.svg)

**LD 023.** N1이 A 명령을 정하고 N2가 OFF 구간을 센다. N3는 B 요청과 공백 완료를 함께 검사한다.

**ST 예제**

```iecst
CmdA := RequestA;
Gap(IN := NOT CmdA, PT := T#100ms);
CmdB := RequestB AND NOT CmdA AND Gap.Q;
```

**기억할 점.** 여기서 보장하려는 것은 A→B 방향의 논리 명령 간격이며 양방향 전환의 조건은 별도로 설계한다.

### PLC-04-024 — 타임아웃 감시 (Timeout Monitoring)

#### 핵심 개념

요청한 동작에 정해진 시간 안에 응답이 없으면 완료 지연을 표시한다. 기다리는 상태에서만 타이머를 돌리고 완료나 요청 취소가 들어오면 중단한다.

#### 예제로 이해하기

검사 요청을 낸 뒤 2초 동안 Reply가 없으면 Timeout이 1이다. Reply와 만료가 같은 호출에 보이면 이 예제에서는 Reply가 우선해 타이머 입력이 0이 된다. 경보를 나중까지 보존한다면 별도 래치와 해제 조건을 둔다.

#### LD·ST 실습

![LD 024 타임아웃 감시의 회로](figures/ld-024.svg)

**LD 024.** N1에서 요청과 미응답을 동시에 확인한다. Reply가 들어오면 감시가 풀린다.

**ST 예제**

```iecst
Watch(IN := Request AND NOT Reply, PT := T#2s);
Timeout := Watch.Q;
```

**기억할 점.** 타임아웃 시각과 완료 신호의 우선순위를 경계 사례로 시험한다.

### PLC-04-025 — 운전 시간 누계 (Operation Time Accumulation)

#### 핵심 개념

장치가 실제로 운전한 시간을 모아 정비 기준에 사용한다. 명령을 켠 시간이 아니라 운전 확인 피드백이 활성 상태였던 샘플 구간을 합산한다.

#### 예제로 이해하기

구동을 요청해도 실제 피드백이 늦는다면 요청부터 피드백까지는 운전 시간으로 세지 않는다. 예제는 이전 호출의 피드백을 이번 간격에 적용하고, ResetHours가 참이면 누계를 초기화한다. 영구 보존은 런타임의 보존 메모리 정책을 확인한다.

<!-- 다음 페이지 -->
#### LD·ST 실습

![LD 025 운전 시간 누계의 회로](figures/ld-025.svg)

**LD 025.** N1에서 누계를 초기화한다. N2·N3는 이전 피드백이 켜져 있었던 구간을 합산하고 상한을 적용한다. N4는 다음 구간의 피드백을 저장한다.

**ST 예제**

```iecst
IF ResetHours THEN
    RunMs := 0;
ELSIF PrevFeedback THEN
    RunMs := MIN(3600000000, RunMs + DeltaMs);
END_IF;
PrevFeedback := RunFeedback;
```

**기억할 점.** 단위 환산 시 잘라 버릴 수 있는 소수 시간은 표시·보고 단계에서만 처리한다.

## 5. 시각 계산과 여러 타이머

### PLC-04-026 — 경과 시간 측정 (Elapsed Time Measurement)

#### 핵심 개념

시작 사건에서 단조 시각을 저장하고 종료 사건에서 현재 시각과의 차이를 확정한다. 도중 요청이 들어와도 같은 측정의 시작을 덮어쓰지 않도록 상태를 둔다.

#### 예제로 이해하기

StartPulse가 1,200 ms에 발생하고 StopPulse가 1,730 ms에 오면 측정값은 530 ms다. 시작·종료가 동시에 들어오면 종료를 우선한다. 측정 중인 상태가 없을 때의 종료는 무시한다.

<!-- 다음 페이지 -->
#### LD·ST 실습

![LD 026 경과 시간 측정의 회로](figures/ld-026.svg)

**LD 026.** N1·N2는 종료된 측정의 결과를 저장하고 상태를 끈다. N3·N4는 종료가 없는 호출에서만 새 측정을 시작한다.

**ST 예제**

```iecst
IF StopPulse THEN
    IF Measuring THEN
        MeasuredMs := NowMs - StartMs;
        Measuring := FALSE;
    END_IF;
ELSIF StartPulse AND NOT Measuring THEN
    StartMs := NowMs;
    Measuring := TRUE;
END_IF;
```

**기억할 점.** 시작·종료 사건의 처리 순서와 중복 시작을 허용할지를 정한다.

### PLC-04-027 — 타임스탬프 차이 (Timestamp Difference)

#### 핵심 개념

두 사건의 시각을 같은 단위와 같은 기준으로 얻었는지 확인하고 간격을 계산한다. 이 예제는 같은 세션의 단조 밀리초 기록을 가정한다.

#### 예제로 이해하기

StartMs가 14,000이고 EndMs가 14,650이면 간격은 650 ms다. 기준 시계가 바뀌거나 끝값이 더 작다면 Valid를 내리고 간격을 0으로 표시한다. 주기형 카운터가 실제로 순환하는 시스템은 PART 4의 033 규칙으로 처리한다.

#### LD·ST 실습

![LD 027 타임스탬프 차이의 회로](figures/ld-027.svg)

**LD 027.** N1이 기준과 순서를 검증한다. N2·N3는 Valid에 따라 차이 또는 0을 저장한다.

**ST 예제**

```iecst
Valid := SameClock AND (EndMs >= StartMs);
IF Valid THEN
    DiffMs := EndMs - StartMs;
ELSE
    DiffMs := 0;
END_IF;
```

**기억할 점.** 시각 데이터와 함께 단위·기준·세션 식별 정보를 기록한다.

### PLC-04-028 — 타이머 없이 시간 재기 (Timing by Scan Count)

#### 핵심 개념

정해진 간격의 호출 수를 세어 대략적인 시간을 얻을 수 있다. IEC 타이머 블록이 필요 없지만 실제 스캔이 일정하다는 전제에 의존한다.

#### 예제로 이해하기

10 ms 주기에서 이미 완료된 활성 구간 여덟 개를 세면 약 80 ms다. Count가 100이면 완료로 보며 계속 증가시키지 않는다. 이 수치는 실제 시간으로 중요하게 쓰기 전에 지터와 누락 호출을 평가해야 한다.

#### LD·ST 실습

![LD 028 타이머 없이 시간 재기의 회로](figures/ld-028.svg)

**LD 028.** N1에서 초기화한다. N2는 활성으로 측정된 호출마다 한 번씩 센다. N3가 목표를 비교한다.

**ST 예제**

```iecst
IF Reset THEN
    Ticks := 0;
ELSIF Credit AND (Ticks < 100) THEN
    Ticks := Ticks + 1;
END_IF;
Done := Ticks >= 100;
```

**기억할 점.** 정밀한 시간을 얻으려면 호출 수와 실제 단조 시각 차이의 관계를 확인한다.

### PLC-04-029 — 시스템 클록 기반 타이머 (Clock-based Timer)

#### 핵심 개념

단조 시계에서 읽은 시각에 지연을 더해 목표 시각을 저장한다. 이후 호출에서 현재 시각이 목표에 도달했는지 판단한다.

#### 예제로 이해하기

1000 ms에 시작해 250 ms를 기다리려면 Deadline을 1250 ms로 저장한다. 스캔이 1248 ms에서 1254 ms로 진행되면 두 번째 호출에 완료를 본다. StartPulse가 다시 1이면 예제는 목표를 다시 계산한다.

#### LD·ST 실습

![LD 029 시스템 클록 기반 타이머의 회로](figures/ld-029.svg)

**LD 029.** N1은 마감 시각을 저장하고 N2는 감시를 켠다. N3에서 새 Deadline과 현재 시각을 비교한다.

**ST 예제**

```iecst
IF StartPulse THEN
    Deadline := NowMs + DelayMs;
    Armed := TRUE;
END_IF;
Done := Armed AND (NowMs >= Deadline);
```

**기억할 점.** 현재 시각과 지연의 합이 자료형에 들어오는지 확인하고 벽시계 조정의 영향을 받지 않는 시간원을 쓴다.

### PLC-04-030 — 타이머 배열 (Timer Array)

#### 핵심 개념

같은 로직을 여러 입력에 적용할 때 타이머 인스턴스를 채널마다 하나씩 둔다. 하나의 타이머에 여러 값을 차례로 넣으면 독립된 경과 시간과 Q가 보존되지 않는다.

#### 예제로 이해하기

입력 0이 먼저 켜지고 입력 1은 200 ms 늦게 켜지면 두 500 ms 타이머의 완료도 그만큼 차이가 난다. ST에서 배열 인스턴스가 지원되면 반복문을 사용하고, LD에서는 두 인스턴스 네트워크를 독립적으로 배치한다.

#### LD·ST 실습

![LD 030 타이머 배열의 회로](figures/ld-030.svg)

**LD 030.** N1은 채널 0 전용, N2는 채널 1 전용 인스턴스를 사용한다. 두 인스턴스 모두 매 호출 실행한다.

**ST 예제**

```iecst
FOR I := 0 TO 1 DO
    Delay[I](IN := InputBit[I], PT := T#500ms);
    Ready[I] := Delay[I].Q;
END_FOR;
```

**기억할 점.** 반복해서 호출하는 코드의 공유와 타이머 상태의 공유를 구분한다.

### PLC-04-031 — 다중 채널 공용 타이머 관리 (Shared Timer across Channels)

#### 핵심 개념

동시에 한 채널만 시간을 재는 요구라면 선택한 소유자 한 명을 기록하고 공용 타이머를 그 채널에만 연결할 수 있다.

#### 예제로 이해하기

대기 중 두 요청이 오면 채널 A가 우선이다. A가 소유하는 동안 B는 이전 시간에 접근하지 않는다. Release 호출에 Owner를 0으로 만들어 타이머 입력을 0으로 평가하고, 다음 호출부터 다시 소유권을 받을 수 있다.

#### ST 예제

```iecst
IF Release THEN
    Owner := 0;
ELSIF Owner = 0 THEN
    IF ReqA THEN Owner := 1;
    ELSIF ReqB THEN Owner := 2;
    END_IF;
END_IF;
Shared(IN := Owner <> 0, PT := T#500ms);
DoneA := Shared.Q AND (Owner = 1);
DoneB := Shared.Q AND (Owner = 2);
```

| 호출 | ReqA | ReqB | Release | Owner | Shared.IN |
| :-- | :--: | :--: | :--: | :--: | :--: |
| 대기 중 동시 요청 | 1 | 1 | 0 | 1 | 1 |
| A 소유 중 | 0 | 1 | 0 | 1 | 1 |
| A 해제 | 0 | 1 | 1 | 0 | 0 |
| 다음 호출 | 0 | 1 | 0 | 2 | 1 |

**기억할 점.** 재배정 전에 타이머를 초기화할 스캔을 확보하고 동시에 여러 채널을 재려면 개별 인스턴스를 둔다.

<!-- 다음 페이지 -->
#### LD 회로

![LD 031 다중 채널 공용 타이머 관리의 회로](figures/ld-031.svg)

**LD 031.** N1은 기존 소유자가 비어 있는지 먼저 기록한다. N2–N4가 배정과 해제를 처리한 다음 N5가 타이머를 호출한다. N6·N7에서 완료를 소유자에게 전달한다.

### PLC-04-032 — 타이머 오버플로 처리 (Timer Overflow Handling)

#### 핵심 개념

누적 시간에 사용한 자료형의 최대값이 가까워질 때 더하기 전에 남은 범위를 확인한다. 이미 넘친 뒤 값을 비교하면 일반적인 숫자 순서로는 오버플로를 찾기 어렵다.

#### 예제로 이해하기

상한 65,535에서 현재값이 65,530이고 이번 변화량이 10이면 더하기 전에 남은 공간이 5임을 확인한다. 예제는 추가 요청이 남은 공간보다 크면 값을 65,535로 고정하고 Overflow를 표시한다.

<!-- 다음 페이지 -->
#### LD·ST 실습

![LD 032 타이머 오버플로 처리의 회로](figures/ld-032.svg)

**LD 032.** N1에서 남은 범위를 계산한다. N2가 오버플로 여부를 결정한 뒤 N3·N4가 포화 또는 덧셈을 선택한다.

**ST 예제**

```iecst
Room := 65535 - AgeMs;
Overflow := DeltaMs > Room;
IF Overflow THEN
    AgeMs := 65535;
ELSE
    AgeMs := AgeMs + DeltaMs;
END_IF;
```

| AgeMs | DeltaMs | Room | Overflow | 갱신값 |
| --: | --: | --: | :--: | --: |
| 65530 | 5 | 5 | 0 | 65535 |
| 65530 | 10 | 5 | 1 | 65535 |

**기억할 점.** 현재값이 이미 정상 범위에 있는지 확인하고 오버플로 정책을 먼저 결정한다.

### PLC-04-033 — 시간 카운터 순환 처리 (Wrapping Time Counter)

#### 핵심 개념

고정 폭 하드웨어 시간 카운터는 최대에 도달하면 0으로 돌아갈 수 있다. 두 샘플 사이에 전체 한 바퀴를 돌지 않았다는 전제에서 한 번의 순환을 보정한다.

#### 예제로 이해하기

16비트 카운터에서 이전 값이 65,530이고 현재값이 4라면, 이전 값부터 0까지 6틱, 이어서 4틱이 지나 총 10틱이다. 65,536과 중간 계산을 담을 수 있는 넓은 정수형으로 변환해 계산한다.

#### ST 예제

```iecst
IF NowTick >= PrevTick THEN
    DeltaTicks := NowTick - PrevTick;
ELSE
    DeltaTicks := (65536 - PrevTick) + NowTick;
END_IF;
PrevTick := NowTick;
```

| PrevTick | NowTick | 계산 | DeltaTicks |
| --: | --: | :-- | --: |
| 100 | 118 | 118 − 100 | 18 |
| 65530 | 4 | (65536 − 65530) + 4 | 10 |

**기억할 점.** 최대 샘플 간격이 카운터의 한 바퀴보다 짧아야 경과 시간을 복원할 수 있다.

<!-- 다음 페이지 -->
#### LD 회로

![LD 033 시간 카운터 순환 처리의 회로](figures/ld-033.svg)

**LD 033.** N1이 순환을 감지한다. 순환이 없으면 N2로 차이를 구하고, 순환했으면 N3·N4로 남은 틱과 현재 틱을 합친다. N5에서만 이전 샘플을 갱신한다.

## 제조사 문서 확인 지점

| 플랫폼 | 확인할 항목 |
| :-- | :-- |
| Schneider Electric Control Expert | TON·TOF·TP의 Q와 ET, 태스크 주기, 보존 메모리 및 시스템 시간 함수 |
| Siemens STEP 7 | IEC 타이머 인스턴스, TONR의 누적 및 리셋 조건, 주기 인터럽트와 시간원 |
| Rockwell Studio 5000 | TON·TOF·RTO 실행 조건, RES 초기화, 타이머 상태 구조 및 프리스캔 |
| CODESYS | Standard 타이머, 단조 시간 함수와 해상도, 함수 블록 배열·보존 변수 |

제품과 런타임의 버전에 맞는 문서에서 시간 자료형의 범위, 기동 상태, 입력·출력 갱신 주기, 고속 출력의 한계를 확인한다.

- IEC 61131-3, *Programmable controllers — Part 3: Programming languages*.
- Schneider Electric, *EcoStruxure Control Expert — Standard Block Library*, 33002519.
- Siemens, *SIMATIC S7-1200 Programmable Controller System Manual*, A5E02486680.
- Rockwell Automation, *Logix 5000 Controllers General Instructions Reference Manual*, 1756-RM003.
- CODESYS Standard Library의 *TON*, *TOF*, *TP* 및 시스템 시간 라이브러리 문서.
