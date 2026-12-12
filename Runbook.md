# PLC 기술 매뉴얼 작업 체크리스트

[사전 기획서](Pre_Planning.md)의 기술을 하나씩 작성해 그림이 포함된 한국어 실무 매뉴얼을 만들고, 최종본을 PDF로 내보낸다.

## 작업을 이어가는 방법

1. 작업할 미완료 항목 하나를 고른다. 순서 지정이 없으면 목록의 첫 번째 미완료 기술부터 진행한다.
2. 항목 ID로 원고와 그림을 연결한다. 본문에는 해결하려는 문제, 핵심 원리, 적용 조건, 예외 상황, 참고자료를 담고, 해당하는 LD 회로·ST 코드·스캔별 동작 예시를 추가한다.
3. 회로도, 타이밍 차트, 상태 전이도 등 동작을 설명하는 그림을 본문에 넣고 캡션과 판독성을 확인한다. 회로나 신호 관계를 정확하게 표현해야 하는 그림은 SVG 등 벡터 형식으로 작성한다.
4. 그림·코드·설명의 일치 여부를 검토한다. 컴파일, 실제 PLC 실행, 제조사 호환성은 확인한 범위만 기록하고, 확인하지 못한 부분에는 미확인 또는 미실행 상태를 표시한다.
5. 원고와 그림 작성 및 검토를 마치면 해당 항목을 `[x]`로 바꾼다. 할당량으로 중단하면 체크박스를 비워 두고 항목 아래에 남은 작업을 한 줄로 적는다. 다음 세션에서는 그 메모부터 이어서 진행한다.

## 최종 PDF 제작

- [ ] 완료된 원고와 그림을 권·장 순서로 통합하고 목차, 기술 색인, 참고자료를 정리한다.
- [ ] A4 세로형 PDF를 내보내고, 한글 텍스트 검색, 목차와 쪽 번호, 그림·표·코드의 잘림 및 가독성을 확인한다.

## 기술별 체크리스트

### PART 1. PLC 스캔 및 실행 구조

[본문 및 그림](manual/part-01/README.md) · [A4 PDF](manual/part-01/part-01.pdf)

- [x] `PLC-01-001` PLC Scan Cycle
- [x] `PLC-01-002` Input Image Table
- [x] `PLC-01-003` Output Image Table
- [x] `PLC-01-004` Process Image
- [x] `PLC-01-005` Scan Order
- [x] `PLC-01-006` Top-to-Bottom Execution
- [x] `PLC-01-007` Previous Scan Memory
- [x] `PLC-01-008` Scan-based Programming
- [x] `PLC-01-009` Single Scan Execution
- [x] `PLC-01-010` One Scan Delay
- [x] `PLC-01-011` First Scan Initialization
- [x] `PLC-01-012` Last Scan Processing
- [x] `PLC-01-013` Cold Start / Warm Start / Hot Start
- [x] `PLC-01-014` Retentive Memory
- [x] `PLC-01-015` Non-retentive Memory
- [x] `PLC-01-016` Immediate I/O Refresh
- [x] `PLC-01-017` Asynchronous I/O Update
- [x] `PLC-01-018` Cyclic Task
- [x] `PLC-01-019` Periodic Task
- [x] `PLC-01-020` Event Task
- [x] `PLC-01-021` Interrupt Task
- [x] `PLC-01-022` Task Priority
- [x] `PLC-01-023` Task Preemption
- [x] `PLC-01-024` Scan Time Measurement
- [x] `PLC-01-025` Execution Time Budget
- [x] `PLC-01-026` Watchdog Timer
- [x] `PLC-01-027` Multi-task Data Sharing
- [x] `PLC-01-028` Race Condition
- [x] `PLC-01-029` Deterministic Execution
- [x] `PLC-01-030` Jitter Compensation

### PART 2. 래더 논리회로 및 접점 조합 테크닉

[본문 및 그림](manual/part-02/README.md) · [A4 PDF](manual/part-02/part-02.pdf) · [통합 편집본 PDF](manual/plc-programming-encyclopedia.pdf)

- [x] `PLC-02-001` 기본 자기유지 회로
- [x] `PLC-02-002` 단일 코일 자기유지
- [x] `PLC-02-003` SET / RESET 자기유지
- [x] `PLC-02-004` Seal-in Circuit
- [x] `PLC-02-005` Start Priority Latch
- [x] `PLC-02-006` Stop Priority Latch
- [x] `PLC-02-007` Set-dominant Latch
- [x] `PLC-02-008` Reset-dominant Latch
- [x] `PLC-02-009` RS Flip-Flop
- [x] `PLC-02-010` SR Flip-Flop
- [x] `PLC-02-011` D Flip-Flop
- [x] `PLC-02-012` T Flip-Flop
- [x] `PLC-02-013` JK Flip-Flop
- [x] `PLC-02-014` XOR Flip-Flop
- [x] `PLC-02-015` 단일 버튼 ON/OFF 전환
- [x] `PLC-02-016` A접점과 B접점 교차 조합
- [x] `PLC-02-017` 단일 코일 Toggle 회로
- [x] `PLC-02-018` 보조 릴레이 없는 Toggle 구현
- [x] `PLC-02-019` 접점 최소화 기법
- [x] `PLC-02-020` 코일 최소화 기법
- [x] `PLC-02-021` 드모르간 법칙
- [x] `PLC-02-022` Boolean Algebra
- [x] `PLC-02-023` Karnaugh Map
- [x] `PLC-02-024` Quine–McCluskey Algorithm
- [x] `PLC-02-025` 논리식 인수분해
- [x] `PLC-02-026` 직렬·병렬 접점 최적화
- [x] `PLC-02-027` NAND / NOR 기반 회로
- [x] `PLC-02-028` XOR / XNOR 회로
- [x] `PLC-02-029` Exclusive Interlock
- [x] `PLC-02-030` Mutual Exclusion
- [x] `PLC-02-031` Multiplexer
- [x] `PLC-02-032` Demultiplexer
- [x] `PLC-02-033` Encoder
- [x] `PLC-02-034` Decoder
- [x] `PLC-02-035` Priority Encoder
- [x] `PLC-02-036` One-hot Logic
- [x] `PLC-02-037` One-cold Logic
- [x] `PLC-02-038` Truth Table 기반 설계
- [x] `PLC-02-039` 최소 접점 논리회로 설계

### PART 3. 에지 검출 및 신호 처리

[LD·ST 본문 및 그림](manual/part-03/README.md) · [A4 PDF](manual/part-03/part-03.pdf) · [통합 편집본 PDF](manual/plc-programming-encyclopedia.pdf)

- [x] `PLC-03-001` Rising Edge Detection
- [x] `PLC-03-002` Falling Edge Detection
- [x] `PLC-03-003` Both Edge Detection
- [x] `PLC-03-004` XOR Change Detection
- [x] `PLC-03-005` Previous State Comparison
- [x] `PLC-03-006` One-shot Pulse
- [x] `PLC-03-007` One-shot Rising
- [x] `PLC-03-008` One-shot Falling
- [x] `PLC-03-009` Pulse Stretching
- [x] `PLC-03-010` Pulse Shortening
- [x] `PLC-03-011` Pulse Catching
- [x] `PLC-03-012` Pulse Latching
- [x] `PLC-03-013` Pulse Swallowing
- [x] `PLC-03-014` Pulse Counting
- [x] `PLC-03-015` Short Pulse Detection
- [x] `PLC-03-016` Long Press Detection
- [x] `PLC-03-017` Double Click Detection
- [x] `PLC-03-018` Multi-click Detection
- [x] `PLC-03-019` Button Toggle
- [x] `PLC-03-020` Button Debouncing
- [x] `PLC-03-021` Hardware Debounce
- [x] `PLC-03-022` Software Debounce
- [x] `PLC-03-023` ON Delay Debounce
- [x] `PLC-03-024` OFF Delay Debounce
- [x] `PLC-03-025` Stable State Detection
- [x] `PLC-03-026` Glitch Filtering
- [x] `PLC-03-027` Missing Pulse Detection
- [x] `PLC-03-028` Stuck ON Detection
- [x] `PLC-03-029` Stuck OFF Detection
- [x] `PLC-03-030` Sensor Chattering Detection
- [x] `PLC-03-031` Sensor Transition Counting

### PART 4. 타이머 및 시간 제어 테크닉

[LD·ST 본문 및 그림](manual/part-04/README.md) · [A4 PDF](manual/part-04/part-04.pdf) · [통합 편집본 PDF](manual/plc-programming-encyclopedia.pdf)

- [x] `PLC-04-001` TON
- [x] `PLC-04-002` TOF
- [x] `PLC-04-003` TP
- [x] `PLC-04-004` Retentive Timer
- [x] `PLC-04-005` Timer Cascade
- [x] `PLC-04-006` Timer Reset Pattern
- [x] `PLC-04-007` Timer Accumulation
- [x] `PLC-04-008` Timer Pause / Resume
- [x] `PLC-04-009` Retriggerable Timer
- [x] `PLC-04-010` Non-retriggerable Timer
- [x] `PLC-04-011` Delayed Pulse
- [x] `PLC-04-012` Periodic Pulse Generator
- [x] `PLC-04-013` Flicker Circuit
- [x] `PLC-04-014` 단일 타이머 점멸 회로
- [x] `PLC-04-015` 비대칭 점멸 회로
- [x] `PLC-04-016` Duty Cycle Generator
- [x] `PLC-04-017` PWM
- [x] `PLC-04-018` PFM
- [x] `PLC-04-019` Pulse Density Modulation
- [x] `PLC-04-020` Burst Control
- [x] `PLC-04-021` Minimum ON Time
- [x] `PLC-04-022` Minimum OFF Time
- [x] `PLC-04-023` Dead Time
- [x] `PLC-04-024` Timeout Monitoring
- [x] `PLC-04-025` Operation Time Accumulation
- [x] `PLC-04-026` Elapsed Time Measurement
- [x] `PLC-04-027` Timestamp Difference
- [x] `PLC-04-028` Timer 없이 시간 측정하기
- [x] `PLC-04-029` 시스템 클록 기반 타이머
- [x] `PLC-04-030` 타이머 배열
- [x] `PLC-04-031` 다중 채널 공용 타이머 관리
- [x] `PLC-04-032` 타이머 오버플로 처리
- [x] `PLC-04-033` 시간 카운터 순환 처리

### PART 5. 카운터 및 숫자 처리

[LD·ST 본문 및 그림](manual/part-05/README.md) · [A4 PDF](manual/part-05/part-05.pdf) · [통합 편집본 PDF](manual/plc-programming-encyclopedia.pdf)

- [x] `PLC-05-001` Up Counter
- [x] `PLC-05-002` Down Counter
- [x] `PLC-05-003` Up/Down Counter
- [x] `PLC-05-004` Saturating Counter
- [x] `PLC-05-005` Wrapping Counter
- [x] `PLC-05-006` Modulo Counter
- [x] `PLC-05-007` Ring Counter
- [x] `PLC-05-008` Johnson Counter
- [x] `PLC-05-009` Binary Counter
- [x] `PLC-05-010` BCD Counter
- [x] `PLC-05-011` Gray Code Counter
- [x] `PLC-05-012` High Speed Counter
- [x] `PLC-05-013` Quadrature Encoder Counting
- [x] `PLC-05-014` Counter Overflow Detection
- [x] `PLC-05-015` Counter Underflow Detection
- [x] `PLC-05-016` Counter Rollover Compensation
- [x] `PLC-05-017` Batch Counter
- [x] `PLC-05-018` Production Counter
- [x] `PLC-05-019` Takt Time Counter
- [x] `PLC-05-020` OEE Counter
- [x] `PLC-05-021` Reject Counter
- [x] `PLC-05-022` Cycle Counter
- [x] `PLC-05-023` Running Total
- [x] `PLC-05-024` Delta Calculation
- [x] `PLC-05-025` 누적값 차분 계산
- [x] `PLC-05-026` 생산량 시간대별 집계
- [x] `PLC-05-027` 다중 카운터 최적화
- [x] `PLC-05-028` 카운터 초기화 및 전원 복구 패턴

### PART 6. 비트 연산 및 비트 조작

[LD·ST 본문 및 그림](manual/part-06/README.md) · [A4 PDF](manual/part-06/part-06.pdf) · [통합 편집본 PDF](manual/plc-programming-encyclopedia.pdf)

- [x] `PLC-06-001` AND
- [x] `PLC-06-002` OR
- [x] `PLC-06-003` XOR
- [x] `PLC-06-004` NOT
- [x] `PLC-06-005` NAND
- [x] `PLC-06-006` NOR
- [x] `PLC-06-007` XNOR
- [x] `PLC-06-008` Bit Masking
- [x] `PLC-06-009` Bit Set
- [x] `PLC-06-010` Bit Clear
- [x] `PLC-06-011` Bit Toggle
- [x] `PLC-06-012` Bit Test
- [x] `PLC-06-013` Bit Field Extraction
- [x] `PLC-06-014` Bit Field Insertion
- [x] `PLC-06-015` Bit Packing
- [x] `PLC-06-016` Bit Unpacking
- [x] `PLC-06-017` BOOL Array to WORD
- [x] `PLC-06-018` WORD to BOOL Array
- [x] `PLC-06-019` BYTE / WORD / DWORD / LWORD 처리
- [x] `PLC-06-020` SHL
- [x] `PLC-06-021` SHR
- [x] `PLC-06-022` ROL
- [x] `PLC-06-023` ROR
- [x] `PLC-06-024` Arithmetic Shift
- [x] `PLC-06-025` Logical Shift
- [x] `PLC-06-026` Bit Rotation
- [x] `PLC-06-027` Bit Reversal
- [x] `PLC-06-028` Byte Swapping
- [x] `PLC-06-029` Word Swapping
- [x] `PLC-06-030` Endianness Conversion
- [x] `PLC-06-031` Population Count
- [x] `PLC-06-032` Hamming Weight
- [x] `PLC-06-033` Hamming Distance
- [x] `PLC-06-034` Brian Kernighan's Bit Counting Algorithm
- [x] `PLC-06-035` Find First Set Bit
- [x] `PLC-06-036` Find Last Set Bit
- [x] `PLC-06-037` Least Significant Bit Isolation
- [x] `PLC-06-038` Most Significant Bit Detection
- [x] `PLC-06-039` Lowest Set Bit Clearing
- [x] `PLC-06-040` Power of Two Detection
- [x] `PLC-06-041` Bit Scan Forward
- [x] `PLC-06-042` Bit Scan Reverse
- [x] `PLC-06-043` Bitwise Change Detection
- [x] `PLC-06-044` 다중 신호 일괄 상승 에지 검출
- [x] `PLC-06-045` 다중 신호 일괄 하강 에지 검출
- [x] `PLC-06-046` 다중 신호 일괄 상태 변경 검출
- [x] `PLC-06-047` Missing Bit Detection
- [x] `PLC-06-048` Required Bit Mask
- [x] `PLC-06-049` Forbidden Bit Mask
- [x] `PLC-06-050` Dynamic Interlock Mask
- [x] `PLC-06-051` Status Word Decoding
- [x] `PLC-06-052` Control Word Encoding
- [x] `PLC-06-053` Alarm Word Management
- [x] `PLC-06-054` Bit Flag Management
- [x] `PLC-06-055` Bitset
- [x] `PLC-06-056` Signed / Unsigned Conversion
- [x] `PLC-06-057` Two's Complement
- [x] `PLC-06-058` Sign Extension
- [x] `PLC-06-059` Zero Extension
- [x] `PLC-06-060` Gray Code Encoding / Decoding
- [x] `PLC-06-061` BCD Encoding / Decoding

### PART 7. 수학 및 데이터 연산 최적화

[LD·ST 본문 및 그림](manual/part-07/README.md) · [A4 PDF](manual/part-07/part-07.pdf) · [통합 편집본 PDF](manual/plc-programming-encyclopedia.pdf)

- [x] `PLC-07-001` MIN / MAX
- [x] `PLC-07-002` LIMIT / CLAMP
- [x] `PLC-07-003` Saturation Arithmetic
- [x] `PLC-07-004` Deadband
- [x] `PLC-07-005` Hysteresis
- [x] `PLC-07-006` Linear Scaling
- [x] `PLC-07-007` Linear Interpolation
- [x] `PLC-07-008` Bilinear Interpolation
- [x] `PLC-07-009` Piecewise Linear Approximation
- [x] `PLC-07-010` Polynomial Approximation
- [x] `PLC-07-011` Lookup Table
- [x] `PLC-07-012` Fixed Point Arithmetic
- [x] `PLC-07-013` Floating Point Arithmetic
- [x] `PLC-07-014` Integer Arithmetic Optimization
- [x] `PLC-07-015` Overflow-safe Arithmetic
- [x] `PLC-07-016` Division by Zero Protection
- [x] `PLC-07-017` Modulo Arithmetic
- [x] `PLC-07-018` Rounding
- [x] `PLC-07-019` Truncation
- [x] `PLC-07-020` Precision Loss
- [x] `PLC-07-021` Numerical Stability
- [x] `PLC-07-022` Euclidean Algorithm
- [x] `PLC-07-023` Greatest Common Divisor
- [x] `PLC-07-024` Least Common Multiple
- [x] `PLC-07-025` Binary Search
- [x] `PLC-07-026` Fast Exponentiation
- [x] `PLC-07-027` CORDIC Algorithm
- [x] `PLC-07-028` Integer Square Root
- [x] `PLC-07-029` Newton–Raphson Method
- [x] `PLC-07-030` Bresenham Algorithm
- [x] `PLC-07-031` Digital Differential Analyzer
- [x] `PLC-07-032` Phase Accumulator
- [x] `PLC-07-033` Kahan Summation
- [x] `PLC-07-034` Welford's Online Algorithm
- [x] `PLC-07-035` Running Mean
- [x] `PLC-07-036` Running Variance
- [x] `PLC-07-037` Incremental Average
- [x] `PLC-07-038` Incremental Calculation

### PART 8. 배열, 데이터 구조 및 메모리 관리

[LD·ST 본문 및 그림](manual/part-08/README.md) · [A4 PDF](manual/part-08/part-08.pdf) · [통합 편집본 PDF](manual/plc-programming-encyclopedia.pdf)

- [x] `PLC-08-001` Array Indexing
- [x] `PLC-08-002` Multidimensional Array
- [x] `PLC-08-003` Structure / DDT / UDT
- [x] `PLC-08-004` Array of Structures
- [x] `PLC-08-005` Structure of Arrays
- [x] `PLC-08-006` Pointer / Reference
- [x] `PLC-08-007` Indexed Addressing
- [x] `PLC-08-008` Indirect Addressing
- [x] `PLC-08-009` Dynamic Indexing
- [x] `PLC-08-010` Bounds Checking
- [x] `PLC-08-011` Shift Register
- [x] `PLC-08-012` Bit Shift Register
- [x] `PLC-08-013` WORD Shift Register
- [x] `PLC-08-014` FIFO
- [x] `PLC-08-015` LIFO
- [x] `PLC-08-016` Stack
- [x] `PLC-08-017` Queue
- [x] `PLC-08-018` Ring Buffer
- [x] `PLC-08-019` Circular Buffer
- [x] `PLC-08-020` Double Buffer
- [x] `PLC-08-021` Triple Buffer
- [x] `PLC-08-022` Ping-pong Buffer
- [x] `PLC-08-023` Sliding Window
- [x] `PLC-08-024` Moving Window
- [x] `PLC-08-025` Lookup Table
- [x] `PLC-08-026` Free Slot Search
- [x] `PLC-08-027` Linked List
- [x] `PLC-08-028` Static Memory Pool
- [x] `PLC-08-029` Bitmap Allocation
- [x] `PLC-08-030` Sparse Array
- [x] `PLC-08-031` Hash Table
- [x] `PLC-08-032` Open Addressing
- [x] `PLC-08-033` Linear Probing
- [x] `PLC-08-034` Direct Address Table
- [x] `PLC-08-035` Priority Queue
- [x] `PLC-08-036` Binary Heap
- [x] `PLC-08-037` Recipe Table
- [x] `PLC-08-038` Event Queue
- [x] `PLC-08-039` Message Queue
- [x] `PLC-08-040` 데이터 중복 검출
- [x] `PLC-08-041` 배열 데이터 압축
- [x] `PLC-08-042` 배열 전체 이동 방지
- [x] `PLC-08-043` 인덱스 기반 제품 추적
- [x] `PLC-08-044` 대용량 배열 초기화 최적화

### PART 9. 검색 및 정렬 알고리즘

[본문 및 그림](manual/part-09/README.md) · [A4 PDF](manual/part-09/part-09.pdf) · [통합 편집본 PDF](manual/plc-programming-encyclopedia.pdf)

- [x] `PLC-09-001` Linear Search
- [x] `PLC-09-002` Binary Search
- [x] `PLC-09-003` Lower Bound
- [x] `PLC-09-004` Upper Bound
- [x] `PLC-09-005` Interpolation Search
- [x] `PLC-09-006` Hash-based Search
- [x] `PLC-09-007` Bubble Sort
- [x] `PLC-09-008` Selection Sort
- [x] `PLC-09-009` Insertion Sort
- [x] `PLC-09-010` Shell Sort
- [x] `PLC-09-011` Quick Sort
- [x] `PLC-09-012` Merge Sort
- [x] `PLC-09-013` Heap Sort
- [x] `PLC-09-014` Counting Sort
- [x] `PLC-09-015` Radix Sort
- [x] `PLC-09-016` Partial Sort
- [x] `PLC-09-017` Top-K Selection
- [x] `PLC-09-018` Minimum / Maximum Search
- [x] `PLC-09-019` Median Selection
- [x] `PLC-09-020` Duplicate Detection
- [x] `PLC-09-021` Unique Value Extraction
- [x] `PLC-09-022` Threshold Search
- [x] `PLC-09-023` Table Matching
- [x] `PLC-09-024` 바코드 검색 최적화
- [x] `PLC-09-025` 레시피 검색 최적화
- [x] `PLC-09-026` 생산 이력 검색 최적화
- [x] `PLC-09-027` 여러 PLC 스캔에 분할하여 실행하는 검색 및 정렬

### PART 10. 순차제어 및 상태 머신

[본문 및 그림](manual/part-10/README.md) · [A4 PDF](manual/part-10/part-10.pdf)

- [x] `PLC-10-001` Step Sequence
- [x] `PLC-10-002` STEP 번호 기반 순차제어
- [x] `PLC-10-003` CASE State Machine
- [x] `PLC-10-004` Finite State Machine
- [x] `PLC-10-005` Extended State Machine
- [x] `PLC-10-006` Hierarchical State Machine
- [x] `PLC-10-007` Moore Machine
- [x] `PLC-10-008` Mealy Machine
- [x] `PLC-10-009` One-hot State Machine
- [x] `PLC-10-010` Bit-based Sequence
- [x] `PLC-10-011` Table-driven State Machine
- [x] `PLC-10-012` Transition Table
- [x] `PLC-10-013` State Transition Guard
- [x] `PLC-10-014` State Entry Action
- [x] `PLC-10-015` State Exit Action
- [x] `PLC-10-016` State Action
- [x] `PLC-10-017` Step Entry Pulse
- [x] `PLC-10-018` Step Exit Pulse
- [x] `PLC-10-019` NextStep Pattern
- [x] `PLC-10-020` Double-buffered State Transition
- [x] `PLC-10-021` Single Transition per Scan
- [x] `PLC-10-022` Parallel Sequence
- [x] `PLC-10-023` Synchronization Barrier
- [x] `PLC-10-024` Fork / Join
- [x] `PLC-10-025` Sub-sequence
- [x] `PLC-10-026` Nested Sequence
- [x] `PLC-10-027` Step Timeout
- [x] `PLC-10-028` Sequence Abort
- [x] `PLC-10-029` Sequence Pause / Resume
- [x] `PLC-10-030` Sequence Reset
- [x] `PLC-10-031` Sequence Rollback
- [x] `PLC-10-032` Step Recovery
- [x] `PLC-10-033` Interrupted Cycle Recovery
- [x] `PLC-10-034` Restart from Previous Step
- [x] `PLC-10-035` Restart from Safe Step
- [x] `PLC-10-036` Auto / Manual Mode Separation
- [x] `PLC-10-037` Homing Sequence
- [x] `PLC-10-038` Dry Run
- [x] `PLC-10-039` Single Step Mode
- [x] `PLC-10-040` Cycle Stop
- [x] `PLC-10-041` Immediate Stop
- [x] `PLC-10-042` Controlled Stop
- [x] `PLC-10-043` Recipe-driven Sequence
- [x] `PLC-10-044` Event-driven Sequence
- [x] `PLC-10-045` Command-driven Sequence
- [x] `PLC-10-046` PackML State Model
- [x] `PLC-10-047` ISA-88 State and Procedural Model
- [x] `PLC-10-048` SFC / GRAFCET 설계 패턴

### PART 11. 인터록, 고장 및 상태 감시

[본문 및 그림](manual/part-11/README.md) · [A4 PDF](manual/part-11/part-11.pdf)

- [x] `PLC-11-001` Permissive Logic
- [x] `PLC-11-002` Interlock Logic
- [x] `PLC-11-003` Mutual Interlock
- [x] `PLC-11-004` Cross Interlock
- [x] `PLC-11-005` Zone Interlock
- [x] `PLC-11-006` Priority Interlock
- [x] `PLC-11-007` Dynamic Interlock Mask
- [x] `PLC-11-008` Global Interlock
- [x] `PLC-11-009` Local Interlock
- [x] `PLC-11-010` First-Out Detection
- [x] `PLC-11-011` First Fault Capture
- [x] `PLC-11-012` First Fault Bitmask
- [x] `PLC-11-013` Last Fault Detection
- [x] `PLC-11-014` Alarm Latching
- [x] `PLC-11-015` Alarm Acknowledgement
- [x] `PLC-11-016` Alarm Reset
- [x] `PLC-11-017` Alarm Grouping
- [x] `PLC-11-018` Alarm Suppression
- [x] `PLC-11-019` Alarm Shelving
- [x] `PLC-11-020` Alarm Flood Detection
- [x] `PLC-11-021` Alarm Priority
- [x] `PLC-11-022` Fault Cascading
- [x] `PLC-11-023` Root Cause Detection
- [x] `PLC-11-024` Fault Snapshot
- [x] `PLC-11-025` Fault History
- [x] `PLC-11-026` Fault Code Encoding
- [x] `PLC-11-027` Sequence of Events
- [x] `PLC-11-028` Command / Feedback Monitoring
- [x] `PLC-11-029` Motor Feedback Timeout
- [x] `PLC-11-030` Cylinder Position Timeout
- [x] `PLC-11-031` Sensor Discrepancy Detection
- [x] `PLC-11-032` Sensor Plausibility Check
- [x] `PLC-11-033` Impossible State Detection
- [x] `PLC-11-034` Invalid Transition Detection
- [x] `PLC-11-035` Stuck Sensor Detection
- [x] `PLC-11-036` Wire Break Detection
- [x] `PLC-11-037` Watchdog Monitoring
- [x] `PLC-11-038` Heartbeat Monitoring
- [x] `PLC-11-039` Communication Loss Detection
- [x] `PLC-11-040` Failover Detection
- [x] `PLC-11-041` Recovery Permission
- [x] `PLC-11-042` Fault Injection Testing

### PART 12. 다수결, 이중화 및 신뢰성

[본문 및 그림](manual/part-12/README.md) · [A4 PDF](manual/part-12/part-12.pdf)

- [x] `PLC-12-001` Majority Voting
- [x] `PLC-12-002` 1oo2 Voting
- [x] `PLC-12-003` 2oo2 Voting
- [x] `PLC-12-004` 2oo3 Voting
- [x] `PLC-12-005` M-out-of-N Voting
- [x] `PLC-12-006` Median Voting
- [x] `PLC-12-007` Weighted Voting
- [x] `PLC-12-008` Sensor Redundancy
- [x] `PLC-12-009` Sensor Disagreement Detection
- [x] `PLC-12-010` Primary / Standby
- [x] `PLC-12-011` Hot Standby
- [x] `PLC-12-012` Cold Standby
- [x] `PLC-12-013` Active / Passive
- [x] `PLC-12-014` Active / Active
- [x] `PLC-12-015` Failover
- [x] `PLC-12-016` Failback
- [x] `PLC-12-017` Heartbeat Arbitration
- [x] `PLC-12-018` Master Selection
- [x] `PLC-12-019` Priority Election
- [x] `PLC-12-020` Split Brain Prevention
- [x] `PLC-12-021` Quorum 개념
- [x] `PLC-12-022` Raft의 설계 개념을 PLC에 응용하는 사례
- [x] `PLC-12-023` Redundant Communication
- [x] `PLC-12-024` Redundant Data Validation
- [x] `PLC-12-025` Graceful Degradation
- [x] `PLC-12-026` Fault-tolerant Design
- [x] `PLC-12-027` Fail-safe Design

### PART 13. PLC 간 통신 및 핸드셰이크

- [ ] `PLC-13-001` Request / Acknowledge
- [ ] `PLC-13-002` Ready / Busy / Done / Error
- [ ] `PLC-13-003` Four-phase Handshake
- [ ] `PLC-13-004` Two-phase Handshake
- [ ] `PLC-13-005` Toggle Handshake
- [ ] `PLC-13-006` XOR Handshake
- [ ] `PLC-13-007` Sequence Number Handshake
- [ ] `PLC-13-008` Transaction ID
- [ ] `PLC-13-009` Mailbox Pattern
- [ ] `PLC-13-010` Command / Response Pattern
- [ ] `PLC-13-011` Producer / Consumer Pattern
- [ ] `PLC-13-012` Publish / Subscribe Pattern
- [ ] `PLC-13-013` Send / Receive Buffer
- [ ] `PLC-13-014` Data Valid Flag
- [ ] `PLC-13-015` Data Ready Flag
- [ ] `PLC-13-016` Data Accepted Flag
- [ ] `PLC-13-017` Double Buffering
- [ ] `PLC-13-018` Atomic Data Transfer
- [ ] `PLC-13-019` Consistent Data Snapshot
- [ ] `PLC-13-020` Version Counter
- [ ] `PLC-13-021` Sequence Lock
- [ ] `PLC-13-022` Transaction Commit
- [ ] `PLC-13-023` Retry Pattern
- [ ] `PLC-13-024` Retry Counter
- [ ] `PLC-13-025` Exponential Backoff
- [ ] `PLC-13-026` Timeout / Retry
- [ ] `PLC-13-027` Duplicate Message Detection
- [ ] `PLC-13-028` Duplicate Command Prevention
- [ ] `PLC-13-029` Idempotency
- [ ] `PLC-13-030` Out-of-order Message Detection
- [ ] `PLC-13-031` Stale Data Detection
- [ ] `PLC-13-032` Sequence Number Rollover
- [ ] `PLC-13-033` Heartbeat Counter
- [ ] `PLC-13-034` Watchdog Counter
- [ ] `PLC-13-035` Timestamp Validation
- [ ] `PLC-13-036` Communication Recovery
- [ ] `PLC-13-037` Polling Scheduler
- [ ] `PLC-13-038` Round Robin Polling
- [ ] `PLC-13-039` Priority Polling
- [ ] `PLC-13-040` Dynamic Polling
- [ ] `PLC-13-041` Communication Rate Limiting
- [ ] `PLC-13-042` Data Change Transmission
- [ ] `PLC-13-043` Report by Exception
- [ ] `PLC-13-044` Checksum
- [ ] `PLC-13-045` CRC
- [ ] `PLC-13-046` LRC
- [ ] `PLC-13-047` Parity
- [ ] `PLC-13-048` Modbus RTU
- [ ] `PLC-13-049` Modbus TCP
- [ ] `PLC-13-050` EtherNet/IP
- [ ] `PLC-13-051` PROFINET
- [ ] `PLC-13-052` EtherCAT
- [ ] `PLC-13-053` CANopen
- [ ] `PLC-13-054` OPC UA
- [ ] `PLC-13-055` MQTT
- [ ] `PLC-13-056` TCP Socket
- [ ] `PLC-13-057` UDP Socket
- [ ] `PLC-13-058` 바코드 리더 통신
- [ ] `PLC-13-059` 서보 드라이브 통신
- [ ] `PLC-13-060` 인버터 Control Word / Status Word 처리
- [ ] `PLC-13-061` 통신 장애 후 재동기화
- [ ] `PLC-13-062` 양쪽 PLC가 서로 다른 시점에 재부팅될 때의 복구 방법

### PART 14. 아날로그 신호 및 디지털 필터

- [ ] `PLC-14-001` Analog Scaling
- [ ] `PLC-14-002` Sensor Calibration
- [ ] `PLC-14-003` Offset Compensation
- [ ] `PLC-14-004` Gain Compensation
- [ ] `PLC-14-005` Two-point Calibration
- [ ] `PLC-14-006` Multi-point Calibration
- [ ] `PLC-14-007` Linearization
- [ ] `PLC-14-008` Deadband
- [ ] `PLC-14-009` Hysteresis
- [ ] `PLC-14-010` Schmitt Trigger
- [ ] `PLC-14-011` Moving Average Filter
- [ ] `PLC-14-012` Simple Moving Average
- [ ] `PLC-14-013` Weighted Moving Average
- [ ] `PLC-14-014` Exponential Moving Average
- [ ] `PLC-14-015` Median Filter
- [ ] `PLC-14-016` Trimmed Mean Filter
- [ ] `PLC-14-017` Minimum / Maximum Filter
- [ ] `PLC-14-018` FIR Filter
- [ ] `PLC-14-019` IIR Filter
- [ ] `PLC-14-020` Low-pass Filter
- [ ] `PLC-14-021` High-pass Filter
- [ ] `PLC-14-022` Band-pass Filter
- [ ] `PLC-14-023` Notch Filter
- [ ] `PLC-14-024` Butterworth Filter
- [ ] `PLC-14-025` Alpha Filter
- [ ] `PLC-14-026` Alpha-Beta Filter
- [ ] `PLC-14-027` Kalman Filter
- [ ] `PLC-14-028` Complementary Filter
- [ ] `PLC-14-029` Savitzky–Golay Filter
- [ ] `PLC-14-030` Hampel Filter
- [ ] `PLC-14-031` Outlier Rejection
- [ ] `PLC-14-032` Spike Removal
- [ ] `PLC-14-033` Rate of Change Limiting
- [ ] `PLC-14-034` Slew Rate Limiter
- [ ] `PLC-14-035` Derivative Estimation
- [ ] `PLC-14-036` Numerical Integration
- [ ] `PLC-14-037` Sensor Fusion
- [ ] `PLC-14-038` Signal Quality Monitoring
- [ ] `PLC-14-039` Adaptive Threshold
- [ ] `PLC-14-040` Auto Zero
- [ ] `PLC-14-041` Drift Compensation
- [ ] `PLC-14-042` Peak Hold
- [ ] `PLC-14-043` Peak Detection
- [ ] `PLC-14-044` RMS Calculation
- [ ] `PLC-14-045` Zero Crossing Detection
- [ ] `PLC-14-046` FFT
- [ ] `PLC-14-047` Goertzel Algorithm

### PART 15. 제어공학 및 공정 제어

- [ ] `PLC-15-001` ON/OFF Control
- [ ] `PLC-15-002` Bang-bang Control
- [ ] `PLC-15-003` Hysteresis Control
- [ ] `PLC-15-004` Time Proportional Control
- [ ] `PLC-15-005` P Control
- [ ] `PLC-15-006` PI Control
- [ ] `PLC-15-007` PD Control
- [ ] `PLC-15-008` PID Control
- [ ] `PLC-15-009` Positional PID
- [ ] `PLC-15-010` Incremental PID
- [ ] `PLC-15-011` Velocity-form PID
- [ ] `PLC-15-012` Anti-Windup
- [ ] `PLC-15-013` Integrator Clamping
- [ ] `PLC-15-014` Back-calculation Anti-Windup
- [ ] `PLC-15-015` Bumpless Transfer
- [ ] `PLC-15-016` Derivative Filtering
- [ ] `PLC-15-017` Derivative on Measurement
- [ ] `PLC-15-018` Feedforward Control
- [ ] `PLC-15-019` Feedback Control
- [ ] `PLC-15-020` Cascade Control
- [ ] `PLC-15-021` Ratio Control
- [ ] `PLC-15-022` Split-range Control
- [ ] `PLC-15-023` Override Control
- [ ] `PLC-15-024` Gain Scheduling
- [ ] `PLC-15-025` Setpoint Ramp
- [ ] `PLC-15-026` Setpoint Weighting
- [ ] `PLC-15-027` Dead Time Compensation
- [ ] `PLC-15-028` Smith Predictor
- [ ] `PLC-15-029` Relay Auto-tuning
- [ ] `PLC-15-030` Ziegler–Nichols Tuning
- [ ] `PLC-15-031` Cohen–Coon Tuning
- [ ] `PLC-15-032` Fuzzy Logic Control
- [ ] `PLC-15-033` Adaptive Control
- [ ] `PLC-15-034` Model Predictive Control
- [ ] `PLC-15-035` Sliding Mode Control
- [ ] `PLC-15-036` State Observer
- [ ] `PLC-15-037` Disturbance Observer

### PART 16. 모션제어 및 위치 제어

- [ ] `PLC-16-001` Position Control
- [ ] `PLC-16-002` Velocity Control
- [ ] `PLC-16-003` Torque Control
- [ ] `PLC-16-004` Homing Algorithm
- [ ] `PLC-16-005` Position Window
- [ ] `PLC-16-006` In-position Detection
- [ ] `PLC-16-007` Following Error
- [ ] `PLC-16-008` Encoder Position Tracking
- [ ] `PLC-16-009` Encoder Rollover
- [ ] `PLC-16-010` Multi-turn Position
- [ ] `PLC-16-011` Backlash Compensation
- [ ] `PLC-16-012` Gear Ratio Calculation
- [ ] `PLC-16-013` Electronic Gearing
- [ ] `PLC-16-014` Electronic Cam
- [ ] `PLC-16-015` Virtual Master Axis
- [ ] `PLC-16-016` Axis Synchronization
- [ ] `PLC-16-017` Linear Interpolation
- [ ] `PLC-16-018` Circular Interpolation
- [ ] `PLC-16-019` Bresenham Line Algorithm
- [ ] `PLC-16-020` Digital Differential Analyzer
- [ ] `PLC-16-021` Trapezoidal Velocity Profile
- [ ] `PLC-16-022` Triangular Velocity Profile
- [ ] `PLC-16-023` S-Curve Motion Profile
- [ ] `PLC-16-024` Jerk-limited Motion
- [ ] `PLC-16-025` Acceleration Limiting
- [ ] `PLC-16-026` Deceleration Limiting
- [ ] `PLC-16-027` Ramp Generator
- [ ] `PLC-16-028` Motion Blending
- [ ] `PLC-16-029` Lookahead
- [ ] `PLC-16-030` Rotary Shortest Path
- [ ] `PLC-16-031` Angle Normalization
- [ ] `PLC-16-032` Modulo Axis
- [ ] `PLC-16-033` Conveyor Tracking
- [ ] `PLC-16-034` Flying Shear
- [ ] `PLC-16-035` Flying Saw
- [ ] `PLC-16-036` Registration Control
- [ ] `PLC-16-037` Position Compensation
- [ ] `PLC-16-038` Dynamic Position Offset
- [ ] `PLC-16-039` PLCopen Motion Control Pattern

### PART 17. 컨베이어 및 제품 추적

- [ ] `PLC-17-001` Bit Shift Tracking
- [ ] `PLC-17-002` WORD Shift Tracking
- [ ] `PLC-17-003` Array-based Tracking
- [ ] `PLC-17-004` FIFO Product Tracking
- [ ] `PLC-17-005` Ring Buffer Tracking
- [ ] `PLC-17-006` Encoder-based Tracking
- [ ] `PLC-17-007` Distance-based Tracking
- [ ] `PLC-17-008` Time-based Tracking
- [ ] `PLC-17-009` Position-based Tracking
- [ ] `PLC-17-010` Barcode Tracking
- [ ] `PLC-17-011` Product ID Tracking
- [ ] `PLC-17-012` Virtual Product Tracking
- [ ] `PLC-17-013` Product Gap Detection
- [ ] `PLC-17-014` Missing Product Detection
- [ ] `PLC-17-015` Duplicate Product Detection
- [ ] `PLC-17-016` Product Merge
- [ ] `PLC-17-017` Product Split
- [ ] `PLC-17-018` Accumulation Conveyor
- [ ] `PLC-17-019` Zero Pressure Accumulation
- [ ] `PLC-17-020` Zone Control
- [ ] `PLC-17-021` Reject Timing
- [ ] `PLC-17-022` Reject Queue
- [ ] `PLC-17-023` Reject Confirmation
- [ ] `PLC-17-024` Inspection Result Tracking
- [ ] `PLC-17-025` Dynamic Routing
- [ ] `PLC-17-026` Sorter Control
- [ ] `PLC-17-027` Conveyor Speed Compensation
- [ ] `PLC-17-028` Belt Slip Detection
- [ ] `PLC-17-029` WIP Management
- [ ] `PLC-17-030` Buffer Capacity Management
- [ ] `PLC-17-031` 생산라인 재가동 시 제품 데이터 복원

### PART 18. 자원 관리 및 스케줄링

- [ ] `PLC-18-001` Round Robin
- [ ] `PLC-18-002` Weighted Round Robin
- [ ] `PLC-18-003` Priority Scheduling
- [ ] `PLC-18-004` First Come First Served
- [ ] `PLC-18-005` Shortest Job First
- [ ] `PLC-18-006` Earliest Deadline First
- [ ] `PLC-18-007` Rate Monotonic Scheduling
- [ ] `PLC-18-008` Aging
- [ ] `PLC-18-009` Starvation Prevention
- [ ] `PLC-18-010` Fair Scheduling
- [ ] `PLC-18-011` Token Passing
- [ ] `PLC-18-012` Token Ring
- [ ] `PLC-18-013` Token Bucket
- [ ] `PLC-18-014` Leaky Bucket
- [ ] `PLC-18-015` Resource Arbitration
- [ ] `PLC-18-016` Mutex
- [ ] `PLC-18-017` Semaphore
- [ ] `PLC-18-018` Counting Semaphore
- [ ] `PLC-18-019` Monitor Pattern
- [ ] `PLC-18-020` Producer / Consumer
- [ ] `PLC-18-021` Bounded Buffer
- [ ] `PLC-18-022` Deadlock Prevention
- [ ] `PLC-18-023` Deadlock Avoidance
- [ ] `PLC-18-024` Deadlock Detection
- [ ] `PLC-18-025` Banker's Algorithm
- [ ] `PLC-18-026` Resource Allocation Graph
- [ ] `PLC-18-027` Dining Philosophers Problem
- [ ] `PLC-18-028` Lock Ordering
- [ ] `PLC-18-029` Priority Inversion
- [ ] `PLC-18-030` Priority Inheritance
- [ ] `PLC-18-031` Lease-based Resource Allocation
- [ ] `PLC-18-032` Motor Lead / Lag
- [ ] `PLC-18-033` Duty / Standby Rotation
- [ ] `PLC-18-034` Equal Running Hours
- [ ] `PLC-18-035` Load Balancing
- [ ] `PLC-18-036` 다중 펌프 교번 운전
- [ ] `PLC-18-037` 다중 로봇 작업영역 관리
- [ ] `PLC-18-038` 다중 실린더 공유영역 관리

### PART 19. 경로 탐색 및 산업용 최적화

- [ ] `PLC-19-001` Greedy Algorithm
- [ ] `PLC-19-002` Dynamic Programming
- [ ] `PLC-19-003` Dijkstra Algorithm
- [ ] `PLC-19-004` A* Algorithm
- [ ] `PLC-19-005` Breadth-first Search
- [ ] `PLC-19-006` Depth-first Search
- [ ] `PLC-19-007` Flood Fill
- [ ] `PLC-19-008` Traveling Salesman Problem
- [ ] `PLC-19-009` Hungarian Algorithm
- [ ] `PLC-19-010` Bin Packing
- [ ] `PLC-19-011` Knapsack Problem
- [ ] `PLC-19-012` Branch and Bound
- [ ] `PLC-19-013` Genetic Algorithm
- [ ] `PLC-19-014` Simulated Annealing
- [ ] `PLC-19-015` Ant Colony Optimization
- [ ] `PLC-19-016` Particle Swarm Optimization
- [ ] `PLC-19-017` Hill Climbing
- [ ] `PLC-19-018` Constraint Satisfaction
- [ ] `PLC-19-019` Linear Programming
- [ ] `PLC-19-020` Integer Programming
- [ ] `PLC-19-021` 작업 순서 최적화
- [ ] `PLC-19-022` AGV 경로 관리
- [ ] `PLC-19-023` 창고 및 스태커 크레인 경로 최적화
- [ ] `PLC-19-024` 절단 길이 최적화
- [ ] `PLC-19-025` 제품 배치 최적화
- [ ] `PLC-19-026` 다중 설비 생산 분배

### PART 20. 데이터 로깅 및 진단 알고리즘

- [ ] `PLC-20-001` Circular Event Log
- [ ] `PLC-20-002` Alarm History Buffer
- [ ] `PLC-20-003` First Fault Snapshot
- [ ] `PLC-20-004` Black Box Recorder
- [ ] `PLC-20-005` Pre-trigger Recording
- [ ] `PLC-20-006` Post-trigger Recording
- [ ] `PLC-20-007` Triggered Data Logging
- [ ] `PLC-20-008` Change-based Logging
- [ ] `PLC-20-009` Periodic Logging
- [ ] `PLC-20-010` Delta Encoding
- [ ] `PLC-20-011` Run-length Encoding
- [ ] `PLC-20-012` Data Compression
- [ ] `PLC-20-013` Data Integrity Check
- [ ] `PLC-20-014` Online Statistics
- [ ] `PLC-20-015` Moving Minimum / Maximum
- [ ] `PLC-20-016` Running Standard Deviation
- [ ] `PLC-20-017` Histogram
- [ ] `PLC-20-018` Control Chart
- [ ] `PLC-20-019` Statistical Process Control
- [ ] `PLC-20-020` CUSUM
- [ ] `PLC-20-021` EWMA Control Chart
- [ ] `PLC-20-022` Trend Detection
- [ ] `PLC-20-023` Anomaly Detection
- [ ] `PLC-20-024` Threshold-based Diagnostics
- [ ] `PLC-20-025` Baseline Comparison
- [ ] `PLC-20-026` Wear Monitoring
- [ ] `PLC-20-027` Predictive Maintenance
- [ ] `PLC-20-028` Motor Running Hours
- [ ] `PLC-20-029` Cycle Time Deviation
- [ ] `PLC-20-030` Mean Time Between Failures
- [ ] `PLC-20-031` Mean Time To Repair
- [ ] `PLC-20-032` 설비 상태 스냅샷
- [ ] `PLC-20-033` PLC 자체 진단 정보 수집

### PART 21. ST 고급 문법 및 프로그래밍 테크닉

- [ ] `PLC-21-001` IF / ELSIF / ELSE
- [ ] `PLC-21-002` CASE
- [ ] `PLC-21-003` FOR
- [ ] `PLC-21-004` WHILE
- [ ] `PLC-21-005` REPEAT
- [ ] `PLC-21-006` EXIT
- [ ] `PLC-21-007` RETURN
- [ ] `PLC-21-008` CONTINUE 지원 여부
- [ ] `PLC-21-009` Nested Loop
- [ ] `PLC-21-010` Loop Unrolling
- [ ] `PLC-21-011` Early Exit
- [ ] `PLC-21-012` Guard Clause
- [ ] `PLC-21-013` Short-circuit Evaluation 지원 여부
- [ ] `PLC-21-014` Conditional Assignment
- [ ] `PLC-21-015` SEL
- [ ] `PLC-21-016` MUX
- [ ] `PLC-21-017` Function
- [ ] `PLC-21-018` Function Block
- [ ] `PLC-21-019` Program Organization Unit
- [ ] `PLC-21-020` VAR_INPUT
- [ ] `PLC-21-021` VAR_OUTPUT
- [ ] `PLC-21-022` VAR_IN_OUT
- [ ] `PLC-21-023` VAR_TEMP
- [ ] `PLC-21-024` VAR_STAT 등 제조사별 변수 영역
- [ ] `PLC-21-025` Local Variable
- [ ] `PLC-21-026` Global Variable
- [ ] `PLC-21-027` Constant
- [ ] `PLC-21-028` Retain Variable
- [ ] `PLC-21-029` Persistent Variable
- [ ] `PLC-21-030` Enumerated Type
- [ ] `PLC-21-031` Structure
- [ ] `PLC-21-032` Union 지원 여부
- [ ] `PLC-21-033` Reference
- [ ] `PLC-21-034` Pointer
- [ ] `PLC-21-035` Alias
- [ ] `PLC-21-036` Method
- [ ] `PLC-21-037` Property
- [ ] `PLC-21-038` Interface
- [ ] `PLC-21-039` Inheritance
- [ ] `PLC-21-040` Polymorphism
- [ ] `PLC-21-041` Object-oriented PLC Programming
- [ ] `PLC-21-042` Generic Function 지원 여부
- [ ] `PLC-21-043` Recursive Function 지원 여부
- [ ] `PLC-21-044` Function Block Instance
- [ ] `PLC-21-045` Multi-instance Function Block
- [ ] `PLC-21-046` Function Block Array
- [ ] `PLC-21-047` Reentrant Programming
- [ ] `PLC-21-048` Pure Function Pattern
- [ ] `PLC-21-049` State-retaining Function Block
- [ ] `PLC-21-050` 데이터 타입 자동 변환
- [ ] `PLC-21-051` 명시적 데이터 타입 변환
- [ ] `PLC-21-052` 연산자 우선순위
- [ ] `PLC-21-053` 정수 나눗셈
- [ ] `PLC-21-054` 부동소수점 비교
- [ ] `PLC-21-055` 문자열 처리
- [ ] `PLC-21-056` ASCII / HEX 변환
- [ ] `PLC-21-057` 문자열 파싱
- [ ] `PLC-21-058` CSV 데이터 처리
- [ ] `PLC-21-059` 바코드 문자열 분석
- [ ] `PLC-21-060` Date / Time 데이터 처리
- [ ] `PLC-21-061` 오류 코드 반환 패턴
- [ ] `PLC-21-062` 함수 블록 초기화 및 리셋 패턴

### PART 22. PLC 소프트웨어 아키텍처

- [ ] `PLC-22-001` Modular Programming
- [ ] `PLC-22-002` Structured Programming
- [ ] `PLC-22-003` Top-down Design
- [ ] `PLC-22-004` Bottom-up Design
- [ ] `PLC-22-005` Layered Architecture
- [ ] `PLC-22-006` Hardware Abstraction Layer
- [ ] `PLC-22-007` I/O Mapping Layer
- [ ] `PLC-22-008` Input Conditioning Layer
- [ ] `PLC-22-009` Output Arbitration Layer
- [ ] `PLC-22-010` Equipment Module
- [ ] `PLC-22-011` Control Module
- [ ] `PLC-22-012` Device Function Block
- [ ] `PLC-22-013` Reusable Function Block
- [ ] `PLC-22-014` Command Interface
- [ ] `PLC-22-015` Status Interface
- [ ] `PLC-22-016` Alarm Interface
- [ ] `PLC-22-017` Centralized Output Assignment
- [ ] `PLC-22-018` Single Writer Pattern
- [ ] `PLC-22-019` Input Snapshot
- [ ] `PLC-22-020` Calculate / Commit Pattern
- [ ] `PLC-22-021` Double Buffering
- [ ] `PLC-22-022` Separation of Concerns
- [ ] `PLC-22-023` Data-driven Design
- [ ] `PLC-22-024` Table-driven Design
- [ ] `PLC-22-025` Configuration-driven Design
- [ ] `PLC-22-026` Recipe-driven Design
- [ ] `PLC-22-027` Dependency Injection 응용
- [ ] `PLC-22-028` Adapter Pattern
- [ ] `PLC-22-029` Facade Pattern
- [ ] `PLC-22-030` Strategy Pattern
- [ ] `PLC-22-031` State Pattern
- [ ] `PLC-22-032` Observer Pattern
- [ ] `PLC-22-033` Command Pattern
- [ ] `PLC-22-034` Factory Pattern
- [ ] `PLC-22-035` Composite Pattern
- [ ] `PLC-22-036` Template Method Pattern
- [ ] `PLC-22-037` Event Dispatcher
- [ ] `PLC-22-038` Service-oriented Architecture의 PLC 응용
- [ ] `PLC-22-039` PackML
- [ ] `PLC-22-040` ISA-88
- [ ] `PLC-22-041` ISA-95
- [ ] `PLC-22-042` PLCopen Coding Guidelines
- [ ] `PLC-22-043` PLC 프로그램 네이밍 규칙
- [ ] `PLC-22-044` 프로그램 자동 문서화
- [ ] `PLC-22-045` 대규모 프로젝트 Section 분리
- [ ] `PLC-22-046` 여러 개발자 간 코드 표준화

### PART 23. 스캔 속도 및 메모리 최적화

- [ ] `PLC-23-001` Scan Time Optimization
- [ ] `PLC-23-002` Worst-case Execution Time
- [ ] `PLC-23-003` Constant Time Algorithm
- [ ] `PLC-23-004` O(1) / O(n) / O(log n) 이해
- [ ] `PLC-23-005` 불필요한 반복문 제거
- [ ] `PLC-23-006` 반복 연산 캐싱
- [ ] `PLC-23-007` 인덱스 활용
- [ ] `PLC-23-008` 배열 복사 최소화
- [ ] `PLC-23-009` 중복 비교연산 제거
- [ ] `PLC-23-010` 불필요한 데이터 타입 변환 제거
- [ ] `PLC-23-011` 비트 연산 활용
- [ ] `PLC-23-012` 조건부 실행
- [ ] `PLC-23-013` Dirty Flag
- [ ] `PLC-23-014` Change-driven Calculation
- [ ] `PLC-23-015` Lazy Evaluation
- [ ] `PLC-23-016` Incremental Calculation
- [ ] `PLC-23-017` Lookup Table Optimization
- [ ] `PLC-23-018` Fixed Point Optimization
- [ ] `PLC-23-019` Data Alignment
- [ ] `PLC-23-020` Memory Locality
- [ ] `PLC-23-021` Execution Time Profiling
- [ ] `PLC-23-022` Bounded Loop
- [ ] `PLC-23-023` Scan-sliced Algorithm
- [ ] `PLC-23-024` 여러 스캔에 분할 실행하는 반복문
- [ ] `PLC-23-025` 작업 큐 기반 연산 분산
- [ ] `PLC-23-026` Time Budget Scheduling
- [ ] `PLC-23-027` Task Load Balancing
- [ ] `PLC-23-028` 고속 태스크와 저속 태스크 분리
- [ ] `PLC-23-029` Watchdog 초과 방지
- [ ] `PLC-23-030` PLC 모델별 연산 성능 차이

### PART 24. 현장 프로그래밍 실수 및 안티패턴

- [ ] `PLC-24-001` 중복 코일 사용
- [ ] `PLC-24-002` Double Coil Problem
- [ ] `PLC-24-003` 동일 변수 다중 쓰기
- [ ] `PLC-24-004` SET / RESET 충돌
- [ ] `PLC-24-005` 스캔 순서 의존성
- [ ] `PLC-24-006` 한 스캔 내 다중 STEP 진행
- [ ] `PLC-24-007` 상승 에지 기억 변수 중복 사용
- [ ] `PLC-24-008` 조건부 함수 블록 호출 문제
- [ ] `PLC-24-009` 조건부 타이머 호출 문제
- [ ] `PLC-24-010` 타이머 인스턴스 재사용 문제
- [ ] `PLC-24-011` 무한 루프
- [ ] `PLC-24-012` 과도한 FOR / WHILE 반복
- [ ] `PLC-24-013` 배열 범위 초과
- [ ] `PLC-24-014` 잘못된 간접 주소 참조
- [ ] `PLC-24-015` 정수 오버플로
- [ ] `PLC-24-016` 부동소수점 정밀도 문제
- [ ] `PLC-24-017` 부호 있는 값과 없는 값의 혼동
- [ ] `PLC-24-018` WORD와 INT 혼용
- [ ] `PLC-24-019` BYTE / WORD 순서 오류
- [ ] `PLC-24-020` Modbus 주소 Offset 오류
- [ ] `PLC-24-021` 레지스터 주소와 실제 메모리 주소 혼동
- [ ] `PLC-24-022` 통신 펄스 유실
- [ ] `PLC-24-023` 통신 데이터 불일치
- [ ] `PLC-24-024` 재부팅 후 핸드셰이크 오류
- [ ] `PLC-24-025` 이전 데이터 재사용
- [ ] `PLC-24-026` 초기화 누락
- [ ] `PLC-24-027` Retain Memory 오사용
- [ ] `PLC-24-028` 고장 복구 후 자동 재시작 위험
- [ ] `PLC-24-029` 수동 운전과 자동 운전 충돌
- [ ] `PLC-24-030` 인터록 우회 문제
- [ ] `PLC-24-031` 알람 연쇄 발생
- [ ] `PLC-24-032` Deadlock
- [ ] `PLC-24-033` Livelock
- [ ] `PLC-24-034` Starvation
- [ ] `PLC-24-035` Race Condition
- [ ] `PLC-24-036` Priority Inversion
- [ ] `PLC-24-037` Magic Number
- [ ] `PLC-24-038` Spaghetti Logic
- [ ] `PLC-24-039` 과도한 전역변수 사용
- [ ] `PLC-24-040` 지나치게 복잡한 래더 회로
- [ ] `PLC-24-041` 제조사 종속 문법의 무분별한 사용
- [ ] `PLC-24-042` 잘못된 온라인 변경
- [ ] `PLC-24-043` 프로그램 다운로드 후 초기 상태 불일치

### PART 25. PLC 안전 및 검증

- [ ] `PLC-25-001` IEC 61508 개념
- [ ] `PLC-25-002` IEC 62061 개념
- [ ] `PLC-25-003` ISO 13849 개념
- [ ] `PLC-25-004` Safety PLC
- [ ] `PLC-25-005` Safety Function Block
- [ ] `PLC-25-006` Safety Integrity Level
- [ ] `PLC-25-007` Performance Level
- [ ] `PLC-25-008` Emergency Stop
- [ ] `PLC-25-009` Safe Torque Off
- [ ] `PLC-25-010` Safe Stop
- [ ] `PLC-25-011` Safe Limited Speed
- [ ] `PLC-25-012` Feedback Monitoring
- [ ] `PLC-25-013` Discrepancy Time
- [ ] `PLC-25-014` External Device Monitoring
- [ ] `PLC-25-015` Manual Reset
- [ ] `PLC-25-016` Restart Interlock
- [ ] `PLC-25-017` Unintended Restart Prevention
- [ ] `PLC-25-018` Fail-safe State
- [ ] `PLC-25-019` Diagnostic Coverage
- [ ] `PLC-25-020` Common Cause Failure
- [ ] `PLC-25-021` Risk Assessment
- [ ] `PLC-25-022` FMEA
- [ ] `PLC-25-023` Fault Tree Analysis
- [ ] `PLC-25-024` Unit Test
- [ ] `PLC-25-025` Integration Test
- [ ] `PLC-25-026` Simulation Test
- [ ] `PLC-25-027` Hardware-in-the-loop
- [ ] `PLC-25-028` Software-in-the-loop
- [ ] `PLC-25-029` Truth Table Test
- [ ] `PLC-25-030` Boundary Value Test
- [ ] `PLC-25-031` State Transition Test
- [ ] `PLC-25-032` Fault Injection Test
- [ ] `PLC-25-033` Regression Test
- [ ] `PLC-25-034` PLC Program Review
- [ ] `PLC-25-035` Online Change Verification

### PART 26. 구형 PLC 프로그램 변환 및 리팩토링

- [ ] `PLC-26-001` LL984에서 IEC LD로 변환
- [ ] `PLC-26-002` LL984에서 ST로 변환
- [ ] `PLC-26-003` Concept에서 Unity Pro로 변환
- [ ] `PLC-26-004` Quantum에서 M580으로 마이그레이션
- [ ] `PLC-26-005` GX Works2에서 GX Works3로 변환
- [ ] `PLC-26-006` 레거시 메모리 주소 변환
- [ ] `PLC-26-007` 0xxxx / 1xxxx / 3xxxx / 4xxxx 주소 체계
- [ ] `PLC-26-008` %M / %MW / %I / %Q 주소 체계
- [ ] `PLC-26-009` Located Variable
- [ ] `PLC-26-010` Unlocated Variable
- [ ] `PLC-26-011` Device DDT
- [ ] `PLC-26-012` Topological Address
- [ ] `PLC-26-013` 16비트 및 32비트 데이터 정렬
- [ ] `PLC-26-014` 배열 및 구조체 변환
- [ ] `PLC-26-015` 기존 통신 메모리 맵 유지
- [ ] `PLC-26-016` 기존 래더의 ST 리팩토링
- [ ] `PLC-26-017` 타이머 동작 차이 검증
- [ ] `PLC-26-018` 스캔 실행 순서 차이 검증
- [ ] `PLC-26-019` 데이터 타입 변환
- [ ] `PLC-26-020` 상태 워드 마이그레이션
- [ ] `PLC-26-021` 기능적 동등성 검증
- [ ] `PLC-26-022` 프로그램 변경 전후 비교
- [ ] `PLC-26-023` 구형 프로그램의 숨겨진 동작 의존성 분석

## 중점 실무 예제

기술 항목에서 예제를 함께 다룬 경우, 해당 원고가 이 예제의 기준도 충족하는지 확인하고 같은 원고를 연결한다.

- [ ] `PLC-EX-001` XOR 연산 하나로 Flip-Flop 구현
- [ ] `PLC-EX-002` A접점과 B접점 조합으로 Toggle 구현
- [ ] `PLC-EX-003` 현재 WORD와 이전 WORD의 XOR로 16개 신호 변경 검출
- [ ] `PLC-EX-004` 비트 마스크로 수십 개의 인터록 일괄 검사
- [ ] `PLC-EX-005` 비트 연산으로 미충족 인터록 검출
- [ ] `PLC-EX-006` 타이머 없이 히스테리시스 구현
- [ ] `PLC-EX-007` 접점 6개로 2oo3 다수결 회로 구현
- [ ] `PLC-EX-008` 최초 고장만 기억하는 First-Out 회로
- [ ] `PLC-EX-009` NextStep 변수로 스캔당 한 번만 상태 전이
- [ ] `PLC-EX-010` REQ와 ACK 비트 2개로 Toggle Handshake
- [ ] `PLC-EX-011` 시프트 레지스터로 제품 위치 및 불량 정보 추적
- [ ] `PLC-EX-012` Ring Buffer로 배열 데이터 복사 제거
- [ ] `PLC-EX-013` 인덱스 하나로 FIFO 구현
- [ ] `PLC-EX-014` 비트 마스크로 운전모드별 조건 변경
- [ ] `PLC-EX-015` 카운터를 이용한 통신 Watchdog
- [ ] `PLC-EX-016` 변경된 데이터만 송신하는 통신 최적화
- [ ] `PLC-EX-017` Gray Code를 이용한 비동기 신호 판독 안정화
- [ ] `PLC-EX-018` 정수 연산만으로 위치 보간
- [ ] `PLC-EX-019` Bresenham 알고리즘을 이용한 펄스 분배
- [ ] `PLC-EX-020` 실행 중인 모터의 누적 운전시간 기반 자동 교대
- [ ] `PLC-EX-021` 배열에 조건과 동작을 저장하여 순차제어 자동화
- [ ] `PLC-EX-022` 상태 전이표를 이용하여 복잡한 CASE문 축소
- [ ] `PLC-EX-023` 여러 PLC 스캔에 연산을 분산하여 Watchdog 초과 방지
- [ ] `PLC-EX-024` Lookup Table로 삼각함수 및 복잡한 계산 최적화
- [ ] `PLC-EX-025` 여러 설비가 서로 기다리는 Deadlock 예방
- [ ] `PLC-EX-026` 고장 발생 직전 데이터를 보존하는 Black Box Recorder
- [ ] `PLC-EX-027` 전원 재투입 후 공정을 안전하게 복구하는 상태 머신
- [ ] `PLC-EX-028` 함수 블록 배열을 이용한 수십 개 동일 설비 제어
- [ ] `PLC-EX-029` Producer / Consumer 패턴을 이용한 비동기 데이터 처리
