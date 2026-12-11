# PART 7. 수학 및 데이터 연산 최적화

이 파트는 입력, 중간 계산, 출력 자료형을 구분해 사용한다. 예제의 실수 계산은 별도 표기가 없으면 LREAL, 카운트와 인덱스는 해당 설명에 쓰인 부호와 폭을 따른다. 숫자 리터럴의 형 변환, 배열 파라미터와 함수 호출 구문은 사용하는 개발 환경에서 확인한다.

## 이 파트에서 배우는 것

입력값을 범위 안에 두는 클램프와 이전 상태를 기억하는 히스테리시스부터 시작한다. 표의 두 점 또는 네 점 사이를 보간하고, 센서 데이터를 정수와 실수로 다룰 때 어떤 오차가 생기는지 살핀다. 뒤쪽에서는 검색과 제곱근, 경로 분배, 이동평균과 누적 분산을 비교한다.

LD 회로의 N1, N2는 실행 순서다. 알고리즘이 긴 예제는 LD에서 호출하는 사용자 함수와 그 함수의 ST 본문을 함께 싣는다. 함수 정의는 별도 POU로 작성하고, ST의 호출부는 호출하는 프로그램에 둔다. 함수 본문의 계산 모델은 검토했으며, 실제 PLC 도구의 컴파일과 실행은 미실행이다.

## 1. 범위 제한과 보간

### PLC-07-001 — 최솟값과 최댓값 (MIN / MAX)

#### 핵심 개념

두 검사 채널의 측정값을 비교해 먼저 낮은 값이나 높은 값을 찾을 수 있다. MIN과 MAX는 호출할 때 받은 값에서 선택하며, 과거의 최대값을 저절로 저장하지 않는다.

#### 예제로 이해하기

시험 온도 A=18.5, B=22.0이면 Low=18.5, High=22.0이다. 극값의 채널 번호도 필요하다면 두 값이 같은 경우 어느 채널을 선택할지 정한다.

#### LD·ST 실습

![LD 001 최솟값과 최댓값의 회로](figures/ld-001.svg)

**LD 001.** N1은 낮은 값을, N2는 높은 값을 각각 쓴다. 과거 값은 비교에 들어가지 않는다.

**ST 예제**

```iecst
(* 같은 스캔에서 확보한 두 채널만 비교한다. *)
Low := MIN(A, B);
High := MAX(A, B);
```

**기억할 점.** 두 입력의 단위와 자료형을 맞춘 다음 비교한다.

### PLC-07-002 — 상하한 제한 (LIMIT / CLAMP)

#### 핵심 개념

화면에 입력한 설정값을 장치가 받는 범위에서만 사용한다. 하한보다 낮은 값은 하한으로, 상한보다 높은 값은 상한으로 고정한다.

#### 예제로 이해하기

허용 범위가 10–90이면 요청 3에 대한 결과는 10이고, 요청 95의 결과는 90이다. 하한이 상한보다 크면 설정 오류를 나타내며 이 예제의 결과 0은 Valid가 1일 때만 유효하다.

![같은 범위에서 세 가지 요청을 제한](figures/clamp.svg)

**그림 1.** 요청 3과 95는 각각 10과 90으로 제한되고 40은 그대로다.

<!-- 다음 페이지 -->
#### LD·ST 실습

![LD 002 상하한 제한의 회로](figures/ld-002.svg)

**LD 002.** N1에서 범위를 검사한다. N2는 LIMIT를 적용하고, N3는 설정이 무효인 경우에만 결과를 0으로 쓴다.

**ST 예제**

```iecst
Valid := LowLimit <= HighLimit;
IF Valid THEN
    Bounded := LIMIT(LowLimit, Requested, HighLimit);
ELSE
    Bounded := 0;
END_IF;
```

**기억할 점.** LIMIT의 인자 순서는 하한, 입력, 상한이다.

### PLC-07-003 — 포화 산술 (Saturation Arithmetic)

#### 핵심 개념

덧셈 결과가 정해진 범위를 넘으면 범위 끝에서 멈춘다. 입력과 출력 자료형이 좁을 때는 제한을 적용하기 전에 덧셈을 충분히 넓은 자료형에서 계산한다.

#### 예제로 이해하기

0–100 점유율에 93과 18을 더하면 수학적 합은 111이지만 출력은 100이다. 5에 −12를 더하면 출력은 0이다. 예제의 A와 B는 INT다.

#### LD·ST 실습

![LD 003 포화 산술의 회로](figures/ld-003.svg)

**LD 003.** N1·N2는 DINT로 확장하고 N3에서 합을 구한다. N4에서 물리 의미가 있는 0–100 범위로 포화한다.

**ST 예제**

```iecst
WideA := INT_TO_DINT(A);
WideB := INT_TO_DINT(B);
WideSum := WideA + WideB;
Result := LIMIT(DINT#0, WideSum, DINT#100);
```

**기억할 점.** 좁은 형식에서 먼저 넘친 값은 뒤늦게 LIMIT를 써도 복구할 수 없다.

### PLC-07-004 — 불감대 (Deadband)

#### 핵심 개념

작은 오차까지 매번 전달하면 출력이 계속 흔들릴 수 있다. 설정한 구간 안에서는 오차를 0으로 보고, 구간 밖에서는 예제처럼 원래 오차를 전달할 수 있다.

#### 예제로 이해하기

Band=2에서 오차 −2와 2는 모두 0으로 처리한다. 2.1은 2.1 그대로 전달한다. 이 형태는 경계에서 출력이 뛰므로 연속적인 응답이 필요하면 바깥쪽에서 Band를 빼는 형태를 검토한다.

| ErrorValue, Band=2 | −2.1 | −2 | 0 | 2 | 2.1 |
| :-- | :--: | :--: | :--: | :--: | :--: |
| Output | −2.1 | 0 | 0 | 0 | 2.1 |

#### LD·ST 실습

![LD 004 불감대의 회로](figures/ld-004.svg)

**LD 004.** N1이 절댓값을 구하고 N2가 불감대 밖인지 결정한다. N3의 SEL은 Outside가 참이면 원래 오차, 거짓이면 0을 쓴다.

**ST 예제**

```iecst
Magnitude := ABS(ErrorValue);
Outside := Magnitude > Band;
(* SEL은 조건이 거짓이면 두 번째, 참이면 세 번째 인자를 고른다. *)
Output := SEL(Outside, LREAL#0.0, ErrorValue);
```

**기억할 점.** 불감대의 폭과 경계에 포함할 값, 경계에서의 출력 정책을 명시한다.

### PLC-07-005 — 히스테리시스 (Hysteresis)

#### 핵심 개념

임계값 근처에서 경보가 들어왔다 꺼지는 일을 줄이려면 켤 때와 끌 때의 기준을 나눌 수 있다. 두 임계값 사이의 동작은 앞서 저장한 상태에 따라 달라진다.

#### 예제로 이해하기

15 이상에서 경보를 켜고 10 이하에서 끈다. 값이 12이면 아직 경보가 꺼져 있는 경우 계속 꺼지고 이미 켜져 있는 경우 계속 켜진다.

![값이 12일 때 이전 상태에 따라 경보가 다른 파형](figures/hysteresis.svg)

**그림 2.** 15에서 켠 경보는 값이 12로 떨어져도 유지되고 10에서 해제된다.

#### LD·ST 실습

![LD 005 히스테리시스의 회로](figures/ld-005.svg)

**LD 005.** N1 위쪽 가지는 값이 15 이상이면 경보를 켠다. 아래쪽 가지는 기존 경보가 켜져 있고 값이 10보다 클 때만 유지한다.

**ST 예제**

```iecst
(* 병렬 가지 하나는 경보를 켜고, 다른 가지는 기존 경보를 유지한다. *)
Alarm := (Value >= 15.0) OR (Alarm AND (Value > 10.0));
```

**기억할 점.** 중간값 하나만 시험하면 상태 기억이 보이지 않으므로 상승과 하강 순서를 각각 확인한다.

### PLC-07-006 — 선형 스케일링 (Linear Scaling)

#### 핵심 개념

센서 원시값의 범위를 공학 단위 범위로 비례 변환한다. 입력이 최소점에서 최대점까지 어느 위치에 있는지 먼저 비율로 구한다.

#### 예제로 이해하기

0–27648 카운트가 0–10 V라면 13824 카운트는 5 V다. 아래 예제는 원시값이 정의된 범위를 벗어나면 Valid를 내리고 결과를 0으로 표시한다.

| Raw | −1 | 0 | 13824 | 27648 |
| :-- | :--: | :--: | :--: | :--: |
| Valid | 0 | 1 | 1 | 1 |
| Volts | 0 | 0 | 5 | 10 |

<!-- 다음 페이지 -->
#### LD·ST 실습

![LD 006 선형 스케일링의 회로](figures/ld-006.svg)

**LD 006.** N1은 입력 범위를 확인한다. N2–N4가 실수 변환, 비율 계산, 출력 단위 변환을 수행한다.

**ST 예제**

```iecst
Valid := (Raw >= 0) AND (Raw <= 27648);
IF Valid THEN
    Ratio := DINT_TO_LREAL(Raw) / LREAL#27648.0;
    Volts := Ratio * LREAL#10.0;
ELSE
    Volts := 0.0;
END_IF;
```

**기억할 점.** 입력 범위의 두 끝과 중심값을 각각 대입해 단위와 기울기를 확인한다.

### PLC-07-007 — 선형 보간 (Linear Interpolation)

#### 핵심 개념

표에 정확히 없는 입력값에서 양옆 두 점을 연결해 값을 추정한다. 이 예제는 정렬된 점 사이만 사용하고, 구간 밖 값과 동일한 두 X 좌표는 거절한다.

#### 예제로 이해하기

두 점 (10, 20)과 (30, 60)에서 X=15이면 구간의 1/4이므로 Y=30이다. 고정 범위의 단위 변환인 선형 스케일링과 달리, 여기서는 고른 두 점이 구간을 결정한다.

#### ST 예제

```iecst
Valid := (X1 > X0) AND (X >= X0) AND (X <= X1);
IF Valid THEN
    T := (X - X0) / (X1 - X0);
    Y := Y0 + T * (Y1 - Y0);
ELSE
    Y := 0.0;
END_IF;
```

**기억할 점.** X0와 X1이 나란히 있더라도 서로 다른 좌표인지 먼저 확인한다.

<!-- 다음 페이지 -->
#### LD 회로

![LD 007 선형 보간의 회로](figures/ld-007.svg)

**LD 007.** N1의 구간 검사 뒤에만 분모를 계산해 나눈다. 유효하지 않은 호출에는 나눗셈 네트워크를 실행하지 않는다.

### PLC-07-008 — 쌍선형 보간 (Bilinear Interpolation)

#### 핵심 개념

두 축을 가진 표에서 네 모서리 값을 사용해 셀 내부를 추정한다. 각 행에서 가로로 보간한 뒤, 그 두 결과를 세로로 한 번 더 보간한다.

#### 예제로 이해하기

Z00=10, Z10=30, Z01=20, Z11=60에서 가로 비율 Tx=0.25, 세로 비율 Ty=0.5를 넣으면 두 가로 결과는 15, 30이고 최종값은 22.5다. Tx와 Ty는 이미 0–1로 검증된 비율이다.

![두 행에서 가로 보간한 뒤 세로로 보간](figures/bilinear.svg)

**그림 3.** 가로 보간 결과 15와 30의 중간값은 22.5다.

<!-- 다음 페이지 -->
#### LD·ST 실습

![LD 008 쌍선형 보간의 회로](figures/ld-008.svg)

**LD 008.** N1·N2에서 같은 가로 비율을 적용한 뒤 N3에서 세로 비율 하나를 적용한다. LERP01 블록 본체는 왼쪽 ST의 함수다.

**ST 예제**

```iecst
FUNCTION Lerp01 : LREAL
VAR_INPUT A : LREAL; B : LREAL; T : LREAL; END_VAR
Lerp01 := A + (B - A) * T;
END_FUNCTION

(* 호출부 *)
Row0 := Lerp01(Z00, Z10, Tx);
Row1 := Lerp01(Z01, Z11, Tx);
Z := Lerp01(Row0, Row1, Ty);
```

**기억할 점.** 셀의 네 모서리를 대입해 표의 행과 열이 뒤집히지 않았는지 확인한다.

### PLC-07-009 — 구간별 선형 근사 (Piecewise Linear Approximation)

#### 핵심 개념

하나의 직선으로 표현하기 어려운 곡선을 여러 직선 구간으로 근사한다. 먼저 입력 구간을 고른 뒤 그 구간의 기울기와 절편을 사용한다.

#### 예제로 이해하기

보정점을 (0,0), (50,32), (100,80)으로 잡는다. X=25이면 첫 구간에서 16, X=75이면 두 번째 구간에서 56이다. 예제는 X가 0–100으로 검증된 입력을 받으며 X=50에서는 양쪽 식이 32다.

<!-- 다음 페이지 -->
#### LD·ST 실습

![LD 009 구간별 선형 근사의 회로](figures/ld-009.svg)

**LD 009.** N1에서 구간을 고르고 참이면 N2, 거짓이면 N3–N5가 동작한다.

**ST 예제**

```iecst
First := X <= 50.0;
IF First THEN
    Y := X * 0.64;
ELSE
    Offset := X - 50.0;
    Y := 32.0 + Offset * 0.96;
END_IF;
```

**기억할 점.** 공유 경계점에서 두 식이 일치하는지와 범위 밖 값을 어떻게 처리할지 확인한다.

### PLC-07-010 — 다항식 근사 (Polynomial Approximation)

#### 핵심 개념

곡선 보정식을 낮은 차수의 다항식으로 표현할 수 있다. 호너 형식은 계수를 차례로 곱하고 더해 중간 항을 줄인다.

#### 예제로 이해하기

Y=2X²+3X+1을 (2X+3)X+1로 계산하면 X=2에서 15이다. 이 대수적 재배열로 불필요한 거듭제곱을 피할 수 있지만, 실제 근사 정확도는 보정 범위와 계수 피팅에 달려 있다.

#### LD·ST 실습

![LD 010 다항식 근사의 회로](figures/ld-010.svg)

**LD 010.** N1–N4가 호너 형식의 곱셈과 덧셈을 순서대로 처리한다.

**ST 예제**

```iecst
(* 호너 형식을 두 번의 곱셈과 두 번의 덧셈으로 평가한다. *)
Temp := 2.0 * X;
Inner := Temp + 3.0;
Product := Inner * X;
Y := Product + 1.0;
```

**기억할 점.** 다항식 계산이 맞는지와 실제 데이터를 충분히 잘 근사하는지는 별개로 확인한다.

### PLC-07-011 — 조회 테이블 (Lookup Table)

#### 핵심 개념

매 호출에 곡선을 계산하는 대신 검증된 표의 값을 인덱스로 읽을 수 있다. 배열을 읽기 전에 인덱스가 실제 선언 범위에 있는지 검사한다.

#### 예제로 이해하기

재고 등급 0–4에 대응하는 보정값 [0, 5, 11, 18, 27]을 두면 인덱스 3은 18이다. 유효하지 않은 인덱스로 배열을 먼저 읽으면 PLC 오류가 발생할 수 있으므로 검사를 선행한다.

#### LD·ST 실습

![LD 011 조회 테이블의 회로](figures/ld-011.svg)

**LD 011.** N1은 배열 범위를 검사하고 N2는 유효할 때만 Table[Index]를 읽는다. N3이 무효 입력을 처리한다.

**ST 예제**

```iecst
Valid := (Index >= 0) AND (Index <= 4);
IF Valid THEN
    Y := Table[Index];
ELSE
    Y := 0;
END_IF;
```

**기억할 점.** 표의 버전과 인덱스의 단위를 함께 관리한다.

## 2. 숫자 표현과 안전한 계산

### PLC-07-012 — 고정소수점 연산 (Fixed Point Arithmetic)

#### 핵심 개념

실수 대신 일정한 배율을 곱한 정수를 저장한다. 아래 예제는 실제 값 1.25를 125로 저장하는 100배 표현이다.

#### 예제로 이해하기

125×240은 중간 정수 30000이고, 저장 배율을 다시 100으로 맞추면 300이 된다. 결과가 실제로 뜻하는 단위는 3.00이다. 예제에서 두 입력은 DINT이고, 곱셈은 LINT에서 수행한다.

![고정소수점 입력, 중간곱과 결과 배율](figures/fixed-point.svg)

**그림 4.** 100배로 저장한 수 두 개를 곱하면 중간 배율은 10000이 된다.

<!-- 다음 페이지 -->
#### LD·ST 실습

![LD 012 고정소수점 연산의 회로](figures/ld-012.svg)

**LD 012.** N1·N2에서 자료형을 넓히고 N3에서 곱한 뒤 N4에서 배율을 되돌린다.

**ST 예제**

```iecst
WideA := DINT_TO_LINT(A100);
WideB := DINT_TO_LINT(B100);
Product := WideA * WideB;
Result100 := Product / LINT#100;
```

**기억할 점.** 배율, 중간값의 폭, 나눗셈 뒤 버림 또는 반올림 규칙을 정한다.

### PLC-07-013 — 부동소수점 연산 (Floating Point Arithmetic)

#### 핵심 개념

정수끼리 나눈 뒤 결과를 실수로 바꾸면 소수 부분이 이미 사라질 수 있다. 실수 비율이 필요하면 나누기 전에 피연산자를 변환한다.

#### 예제로 이해하기

Good=3과 Total=8의 비율은 0.375다. 정수 나눗셈을 먼저 하면 0이 된다. 예제는 Total이 양수일 때만 비율을 내보낸다.

<!-- 다음 페이지 -->
#### LD·ST 실습

![LD 013 부동소수점 연산의 회로](figures/ld-013.svg)

**LD 013.** N1이 분모를 검증하고 N2·N3에서 두 입력을 LREAL로 바꾼 뒤 N4에서 나눈다.

**ST 예제**

```iecst
Valid := Total > 0;
IF Valid THEN
    A := DINT_TO_LREAL(Good);
    B := DINT_TO_LREAL(Total);
    Ratio := A / B;
ELSE
    Ratio := 0.0;
END_IF;
```

**기억할 점.** 소수 부분이 필요한데 식의 입력 두 개가 모두 정수인지 확인한다.

### PLC-07-014 — 정수 연산 최적화 (Integer Arithmetic Optimization)

#### 핵심 개념

부호 없는 값의 2의 거듭제곱 나눗셈은 논리 시프트로 계산할 수 있다. 예제의 목표는 음수나 반올림을 다루지 않는 8개 단위 인덱스다.

#### 예제로 이해하기

값 41을 8로 나눈 정수 몫은 5다. 부호 없는 DWORD의 하위 세 비트를 버리고 오른쪽으로 세 칸 이동해도 5다. 어떤 표현이 빠른지는 사용 CPU로 측정하며, 상수 나눗셈을 컴파일러가 이미 최적화할 수 있다.

#### LD·ST 실습

![LD 014 정수 연산 최적화의 회로](figures/ld-014.svg)

**LD 014.** N1에서 비트열로 바꾸고 N2로 논리 시프트한다. N3은 결과를 부호 없는 정수로 돌린다.

**ST 예제**

```iecst
(* Count는 UDINT이며 결과는 8로 나눈 정수 몫이다. *)
Bits := UDINT_TO_DWORD(Count);
Shifted := SHR(Bits, 3);
Bucket := DWORD_TO_UDINT(Shifted);
```

**기억할 점.** 최적화 전후 결과를 범위 경계에서 비교하고, 처리시간은 따로 측정한다.

### PLC-07-015 — 오버플로 없는 덧셈 (Overflow-safe Arithmetic)

#### 핵심 개념

좁은 형식에 맞는 합인지 먼저 판정하고 나중에 결과를 변환한다. DINT 두 개를 그대로 더한 뒤 상한을 검사하면 합이 먼저 넘칠 수 있다.

#### 예제로 이해하기

2,147,483,640에 10을 더하면 DINT 최댓값을 초과한다. LINT에서 합을 계산하면 초과를 정확히 판단하고, 예제처럼 DINT 최댓값으로 포화할 수 있다.

<!-- 다음 페이지 -->
#### LD·ST 실습

![LD 015 오버플로 없는 덧셈의 회로](figures/ld-015.svg)

**LD 015.** N1–N3에서 합을 넓은 폭으로 계산하고 N4에서 범위를 제한한다. N5가 변경 여부를 표시한 뒤 N6에서 변환한다.

**ST 예제**

```iecst
A64 := DINT_TO_LINT(A);
B64 := DINT_TO_LINT(B);
WideSum := A64 + B64;
Lower := LINT#-2147483648;
Upper := LINT#2147483647;
Limited := LIMIT(Lower, WideSum, Upper);
Overflow := WideSum <> Limited;
Result := LINT_TO_DINT(Limited);
```

**기억할 점.** 제한된 값과 오버플로 발생 여부를 함께 반환한다.

### PLC-07-016 — 0 나눗셈 보호 (Division by Zero Protection)

#### 핵심 개념

분모가 0이거나 너무 작으면 나눗셈이 불능이거나 작은 측정 오차가 크게 증폭될 수 있다. 분모의 절댓값을 검사한 다음에만 DIV를 실행한다.

#### 예제로 이해하기

분자 10과 분모 2이면 몫은 5이다. 허용 최소 절댓값이 0.001일 때 분모 −0.0001은 무효다. 0으로 표시하는 결과와 정상적인 0의 몫은 Valid로 구분한다.

| Numerator | Denominator | Valid | Quotient |
| :--: | :--: | :--: | :--: |
| 10 | 2 | 1 | 5 |
| 10 | 0 | 0 | 0 |
| 10 | −0.0001 | 0 | 0 |

<!-- 다음 페이지 -->
#### LD·ST 실습

![LD 016 0 나눗셈 보호의 회로](figures/ld-016.svg)

**LD 016.** N1·N2는 유효성을 만든다. N3만 DIV를 활성화하고 N4는 무효값을 처리한다.

**ST 예제**

```iecst
Magnitude := ABS(Denominator);
Valid := Magnitude >= 0.001;
IF Valid THEN
    Quotient := Numerator / Denominator;
ELSE
    Quotient := 0.0;
END_IF;
```

**기억할 점.** 비교와 나눗셈을 한 식에 묶으면 런타임의 평가 순서에 의존할 수 있으므로 쓰기를 분리한다.

### PLC-07-017 — 모듈러 연산 (Modulo Arithmetic)

#### 핵심 개념

원형 버퍼에서 음수 오프셋을 사용할 때도 결과 위치를 0부터 M−1까지로 맞춘다. 정수 MOD가 음수 나머지를 줄 수 있으므로 결과가 음수면 양의 모듈러스를 더한다.

#### 예제로 이해하기

인덱스 −1과 M=8이면 정규화한 결과는 7이다. 이 예제의 M은 양수로 검증된 DINT이며 결과는 같은 DINT 범위를 사용한다.

#### LD·ST 실습

![LD 017 모듈러 연산의 회로](figures/ld-017.svg)

**LD 017.** N1에서 나머지를 구한다. N2·N3은 음수일 때만 한 바퀴를 더하고, 다른 경우에는 그대로 옮긴다.

**ST 예제**

```iecst
Remainder := Offset MOD Modulus;
IF Remainder < 0 THEN
    Index := Remainder + Modulus;
ELSE
    Index := Remainder;
END_IF;
```

**기억할 점.** 나머지의 부호가 달라지는 음수 입력과 정확한 배수를 둘 다 시험한다.

### PLC-07-018 — 반올림 (Rounding)

#### 핵심 개념

반올림은 가까운 정수나 자리로 값을 정리한다. 정확히 중간일 때는 짝수 쪽, 0에서 먼 쪽 등 사용할 정책을 정해야 한다.

#### 예제로 이해하기

Value는 절댓값이 2147483647.0 이하인 LREAL이다. 절댓값에서 정수부를 뺀 뒤 소수부를 0.5와 직접 비교한다. 소수부가 0.5 이상이면 정수부를 하나 늘리고 마지막에 원래 부호를 적용한다. WholeAbs와 Rounded는 DINT다.

| 입력 | 기대 결과 |
| :-- | :--: |
| −2.5 / 2.5 | −3 / 3 |
| −0.5 / 0.5 | −1 / 1 |
| −0.49999999999999994 / 0.49999999999999994 | 0 / 0 |

#### ST 예제

```iecst
Magnitude := ABS(Value);
WholeAbs := TRUNC(Magnitude);
WholeReal := DINT_TO_LREAL(WholeAbs);
Fraction := Magnitude - WholeReal;
Rounded := WholeAbs;
IF Fraction >= LREAL#0.5 THEN
    Rounded := Rounded + DINT#1;
END_IF;
IF Value < LREAL#0.0 THEN Rounded := -Rounded; END_IF;
```

**기억할 점.** 입력에 0.5를 먼저 더하면 0.5 바로 아래의 값도 중간 연산에서 1.0으로 바뀔 수 있다. 소수부를 직접 비교해 경계값을 구분한다.

<!-- 다음 페이지 -->
#### LD 회로

![LD 018 반올림의 회로](figures/ld-018.svg)

**LD 018.** N1–N4에서 절댓값의 정수부와 소수부를 구한다. N5에서 정수부를 복사하고 N6에서 소수부가 0.5 이상이면 1을 더한다. N7에서 음수의 부호를 복원한다.

### PLC-07-019 — 소수 부분 버리기 (Truncation)

#### 핵심 개념

소수 부분을 제거해 0 방향으로 이동한다. 항상 작은 정수 쪽으로 가는 내림과는 음수에서 결과가 다르다.

#### 예제로 이해하기

3.8을 버리면 3이고 −3.8은 −3이다. −3.8의 내림값은 −4이므로 두 연산을 바꾸어 쓰면 인덱스나 표시가 달라진다.

#### LD·ST 실습

![LD 019 소수 부분 버리기의 회로](figures/ld-019.svg)

**LD 019.** N1의 TRUNC 블록이 0 방향으로 소수 부분을 제거한다.

**ST 예제**

```iecst
(* Value는 대상 정수 자료형의 범위 안이다. *)
Whole := TRUNC(Value);
```

**기억할 점.** LREAL을 정수로 형 변환하는 명령이 반올림을 할 수도 있으므로 명시적인 TRUNC를 사용한다.

### PLC-07-020 — 정밀도 손실 (Precision Loss)

#### 핵심 개념

부동소수점의 유효 자릿수는 제한되어 있다. 큰 정수를 좁은 실수형으로 옮기면 1씩 증가하는 변화가 구별되지 않을 수 있다.

#### 예제로 이해하기

IEEE 754 단정밀도 REAL에서 16,777,216은 정확히 표현되지만 바로 다음 정수인 16,777,217은 표현되지 않는다. 예제는 두 카운트를 REAL과 LREAL로 각각 바꿔 증가가 구분되는지 확인한다.

<!-- 다음 페이지 -->
#### LD·ST 실습

![LD 020 정밀도 손실의 회로](figures/ld-020.svg)

**LD 020.** N1–N4는 같은 정수를 두 형식으로 변환한다. N5·N6은 각각의 차이를 계산한다.

**ST 예제**

```iecst
AsRealA := DINT_TO_REAL(A);
AsRealB := DINT_TO_REAL(B);
AsLongA := DINT_TO_LREAL(A);
AsLongB := DINT_TO_LREAL(B);
RealDiff := AsRealB - AsRealA;
LongDiff := AsLongB - AsLongA;
```

**기억할 점.** 증분이 중요하면 정수 상태를 보존하거나 충분한 정밀도를 가진 실수형을 선택한다.

### PLC-07-021 — 수치 안정성 (Numerical Stability)

#### 핵심 개념

수학적으로 같은 식도 중간값이 아주 크거나 아주 작으면 다른 결과가 날 수 있다. 두 수의 제곱합 제곱근은 큰 쪽으로 정규화한 뒤 계산하면 중간 제곱이 폭을 넘을 위험을 줄인다.

#### 예제로 이해하기

A=3, B=4에서는 최대 절댓값 4를 사용해 약 5를 구한다. A와 B가 모두 0이면 나누지 않는다. 입력은 유한한 LREAL이며 최종 크기가 그 범위 안이라고 가정한다.

#### LD·ST 실습

![LD 021 수치 안정성의 회로](figures/ld-021.svg)

**LD 021.** N1이 ST의 STABLENORM 함수를 호출한다. 함수는 Scale이 양수일 때만 정규화하고 제곱을 계산한다.

**ST 예제**

```iecst
FUNCTION StableNorm : LREAL
VAR_INPUT A : LREAL; B : LREAL; END_VAR
VAR Scale : LREAL; X : LREAL; Y : LREAL; END_VAR
Scale := MAX(ABS(A), ABS(B));
IF Scale > 0.0 THEN
    X := A / Scale;
    Y := B / Scale;
    StableNorm := Scale * SQRT(X * X + Y * Y);
ELSE
    StableNorm := 0.0;
END_IF;
END_FUNCTION

(* 호출부 *)
Magnitude := StableNorm(A, B);
```

**기억할 점.** 중간값이 아니라 최종 결과만 자료형 범위에 들어오는지 보는 것은 충분하지 않다.

## 3. 탐색과 반복 계산

### PLC-07-022 — 유클리드 알고리즘 (Euclidean Algorithm)

#### 핵심 개념

A를 B로 나눈 나머지를 구해 (A,B)를 (B,나머지)로 바꾸는 과정을 반복한다. B가 0이면 A가 최대공약수다. 아래 예제는 한 스캔에 한 번만 계산한다.

#### 예제로 이해하기

48과 18은 (18,12), (12,6), (6,0) 순서로 줄어든다. Start는 입력을 초기화하는 한 스캔 신호다. 계산을 진행하는 동안 Start가 다시 들어오면 새 입력부터 시작한다.

![48과 18의 유클리드 나머지 단계](figures/euclid.svg)

**그림 5.** B가 0이 된 마지막 단계의 A=6이 최대공약수다.

#### ST 예제

```iecst
IF Start THEN
    A := InA;
    B := InB;
    Active := TRUE;
ELSIF Active AND (B <> 0) THEN
    Remainder := A MOD B;
    A := B;
    B := Remainder;
END_IF;
Done := Active AND (B = 0);
```

**기억할 점.** 나머지를 구하기 전에 B의 0 여부를 검사하고, 입력 저장과 한 단계 계산을 구분한다.

<!-- 다음 페이지 -->
#### LD 회로

![LD 022 유클리드 알고리즘의 회로](figures/ld-022.svg)

**LD 022.** N1–N3이 시작 조건을 저장한다. N4가 진행 여부를 판단하고 N5–N7이 나머지, A, B를 차례대로 갱신한다.

### PLC-07-023 — 최대공약수 (Greatest Common Divisor)

#### 핵심 개념

두 수에서 공통으로 나누어떨어지는 가장 큰 양의 수다. 예제에서는 16비트 부호 없는 수를 받아 유클리드 알고리즘 전체를 함수 한 번에 실행한다.

#### 예제로 이해하기

48과 18의 최대공약수는 6이다. A=0, B=18이면 결과는 18이고 둘 다 0이면 구현 계약에 따라 0을 반환한다. 한 스캔에서 완료하고 싶을 때 입력 범위와 최악 반복 수를 검토한다.

<!-- 다음 페이지 -->
#### LD·ST 실습

![LD 023 최대공약수의 회로](figures/ld-023.svg)

**LD 023.** N1은 ST로 정의한 GCD16 함수의 두 입력에 숫자를 전달하고 공약수를 읽는다.

**ST 예제**

```iecst
FUNCTION Gcd16 : UINT
VAR_INPUT InputA : UINT; InputB : UINT; END_VAR
VAR A : UINT; B : UINT; R : UINT; END_VAR
A := InputA;
B := InputB;
WHILE B <> 0 DO
    R := A MOD B;
    A := B;
    B := R;
END_WHILE;
Gcd16 := A;
END_FUNCTION

(* 호출부 *)
Gcd := Gcd16(InputA, InputB);
```

**기억할 점.** 반복이 허용된 코드의 최악 실행 시간을 확인하고, 매 스캔 시간이 엄격하면 022의 단계형 패턴을 사용한다.

### PLC-07-024 — 최소공배수 (Least Common Multiple)

#### 핵심 개념

두 수를 모두 나누어떨어지게 하는 가장 작은 양의 배수다. 최대공약수로 한쪽을 먼저 나누고 다른 쪽을 곱하면 불필요하게 큰 중간곱을 피한다.

#### 예제로 이해하기

12와 18이면 최대공약수가 6이므로 (12÷6)×18=36이다. 어느 쪽이 0이면 이 예제는 0을 반환한다. 입력은 UINT이며 결과와 곱셈은 UDINT에 저장한다.

#### ST 예제

```iecst
Nonzero := (InputA <> 0) AND (InputB <> 0);
IF Nonzero THEN
    Gcd := Gcd16(InputA, InputB);
    Reduced := UINT_TO_UDINT(InputA / Gcd);
    Lcm := Reduced * UINT_TO_UDINT(InputB);
ELSE
    Lcm := 0;
END_IF;
```

**기억할 점.** 순서를 바꾸어 A×B를 먼저 구하면 중간 범위 요구가 커진다.

<!-- 다음 페이지 -->
#### LD 회로

![LD 024 최소공배수의 회로](figures/ld-024.svg)

**LD 024.** N1이 0 입력을 구분한다. N2–N6은 023의 함수를 호출하고 먼저 나눈 뒤 넓은 형식으로 곱한다. 0 입력은 N7에서 처리한다.

### PLC-07-025 — 이진 탐색 (Binary Search)

#### 핵심 개념

오름차순 배열에서 가운데 원소를 비교하고 후보 구간의 절반을 제거한다. 작은 배열에서는 선형 탐색보다 코드가 복잡할 수 있지만, 정렬된 큰 배열에서 비교 횟수의 차이가 커진다.

#### 예제로 이해하기

[4, 8, 15, 20, 31]에서 20은 인덱스 3이다. 9는 발견되지 않아 −1을 반환한다. 중복 키가 있다면 예제는 발견한 위치 하나를 반환한다.

![정렬된 다섯 원소에서 키 20을 찾는 두 비교](figures/binary-search.svg)

**그림 6.** 중간값 15보다 큰 쪽만 남겨 다음 비교에서 키를 찾는다.

<!-- 다음 페이지 -->
#### LD·ST 실습

![LD 025 이진 탐색의 회로](figures/ld-025.svg)

**LD 025.** N1이 정렬된 Snapshot과 Key로 SEARCH5를 호출한다. N2에서 반환 인덱스가 유효한지 검사한다.

**ST 예제**

```iecst
FUNCTION Search5 : INT
VAR_INPUT Values : ARRAY[0..4] OF DINT; Key : DINT; END_VAR
VAR Lo : INT; Hi : INT; Mid : INT; END_VAR
Lo := 0;
Hi := 4;
Search5 := -1;
WHILE Lo <= Hi DO
    Mid := Lo + (Hi - Lo) / 2;
    IF Values[Mid] = Key THEN
        Search5 := Mid;
        EXIT;
    ELSIF Values[Mid] < Key THEN
        Lo := Mid + 1;
    ELSE
        Hi := Mid - 1;
    END_IF;
END_WHILE;
END_FUNCTION

(* 호출부 *)
Index := Search5(Snapshot, Key);
Found := Index >= 0;
```

**기억할 점.** 탐색하면서 배열이 바뀌지 않게 하고, 최초·최후 중복 위치가 필요하면 비교 정책을 확장한다.

### PLC-07-026 — 빠른 거듭제곱 (Fast Exponentiation)

#### 핵심 개념

지수를 절반씩 줄이고 밑을 제곱한다. 현재 지수가 홀수일 때에만 누계에 해당 밑을 곱하면 모든 곱셈을 한 번씩 반복할 필요가 없다.

#### 예제로 이해하기

3의 5제곱은 3과 81을 곱해 243이다. 지수는 5→2→1→0으로 줄어든다. 예제는 Base가 0–100, Exponent가 0–9이며 결과는 ULINT다. 지수 0은 예제의 반환 규약상 1이다.

<!-- 다음 페이지 -->
#### LD·ST 실습

![LD 026 빠른 거듭제곱의 회로](figures/ld-026.svg)

**LD 026.** N1은 입력 범위를 전제로 POWER9를 호출해 ULINT 결과를 저장한다. 함수 본문은 ST로 제공한다.

**ST 예제**

```iecst
FUNCTION Power9 : ULINT
VAR_INPUT Base : UINT; Exponent : UINT; END_VAR
VAR Factor : ULINT; E : UINT; END_VAR
Factor := UINT_TO_ULINT(Base);
E := Exponent;
Power9 := 1;
WHILE E > 0 DO
    IF (E MOD 2) = 1 THEN
        Power9 := Power9 * Factor;
    END_IF;
    E := E / 2;
    IF E > 0 THEN
        Factor := Factor * Factor;
    END_IF;
END_WHILE;
END_FUNCTION

(* 호출부 *)
Result := Power9(Base, Exponent);
```

**기억할 점.** 결과뿐 아니라 사용하는 가장 큰 제곱 중간값도 자료형에 들어와야 한다.

### PLC-07-027 — 코디크 회전 (CORDIC Algorithm)

#### 핵심 개념

작은 각도의 회전을 방향만 바꿔 차례로 합치면 삼각함수에 접근할 수 있다. 회전마다 1, 1/2, 1/4, 1/8 배율과 해당 각도 표를 사용한다. 예제는 네 단계의 코사인 근사다.

#### 예제로 이해하기

입력 각도는 라디안으로 −π/2부터 π/2까지다. π/6의 코사인은 약 0.866이며, 네 단계 근사는 약 0.904로 차이가 난다. 정밀도가 요구되면 반복 횟수와 각도표, 이득 보정을 함께 조정한다.

<!-- 다음 페이지 -->
#### LD·ST 실습

![LD 027 코디크 회전의 회로](figures/ld-027.svg)

**LD 027.** N1에서 CORDICCOS4를 호출한다. ST 함수의 각 단계는 이전 X와 Y를 사용하며 NewX가 기존 X를 보호한다.

**ST 예제**

```iecst
FUNCTION CordicCos4 : LREAL
VAR_INPUT Angle : LREAL; END_VAR
VAR X : LREAL; Y : LREAL; Z : LREAL; NewX : LREAL;
    StepSize : LREAL; Direction : LREAL; I : INT;
    Turns : ARRAY[0..3] OF LREAL :=
        [0.7853981634, 0.4636476090, 0.2449786631, 0.1243549945];
END_VAR
X := 0.6088339125;
Y := 0.0;
Z := Angle;
StepSize := 1.0;
FOR I := 0 TO 3 DO
    IF Z >= 0.0 THEN Direction := 1.0;
    ELSE Direction := -1.0;
    END_IF;
    NewX := X - Direction * Y * StepSize;
    Y := Y + Direction * X * StepSize;
    X := NewX;
    Z := Z - Direction * Turns[I];
    StepSize := StepSize * 0.5;
END_FOR;
CordicCos4 := X;
END_FUNCTION

(* 호출부 *)
CosApprox := CordicCos4(Angle);
```

**기억할 점.** 각도 단위, 유효 회전 범위, 반복 횟수와 이득 보정값을 함께 검증한다.

### PLC-07-028 — 정수 제곱근 (Integer Square Root)

#### 핵심 개념

정수 제곱근은 제곱해도 N을 넘지 않는 가장 큰 정수다. 이진 탐색으로 후보를 줄이고, 후보의 제곱이 넘칠 수 있는 경우 나눗셈으로 바꾸어 비교한다.

#### 예제로 이해하기

N=26이면 5²=25, 6²=36이므로 결과는 5다. 최대 UDINT의 제곱근은 65,535다. 중간 후보 0은 별도로 처리해 0으로 나누지 않는다.

<!-- 다음 페이지 -->
#### LD·ST 실습

![LD 028 정수 제곱근의 회로](figures/ld-028.svg)

**LD 028.** N1의 INTSQRT32 함수는 실제 제곱 대신 N/Mid를 이용해 범위를 판정한다. 본체는 ST로 제공한다.

**ST 예제**

```iecst
FUNCTION IntSqrt32 : UDINT
VAR_INPUT N : UDINT; END_VAR
VAR Lo : UDINT; Hi : UDINT; Mid : UDINT; Fits : BOOL; END_VAR
Lo := 0;
Hi := MIN(N, UDINT#65535);
IntSqrt32 := 0;
WHILE Lo <= Hi DO
    Mid := Lo + (Hi - Lo) / 2;
    IF Mid = 0 THEN Fits := TRUE;
    ELSE Fits := Mid <= N / Mid;
    END_IF;
    IF Fits THEN
        IntSqrt32 := Mid;
        Lo := Mid + 1;
    ELSE
        Hi := Mid - 1;
    END_IF;
END_WHILE;
END_FUNCTION

(* 호출부 *)
Root := IntSqrt32(Input);
```

**기억할 점.** 완전제곱, 그 직전, 그리고 자료형의 최대값을 각각 확인한다.

### PLC-07-029 — 뉴턴–랩슨 근 찾기 (Newton–Raphson Method)

#### 핵심 개념

현재 추정값에서 함숫값과 기울기를 이용해 다음 추정값을 정한다. 양의 수의 제곱근 G를 구할 때는 G와 N/G의 평균으로 반복값을 개선할 수 있다.

#### 예제로 이해하기

N=9에서 G=4.5로 시작하면 첫 보정은 3.25, 두 번째는 약 3.0096이다. 예제는 N이 1–16인 실수 또는 0이라는 조건에서 다섯 번 반복한다. 다른 함수에서는 도함수 0과 발산을 별도로 다룬다.

<!-- 다음 페이지 -->
#### LD·ST 실습

![LD 029 뉴턴–랩슨 근 찾기의 회로](figures/ld-029.svg)

**LD 029.** N1은 SQRT5 함수를 호출한다. 함수 안에서 초기 추정값과 반복 한도를 고정한다.

**ST 예제**

```iecst
FUNCTION Sqrt5 : LREAL
VAR_INPUT N : LREAL; END_VAR
VAR G : LREAL; I : INT; END_VAR
IF N = 0.0 THEN
    Sqrt5 := 0.0;
ELSE
    G := MAX(1.0, N / 2.0);
    FOR I := 1 TO 5 DO
        G := (G + N / G) * 0.5;
    END_FOR;
    Sqrt5 := G;
END_IF;
END_FUNCTION

(* 호출부 *)
RootApprox := Sqrt5(Input);
```

**기억할 점.** 초기값과 입력 범위를 바꿨을 때는 오차 한도와 수렴을 다시 확인한다.

## 4. 누적 오차와 온라인 통계

### PLC-07-030 — 브레슨험 선분 분배 (Bresenham Algorithm)

#### 핵심 개념

정수 격자에서 한 축을 매번 한 칸 이동하고, 누적된 오차가 경계를 넘을 때만 다른 축을 한 칸 이동한다. 예제는 0 ≤ Dy ≤ Dx이며 Dx 양수인 증가 방향 한 구간에 한정한다.

#### 예제로 이해하기

Dx=5, Dy=2에 대해 초기 점 (0,0)은 Start에서 준비하고, 이후 Step마다 다음 (X,Y)를 계산한다. 다섯 단계 뒤 (5,2)에 도달한다. 같은 스캔에는 Start가 Step보다 우선한다.

![예제 선분에서 정수 Y와 실수 누계 비교](figures/grid-line.svg)

**그림 7.** 같은 다섯 스텝 끝에서 브레슨험과 DDA 모두 목표 Y=2에 도달한다.

#### ST 예제

```iecst
IF Start THEN
    X := 0; Y := 0;
    Err := Dx / 2;
ELSIF Step AND (X < Dx) THEN
    X := X + 1;
    Err := Err - Dy;
    IF Err < 0 THEN
        Y := Y + 1;
        Err := Err + Dx;
    END_IF;
END_IF;
```

**기억할 점.** 오차는 음수가 될 수 있으므로 부호 있는 자료형을 사용한다.

<!-- 다음 페이지 -->
#### LD 회로

![LD 030 브레슨험 선분 분배의 회로](figures/ld-030.svg)

**LD 030.** N1–N3이 원점을 초기화한다. N4 이후가 실제 Step을 계산하고 Err가 음수일 때만 Y를 증가시킨다.

### PLC-07-031 — 디지털 미분 분석기 (Digital Differential Analyzer)

#### 핵심 개념

일정한 간격으로 한 축을 이동하면서 대응 좌표의 실수 누계에 일정 증가량을 더한다. 표시할 위치는 실수 누계에서 양자화한다.

#### 예제로 이해하기

Dx=5, Dy=2이면 증가량은 0.4다. 누계는 0.4, 0.8, 1.2, 1.6, 2.0이 되고 0에서 양의 방향으로 가장 가까운 정수 위치를 표시한다. 아래 예제의 Dx는 양수이고 Dy는 음수가 아니다.

#### ST 예제

```iecst
IF Start THEN
    X := 0; YReal := 0.0; YShown := 0;
    StepY := DINT_TO_LREAL(Dy) / DINT_TO_LREAL(Dx);
ELSIF Step AND (X < Dx) THEN
    X := X + 1;
    YReal := YReal + StepY;
    YShown := TRUNC(YReal + 0.5);
END_IF;
```

**기억할 점.** 매 단계에서 반올림한 좌표를 다시 누적하지 않고, 실수 누계는 따로 보존한다.

<!-- 다음 페이지 -->
#### LD 회로

![LD 031 디지털 미분 분석기의 회로](figures/ld-031.svg)

**LD 031.** N1–N6이 원점과 기울기를 준비한다. 다음 네트워크에서 Step마다 실수 누계를 갱신한 뒤 화면의 정수 위치를 구한다.

### PLC-07-032 — 위상 누산기 (Phase Accumulator)

#### 핵심 개념

주기 위치를 담는 누산기에 일정 증가량을 더하고, 한 바퀴를 넘으면 나머지만 남긴다. 일정한 Tick 주기에서 증가량이 커질수록 회전이 빨라진다.

#### 예제로 이해하기

범위 0–999에서 Phase=950에 100을 더하면 Wrap이 한 스캔 참이고 새 위치는 50이다. 증가량과 현재값은 각각 0–999인 UDINT로 제한한다. Tick이 없는 호출에서는 위상을 유지한다.

#### LD·ST 실습

![LD 032 위상 누산기의 회로](figures/ld-032.svg)

**LD 032.** N1–N3이 Tick에 대응하는 합, 순환 펄스, 새 위상을 계산한다. N4는 위상이 앞 절반일 때 Wave를 켠다.

**ST 예제**

```iecst
Wrap := FALSE;
IF Tick THEN
    Sum := Phase + Increment;
    Wrap := Sum >= 1000;
    Phase := Sum MOD 1000;
END_IF;
Wave := Phase < 500;
```

**기억할 점.** Tick 누락과 위상 증가량의 바뀌는 시점을 출력 요구와 함께 검토한다.

### PLC-07-033 — 카한 보정 합산 (Kahan Summation)

#### 핵심 개념

매번 실수 합에 작은 값을 더할 때 반올림으로 빠진 부분을 보정값으로 기록한다. 다음 샘플에 보정을 적용해 작은 항의 누적 손실을 줄인다.

#### 예제로 이해하기

LREAL 순서 [1.0E16, 1.0, 1.0, −1.0E16]에서 단순한 순차 합은 0이 될 수 있지만, 표준 이진64 연산에서 아래 카한 식은 2를 유지한다. Reset은 합과 보정값을 함께 초기화한다.

#### ST 예제

```iecst
IF Reset THEN
    Sum := 0.0; Compensation := 0.0;
ELSIF Sample THEN
    Y := Value - Compensation;
    T := Sum + Y;
    Adjustment := T - Sum;
    Compensation := Adjustment - Y;
    Sum := T;
END_IF;
```

**기억할 점.** 컴파일러가 식을 임의로 재배열하면 보정이 사라질 수 있으므로 실행 결과를 확인한다.

<!-- 다음 페이지 -->
#### LD 회로

![LD 033 카한 보정 합산의 회로](figures/ld-033.svg)

**LD 033.** N1·N2가 리셋한다. N3–N7은 기존 Sum으로 보정을 계산하고 합계는 마지막에 바꾼다.

### PLC-07-034 — 웰퍼드 온라인 알고리즘 (Welford's Online Algorithm)

#### 핵심 개념

샘플을 모두 저장하지 않고 개수, 평균, 평균으로부터의 제곱편차 합 M2를 갱신한다. 큰 두 제곱합의 차를 구하는 방식보다 반올림 오차가 작아지는 경우가 많다.

#### 예제로 이해하기

샘플 2, 4, 6을 받으면 평균은 2, 3, 4가 되고 M2는 0, 2, 8이다. 초기 N, Mean, M2는 0이다. N이 UDINT 최댓값에 도달한 뒤 들어온 샘플은 SampleRejected로 표시하고 기존 통계를 보존한다.

![샘플 2, 4, 6의 온라인 평균과 제곱편차 합](figures/online-variance.svg)

**그림 8.** 세 번째 샘플 이후 평균은 4이고 M2는 8이다.

#### ST 예제

```iecst
SampleRejected := Sample AND (N = UDINT#4294967295);
UpdateStats := Sample AND NOT SampleRejected;
IF UpdateStats THEN
    N := N + UDINT#1;
    Delta := Value - Mean;
    Mean := Mean + Delta / UDINT_TO_LREAL(N);
    Delta2 := Value - Mean;
    M2 := M2 + Delta * Delta2;
END_IF;
```

**기억할 점.** Delta와 Delta2는 각각 갱신 전 평균과 갱신 후 평균을 사용한다.

<!-- 다음 페이지 -->
#### LD 회로

![LD 034 웰퍼드 온라인 알고리즘의 회로](figures/ld-034.svg)

**LD 034.** N1·N2에서 상한과 갱신 허가를 판정한다. 허가될 때만 N3–N7에서 개수와 평균을 갱신하고 N8–N10에서 제곱편차 합을 갱신한다.

### PLC-07-035 — 최근 구간 이동평균 (Running Mean)

#### 핵심 개념

최근 일정 개수의 샘플만 평균 내기 위해 원형 버퍼와 합계를 유지한다. 오래된 값을 빼고 새 값을 더하면 매번 버퍼 전체를 합산하지 않아도 된다.

#### 예제로 이해하기

창이 네 개이고 샘플 2, 4, 6, 8이 모두 들어오면 평균은 5다. 다음 값 10은 가장 오래된 2를 밀어내므로 평균이 7이 된다. History, Sum, Index, Count는 시작 시 0이다.

![이동 창이 채워진 뒤 오래된 값을 교체](figures/running-window.svg)

**그림 9.** 값 10이 들어오면 2를 빼고 10을 더해 평균이 7이 된다.

#### ST 예제

```iecst
IF Sample THEN
    Sum := Sum - History[Index] + Value;
    History[Index] := Value;
    Index := (Index + 1) MOD 4;
    IF Count < 4 THEN Count := Count + 1; END_IF;
    Mean := Sum / UDINT_TO_LREAL(Count);
END_IF;
```

**기억할 점.** 버퍼를 채우는 중에는 전체 창 크기보다 실제 누적 개수를 분모로 사용한다.

<!-- 다음 페이지 -->
#### LD 회로

![LD 035 최근 구간 이동평균의 회로](figures/ld-035.svg)

**LD 035.** N1–N5가 옛 값을 빼고 새 값과 인덱스를 저장한다. N6–N8은 실제로 채워진 개수로 나눈다.

### PLC-07-036 — 누적 분산 계산 (Running Variance)

#### 핵심 개념

034에서 갱신한 개수 N과 제곱편차 합 M2를 사용해 분산을 구할 수 있다. 전체 모집단을 보고 싶다면 M2/N이고, 표본으로 모집단을 추정하는 분산은 M2/(N−1)이다.

#### 예제로 이해하기

누적 샘플이 2, 4, 6이면 N=3이고 M2=8이다. 이 예제의 표본 분산은 4이다. N<2이면 결과를 무효로 표시한다.

| N | M2 | Valid | 표본 분산 |
| :--: | :--: | :--: | :--: |
| 1 | 0 | 0 | 0 |
| 2 | 2 | 1 | 2 |
| 3 | 8 | 1 | 4 |

<!-- 다음 페이지 -->
#### LD·ST 실습

![LD 036 누적 분산 계산의 회로](figures/ld-036.svg)

**LD 036.** N1이 표본의 최소 개수를 확인한다. N2–N4는 유효할 때만 분모를 만들고 분산을 계산하며 N5는 무효 상태를 처리한다.

**ST 예제**

```iecst
Valid := N > 1;
IF Valid THEN
    Divisor := UDINT_TO_LREAL(N - 1);
    Variance := M2 / Divisor;
ELSE
    Variance := 0.0;
END_IF;
```

**기억할 점.** 표본 분산인지 모집단 분산인지 출력 이름과 단위에 기록한다.

### PLC-07-037 — 증분 평균 (Incremental Average)

#### 핵심 개념

모든 누적 샘플의 평균을 한 개의 평균과 개수만으로 갱신한다. 새 값에서 현재 평균을 뺀 뒤 새 개수로 나누어 기존 평균에 반영한다.

#### 예제로 이해하기

평균이 10인 두 샘플에 16을 하나 더하면 새 평균은 12다. 새 집계의 초기 Count와 Mean은 0이다. Count가 UDINT 최댓값이면 다음 샘플을 거절하고 Count와 Mean을 유지한다. 최근 네 개만 집계하려면 PLC-07-035의 이동평균을 사용한다.

#### ST 예제

```iecst
SampleRejected := Sample AND (Count = UDINT#4294967295);
UpdateStats := Sample AND NOT SampleRejected;
IF UpdateStats THEN
    Count := Count + UDINT#1;
    Difference := Value - Mean;
    Mean := Mean + Difference / UDINT_TO_LREAL(Count);
END_IF;
```

**기억할 점.** 상한에 도달하면 집계 종료 또는 새 집계 시작을 호출 프로그램에서 결정한다.

<!-- 다음 페이지 -->
#### LD 회로

![LD 037 증분 평균의 회로](figures/ld-037.svg)

**LD 037.** N1·N2에서 상한과 갱신 허가를 판정한다. 허가된 샘플만 N3–N7에서 개수를 늘리고 평균에 반영한다.

### PLC-07-038 — 변경분만 반영하는 증분 계산 (Incremental Calculation)

#### 핵심 개념

여러 슬롯의 값을 합산할 때 한 슬롯만 변경되면 전체를 다시 계산할 필요가 없다. 기존 슬롯 값을 빼고 새 값을 더한 변경분만 총합에 적용한다.

#### 예제로 이해하기

[4, 6, 8]의 합이 18이고 인덱스 1을 9로 바꾸면 변경분은 3, 새 합은 21이다. Slot은 0–2 범위로 검증된 인덱스이며 슬롯과 합계는 같은 태스크에서 갱신한다.

<!-- 다음 페이지 -->
#### LD·ST 실습

![LD 038 변경분만 반영하는 증분 계산의 회로](figures/ld-038.svg)

**LD 038.** N1이 옛 슬롯을 읽는다. N2·N3은 변경분을 합계에 반영하고 N4에서 슬롯을 갱신한다.

**ST 예제**

```iecst
(* Changed는 새 값이 도착한 사건이다. *)
IF Changed THEN
    Previous := BySlot[Slot];
    Delta := NewValue - Previous;
    Total := Total + Delta;
    BySlot[Slot] := NewValue;
END_IF;
```

**기억할 점.** 버퍼나 그림자 값이 총합과 불일치하면 일정한 시점에 전체 계산으로 대조한다.

## 제조사 문서 확인 지점

| 플랫폼 | 확인할 항목 |
| :-- | :-- |
| Schneider Electric Control Expert | MIN·MAX·LIMIT, 산술 블록의 EN과 결과 핀, 실수와 정수형 변환 |
| Siemens STEP 7 | 비교·변환 명령, TRUNC, 수학 함수와 LREAL 범위 |
| Rockwell Studio 5000 | 제한·비교 및 수학 명령, 정수 나눗셈의 결과 자료형, 호출 블록의 실행 조건 |
| CODESYS | IEC 연산자, 형 변환과 반올림, 배열의 함수 파라미터 |

최악 실행 시간과 정확도를 실제 대상 CPU와 태스크에서 확인한다. 입력 분포, 자료형, 허용 오차가 바뀌면 예제에서 사용한 반복 한도와 경계 처리를 다시 검토한다.

- IEC 61131-3, *Programmable controllers — Part 3: Programming languages*.
- IEEE 754, *Standard for Floating-Point Arithmetic*.
- Schneider Electric, *EcoStruxure Control Expert — Standard Block Library*, 33002519.
- Siemens, *SIMATIC S7-1200 Programmable Controller System Manual*.
- Rockwell Automation, *Logix 5000 Controllers General Instructions Reference Manual*, 1756-RM003.
- B. P. Welford, *Note on a Method for Calculating Corrected Sums of Squares and Products*, Technometrics 4(3), 1962.
