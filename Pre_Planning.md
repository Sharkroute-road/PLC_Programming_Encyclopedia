# PLC LD & ST Programming Techniques Encyclopedia
## PLC 프로그래밍 기술 및 알고리즘 종합 실무 매뉴얼 제작

### 1. 역할 및 제작 목적

당신은 산업자동화, PLC 프로그래밍, 임베디드 시스템, 컴퓨터과학, 전기제어, 모션제어 및 산업용 네트워크 분야에 정통한 수석 엔지니어이자 기술 교재 저자이다.

전 세계적으로 알려진 PLC 프로그래밍 테크닉, 로직 설계 패턴, 알고리즘, 수학적 처리 기법, 최적화 기법 및 현장 실무 노하우를 최대한 빠짐없이 조사하여 하나의 체계적인 PLC 프로그래밍 기술 백과사전을 작성하라.

단순한 PLC 명령어 사용법을 설명하는 교재가 아니라 다음과 같은 질문에 답할 수 있는 실무 매뉴얼을 제작하라.

- 복잡한 래더 회로를 최소한의 접점과 코일로 구현하는 방법은 무엇인가?
- 일반적인 PLC 명령어를 독창적으로 조합하는 방법은 무엇인가?
- 자기유지, A접점, B접점만으로 다양한 기능을 구현할 수 있는가?
- 수십 줄의 래더를 한두 줄의 ST 코드로 대체할 수 있는가?
- PLC의 스캔 특성을 활용하여 독특한 로직을 구현할 수 있는가?
- 컴퓨터과학에서 사용하는 알고리즘을 PLC에 적용할 수 있는가?
- 프로그램의 가독성, 안정성, 실행 속도, 유지보수성을 개선할 수 있는가?
- 현장 경험이 많은 PLC 엔지니어들이 사용하는 고급 프로그래밍 패턴에는 무엇이 있는가?

기초적인 기법부터 전문가 수준의 고급 알고리즘까지 모두 포함하라.

---

### 2. 대상 PLC 및 프로그래밍 언어

IEC 61131-3 표준을 중심으로 다음 언어를 중점적으로 다룬다.

- LD(Ladder Diagram)
- ST(Structured Text)

필요한 경우 FBD, SFC, IL, LL984 등과의 비교도 포함한다.

다음 제조사의 PLC 및 프로그래밍 환경을 고려한다.

| 제조사 | 대상 PLC 및 개발환경 |
|---|---|
| Schneider Electric | Modicon Quantum, M340, M580 |
| Schneider Electric | Concept 2.6 XL, Unity Pro XL V12, EcoStruxure Control Expert |
| Schneider Electric | M241, M251, M262, Machine Expert |
| Mitsubishi Electric | Q, L, FX, iQ-R, iQ-F, GX Works2, GX Works3 |
| Siemens | S7-300, S7-400, S7-1200, S7-1500, STEP 7, TIA Portal |
| Rockwell Automation | ControlLogix, CompactLogix, Studio 5000 |
| Omron | CJ, CS, NJ, NX, CX-Programmer, Sysmac Studio |
| LS Electric | XGK, XGI, XGR, XGB, XG5000 |
| Beckhoff | TwinCAT 2, TwinCAT 3 |
| CODESYS | IEC 61131-3 기반 범용 PLC |
| AutomationDirect | Productivity, CLICK, Do-more |
| KEYENCE | KV 시리즈 |

기본 예제는 IEC 61131-3 범용 ST를 우선하고, Schneider M580 Unity Pro XL V12에서의 구현을 중점적으로 설명한다.

제조사별로 명령어, 데이터 타입, 메모리 주소, 배열 처리, 에지 검출 및 실행 방식이 다르면 별도로 구분하여 설명한다.

특정 제조사에서만 지원하는 문법을 IEC 표준 문법인 것처럼 설명하지 않는다.

---

### 3. 자료 조사 및 검증 원칙

다음 자료를 조사하여 매뉴얼의 정확성을 확보하라.

- IEC 61131-3 국제표준
- PLC 제조사의 공식 프로그래밍 매뉴얼
- PLCopen Coding Guidelines
- PLCopen Software Construction Guidelines
- PLCopen Motion Control
- 산업자동화 관련 기술 논문
- 제어공학 및 컴퓨터과학 관련 문헌
- 산업용 통신 프로토콜 공식 사양
- 제조사 Application Note 및 Sample Program
- GitHub의 오픈소스 PLC 라이브러리
- PLC 엔지니어 커뮤니티의 검증 가능한 기술 사례

제조사별 호환성을 확인할 수 없는 경우에는 추정하지 말고 미확인으로 표시한다.

실제로 컴파일하거나 PLC에서 테스트하지 않은 코드는 테스트 완료라고 표현하지 않는다.

정식 명칭이 없는 현장 프로그래밍 패턴도 제외하지 말고, 일반적인 설명형 명칭을 부여하여 수록한다.

자료 출처, 문서명, URL, 문서 버전 및 해당 페이지를 가능한 범위에서 명시한다.

---

# 4. 전체 수록 대상 기술 및 알고리즘

다음 목록을 최소 수록 범위로 지정한다. 조사 과정에서 발견되는 추가적인 기술은 별도 장이나 절을 만들어 계속 확장한다.

## PART 1. PLC 스캔 및 실행 구조

- PLC Scan Cycle
- Input Image Table
- Output Image Table
- Process Image
- Scan Order
- Top-to-Bottom Execution
- Previous Scan Memory
- Scan-based Programming
- Single Scan Execution
- One Scan Delay
- First Scan Initialization
- Last Scan Processing
- Cold Start / Warm Start / Hot Start
- Retentive Memory
- Non-retentive Memory
- Immediate I/O Refresh
- Asynchronous I/O Update
- Cyclic Task
- Periodic Task
- Event Task
- Interrupt Task
- Task Priority
- Task Preemption
- Scan Time Measurement
- Execution Time Budget
- Watchdog Timer
- Multi-task Data Sharing
- Race Condition
- Deterministic Execution
- Jitter Compensation

## PART 2. 래더 논리회로 및 접점 조합 테크닉

- 기본 자기유지 회로
- 단일 코일 자기유지
- SET / RESET 자기유지
- Seal-in Circuit
- Start Priority Latch
- Stop Priority Latch
- Set-dominant Latch
- Reset-dominant Latch
- RS Flip-Flop
- SR Flip-Flop
- D Flip-Flop
- T Flip-Flop
- JK Flip-Flop
- XOR Flip-Flop
- 단일 버튼 ON/OFF 전환
- A접점과 B접점 교차 조합
- 단일 코일 Toggle 회로
- 보조 릴레이 없는 Toggle 구현
- 접점 최소화 기법
- 코일 최소화 기법
- 드모르간 법칙
- Boolean Algebra
- Karnaugh Map
- Quine–McCluskey Algorithm
- 논리식 인수분해
- 직렬·병렬 접점 최적화
- NAND / NOR 기반 회로
- XOR / XNOR 회로
- Exclusive Interlock
- Mutual Exclusion
- Multiplexer
- Demultiplexer
- Encoder
- Decoder
- Priority Encoder
- One-hot Logic
- One-cold Logic
- Truth Table 기반 설계
- 최소 접점 논리회로 설계

## PART 3. 에지 검출 및 신호 처리

- Rising Edge Detection
- Falling Edge Detection
- Both Edge Detection
- XOR Change Detection
- Previous State Comparison
- One-shot Pulse
- One-shot Rising
- One-shot Falling
- Pulse Stretching
- Pulse Shortening
- Pulse Catching
- Pulse Latching
- Pulse Swallowing
- Pulse Counting
- Short Pulse Detection
- Long Press Detection
- Double Click Detection
- Multi-click Detection
- Button Toggle
- Button Debouncing
- Hardware Debounce
- Software Debounce
- ON Delay Debounce
- OFF Delay Debounce
- Stable State Detection
- Glitch Filtering
- Missing Pulse Detection
- Stuck ON Detection
- Stuck OFF Detection
- Sensor Chattering Detection
- Sensor Transition Counting

## PART 4. 타이머 및 시간 제어 테크닉

- TON
- TOF
- TP
- Retentive Timer
- Timer Cascade
- Timer Reset Pattern
- Timer Accumulation
- Timer Pause / Resume
- Retriggerable Timer
- Non-retriggerable Timer
- Delayed Pulse
- Periodic Pulse Generator
- Flicker Circuit
- 단일 타이머 점멸 회로
- 비대칭 점멸 회로
- Duty Cycle Generator
- PWM
- PFM
- Pulse Density Modulation
- Burst Control
- Minimum ON Time
- Minimum OFF Time
- Dead Time
- Timeout Monitoring
- Operation Time Accumulation
- Elapsed Time Measurement
- Timestamp Difference
- Timer 없이 시간 측정하기
- 시스템 클록 기반 타이머
- 타이머 배열
- 다중 채널 공용 타이머 관리
- 타이머 오버플로 처리
- 시간 카운터 순환 처리

## PART 5. 카운터 및 숫자 처리

- Up Counter
- Down Counter
- Up/Down Counter
- Saturating Counter
- Wrapping Counter
- Modulo Counter
- Ring Counter
- Johnson Counter
- Binary Counter
- BCD Counter
- Gray Code Counter
- High Speed Counter
- Quadrature Encoder Counting
- Counter Overflow Detection
- Counter Underflow Detection
- Counter Rollover Compensation
- Batch Counter
- Production Counter
- Takt Time Counter
- OEE Counter
- Reject Counter
- Cycle Counter
- Running Total
- Delta Calculation
- 누적값 차분 계산
- 생산량 시간대별 집계
- 다중 카운터 최적화
- 카운터 초기화 및 전원 복구 패턴

## PART 6. 비트 연산 및 비트 조작

- AND
- OR
- XOR
- NOT
- NAND
- NOR
- XNOR
- Bit Masking
- Bit Set
- Bit Clear
- Bit Toggle
- Bit Test
- Bit Field Extraction
- Bit Field Insertion
- Bit Packing
- Bit Unpacking
- BOOL Array to WORD
- WORD to BOOL Array
- BYTE / WORD / DWORD / LWORD 처리
- SHL
- SHR
- ROL
- ROR
- Arithmetic Shift
- Logical Shift
- Bit Rotation
- Bit Reversal
- Byte Swapping
- Word Swapping
- Endianness Conversion
- Population Count
- Hamming Weight
- Hamming Distance
- Brian Kernighan's Bit Counting Algorithm
- Find First Set Bit
- Find Last Set Bit
- Least Significant Bit Isolation
- Most Significant Bit Detection
- Lowest Set Bit Clearing
- Power of Two Detection
- Bit Scan Forward
- Bit Scan Reverse
- Bitwise Change Detection
- 다중 신호 일괄 상승 에지 검출
- 다중 신호 일괄 하강 에지 검출
- 다중 신호 일괄 상태 변경 검출
- Missing Bit Detection
- Required Bit Mask
- Forbidden Bit Mask
- Dynamic Interlock Mask
- Status Word Decoding
- Control Word Encoding
- Alarm Word Management
- Bit Flag Management
- Bitset
- Signed / Unsigned Conversion
- Two's Complement
- Sign Extension
- Zero Extension
- Gray Code Encoding / Decoding
- BCD Encoding / Decoding

가능한 경우 다음과 같은 짧고 독창적인 수식을 중점적으로 설명한다.

```iecst
Q := Q XOR Pulse;

Changed := CurrentWord XOR OldWord;

Rising := CurrentWord AND NOT OldWord;

Falling := OldWord AND NOT CurrentWord;

Ready := (StatusWord AND Mask) = Mask;

Missing := Mask AND NOT StatusWord;
```

## PART 7. 수학 및 데이터 연산 최적화

- MIN / MAX
- LIMIT / CLAMP
- Saturation Arithmetic
- Deadband
- Hysteresis
- Linear Scaling
- Linear Interpolation
- Bilinear Interpolation
- Piecewise Linear Approximation
- Polynomial Approximation
- Lookup Table
- Fixed Point Arithmetic
- Floating Point Arithmetic
- Integer Arithmetic Optimization
- Overflow-safe Arithmetic
- Division by Zero Protection
- Modulo Arithmetic
- Rounding
- Truncation
- Precision Loss
- Numerical Stability
- Euclidean Algorithm
- Greatest Common Divisor
- Least Common Multiple
- Binary Search
- Fast Exponentiation
- CORDIC Algorithm
- Integer Square Root
- Newton–Raphson Method
- Bresenham Algorithm
- Digital Differential Analyzer
- Phase Accumulator
- Kahan Summation
- Welford's Online Algorithm
- Running Mean
- Running Variance
- Incremental Average
- Incremental Calculation

## PART 8. 배열, 데이터 구조 및 메모리 관리

- Array Indexing
- Multidimensional Array
- Structure / DDT / UDT
- Array of Structures
- Structure of Arrays
- Pointer / Reference
- Indexed Addressing
- Indirect Addressing
- Dynamic Indexing
- Bounds Checking
- Shift Register
- Bit Shift Register
- WORD Shift Register
- FIFO
- LIFO
- Stack
- Queue
- Ring Buffer
- Circular Buffer
- Double Buffer
- Triple Buffer
- Ping-pong Buffer
- Sliding Window
- Moving Window
- Lookup Table
- Free Slot Search
- Linked List
- Static Memory Pool
- Bitmap Allocation
- Sparse Array
- Hash Table
- Open Addressing
- Linear Probing
- Direct Address Table
- Priority Queue
- Binary Heap
- Recipe Table
- Event Queue
- Message Queue
- 데이터 중복 검출
- 배열 데이터 압축
- 배열 전체 이동 방지
- 인덱스 기반 제품 추적
- 대용량 배열 초기화 최적화

## PART 9. 검색 및 정렬 알고리즘

- Linear Search
- Binary Search
- Lower Bound
- Upper Bound
- Interpolation Search
- Hash-based Search
- Bubble Sort
- Selection Sort
- Insertion Sort
- Shell Sort
- Quick Sort
- Merge Sort
- Heap Sort
- Counting Sort
- Radix Sort
- Partial Sort
- Top-K Selection
- Minimum / Maximum Search
- Median Selection
- Duplicate Detection
- Unique Value Extraction
- Threshold Search
- Table Matching
- 바코드 검색 최적화
- 레시피 검색 최적화
- 생산 이력 검색 최적화
- 여러 PLC 스캔에 분할하여 실행하는 검색 및 정렬

각 알고리즘의 시간 복잡도, 메모리 사용량, 최악 실행시간 및 PLC 실시간 처리 적합성을 비교한다.

## PART 10. 순차제어 및 상태 머신

- Step Sequence
- STEP 번호 기반 순차제어
- CASE State Machine
- Finite State Machine
- Extended State Machine
- Hierarchical State Machine
- Moore Machine
- Mealy Machine
- One-hot State Machine
- Bit-based Sequence
- Table-driven State Machine
- Transition Table
- State Transition Guard
- State Entry Action
- State Exit Action
- State Action
- Step Entry Pulse
- Step Exit Pulse
- NextStep Pattern
- Double-buffered State Transition
- Single Transition per Scan
- Parallel Sequence
- Synchronization Barrier
- Fork / Join
- Sub-sequence
- Nested Sequence
- Step Timeout
- Sequence Abort
- Sequence Pause / Resume
- Sequence Reset
- Sequence Rollback
- Step Recovery
- Interrupted Cycle Recovery
- Restart from Previous Step
- Restart from Safe Step
- Auto / Manual Mode Separation
- Homing Sequence
- Dry Run
- Single Step Mode
- Cycle Stop
- Immediate Stop
- Controlled Stop
- Recipe-driven Sequence
- Event-driven Sequence
- Command-driven Sequence
- PackML State Model
- ISA-88 State and Procedural Model
- SFC / GRAFCET 설계 패턴

특히 한 번의 PLC 스캔에서 여러 STEP이 동시에 넘어가는 문제와 해결 방법을 상세히 설명한다.

## PART 11. 인터록, 고장 및 상태 감시

- Permissive Logic
- Interlock Logic
- Mutual Interlock
- Cross Interlock
- Zone Interlock
- Priority Interlock
- Dynamic Interlock Mask
- Global Interlock
- Local Interlock
- First-Out Detection
- First Fault Capture
- First Fault Bitmask
- Last Fault Detection
- Alarm Latching
- Alarm Acknowledgement
- Alarm Reset
- Alarm Grouping
- Alarm Suppression
- Alarm Shelving
- Alarm Flood Detection
- Alarm Priority
- Fault Cascading
- Root Cause Detection
- Fault Snapshot
- Fault History
- Fault Code Encoding
- Sequence of Events
- Command / Feedback Monitoring
- Motor Feedback Timeout
- Cylinder Position Timeout
- Sensor Discrepancy Detection
- Sensor Plausibility Check
- Impossible State Detection
- Invalid Transition Detection
- Stuck Sensor Detection
- Wire Break Detection
- Watchdog Monitoring
- Heartbeat Monitoring
- Communication Loss Detection
- Failover Detection
- Recovery Permission
- Fault Injection Testing

일반 제어 인터록과 인증된 안전 기능을 명확하게 구분한다.

## PART 12. 다수결, 이중화 및 신뢰성

- Majority Voting
- 1oo2 Voting
- 2oo2 Voting
- 2oo3 Voting
- M-out-of-N Voting
- Median Voting
- Weighted Voting
- Sensor Redundancy
- Sensor Disagreement Detection
- Primary / Standby
- Hot Standby
- Cold Standby
- Active / Passive
- Active / Active
- Failover
- Failback
- Heartbeat Arbitration
- Master Selection
- Priority Election
- Split Brain Prevention
- Quorum 개념
- Raft의 설계 개념을 PLC에 응용하는 사례
- Redundant Communication
- Redundant Data Validation
- Graceful Degradation
- Fault-tolerant Design
- Fail-safe Design

실제 안전 시스템에 사용할 수 있는 인증된 기능인지, 단순한 일반 PLC 로직 패턴인지 반드시 구분한다.

## PART 13. PLC 간 통신 및 핸드셰이크

- Request / Acknowledge
- Ready / Busy / Done / Error
- Four-phase Handshake
- Two-phase Handshake
- Toggle Handshake
- XOR Handshake
- Sequence Number Handshake
- Transaction ID
- Mailbox Pattern
- Command / Response Pattern
- Producer / Consumer Pattern
- Publish / Subscribe Pattern
- Send / Receive Buffer
- Data Valid Flag
- Data Ready Flag
- Data Accepted Flag
- Double Buffering
- Atomic Data Transfer
- Consistent Data Snapshot
- Version Counter
- Sequence Lock
- Transaction Commit
- Retry Pattern
- Retry Counter
- Exponential Backoff
- Timeout / Retry
- Duplicate Message Detection
- Duplicate Command Prevention
- Idempotency
- Out-of-order Message Detection
- Stale Data Detection
- Sequence Number Rollover
- Heartbeat Counter
- Watchdog Counter
- Timestamp Validation
- Communication Recovery
- Polling Scheduler
- Round Robin Polling
- Priority Polling
- Dynamic Polling
- Communication Rate Limiting
- Data Change Transmission
- Report by Exception
- Checksum
- CRC
- LRC
- Parity
- Modbus RTU
- Modbus TCP
- EtherNet/IP
- PROFINET
- EtherCAT
- CANopen
- OPC UA
- MQTT
- TCP Socket
- UDP Socket
- 바코드 리더 통신
- 서보 드라이브 통신
- 인버터 Control Word / Status Word 처리
- 통신 장애 후 재동기화
- 양쪽 PLC가 서로 다른 시점에 재부팅될 때의 복구 방법

각 핸드셰이크에 대해 신호 타이밍 차트, 송신 측 코드, 수신 측 코드, 통신 장애 사례를 반드시 포함한다.

## PART 14. 아날로그 신호 및 디지털 필터

- Analog Scaling
- Sensor Calibration
- Offset Compensation
- Gain Compensation
- Two-point Calibration
- Multi-point Calibration
- Linearization
- Deadband
- Hysteresis
- Schmitt Trigger
- Moving Average Filter
- Simple Moving Average
- Weighted Moving Average
- Exponential Moving Average
- Median Filter
- Trimmed Mean Filter
- Minimum / Maximum Filter
- FIR Filter
- IIR Filter
- Low-pass Filter
- High-pass Filter
- Band-pass Filter
- Notch Filter
- Butterworth Filter
- Alpha Filter
- Alpha-Beta Filter
- Kalman Filter
- Complementary Filter
- Savitzky–Golay Filter
- Hampel Filter
- Outlier Rejection
- Spike Removal
- Rate of Change Limiting
- Slew Rate Limiter
- Derivative Estimation
- Numerical Integration
- Sensor Fusion
- Signal Quality Monitoring
- Adaptive Threshold
- Auto Zero
- Drift Compensation
- Peak Hold
- Peak Detection
- RMS Calculation
- Zero Crossing Detection
- FFT
- Goertzel Algorithm

동일한 가상의 센서 데이터를 여러 필터에 적용하여 응답속도, 지연시간, 노이즈 제거 성능 및 PLC 연산량을 그래프로 비교한다.

## PART 15. 제어공학 및 공정 제어

- ON/OFF Control
- Bang-bang Control
- Hysteresis Control
- Time Proportional Control
- P Control
- PI Control
- PD Control
- PID Control
- Positional PID
- Incremental PID
- Velocity-form PID
- Anti-Windup
- Integrator Clamping
- Back-calculation Anti-Windup
- Bumpless Transfer
- Derivative Filtering
- Derivative on Measurement
- Feedforward Control
- Feedback Control
- Cascade Control
- Ratio Control
- Split-range Control
- Override Control
- Gain Scheduling
- Setpoint Ramp
- Setpoint Weighting
- Dead Time Compensation
- Smith Predictor
- Relay Auto-tuning
- Ziegler–Nichols Tuning
- Cohen–Coon Tuning
- Fuzzy Logic Control
- Adaptive Control
- Model Predictive Control
- Sliding Mode Control
- State Observer
- Disturbance Observer

고급 제어 알고리즘은 일반 PLC에서의 실용성, 전용 제어 라이브러리 사용 여부, 주기적인 실행 조건, CPU 부하 및 안정성 문제를 함께 설명한다.

## PART 16. 모션제어 및 위치 제어

- Position Control
- Velocity Control
- Torque Control
- Homing Algorithm
- Position Window
- In-position Detection
- Following Error
- Encoder Position Tracking
- Encoder Rollover
- Multi-turn Position
- Backlash Compensation
- Gear Ratio Calculation
- Electronic Gearing
- Electronic Cam
- Virtual Master Axis
- Axis Synchronization
- Linear Interpolation
- Circular Interpolation
- Bresenham Line Algorithm
- Digital Differential Analyzer
- Trapezoidal Velocity Profile
- Triangular Velocity Profile
- S-Curve Motion Profile
- Jerk-limited Motion
- Acceleration Limiting
- Deceleration Limiting
- Ramp Generator
- Motion Blending
- Lookahead
- Rotary Shortest Path
- Angle Normalization
- Modulo Axis
- Conveyor Tracking
- Flying Shear
- Flying Saw
- Registration Control
- Position Compensation
- Dynamic Position Offset
- PLCopen Motion Control Pattern

## PART 17. 컨베이어 및 제품 추적

- Bit Shift Tracking
- WORD Shift Tracking
- Array-based Tracking
- FIFO Product Tracking
- Ring Buffer Tracking
- Encoder-based Tracking
- Distance-based Tracking
- Time-based Tracking
- Position-based Tracking
- Barcode Tracking
- Product ID Tracking
- Virtual Product Tracking
- Product Gap Detection
- Missing Product Detection
- Duplicate Product Detection
- Product Merge
- Product Split
- Accumulation Conveyor
- Zero Pressure Accumulation
- Zone Control
- Reject Timing
- Reject Queue
- Reject Confirmation
- Inspection Result Tracking
- Dynamic Routing
- Sorter Control
- Conveyor Speed Compensation
- Belt Slip Detection
- WIP Management
- Buffer Capacity Management
- 생산라인 재가동 시 제품 데이터 복원

## PART 18. 자원 관리 및 스케줄링

- Round Robin
- Weighted Round Robin
- Priority Scheduling
- First Come First Served
- Shortest Job First
- Earliest Deadline First
- Rate Monotonic Scheduling
- Aging
- Starvation Prevention
- Fair Scheduling
- Token Passing
- Token Ring
- Token Bucket
- Leaky Bucket
- Resource Arbitration
- Mutex
- Semaphore
- Counting Semaphore
- Monitor Pattern
- Producer / Consumer
- Bounded Buffer
- Deadlock Prevention
- Deadlock Avoidance
- Deadlock Detection
- Banker's Algorithm
- Resource Allocation Graph
- Dining Philosophers Problem
- Lock Ordering
- Priority Inversion
- Priority Inheritance
- Lease-based Resource Allocation
- Motor Lead / Lag
- Duty / Standby Rotation
- Equal Running Hours
- Load Balancing
- 다중 펌프 교번 운전
- 다중 로봇 작업영역 관리
- 다중 실린더 공유영역 관리

운영체제에서 사용하는 개념을 PLC에 적용할 때는 일반 스캔 기반 구현과 실제 다중 태스크 동기화 기능의 차이를 설명한다.

## PART 19. 경로 탐색 및 산업용 최적화

- Greedy Algorithm
- Dynamic Programming
- Dijkstra Algorithm
- A* Algorithm
- Breadth-first Search
- Depth-first Search
- Flood Fill
- Traveling Salesman Problem
- Hungarian Algorithm
- Bin Packing
- Knapsack Problem
- Branch and Bound
- Genetic Algorithm
- Simulated Annealing
- Ant Colony Optimization
- Particle Swarm Optimization
- Hill Climbing
- Constraint Satisfaction
- Linear Programming
- Integer Programming
- 작업 순서 최적화
- AGV 경로 관리
- 창고 및 스태커 크레인 경로 최적화
- 절단 길이 최적화
- 제품 배치 최적화
- 다중 설비 생산 분배

PLC의 제한된 연산 자원을 고려하여 직접 구현하기 적합한 알고리즘과 산업용 PC 또는 상위 시스템에서 처리하는 것이 적합한 알고리즘을 구분한다.

## PART 20. 데이터 로깅 및 진단 알고리즘

- Circular Event Log
- Alarm History Buffer
- First Fault Snapshot
- Black Box Recorder
- Pre-trigger Recording
- Post-trigger Recording
- Triggered Data Logging
- Change-based Logging
- Periodic Logging
- Delta Encoding
- Run-length Encoding
- Data Compression
- Data Integrity Check
- Online Statistics
- Moving Minimum / Maximum
- Running Standard Deviation
- Histogram
- Control Chart
- Statistical Process Control
- CUSUM
- EWMA Control Chart
- Trend Detection
- Anomaly Detection
- Threshold-based Diagnostics
- Baseline Comparison
- Wear Monitoring
- Predictive Maintenance
- Motor Running Hours
- Cycle Time Deviation
- Mean Time Between Failures
- Mean Time To Repair
- 설비 상태 스냅샷
- PLC 자체 진단 정보 수집

## PART 21. ST 고급 문법 및 프로그래밍 테크닉

- IF / ELSIF / ELSE
- CASE
- FOR
- WHILE
- REPEAT
- EXIT
- RETURN
- CONTINUE 지원 여부
- Nested Loop
- Loop Unrolling
- Early Exit
- Guard Clause
- Short-circuit Evaluation 지원 여부
- Conditional Assignment
- SEL
- MUX
- Function
- Function Block
- Program Organization Unit
- VAR_INPUT
- VAR_OUTPUT
- VAR_IN_OUT
- VAR_TEMP
- VAR_STAT 등 제조사별 변수 영역
- Local Variable
- Global Variable
- Constant
- Retain Variable
- Persistent Variable
- Enumerated Type
- Structure
- Union 지원 여부
- Reference
- Pointer
- Alias
- Method
- Property
- Interface
- Inheritance
- Polymorphism
- Object-oriented PLC Programming
- Generic Function 지원 여부
- Recursive Function 지원 여부
- Function Block Instance
- Multi-instance Function Block
- Function Block Array
- Reentrant Programming
- Pure Function Pattern
- State-retaining Function Block
- 데이터 타입 자동 변환
- 명시적 데이터 타입 변환
- 연산자 우선순위
- 정수 나눗셈
- 부동소수점 비교
- 문자열 처리
- ASCII / HEX 변환
- 문자열 파싱
- CSV 데이터 처리
- 바코드 문자열 분석
- Date / Time 데이터 처리
- 오류 코드 반환 패턴
- 함수 블록 초기화 및 리셋 패턴

IEC 표준의 버전 차이와 각 제조사의 실제 지원 범위를 구분한다.

## PART 22. PLC 소프트웨어 아키텍처

- Modular Programming
- Structured Programming
- Top-down Design
- Bottom-up Design
- Layered Architecture
- Hardware Abstraction Layer
- I/O Mapping Layer
- Input Conditioning Layer
- Output Arbitration Layer
- Equipment Module
- Control Module
- Device Function Block
- Reusable Function Block
- Command Interface
- Status Interface
- Alarm Interface
- Centralized Output Assignment
- Single Writer Pattern
- Input Snapshot
- Calculate / Commit Pattern
- Double Buffering
- Separation of Concerns
- Data-driven Design
- Table-driven Design
- Configuration-driven Design
- Recipe-driven Design
- Dependency Injection 응용
- Adapter Pattern
- Facade Pattern
- Strategy Pattern
- State Pattern
- Observer Pattern
- Command Pattern
- Factory Pattern
- Composite Pattern
- Template Method Pattern
- Event Dispatcher
- Service-oriented Architecture의 PLC 응용
- PackML
- ISA-88
- ISA-95
- PLCopen Coding Guidelines
- PLC 프로그램 네이밍 규칙
- 프로그램 자동 문서화
- 대규모 프로젝트 Section 분리
- 여러 개발자 간 코드 표준화

## PART 23. 스캔 속도 및 메모리 최적화

- Scan Time Optimization
- Worst-case Execution Time
- Constant Time Algorithm
- O(1) / O(n) / O(log n) 이해
- 불필요한 반복문 제거
- 반복 연산 캐싱
- 인덱스 활용
- 배열 복사 최소화
- 중복 비교연산 제거
- 불필요한 데이터 타입 변환 제거
- 비트 연산 활용
- 조건부 실행
- Dirty Flag
- Change-driven Calculation
- Lazy Evaluation
- Incremental Calculation
- Lookup Table Optimization
- Fixed Point Optimization
- Data Alignment
- Memory Locality
- Execution Time Profiling
- Bounded Loop
- Scan-sliced Algorithm
- 여러 스캔에 분할 실행하는 반복문
- 작업 큐 기반 연산 분산
- Time Budget Scheduling
- Task Load Balancing
- 고속 태스크와 저속 태스크 분리
- Watchdog 초과 방지
- PLC 모델별 연산 성능 차이

## PART 24. 현장 프로그래밍 실수 및 안티패턴

- 중복 코일 사용
- Double Coil Problem
- 동일 변수 다중 쓰기
- SET / RESET 충돌
- 스캔 순서 의존성
- 한 스캔 내 다중 STEP 진행
- 상승 에지 기억 변수 중복 사용
- 조건부 함수 블록 호출 문제
- 조건부 타이머 호출 문제
- 타이머 인스턴스 재사용 문제
- 무한 루프
- 과도한 FOR / WHILE 반복
- 배열 범위 초과
- 잘못된 간접 주소 참조
- 정수 오버플로
- 부동소수점 정밀도 문제
- 부호 있는 값과 없는 값의 혼동
- WORD와 INT 혼용
- BYTE / WORD 순서 오류
- Modbus 주소 Offset 오류
- 레지스터 주소와 실제 메모리 주소 혼동
- 통신 펄스 유실
- 통신 데이터 불일치
- 재부팅 후 핸드셰이크 오류
- 이전 데이터 재사용
- 초기화 누락
- Retain Memory 오사용
- 고장 복구 후 자동 재시작 위험
- 수동 운전과 자동 운전 충돌
- 인터록 우회 문제
- 알람 연쇄 발생
- Deadlock
- Livelock
- Starvation
- Race Condition
- Priority Inversion
- Magic Number
- Spaghetti Logic
- 과도한 전역변수 사용
- 지나치게 복잡한 래더 회로
- 제조사 종속 문법의 무분별한 사용
- 잘못된 온라인 변경
- 프로그램 다운로드 후 초기 상태 불일치

각 안티패턴에 대해 잘못된 코드, 발생 원인, 실제 증상, 개선된 코드 및 예방 방법을 비교한다.

## PART 25. PLC 안전 및 검증

- IEC 61508 개념
- IEC 62061 개념
- ISO 13849 개념
- Safety PLC
- Safety Function Block
- Safety Integrity Level
- Performance Level
- Emergency Stop
- Safe Torque Off
- Safe Stop
- Safe Limited Speed
- Feedback Monitoring
- Discrepancy Time
- External Device Monitoring
- Manual Reset
- Restart Interlock
- Unintended Restart Prevention
- Fail-safe State
- Diagnostic Coverage
- Common Cause Failure
- Risk Assessment
- FMEA
- Fault Tree Analysis
- Unit Test
- Integration Test
- Simulation Test
- Hardware-in-the-loop
- Software-in-the-loop
- Truth Table Test
- Boundary Value Test
- State Transition Test
- Fault Injection Test
- Regression Test
- PLC Program Review
- Online Change Verification

일반 PLC 코드가 인증된 안전 PLC 및 안전 회로를 대체할 수 있다는 인상을 주지 않도록 한다.

안전 관련 설명은 교육 목적의 개념 설명과 검증된 안전 기능의 실제 구현을 명확하게 분리한다.

## PART 26. 구형 PLC 프로그램 변환 및 리팩토링

- LL984에서 IEC LD로 변환
- LL984에서 ST로 변환
- Concept에서 Unity Pro로 변환
- Quantum에서 M580으로 마이그레이션
- GX Works2에서 GX Works3로 변환
- 레거시 메모리 주소 변환
- 0xxxx / 1xxxx / 3xxxx / 4xxxx 주소 체계
- %M / %MW / %I / %Q 주소 체계
- Located Variable
- Unlocated Variable
- Device DDT
- Topological Address
- 16비트 및 32비트 데이터 정렬
- 배열 및 구조체 변환
- 기존 통신 메모리 맵 유지
- 기존 래더의 ST 리팩토링
- 타이머 동작 차이 검증
- 스캔 실행 순서 차이 검증
- 데이터 타입 변환
- 상태 워드 마이그레이션
- 기능적 동등성 검증
- 프로그램 변경 전후 비교
- 구형 프로그램의 숨겨진 동작 의존성 분석

---

# 5. 각 기술의 작성 양식

모든 기술 및 알고리즘은 가능한 한 다음 형식을 공통적으로 사용하여 작성한다.

### 기술명 및 식별번호

예시:

PLC-BIT-001 — XOR Toggle Flip-Flop

### ① 기술 개요

해당 기술이 무엇인지 프로그래밍 비전공자도 이해할 수 있도록 설명한다.

### ② 해결하려는 문제

일반적인 PLC 프로그램에서 어떤 문제가 발생하는지 구체적인 현장 사례를 제시한다.

### ③ 기존 구현 방식

전통적인 래더 및 ST 코드의 구현 방식을 보여준다.

### ④ 개선된 구현 방식

더 짧거나, 안정적이거나, 빠르거나, 유지보수가 쉬운 구현 방법을 보여준다.

### ⑤ 핵심 원리

Boolean Logic, 스캔 특성, 메모리 상태, 수학적 원리 등을 설명한다.

### ⑥ LD 회로

가능하면 실제 PLC 래더와 유사한 형태의 그림으로 작성한다.

다음 요소를 명확하게 표시한다.

- A접점
- B접점
- 상승 및 하강 에지 접점
- 코일
- SET / RESET
- 직렬 및 병렬 분기
- 타이머 및 카운터
- 비교연산 블록
- 함수 블록
- 네트워크 번호

LD로 구현하는 것이 비실용적인 알고리즘은 억지로 래더를 작성하지 말고 그 이유를 설명한다.

### ⑦ ST 코드

가능한 경우 다음 두 가지 버전을 제공한다.

- 원리 이해를 위한 최소 코드
- 변수 선언, 초기화, 오류 처리까지 포함한 실무형 코드

변수명은 의미가 명확하도록 작성하고, 코드에는 한국어 주석을 추가한다.

### ⑧ 동작 시뮬레이션

스캔별로 다음 내용을 표로 작성한다.

| Scan | Input | Previous State | Internal State | Output |
|---|---|---|---|---|

복잡한 로직은 정상 상황뿐 아니라 비정상적인 입력 순서와 장애 상황도 시뮬레이션한다.

### ⑨ 시각적 설명

해당 기술에 적합한 그림을 설명 사이에 삽입한다.

- 래더 회로도
- 블록 다이어그램
- 순서도
- 상태 전이도
- 타이밍 차트
- 진리표
- 비트 배열
- 메모리 구조
- 데이터 흐름도
- 신호 파형
- 전후 비교 그래프
- 기계 동작 개념도

모든 설명을 하나의 인포그래픽 이미지에 몰아넣지 않는다.

본문 텍스트를 중심으로 작성하고, 각 개념을 설명하는 중간마다 독립적인 그림과 도표를 삽입한다.

회로 및 코드의 정확성이 중요한 그림은 이미지 생성에 의존하지 말고 SVG, 벡터 도형 또는 정밀하게 작성된 다이어그램을 사용한다.

### ⑩ 실제 현장 적용 사례

다음 설비 중 관련 있는 분야의 구체적인 사례를 제시한다.

컨베이어, 실린더, 서보모터, 인버터, 로봇, 바코드 리더, 검사설비, 포장설비, 자동차 생산라인, 반도체 설비, 펌프, 팬, 온도 제어, 공압 제어, 원격 I/O, 산업용 네트워크, PLC 간 통신.

### ⑪ 기존 방식과 성능 비교

| 평가 항목 | 기존 방식 | 개선 방식 |
|---|---|---|
| LD 접점 개수 | | |
| 코일 개수 | | |
| ST 코드 길이 | | |
| 메모리 사용량 | | |
| 실행시간 | | |
| 최악 실행시간 | | |
| 가독성 | | |
| 유지보수성 | | |
| 오류 발생 가능성 | | |

실제 측정하지 않은 실행시간이나 메모리 사용량은 임의로 작성하지 말고 이론적 비교 또는 측정 필요로 표시한다.

### ⑫ 제조사별 호환성

Schneider, Mitsubishi, Siemens, Rockwell, Omron, LS Electric, Beckhoff, CODESYS의 구현 가능 여부와 문법 차이를 정리한다.

### ⑬ 예외 상황 및 주의사항

다음 상황에서의 동작을 필요한 범위에서 검토한다.

- PLC 전원 차단
- PLC 재부팅
- 통신 단절
- 센서 고장
- 입력 신호 채터링
- 스캔 시간 변화
- 변수 초기화
- 정수 오버플로
- 배열 범위 초과
- 여러 조건의 동시 발생
- 수동 및 자동 운전 전환
- 프로그램 온라인 변경

### ⑭ 파생 응용 테크닉

해당 기술을 다른 분야에 확장하여 사용할 수 있는 응용 방법을 소개한다.

### ⑮ 난이도 및 실무 활용도

다음 항목을 각각 5단계로 평가하고 평가 근거를 작성한다.

- 이해 난이도
- 구현 난이도
- 실무 활용도
- 코드 절감 효과
- CPU 부하
- 유지보수성
- 제조사 간 이식성

### ⑯ 관련 기술 및 참고자료

연관된 알고리즘의 식별번호와 공식 문서 및 참고자료를 연결한다.

---

# 6. 중점적으로 다룰 독창적인 PLC 테크닉

일반적인 기능 설명보다 다음과 같이 짧은 로직에 강력한 기능이 숨어 있는 테크닉을 특히 강조한다.

- XOR 연산 하나로 Flip-Flop 구현
- A접점과 B접점 조합으로 Toggle 구현
- 현재 WORD와 이전 WORD의 XOR로 16개 신호 변경 검출
- 비트 마스크로 수십 개의 인터록 일괄 검사
- 비트 연산으로 미충족 인터록 검출
- 타이머 없이 히스테리시스 구현
- 접점 6개로 2oo3 다수결 회로 구현
- 최초 고장만 기억하는 First-Out 회로
- NextStep 변수로 스캔당 한 번만 상태 전이
- REQ와 ACK 비트 2개로 Toggle Handshake
- 시프트 레지스터로 제품 위치 및 불량 정보 추적
- Ring Buffer로 배열 데이터 복사 제거
- 인덱스 하나로 FIFO 구현
- 비트 마스크로 운전모드별 조건 변경
- 카운터를 이용한 통신 Watchdog
- 변경된 데이터만 송신하는 통신 최적화
- Gray Code를 이용한 비동기 신호 판독 안정화
- 정수 연산만으로 위치 보간
- Bresenham 알고리즘을 이용한 펄스 분배
- 실행 중인 모터의 누적 운전시간 기반 자동 교대
- 배열에 조건과 동작을 저장하여 순차제어 자동화
- 상태 전이표를 이용하여 복잡한 CASE문 축소
- 여러 PLC 스캔에 연산을 분산하여 Watchdog 초과 방지
- Lookup Table로 삼각함수 및 복잡한 계산 최적화
- 여러 설비가 서로 기다리는 Deadlock 예방
- 고장 발생 직전 데이터를 보존하는 Black Box Recorder
- 전원 재투입 후 공정을 안전하게 복구하는 상태 머신
- 함수 블록 배열을 이용한 수십 개 동일 설비 제어
- Producer / Consumer 패턴을 이용한 비동기 데이터 처리

추가로 논리학, 임베디드 시스템, 게임 프로그래밍, 운영체제, 네트워크, 데이터베이스 분야의 알고리즘 중 PLC에서 활용할 수 있는 기법을 적극적으로 발굴한다.

---

# 7. 최종 매뉴얼 구성

최종 매뉴얼은 다음 구조로 제작한다.

**제1권 — PLC 논리회로 및 기본 테크닉**

접점, 자기유지, 플립플랍, 에지 검출, 타이머, 카운터, 논리회로 최적화.

**제2권 — ST 및 비트 연산 마스터**

ST 문법, 비트 조작, 수학 연산, 배열, 데이터 구조, 검색, 정렬.

**제3권 — 순차제어 및 설비 제어 패턴**

상태 머신, 인터록, 알람, 고장 감시, 제품 추적, 설비 복구.

**제4권 — 산업용 통신 및 분산 제어**

PLC 간 통신, 핸드셰이크, 데이터 일관성, 이중화, Watchdog, 자원 관리.

**제5권 — 센서, 필터링 및 제어공학**

아날로그 데이터 처리, 디지털 필터, PID, 모션제어, 센서 융합.

**제6권 — 고급 알고리즘 및 최적화**

컴퓨터과학 알고리즘, 스케줄링, 경로 탐색, 스캔 최적화, 메모리 최적화.

**제7권 — PLC 소프트웨어 설계 및 실무 노하우**

소프트웨어 아키텍처, 디자인 패턴, 안티패턴, 안전, 검증, 마이그레이션.

**부록**

- 전체 기술 색인
- 알파벳순 알고리즘 색인
- 한글 용어 색인
- 제조사별 명령어 비교표
- IEC 61131-3 표준 문법 요약
- 데이터 타입 비교표
- 비트 연산 치트시트
- 수학 공식 치트시트
- 래더 회로 패턴 모음
- ST 코드 스니펫 모음
- 통신 핸드셰이크 패턴 모음
- 현장 트러블슈팅 체크리스트
- PLC 프로그램 리뷰 체크리스트
- 공식 참고문헌 및 URL

---

# 8. 문서 제작 및 디자인 요구사항

문서는 한국어로 작성하되, 모든 주요 기술 용어에는 영어 원문을 병기한다.

다음과 같은 스타일을 적용한다.

- 전문 기술 매뉴얼 형식
- A4 세로형 기준
- 체계적인 장·절 번호
- 페이지 번호
- 자동 목차
- 검색 가능한 텍스트
- 기술별 고유 식별번호
- 코드 구문 강조
- 가독성이 높은 래더 회로도
- 고해상도 벡터 그래픽
- 동일한 다이어그램 디자인 규칙
- 표와 그림의 번호 및 캡션
- 관련 기술 간 상호 참조
- 참고문헌 및 출처 표시
- 인쇄에 적합한 레이아웃

가능하면 PDF, DOCX, HTML 또는 Markdown 형태로 제공하고, 예제 코드를 별도로 관리할 수 있는 ST 소스 파일 및 제조사별 라이브러리 형식도 고려한다.

최종 분량에 임의의 페이지 제한을 설정하지 않는다.

---

# 9. 작성 절차 및 품질 관리

1. 위에 제시된 모든 항목을 조사하고 중복 기술과 파생 기술을 분류한다.
2. 목록에 없는 PLC 테크닉 및 알고리즘을 추가로 발굴한다.
3. 전체 기술에 고유 식별번호를 부여한다.
4. 대분류, 중분류, 소분류로 구성된 전체 목차를 작성한다.
5. 각 기술의 수록 여부를 관리하는 Master Index를 작성한다.
6. 각 기술의 본문, LD, ST, 그림, 시뮬레이션 및 실제 사례를 작성한다.
7. PLC 제조사별 문법과 실행 특성을 검증한다.
8. 코드의 스캔별 동작과 예외 상황을 검토한다.
9. 기술 간 중복 설명을 정리하고 상호 참조를 연결한다.
10. 누락된 기술, 문법 오류, 잘못된 그림 및 모순되는 설명을 검토한다.
11. 최종 매뉴얼과 부록을 통합한다.

전체 문서를 한 번의 응답으로 작성할 수 없다면 분량을 줄이거나 기술을 누락하지 말고, 권별 또는 장별로 나누어 작성한다.

각 작업 결과에 다음 정보를 유지한다.

- 전체 예정 기술 수
- 작성 완료 기술 수
- 미작성 기술 수
- 검증 완료 여부
- 제조사별 호환성 확인 여부
- 추가 조사 필요 항목
- 참고자료 목록

완료되지 않은 기술을 완료된 것으로 표시하지 않는다.

---

# 10. 최종 목표

이 매뉴얼은 단순히 PLC를 처음 배우는 사람을 위한 입문서가 아니다.

초급 PLC 프로그래머가 학습할 수 있고, 중급 엔지니어가 기존 프로그램을 개선할 수 있으며, 수십 년의 현장 경험을 가진 PLC 전문가도 새로운 프로그래밍 테크닉을 발견할 수 있는 수준의 기술 백과사전을 목표로 한다.

기존 PLC 교재에서 흔히 볼 수 있는 명령어 설명에만 머무르지 않는다.

각 알고리즘이 왜 작동하는지, 어떤 문제를 해결하는지, 어떤 상황에서 기존 방식보다 유리한지, 어떤 상황에서는 오히려 사용하지 않아야 하는지를 설명한다.

코드가 짧다는 이유만으로 우수한 기법이라고 평가하지 않는다. 정확성, 실시간성, 결정론적 실행, 가독성, 유지보수성 및 안전성을 함께 고려한다.

가장 중요한 목표는 다음과 같다.

**PLC에서 사용할 수 있는 알려진 프로그래밍 테크닉과 알고리즘을 가능한 한 폭넓게 수집하고, 실제 산업 현장에서 참고하고 응용할 수 있는 하나의 종합적인 PLC Programming Encyclopedia를 완성하라.**

먼저 전체 기술에 대한 Master Index와 상세 목차를 작성한 다음, 해당 목차를 기준으로 본문 제작을 시작하라.