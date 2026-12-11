# PART 9. 검색 및 정렬 알고리즘

이 파트는 한 주기 태스크에서 고정 길이 작업 배열을 읽고 쓰는 예제를 다룬다. 별도 표기가 없으면 입력은 0부터 7까지의 DINT 8칸 배열, 배열 위치와 반복 변수는 INT다. Position이 −1이면 찾지 못했다는 뜻이다. 하한·상한의 끝 위치 8은 삽입 위치로 쓰며 배열에서 읽기 전에 범위를 확인한다.

## 이 파트에서 배우는 것

센서값이 들어 있는 작은 배열에서 먼저 값을 찾고, 정렬된 배열에서는 탐색 범위를 절반씩 좁힌다. 필요한 순위만 찾는 방법과 전체 정렬을 비교한 뒤 바코드, 레시피, 생산 이력에 적용한다. 마지막 실습은 검색과 정렬에 쓰는 일을 여러 PLC 스캔에 나눈다.

LD에서 긴 반복을 호출하는 블록의 정의는 ST로 제공한다. 각 함수 블록을 별도 POU로 만들고 인스턴스는 호출 프로그램에 둔다. 호출이 끝나면 SearchJob.Position이나 SortJob.Valid처럼 인스턴스 이름으로 출력에 접근한다. Data ↔와 같은 표시는 VAR_IN_OUT 연결이다. 전체 정렬 예제에서 Work는 원본을 보존할 때 준비하는 별도 작업 배열이다. 한 스캔에서 끝나는 정렬은 새 데이터가 준비됐을 때 호출한다.

스캔 비용은 자료 수 n을 기준으로 한 이론값이다. O(n)은 자료가 늘어나는 비율만큼 일이 늘고, O(log n)은 매번 절반으로 좁힐 때의 반복 수를 나타낸다. 비용이 큰 예제는 최대 길이, 가장 불리한 입력 분포와 메모리 복사까지 포함해 대상 PLC에서 확인한다. 이 파트의 정상·경계 사례는 참조 모델에서 검토했으며 제조사 도구 컴파일, 실제 PLC 실행과 실행시간 측정은 미실행이다.

## 1. 키 검색과 삽입 위치

### PLC-09-001 — 선형 검색 (Linear Search)

#### 핵심 개념

컨베이어에 남은 제품 번호가 정렬되어 있지 않아도 앞에서부터 같은 번호를 찾을 수 있다. 일치하는 첫 위치를 기록하면 중복 번호가 있을 때도 반환 기준이 일정하다.

#### 예제로 이해하기

Data가 [8, 3, 3]이고 Key가 3이면 위치 1이다. Key가 6이면 −1이다. Data는 DINT 3칸 배열, Key는 DINT, Position과 I는 INT다.

**스캔 비용.** n개 중 최악 n회 비교, 추가 저장 O(1). 배열이 짧거나 입력 순서를 유지해야 할 때 간단하다.

#### LD·ST 실습

![LD 001 선형 검색의 회로](figures/ld-001.svg)

**LD 001.** N1이 미발견 값 −1을 쓴다. N2–N4는 아직 찾지 않았을 때 앞에서부터 한 칸씩 비교한다.

**ST 예제**

```iecst
Position := -1;
FOR I := 0 TO 2 DO
    IF Data[I] = Key THEN
        Position := I;
        EXIT;
    END_IF;
END_FOR;
```

### PLC-09-002 — 이진 검색 (Binary Search)

#### 핵심 개념

키가 오름차순으로 정렬돼 있으면 가운데 값과 비교한 뒤 왼쪽 또는 오른쪽 절반만 남길 수 있다. 인덱스 구간이 비면 찾을 값이 없다.

#### 예제로 이해하기

DINT 배열 Data[0..7]에 [2, 4, 6, 9, 12, 15, 21, 30]을 넣고 Key에 21을 쓴다. 위치 3, 5, 6 순으로 확인하며 호출 뒤 SearchJob.Position은 6이다. 중복이 있을 때는 비교 중 처음 만난 위치를 반환한다.

![이진 검색이 비교 구간을 절반으로 줄이는 순서](figures/binary-steps.svg)

**그림 1.** [0..7]에서 시작해 [4..7], [6..7]로 좁힌 뒤 위치 6의 21을 찾는다.

**스캔 비용.** 최악 O(log n), 추가 저장 O(1). 8칸에서 가운데 값을 최대 네 번 읽는다.

#### LD 회로

![LD 002 이진 검색의 회로](figures/ld-002.svg)

**LD 002.** N1이 ST에서 정의한 함수 블록 인스턴스를 호출한다.

호출 프로그램에 `SearchJob : FbBinary8`를 선언한다. 스캔 본문에서 `SearchJob(Data := Data, Key := Key);`를 호출한다.

<!-- 다음 페이지 -->
#### ST와 스캔 결과

```iecst
FUNCTION_BLOCK FbBinary8
VAR_INPUT Key : DINT; END_VAR
VAR_IN_OUT Data : ARRAY[0..7] OF DINT; END_VAR
VAR_OUTPUT Position : INT; END_VAR
VAR Lo, Hi, Middle : INT; END_VAR
Position := -1;
Lo := 0;
Hi := 7;
WHILE Lo <= Hi DO
    Middle := Lo + (Hi - Lo) / 2;
    IF Data[Middle] = Key THEN
        Position := Middle;
        EXIT;
    ELSIF Data[Middle] < Key THEN
        Lo := Middle + 1;
    ELSE
        Hi := Middle - 1;
    END_IF;
END_WHILE;
END_FUNCTION_BLOCK
```

**기억할 점.** 정렬은 조회 전에 수행하고, 스캔 중에는 같은 배열 스냅숏을 사용한다. 중복의 첫 위치가 필요하면 PLC-09-003을 사용한다.

### PLC-09-003 — 하한 위치 검색 (Lower Bound)

#### 핵심 개념

오름차순 배열에서 Key보다 작지 않은 첫 칸을 찾는다. Lo 이상 Hi 미만의 구간을 남겨 두면 마지막 칸보다 뒤에 삽입할 위치도 표현할 수 있다.

#### 예제로 이해하기

[2, 4, 4, 4, 7, 9, 9, 12]에서 Key가 4이면 Position은 1이다. Key가 13이면 둘 다 8이고, Key가 1이면 둘 다 0이다.

**스캔 비용.** 최악 O(log n), 추가 저장 O(1). 반환 위치 8은 배열을 읽을 수 있는 주소가 아니다.

#### LD·ST 실습

![LD 003 하한 위치 검색의 회로](figures/ld-003.svg)

**LD 003.** N1이 ST에서 정의한 함수 블록 인스턴스를 호출한다.

호출 프로그램에 `Bound : FbLower8`를 선언한다. 스캔 본문에서 `Bound(Data := Data, Key := Key);`를 호출한다.

**ST 예제**

```iecst
FUNCTION_BLOCK FbLower8
VAR_INPUT Key : DINT; END_VAR
VAR_IN_OUT Data : ARRAY[0..7] OF DINT; END_VAR
VAR_OUTPUT Position : INT; END_VAR
VAR Lo, Hi, Middle : INT; END_VAR
Lo := 0;
Hi := 8;
WHILE Lo < Hi DO
    Middle := Lo + (Hi - Lo) / 2;
    IF Data[Middle] < Key THEN
        Lo := Middle + 1;
    ELSE
        Hi := Middle;
    END_IF;
END_WHILE;
Position := Lo;
END_FUNCTION_BLOCK
```

**기억할 점.** 삽입 위치에서 실제로 같은 값을 확인할 때 Position이 8 미만인지 먼저 검사한다.

### PLC-09-004 — 상한 위치 검색 (Upper Bound)

#### 핵심 개념

오름차순 배열에서 Key보다 큰 첫 칸을 찾는다. Lo 이상 Hi 미만의 구간을 남겨 두면 마지막 칸보다 뒤에 삽입할 위치도 표현할 수 있다.

#### 예제로 이해하기

[2, 4, 4, 4, 7, 9, 9, 12]에서 Key가 4이면 Position은 4이다. Key가 13이면 둘 다 8이고, Key가 1이면 둘 다 0이다.

**스캔 비용.** 최악 O(log n), 추가 저장 O(1). 반환 위치 8은 배열을 읽을 수 있는 주소가 아니다.

#### LD·ST 실습

![LD 004 상한 위치 검색의 회로](figures/ld-004.svg)

**LD 004.** N1이 ST에서 정의한 함수 블록 인스턴스를 호출한다.

호출 프로그램에 `Bound : FbUpper8`를 선언한다. 스캔 본문에서 `Bound(Data := Data, Key := Key);`를 호출한다.

**ST 예제**

```iecst
FUNCTION_BLOCK FbUpper8
VAR_INPUT Key : DINT; END_VAR
VAR_IN_OUT Data : ARRAY[0..7] OF DINT; END_VAR
VAR_OUTPUT Position : INT; END_VAR
VAR Lo, Hi, Middle : INT; END_VAR
Lo := 0;
Hi := 8;
WHILE Lo < Hi DO
    Middle := Lo + (Hi - Lo) / 2;
    IF Data[Middle] <= Key THEN
        Lo := Middle + 1;
    ELSE
        Hi := Middle;
    END_IF;
END_WHILE;
Position := Lo;
END_FUNCTION_BLOCK
```

**기억할 점.** 상한과 하한의 차이가 같은 키의 개수다. 이 예제에서는 4−1=3이다.

### PLC-09-005 — 보간 검색 (Interpolation Search)

#### 핵심 개념

정렬된 숫자 키가 고르게 분포하면 양 끝 값 사이에서 찾는 값의 상대 위치를 계산해 첫 조사 위치를 정할 수 있다.

#### 예제로 이해하기

[10, 20, 30, 40, 50, 60, 70, 80]에서 Key=60이면 바로 위치 5를 조사한다. 같은 키가 여러 개면 조사 중 처음 만난 위치를 반환한다. 남은 양 끝 값이 같으면 나눗셈 없이 Lo를 반환하며, 키가 구간 밖이면 −1이다.

**스캔 비용.** 고른 분포에서 기대 O(log log n), 치우친 분포에서는 최악 O(n). 차와 곱을 LINT로 계산하며 추가 저장은 O(1)이다.

#### LD 회로

![LD 005 보간 검색의 회로](figures/ld-005.svg)

**LD 005.** N1이 ST에서 정의한 함수 블록 인스턴스를 호출한다.

호출 프로그램에 `SearchJob : FbInterpolate8`를 선언한다. 스캔 본문에서 `SearchJob(Data := Data, Key := Key);`를 호출한다.

<!-- 다음 페이지 -->
#### ST와 스캔 결과

```iecst
FUNCTION_BLOCK FbInterpolate8
VAR_INPUT Key : DINT; END_VAR
VAR_IN_OUT Data : ARRAY[0..7] OF DINT; END_VAR
VAR_OUTPUT Position : INT; END_VAR
VAR Lo, Hi, Probe : INT; Target, LowKey, HighKey, Offset : LINT; END_VAR
Position := -1;
Target := DINT_TO_LINT(Key);
Lo := 0;
Hi := 7;
WHILE Lo <= Hi DO
    LowKey := DINT_TO_LINT(Data[Lo]);
    HighKey := DINT_TO_LINT(Data[Hi]);
    IF Target < LowKey OR Target > HighKey THEN EXIT; END_IF;
    IF LowKey = HighKey THEN
        Position := Lo;
        EXIT;
    END_IF;
    Offset := (Target - LowKey) * INT_TO_LINT(Hi - Lo);
    Probe := Lo + LINT_TO_INT(Offset / (HighKey - LowKey));
    IF Data[Probe] = Key THEN
        Position := Probe;
        EXIT;
    ELSIF Data[Probe] < Key THEN
        Lo := Probe + 1;
    ELSE
        Hi := Probe - 1;
    END_IF;
END_WHILE;
END_FUNCTION_BLOCK
```

**기억할 점.** 분포가 변하는 입력에서는 최악 비교 횟수를 바탕으로 태스크 시간을 잡는다.

### PLC-09-006 — 해시 기반 검색 (Hash-based Search)

#### 핵심 개념

키를 계산으로 버킷에 배치하고 충돌이 나면 다음 칸을 조사한다. 조회에서의 선형 탐사 경로는 등록할 때와 같아야 한다.

#### 예제로 이해하기

8칸의 Used를 모두 FALSE로 준비한다. 11과 19는 시작 버킷이 3이므로 Keys[3]=11, Keys[4]=19로 두고 Used[3]·Used[4]만 TRUE로 바꾼다. 19를 조회하면 위치 4다. 삭제가 없는 표이므로 빈 버킷에서 탐사를 끝낸다.

**스캔 비용.** 부하율을 낮게 유지하면 평균 O(1), 최악 8회 탐사. 키와 점유 플래그를 버킷당 따로 저장한다.

#### LD 회로

![LD 006 해시 기반 검색의 회로](figures/ld-006.svg)

**LD 006.** N1이 ST에서 정의한 함수 블록 인스턴스를 호출한다.

호출 프로그램에 `SearchJob : FbFindHash8`를 선언한다. 스캔 본문에서 `SearchJob(Keys := Keys, Used := Used, Key := Key);`를 호출한다.

<!-- 다음 페이지 -->
#### ST와 스캔 결과

```iecst
FUNCTION_BLOCK FbFindHash8
VAR_INPUT Key : DINT; END_VAR
VAR_IN_OUT Keys : ARRAY[0..7] OF DINT; Used : ARRAY[0..7] OF BOOL; END_VAR
VAR_OUTPUT Position : INT; END_VAR
VAR Slot, Probe : INT; END_VAR
Position := -1;
Slot := DINT_TO_INT(Key MOD DINT#8);
IF Slot < 0 THEN Slot := Slot + 8; END_IF;
FOR Probe := 1 TO 8 DO
    IF NOT Used[Slot] THEN EXIT; END_IF;
    IF Keys[Slot] = Key THEN
        Position := Slot;
        EXIT;
    END_IF;
    Slot := (Slot + 1) MOD 8;
END_FOR;
END_FUNCTION_BLOCK
```

**기억할 점.** 삭제까지 지원하려면 빈 칸과 삭제 표식을 구분한다. PLC-08-033에 삭제 표식을 사용하는 예제가 있다.

## 2. 배열 전체 정렬

### PLC-09-007 — 버블 정렬 (Bubble Sort)

#### 핵심 개념

인접한 두 값을 비교해 순서가 뒤집혀 있으면 교환한다. 왼쪽부터 한 바퀴 지나가면 그 구간의 가장 큰 값이 끝 칸에 도착한다.

#### 예제로 이해하기

[4, 2, 3, 1]을 한 바퀴 읽으면 [2, 3, 1, 4]가 된다. 예제는 8칸을 정렬하며, 한 바퀴 동안 교환이 없으면 종료한다.

![버블 정렬의 첫 회차에서 큰 값이 오른쪽으로 이동](figures/bubble-pass.svg)

**그림 2.** 각 단계에서 바로 옆의 두 값만 비교한다. 첫 회차가 끝나면 4의 위치가 확정된다.

**스캔 비용.** 최악 28회 비교로 O(n²), 이미 정렬됐으면 7회 비교. 값 교환에 한 칸만 쓰며 같은 키의 순서를 보존한다.

#### LD 회로

![LD 007 버블 정렬의 회로](figures/ld-007.svg)

**LD 007.** N1이 ST에서 정의한 함수 블록 인스턴스를 호출한다.

호출 프로그램에 `SortJob : FbBubble8`를 선언한다. 스캔 본문에서 `SortJob(Data := Work);`를 호출한다.

<!-- 다음 페이지 -->
#### ST와 스캔 결과

```iecst
FUNCTION_BLOCK FbBubble8
VAR_IN_OUT Data : ARRAY[0..7] OF DINT; END_VAR
VAR Last, J : INT; Saved : DINT; Swapped : BOOL; END_VAR
FOR Last := 7 TO 1 BY -1 DO
    Swapped := FALSE;
    FOR J := 0 TO Last - 1 DO
        IF Data[J] > Data[J + 1] THEN
            Saved := Data[J];
            Data[J] := Data[J + 1];
            Data[J + 1] := Saved;
            Swapped := TRUE;
        END_IF;
    END_FOR;
    IF NOT Swapped THEN EXIT; END_IF;
END_FOR;
END_FUNCTION_BLOCK
```

**기억할 점.** 완료된 오른쪽 구간은 다음 회차의 비교 대상에서 제외한다.

### PLC-09-008 — 선택 정렬 (Selection Sort)

#### 핵심 개념

아직 정렬하지 않은 구간에서 최솟값의 위치를 찾고 그 구간의 첫 칸과 한 번 교환한다.

#### 예제로 이해하기

[8, 5, 2, 4]에서 처음 선택한 값은 2다. 위치 0과 2를 교환해 [2, 5, 8, 4]를 만든다. 다음 회차는 위치 1부터 시작한다.

**스캔 비용.** 8칸에서 항상 28회 비교와 최대 7회 교환. 추가 저장 O(1)이지만 교환에는 같은 키의 입력 순서 보장이 없다.

#### LD 회로

![LD 008 선택 정렬의 회로](figures/ld-008.svg)

**LD 008.** N1이 ST에서 정의한 함수 블록 인스턴스를 호출한다.

호출 프로그램에 `SortJob : FbSelection8`를 선언한다. 스캔 본문에서 `SortJob(Data := Work);`를 호출한다.

<!-- 다음 페이지 -->
#### ST와 스캔 결과

```iecst
FUNCTION_BLOCK FbSelection8
VAR_IN_OUT Data : ARRAY[0..7] OF DINT; END_VAR
VAR I, J, Smallest : INT; Saved : DINT; END_VAR
FOR I := 0 TO 6 DO
    Smallest := I;
    FOR J := I + 1 TO 7 DO
        IF Data[J] < Data[Smallest] THEN Smallest := J; END_IF;
    END_FOR;
    IF Smallest <> I THEN
        Saved := Data[I];
        Data[I] := Data[Smallest];
        Data[Smallest] := Saved;
    END_IF;
END_FOR;
END_FUNCTION_BLOCK
```

**기억할 점.** 값 교환 횟수를 줄이고 싶을 때 비교 횟수도 함께 검토한다.

### PLC-09-009 — 삽입 정렬 (Insertion Sort)

#### 핵심 개념

왼쪽의 정렬된 구간에 새 값을 끼운다. 새 값보다 큰 원소를 한 칸씩 오른쪽으로 밀어 넣을 자리를 만든다.

#### 예제로 이해하기

정렬된 [2, 5, 8] 뒤에 4가 오면 8과 5를 옮기고 2 다음에 4를 넣는다. J가 −1이면 배열을 읽기 전에 멈춘다.

**스캔 비용.** 최악 O(n²), 이미 정렬된 경우 O(n). 한 값을 임시 저장하며 같은 값은 이동시키지 않아 기존 순서를 보존한다.

#### LD·ST 실습

![LD 009 삽입 정렬의 회로](figures/ld-009.svg)

**LD 009.** N1이 ST에서 정의한 함수 블록 인스턴스를 호출한다.

호출 프로그램에 `SortJob : FbInsertion8`를 선언한다. 스캔 본문에서 `SortJob(Data := Work);`를 호출한다.

**ST 예제**

```iecst
FUNCTION_BLOCK FbInsertion8
VAR_IN_OUT Data : ARRAY[0..7] OF DINT; END_VAR
VAR I, J : INT; Saved : DINT; END_VAR
FOR I := 1 TO 7 DO
    Saved := Data[I];
    J := I - 1;
    WHILE J >= 0 DO
        IF Data[J] <= Saved THEN EXIT; END_IF;
        Data[J + 1] := Data[J];
        J := J - 1;
    END_WHILE;
    Data[J + 1] := Saved;
END_FOR;
END_FUNCTION_BLOCK
```

### PLC-09-010 — 셸 정렬 (Shell Sort)

#### 핵심 개념

간격을 두고 떨어진 원소끼리 삽입 정렬한 뒤 간격을 줄인다. 먼 곳으로 가야 할 값이 초기에 여러 칸을 건너갈 수 있다.

#### 예제로 이해하기

8칸에서 간격은 4, 2, 1이다. 첫 회차에는 0과 4, 1과 5, 2와 6, 3과 7을 같은 그룹으로 본다. 간격 1에서 전체가 정렬된다.

**스캔 비용.** 최악 시간은 간격열에 좌우된다. 예제의 절반 간격은 O(n²) 상한과 O(1) 추가 저장으로 비교한다.

#### LD 회로

![LD 010 셸 정렬의 회로](figures/ld-010.svg)

**LD 010.** N1이 ST에서 정의한 함수 블록 인스턴스를 호출한다.

호출 프로그램에 `SortJob : FbShell8`를 선언한다. 스캔 본문에서 `SortJob(Data := Work);`를 호출한다.

<!-- 다음 페이지 -->
#### ST와 스캔 결과

```iecst
FUNCTION_BLOCK FbShell8
VAR_IN_OUT Data : ARRAY[0..7] OF DINT; END_VAR
VAR Gap, I, J : INT; Saved : DINT; END_VAR
Gap := 4;
WHILE Gap > 0 DO
    FOR I := Gap TO 7 DO
        Saved := Data[I];
        J := I;
        WHILE J >= Gap DO
            IF Data[J - Gap] <= Saved THEN EXIT; END_IF;
            Data[J] := Data[J - Gap];
            J := J - Gap;
        END_WHILE;
        Data[J] := Saved;
    END_FOR;
    Gap := Gap / 2;
END_WHILE;
END_FUNCTION_BLOCK
```

**기억할 점.** 먼 칸의 이동으로 같은 키의 원래 순서가 달라질 수 있다.

### PLC-09-011 — 퀵 정렬 (Quick Sort)

#### 핵심 개념

기준값보다 작은 원소를 앞으로 모으고 기준값을 분할 경계에 놓는다. 경계 양쪽 구간을 각각 다시 분할한다.

#### 예제로 이해하기

기준값으로 현재 구간의 마지막 값을 쓴다. 처리할 두 구간은 배열 스택에 저장한다. 이미 정렬된 입력이나 모두 같은 입력에서는 분할이 한쪽으로 몰린다. 같은 키의 레코드는 교환으로 순서가 바뀔 수 있다.

**스캔 비용.** 평균 O(n log n), 최악 O(n²). 이 구현은 구간 스택 8칸을 쓴다. 크기 2 이상인 서로 겹치지 않는 구간만 저장하므로 8칸 배열에서 스택을 넘지 않는다.

#### LD 회로

![LD 011 퀵 정렬의 회로](figures/ld-011.svg)

**LD 011.** N1이 ST에서 정의한 함수 블록 인스턴스를 호출한다.

호출 프로그램에 `SortJob : FbQuick8`를 선언한다. 스캔 본문에서 `SortJob(Data := Work);`를 호출한다.

<!-- 다음 페이지 -->
#### ST와 스캔 결과

```iecst
FUNCTION_BLOCK FbQuick8
VAR_IN_OUT Data : ARRAY[0..7] OF DINT; END_VAR
VAR LoStack, HiStack : ARRAY[0..7] OF INT; Lo, Hi, J, Boundary, Pending : INT;
    Pivot, Saved : DINT; END_VAR
LoStack[0] := 0;
HiStack[0] := 7;
Pending := 1;
WHILE Pending > 0 DO
    Pending := Pending - 1;
    Lo := LoStack[Pending]; Hi := HiStack[Pending];
    Pivot := Data[Hi];
    Boundary := Lo;
    FOR J := Lo TO Hi - 1 DO
        IF Data[J] < Pivot THEN
            Saved := Data[Boundary];
            Data[Boundary] := Data[J];
            Data[J] := Saved;
            Boundary := Boundary + 1;
        END_IF;
    END_FOR;
    Data[Hi] := Data[Boundary];
    Data[Boundary] := Pivot;
    IF Boundary - Lo > 1 THEN
        LoStack[Pending] := Lo;
        HiStack[Pending] := Boundary - 1;
        Pending := Pending + 1;
    END_IF;
    IF Hi - Boundary > 1 THEN
        LoStack[Pending] := Boundary + 1;
        HiStack[Pending] := Hi;
        Pending := Pending + 1;
    END_IF;
END_WHILE;
END_FUNCTION_BLOCK
```

### PLC-09-012 — 병합 정렬 (Merge Sort)

#### 핵심 개념

이미 정렬된 두 부분을 비교하며 작은 쪽부터 버퍼에 채운다. 길이 1의 두 구간에서 시작해 길이 2, 4, 8로 합친다.

#### 예제로 이해하기

[2, 8]과 [1, 5]를 합치면 [1, 2, 5, 8]이다. 양쪽의 앞값이 같으면 왼쪽을 먼저 꺼내 입력 순서를 유지한다.

![두 개의 정렬된 구간에서 앞값을 고르는 병합 과정](figures/merge-runs.svg)

**그림 3.** 비교 순서대로 작은 값을 임시 배열에 쓴다. 왼쪽과 오른쪽의 읽기 위치는 따로 움직인다.

**스캔 비용.** 최악 O(n log n), 추가 배열 O(n). 8칸은 3회 병합 단계마다 임시 배열에 쓰고 원본으로 복사한다.

#### LD 회로

![LD 012 병합 정렬의 회로](figures/ld-012.svg)

**LD 012.** N1이 ST에서 정의한 함수 블록 인스턴스를 호출한다.

호출 프로그램에 `SortJob : FbMerge8`를 선언한다. 스캔 본문에서 `SortJob(Data := Work);`를 호출한다.

<!-- 다음 페이지 -->
#### ST와 스캔 결과

```iecst
FUNCTION_BLOCK FbMerge8
VAR_IN_OUT Data : ARRAY[0..7] OF DINT; END_VAR
VAR Temp : ARRAY[0..7] OF DINT;
    Width, Base, Middle, EndAt, LeftPos, RightPos, J : INT; TakeLeft : BOOL;
    END_VAR
Width := 1;
WHILE Width < 8 DO
    Base := 0;
    WHILE Base < 8 DO
        Middle := Base + Width;
        EndAt := Middle + Width;
        LeftPos := Base;
        RightPos := Middle;
        FOR J := Base TO EndAt - 1 DO
            IF LeftPos >= Middle THEN
                TakeLeft := FALSE;
            ELSIF RightPos >= EndAt THEN
                TakeLeft := TRUE;
            ELSE
                TakeLeft := Data[LeftPos] <= Data[RightPos];
            END_IF;
            IF TakeLeft THEN
                Temp[J] := Data[LeftPos];
                LeftPos := LeftPos + 1;
            ELSE
                Temp[J] := Data[RightPos];
                RightPos := RightPos + 1;
            END_IF;
        END_FOR;
        Base := EndAt;
    END_WHILE;
    FOR J := 0 TO 7 DO Data[J] := Temp[J]; END_FOR;
    Width := Width * 2;
END_WHILE;
END_FUNCTION_BLOCK
```

### PLC-09-013 — 힙 정렬 (Heap Sort)

#### 핵심 개념

부모가 자식보다 크거나 같은 최대 힙을 만든다. 루트의 최댓값을 배열 끝으로 옮기고, 힙의 범위를 한 칸 줄여 다시 정돈한다.

#### 예제로 이해하기

배열에서 위치 i의 왼쪽 자식은 2×i+1이다. 오른쪽 자식은 그다음 칸이다. 범위 안에서 큰 자식과 비교해 루트부터 아래로 내려 보낸다.

FbSiftDown8와 FbHeap8은 각각 별도 함수 블록으로 정의한다. FbHeap8 내부의 Sift가 보조 블록 인스턴스다.

**스캔 비용.** 힙 구성 O(n), 전체 최악 O(n log n). 같은 배열에서 정렬하고 임시 변수만 추가한다.

#### LD 회로

![LD 013 힙 정렬의 회로](figures/ld-013.svg)

**LD 013.** N1이 ST에서 정의한 함수 블록 인스턴스를 호출한다.

호출 프로그램에 `SortJob : FbHeap8`를 선언한다. 스캔 본문에서 `SortJob(Data := Work);`를 호출한다.

<!-- 다음 페이지 -->
#### ST와 스캔 결과

```iecst
FUNCTION_BLOCK FbSiftDown8
VAR_INPUT First, Size : INT; END_VAR
VAR_IN_OUT Data : ARRAY[0..7] OF DINT; END_VAR
VAR Root, Child : INT; Saved : DINT; END_VAR
Root := First;
WHILE Root * 2 + 1 < Size DO
    Child := Root * 2 + 1;
    IF Child + 1 < Size THEN
        IF Data[Child + 1] > Data[Child] THEN Child := Child + 1; END_IF;
    END_IF;
    IF Data[Root] >= Data[Child] THEN EXIT; END_IF;
    Saved := Data[Root];
    Data[Root] := Data[Child];
    Data[Child] := Saved;
    Root := Child;
END_WHILE;
END_FUNCTION_BLOCK
```

```iecst
FUNCTION_BLOCK FbHeap8
VAR_IN_OUT Data : ARRAY[0..7] OF DINT; END_VAR
VAR Sift : FbSiftDown8; Parent, EndAt : INT; Saved : DINT; END_VAR
FOR Parent := 3 TO 0 BY -1 DO
    Sift(Data := Data, First := Parent, Size := 8);
END_FOR;
FOR EndAt := 7 TO 1 BY -1 DO
    Saved := Data[0];
    Data[0] := Data[EndAt];
    Data[EndAt] := Saved;
    Sift(Data := Data, First := 0, Size := EndAt);
END_FOR;
END_FUNCTION_BLOCK
```

**기억할 점.** Size는 힙에 남은 원소 수다. 끝과 루트를 교환하는 과정에서 같은 키의 입력 순서가 바뀔 수 있다.

### PLC-09-014 — 계수 정렬 (Counting Sort)

#### 핵심 개념

값이 작은 정수 범위에 있을 때 각 숫자의 개수를 센 뒤, 낮은 숫자부터 횟수만큼 결과 배열에 쓴다.

#### 예제로 이해하기

범위 0–5에서 [4, 1, 2, 1]이면 1을 두 번, 2와 4를 한 번씩 써서 [1, 1, 2, 4]를 만든다. 8칸 중 범위를 벗어난 값이 있으면 Valid를 끄고 원본 배열을 보존한다.

**스캔 비용.** O(n+r), 추가 저장 O(r). r은 값 범위 크기다. 이 예제는 집계용 카운터 6개를 사용한다.

#### LD 회로

![LD 014 계수 정렬의 회로](figures/ld-014.svg)

**LD 014.** N1이 ST에서 정의한 함수 블록 인스턴스를 호출한다.

호출 프로그램에 `SortJob : FbCounting8`를 선언한다. 스캔 본문에서 `SortJob(Data := Work);`를 호출한다.

<!-- 다음 페이지 -->
#### ST와 스캔 결과

```iecst
FUNCTION_BLOCK FbCounting8
VAR_IN_OUT Data : ARRAY[0..7] OF DINT; END_VAR
VAR_OUTPUT Valid : BOOL; END_VAR
VAR Counts : ARRAY[0..5] OF INT; Bucket, I, WritePos, CopyNo : INT; END_VAR
Valid := TRUE;
FOR Bucket := 0 TO 5 DO Counts[Bucket] := 0; END_FOR;
FOR I := 0 TO 7 DO
    IF Data[I] < 0 OR Data[I] > 5 THEN
        Valid := FALSE;
        RETURN;
    END_IF;
    Bucket := DINT_TO_INT(Data[I]);
    Counts[Bucket] := Counts[Bucket] + 1;
END_FOR;
WritePos := 0;
FOR Bucket := 0 TO 5 DO
    FOR CopyNo := 1 TO Counts[Bucket] DO
        Data[WritePos] := INT_TO_DINT(Bucket);
        WritePos := WritePos + 1;
    END_FOR;
END_FOR;
END_FUNCTION_BLOCK
```

**기억할 점.** 같은 키에 붙은 제품 ID도 유지해야 한다면 누적 위치를 써서 레코드를 별도로 배치한다.

### PLC-09-015 — 기수 정렬 (Radix Sort)

#### 핵심 개념

여러 자리의 정수 키를 한 자리씩 안정적으로 배치한다. 일의 자리부터 시작하면 다음 자리가 같을 때 앞 단계의 순서가 유지된다.

#### 예제로 이해하기

[21, 13, 11, 22]를 일의 자리로 배치하면 [21, 11, 22, 13]이다. 십의 자리로 다시 배치하면 [11, 13, 21, 22]가 된다. 예제는 0–99를 벗어난 값이 있으면 원본을 보존한다.

![일의 자리와 십의 자리 순서로 안정 배치하는 과정](figures/radix-passes.svg)

**그림 4.** 같은 자리 값은 앞에서부터 쓴다. 십의 자리가 1인 11과 13은 앞 단계에서 정해진 순서를 유지한다.

**스캔 비용.** O(d(n+r)), 추가 저장 O(n+r). 두 자리(d=2)와 10개 위치(r=10), 임시 배열 8칸을 사용한다.

#### LD 회로

![LD 015 기수 정렬의 회로](figures/ld-015.svg)

**LD 015.** N1이 ST에서 정의한 함수 블록 인스턴스를 호출한다.

호출 프로그램에 `SortJob : FbRadix8`를 선언한다. 스캔 본문에서 `SortJob(Data := Work);`를 호출한다.

<!-- 다음 페이지 -->
#### ST와 스캔 결과

```iecst
FUNCTION_BLOCK FbRadix8
VAR_IN_OUT Data : ARRAY[0..7] OF DINT; END_VAR
VAR_OUTPUT Valid : BOOL; END_VAR
VAR NextPos : ARRAY[0..9] OF INT; Temp : ARRAY[0..7] OF DINT;
    I, Digit, Pass, Prefix, Frequency : INT; Factor : DINT; END_VAR
Valid := TRUE;
FOR I := 0 TO 7 DO
    IF Data[I] < 0 OR Data[I] > 99 THEN
        Valid := FALSE;
        RETURN;
    END_IF;
END_FOR;
Factor := 1;
FOR Pass := 1 TO 2 DO
    FOR Digit := 0 TO 9 DO NextPos[Digit] := 0; END_FOR;
    FOR I := 0 TO 7 DO
        Digit := DINT_TO_INT((Data[I] / Factor) MOD 10);
        NextPos[Digit] := NextPos[Digit] + 1;
    END_FOR;
    Prefix := 0;
    FOR Digit := 0 TO 9 DO
        Frequency := NextPos[Digit];
        NextPos[Digit] := Prefix;
        Prefix := Prefix + Frequency;
    END_FOR;
    FOR I := 0 TO 7 DO
        Digit := DINT_TO_INT((Data[I] / Factor) MOD 10);
        Temp[NextPos[Digit]] := Data[I];
        NextPos[Digit] := NextPos[Digit] + 1;
    END_FOR;
    FOR I := 0 TO 7 DO Data[I] := Temp[I]; END_FOR;
    Factor := Factor * 10;
END_FOR;
END_FUNCTION_BLOCK
```

## 3. 필요한 값과 순위만 찾기

### PLC-09-016 — 부분 정렬 (Partial Sort)

#### 핵심 개념

작은 값 K개에 순서가 필요하면 앞 K칸만 확정한다. 각 위치의 최솟값을 정한 뒤 다음 칸으로 넘어가고, K칸을 채우면 멈춘다.

#### 예제로 이해하기

[8, 4, 7, 2, 9, 3, 6, 5]에서 K=3이면 앞쪽은 [2, 3, 4]다. 뒤쪽은 처리 과정에서 바뀔 수 있다. K=0은 유효한 빈 결과이며 K가 0–8 밖이면 배열을 그대로 둔다.

**스캔 비용.** 최악 O(nK), 추가 저장 O(1). K=3인 8칸 예제는 7+6+5=18회 키를 비교한다.

#### LD 회로

![LD 016 부분 정렬의 회로](figures/ld-016.svg)

**LD 016.** N1이 ST에서 정의한 함수 블록 인스턴스를 호출한다.

호출 프로그램에 `SortJob : FbPartial8`를 선언한다. 스캔 본문에서 `SortJob(Data := Work, K := K);`를 호출한다.

<!-- 다음 페이지 -->
#### ST와 스캔 결과

```iecst
FUNCTION_BLOCK FbPartial8
VAR_INPUT K : INT; END_VAR
VAR_IN_OUT Data : ARRAY[0..7] OF DINT; END_VAR
VAR_OUTPUT Valid : BOOL; END_VAR
VAR I, J, Smallest : INT; Saved : DINT; END_VAR
Valid := (K >= 0) AND (K <= 8);
IF NOT Valid THEN RETURN; END_IF;
FOR I := 0 TO K - 1 DO
    Smallest := I;
    FOR J := I + 1 TO 7 DO
        IF Data[J] < Data[Smallest] THEN Smallest := J; END_IF;
    END_FOR;
    IF Smallest <> I THEN
        Saved := Data[I];
        Data[I] := Data[Smallest];
        Data[Smallest] := Saved;
    END_IF;
END_FOR;
END_FUNCTION_BLOCK
```

**기억할 점.** 원본의 순서를 보존하려면 복사한 작업 배열에 부분 정렬을 적용한다.

### PLC-09-017 — 상위 K개 선택 (Top-K Selection)

#### 핵심 개념

상위 K값만 필요할 때는 작은 결과 배열을 내림차순으로 유지할 수 있다. 새 값이 들어갈 자리를 찾고 밀려나는 가장 낮은 값을 버린다.

#### 예제로 이해하기

8개 측정값에서 상위 3개를 뽑는다. [12, 5, 18, 18, 1, 7, 3, 4]는 [18, 18, 12]를 반환한다. 원본 순서가 남으므로 나중에 같은 배열을 다른 계산에 쓸 수 있다.

**스캔 비용.** O(nK), 결과 K칸과 소수의 인덱스만 쓴다. 예제의 비교는 값당 최대 3회다.

#### LD 회로

![LD 017 상위 K개 선택의 회로](figures/ld-017.svg)

**LD 017.** N1이 ST에서 정의한 함수 블록 인스턴스를 호출한다.

호출 프로그램에 `SelectTop : FbTop3`를 선언한다. 스캔 본문에서 `SelectTop(Data := Data);`를 호출한다.

<!-- 다음 페이지 -->
#### ST와 스캔 결과

```iecst
FUNCTION_BLOCK FbTop3
VAR_IN_OUT Data : ARRAY[0..7] OF DINT; END_VAR
VAR_OUTPUT Top : ARRAY[0..2] OF DINT; END_VAR
VAR Used, I, J, InsertAt : INT; END_VAR
Used := 0;
FOR I := 0 TO 7 DO
    InsertAt := 0;
    WHILE InsertAt < Used DO
        IF Data[I] > Top[InsertAt] THEN EXIT; END_IF;
        InsertAt := InsertAt + 1;
    END_WHILE;
    IF InsertAt < 3 THEN
        J := MIN(Used, 2);
        WHILE J > InsertAt DO
            Top[J] := Top[J - 1];
            J := J - 1;
        END_WHILE;
        Top[InsertAt] := Data[I];
        IF Used < 3 THEN Used := Used + 1; END_IF;
    END_IF;
END_FOR;
END_FUNCTION_BLOCK
```

**기억할 점.** 같은 값을 중복해서 셀지, 고유 순위를 사용할지 먼저 정한다. 예제는 같은 값도 각각 센다.

### PLC-09-018 — 최솟값·최댓값 검색 (Minimum / Maximum Search)

#### 핵심 개념

가장 낮은 값과 높은 값만 필요할 때 배열을 정렬할 필요가 없다. 첫 원소를 기준값으로 쓰고 나머지를 한 번씩 확인한다.

#### 예제로 이해하기

Data가 [−8, −2, −10, −3]이면 MinValue는 −10, MaxValue는 −2다. 둘 다 0으로 초기화하면 전부 음수인 입력에서 최댓값이 잘못된다.

Data는 ARRAY[0..3] OF DINT, MinValue와 MaxValue는 DINT, I는 INT로 선언한다.

**스캔 비용.** O(n), 추가 저장 O(1). 4칸에서 첫 값을 읽은 뒤 비교는 6회다.

#### ST 예제

```iecst
MinValue := Data[0];
MaxValue := Data[0];
FOR I := 1 TO 3 DO
    IF Data[I] < MinValue THEN MinValue := Data[I]; END_IF;
    IF Data[I] > MaxValue THEN MaxValue := Data[I]; END_IF;
END_FOR;
```

**기억할 점.** 초기값을 배열의 첫 유효 원소로 잡는다. 가변 길이 배열은 빈 경우를 먼저 처리한다.

<!-- 다음 페이지 -->
#### LD 회로

![LD 018 최솟값·최댓값 검색의 회로](figures/ld-018.svg)

**LD 018.** N1·N2에서 첫 원소로 초기화한다. N3–N8은 각 원소를 읽어 더 낮거나 높은 값만 갱신한다.

### PLC-09-019 — 중앙값 선택 (Median Selection)

#### 핵심 개념

중앙값은 순서를 세웠을 때 가운데 순위의 값이다. 짝수 개이면 가운데 두 값의 평균을 사용한다.

#### 예제로 이해하기

[9, 1, 4, 8, 2, 10, 3, 7]에서 가운데 두 값은 4와 7이며 중앙값은 5.5다. PLC-09-016의 FbPartial8로 복사본의 앞 5칸을 확정한다.

**스캔 비용.** 이 부분 정렬 방식은 필요한 순위 수 k에 대해 O(nk), 복사용 배열 O(n)이다. k=5이며 원본 8칸은 그대로 둔다.

#### LD·ST 실습

![LD 019 중앙값 선택의 회로](figures/ld-019.svg)

**LD 019.** N1이 ST에서 정의한 함수 블록 인스턴스를 호출한다.

호출 프로그램에 `SelectMedian : FbMedian8`를 선언한다. 스캔 본문에서 `SelectMedian(Data := Data);`를 호출한다.

**ST 예제**

```iecst
FUNCTION_BLOCK FbMedian8
VAR_IN_OUT Data : ARRAY[0..7] OF DINT; END_VAR
VAR_OUTPUT Median : LREAL; END_VAR
VAR Partial : FbPartial8; Work : ARRAY[0..7] OF DINT; I : INT;
    LeftValue, RightValue : LREAL; END_VAR
FOR I := 0 TO 7 DO Work[I] := Data[I]; END_FOR;
Partial(Data := Work, K := 5);
LeftValue := DINT_TO_LREAL(Work[3]);
RightValue := DINT_TO_LREAL(Work[4]);
Median := (LeftValue + RightValue) / LREAL#2.0;
END_FUNCTION_BLOCK
```

**기억할 점.** 두 정수를 더하기 전에 LREAL로 변환하면 두 DINT의 합이 DINT 범위를 넘는 경우도 계산할 수 있다.

### PLC-09-020 — 중복 검출 (Duplicate Detection)

#### 핵심 개념

두 제품의 키가 같은지 확인한다. 정렬이 필요 없는 짧은 목록에서는 앞 위치를 선택하고 그 뒤의 값만 비교하면 각 쌍을 한 번씩 확인한다.

#### 예제로 이해하기

[7, 5, 12, 5, 7, 8, 2, 9]에서 위치 0의 7을 먼저 검사하므로 DupA=0, DupB=4다. 두 값이 모두 있는 위치를 반환하며 없으면 두 위치 모두 −1이다.

**스캔 비용.** 최악 O(n²), 8칸에서 28쌍이다. 추가 저장 O(1). 첫 중복 쌍을 찾는 즉시 끝낸다.

#### LD·ST 실습

![LD 020 중복 검출의 회로](figures/ld-020.svg)

**LD 020.** N1이 ST에서 정의한 함수 블록 인스턴스를 호출한다.

호출 프로그램에 `Detect : FbDuplicate8`를 선언한다. 스캔 본문에서 `Detect(Data := Data);`를 호출한다.

**ST 예제**

```iecst
FUNCTION_BLOCK FbDuplicate8
VAR_IN_OUT Data : ARRAY[0..7] OF DINT; END_VAR
VAR_OUTPUT DupA, DupB : INT; END_VAR
VAR I, J : INT; END_VAR
DupA := -1;
DupB := -1;
FOR I := 0 TO 6 DO
    FOR J := I + 1 TO 7 DO
        IF Data[I] = Data[J] THEN
            DupA := I;
            DupB := J;
            RETURN;
        END_IF;
    END_FOR;
END_FOR;
END_FUNCTION_BLOCK
```

**기억할 점.** 입력 순서를 기준으로 어느 쌍을 반환할지 정하고, 전체 중복 목록이 필요한 경우에는 첫 발견에서 종료하지 않는다.

### PLC-09-021 — 고유 값 추출 (Unique Value Extraction)

#### 핵심 개념

키가 처음 나타날 때만 결과에 추가한다. 같은 키가 다시 오면 앞에서 기록된 위치를 유지한다.

#### 예제로 이해하기

[5, 5, 3, 7, 3, 7, 5, 7]은 [5, 3, 7]과 Count=3을 낸다. 결과 배열에서 Count 뒤의 칸은 이 호출의 결과에 포함되지 않는다.

**스캔 비용.** 최악 O(n²), 결과 배열 O(n). 같은 키를 많이 만나면 검사할 고유 후보 수가 줄어든다.

#### LD 회로

![LD 021 고유 값 추출의 회로](figures/ld-021.svg)

**LD 021.** N1이 ST에서 정의한 함수 블록 인스턴스를 호출한다.

호출 프로그램에 `Extract : FbUnique8`를 선언한다. 스캔 본문에서 `Extract(Data := Data);`를 호출한다.

<!-- 다음 페이지 -->
#### ST와 스캔 결과

```iecst
FUNCTION_BLOCK FbUnique8
VAR_IN_OUT Data : ARRAY[0..7] OF DINT; END_VAR
VAR_OUTPUT Unique : ARRAY[0..7] OF DINT; Count : INT; END_VAR
VAR I, J : INT; Seen : BOOL; END_VAR
Count := 0;
FOR I := 0 TO 7 DO
    Seen := FALSE;
    FOR J := 0 TO Count - 1 DO
        IF Unique[J] = Data[I] THEN
            Seen := TRUE;
            EXIT;
        END_IF;
    END_FOR;
    IF NOT Seen THEN
        Unique[Count] := Data[I];
        Count := Count + 1;
    END_IF;
END_FOR;
END_FUNCTION_BLOCK
```

**기억할 점.** Unique의 유효 범위는 0부터 Count−1까지다. 이전 호출의 뒤쪽 원소를 결과로 읽지 않는다.

### PLC-09-022 — 임계값 검색 (Threshold Search)

#### 핵심 개념

채널 번호 순으로 설정값 이상인 첫 측정값을 찾아 경보 화면에 표시한다.

#### 예제로 이해하기

Data가 [20, 40, 42]이고 Threshold=40이면 위치 1이다. Threshold=50이면 −1이다. Data는 DINT 3칸 배열, Threshold는 DINT, Position과 I는 INT다.

**스캔 비용.** 최악 O(n), 추가 저장 O(1). 정렬된 값에서 위치만 찾으면 PLC-09-003과 같은 경계 탐색을 쓸 수 있다.

#### LD·ST 실습

![LD 022 임계값 검색의 회로](figures/ld-022.svg)

**LD 022.** N1이 Position을 −1로 준비한다. N2–N4는 아직 후보가 없을 때 각 채널의 임계값을 검사한다.

**ST 예제**

```iecst
Position := -1;
FOR I := 0 TO 2 DO
    IF Data[I] >= Threshold THEN
        Position := I; EXIT;
    END_IF;
END_FOR;
```

### PLC-09-023 — 복합 조건 표 매칭 (Table Matching)

#### 핵심 개념

같은 모델이라도 작업 위치에 따라 사용할 레시피가 다를 수 있다. 행을 선택할 때 모델 번호와 작업 위치를 둘 다 확인한다.

#### 예제로 이해하기

각 배열의 같은 인덱스는 같은 행이다. 모델 [10, 10, 20, 20], 위치 [1, 2, 1, 2], 레시피 [101, 102, 201, 202]에서 모델 10, 위치 2를 입력하면 RecipeId=102다.

**스캔 비용.** 최악 O(n), 각 행에서 조건 두 개를 비교한다. 조회용 추가 저장 O(1).

#### LD 회로

![LD 023 복합 조건 표 매칭의 회로](figures/ld-023.svg)

**LD 023.** N1이 ST에서 정의한 함수 블록 인스턴스를 호출한다.

호출 프로그램에 `MatchRow : FbMatch4`를 선언한다.

```iecst
MatchRow(Models := Models, Stations := Stations, Recipes := Recipes,
    Model := Model, Station := Station);
```

<!-- 다음 페이지 -->
#### ST와 스캔 결과

```iecst
FUNCTION_BLOCK FbMatch4
VAR_INPUT Model, Station : DINT; END_VAR
VAR_IN_OUT Models, Stations, Recipes : ARRAY[0..3] OF DINT; END_VAR
VAR_OUTPUT Found : BOOL; RecipeId : DINT; END_VAR
VAR Row : INT; END_VAR
Found := FALSE;
RecipeId := 0;
FOR Row := 0 TO 3 DO
    IF Models[Row] = Model AND Stations[Row] = Station THEN
        RecipeId := Recipes[Row];
        Found := TRUE;
        EXIT;
    END_IF;
END_FOR;
END_FUNCTION_BLOCK
```

**기억할 점.** 한 조합의 행이 여러 개라면 이 예제는 첫 행을 선택한다. 운전용 표에서는 갱신 시 키의 중복 여부를 점검한다.

## 4. 현장 조회와 스캔 분할

### PLC-09-024 — 바코드 검색 최적화 (Barcode Search Optimization)

#### 핵심 개념

바코드는 앞자리가 0인 경우가 있으므로 문자열로 보존한다. 동일한 길이의 숫자 문자열을 미리 정렬해 두면 새 코드가 들어온 스캔에 이진 검색을 할 수 있다.

#### 예제로 이해하기

표의 처음 세 키가 00000000000003, 00000000000007, 00000000000012이면 두 번째 코드의 위치는 1이다. 상위 수신부에서 14자리 숫자 문자열을 검증하고 새 수신 건에 ScanReady를 한 스캔만 켠다.

**스캔 비용.** 8개 키에서 최악 네 번의 중앙 위치를 검사한다. 문자열 비교 자체의 비용은 길이 m을 포함해 최악 O(m log n)으로 본다.

#### LD 회로

![LD 024 바코드 검색 최적화의 회로](figures/ld-024.svg)

**LD 024.** N1이 ST에서 정의한 함수 블록 인스턴스를 호출한다.

호출 프로그램에 `Barcode : FbBarcode8`를 선언한다. 스캔 본문에서 `Barcode(Codes := Codes, ScanReady := ScanReady, CodeIn := CodeIn);`를 호출한다.

<!-- 다음 페이지 -->
#### ST와 스캔 결과

```iecst
FUNCTION_BLOCK FbBarcode8
VAR_INPUT ScanReady : BOOL; CodeIn : STRING[14]; END_VAR
VAR_IN_OUT Codes : ARRAY[0..7] OF STRING[14]; END_VAR
VAR_OUTPUT Done : BOOL; Position : INT; END_VAR
VAR Lo, Hi, Middle : INT; END_VAR
Position := -1;
Done := ScanReady;
IF NOT ScanReady THEN RETURN; END_IF;
Lo := 0;
Hi := 7;
WHILE Lo <= Hi DO
    Middle := Lo + (Hi - Lo) / 2;
    IF Codes[Middle] = CodeIn THEN
        Position := Middle;
        EXIT;
    ELSIF Codes[Middle] < CodeIn THEN
        Lo := Middle + 1;
    ELSE
        Hi := Middle - 1;
    END_IF;
END_WHILE;
END_FUNCTION_BLOCK
```

**기억할 점.** 표를 바꿀 때도 PLC와 같은 문자열 비교 순서를 사용한다. 조회 중에는 바뀌지 않는 배열을 읽는다.

### PLC-09-025 — 레시피 검색 최적화 (Recipe Search Optimization)

#### 핵심 개념

레시피 ID가 좁고 연속된 범위라면 ID에서 기준값을 빼 곧바로 슬롯을 고를 수 있다. 비활성 슬롯을 구분하면 빈 행을 잘못 적용하지 않는다.

#### 예제로 이해하기

100–107은 Slots[0..7]에 대응한다. RecipeNo=103에서 Enabled[3]이 참이면 Selected에 Slots[3]을 쓴다. 호출 프로그램은 Found가 참일 때만 값을 사용한다.

**스캔 비용.** 조회당 O(1). 지원하는 ID 범위 전체에 슬롯과 활성 플래그가 하나씩 필요하다.

#### LD·ST 실습

![LD 025 레시피 검색 최적화의 회로](figures/ld-025.svg)

**LD 025.** N1이 ST에서 정의한 함수 블록 인스턴스를 호출한다.

호출 프로그램에 `Recipe : FbRecipe8`를 선언한다. 스캔 본문에서 `Recipe(Slots := Slots, Enabled := Enabled, RecipeNo := RecipeNo);`를 호출한다.

**ST 예제**

```iecst
FUNCTION_BLOCK FbRecipe8
VAR_INPUT RecipeNo : DINT; END_VAR
VAR_IN_OUT Slots : ARRAY[0..7] OF DINT; Enabled : ARRAY[0..7] OF BOOL; END_VAR
VAR_OUTPUT Found : BOOL; Selected : DINT; END_VAR
VAR Slot : INT; END_VAR
Found := FALSE;
Selected := 0;
IF RecipeNo < 100 OR RecipeNo > 107 THEN RETURN; END_IF;
Slot := DINT_TO_INT(RecipeNo - 100);
IF Enabled[Slot] THEN
    Selected := Slots[Slot];
    Found := TRUE;
END_IF;
END_FUNCTION_BLOCK
```

### PLC-09-026 — 생산 이력 검색 최적화 (Production History Search Optimization)

#### 핵심 개념

링 버퍼는 끝 칸 다음에 처음 칸을 쓴다. 가장 오래된 레코드부터 매긴 논리 번호로 검색하고, 읽을 때만 실제 배열 주소로 바꾸면 복사를 피할 수 있다.

#### 예제로 이해하기

Head는 가장 오래된 레코드의 실제 슬롯이다. Head=6, Count=4인 이력의 시간 10, 20, 30, 40은 실제 슬롯 6, 7, 0, 1에 있다. 25 ms 이상 40 ms 미만을 조회하면 Position은 논리 번호 2에 해당하는 실제 슬롯 0이다.

![링 버퍼의 논리 순서와 실제 주소 비교](figures/history-ring.svg)

**그림 5.** 오래된 레코드부터 논리 번호를 매기면 실제 주소가 7에서 0으로 돌아가도 시간 순서는 이어진다.

**스캔 비용.** 최악 O(log n) 비교, 조회용 추가 저장 O(1). Stamp는 LINT 밀리초이며 유효 구간의 시간이 비감소 순서를 유지해야 한다.

#### LD 회로

![LD 026 생산 이력 검색 최적화의 회로](figures/ld-026.svg)

**LD 026.** N1이 ST에서 정의한 함수 블록 인스턴스를 호출한다.

호출 프로그램에 `History : FbHistory8`를 선언한다.

```iecst
History(Stamp := Stamp, Head := Head, Count := Count,
    FromMs := FromMs, ToMs := ToMs);
```

<!-- 다음 페이지 -->
#### ST와 스캔 결과

```iecst
FUNCTION_BLOCK FbHistory8
VAR_INPUT Head, Count : INT; FromMs, ToMs : LINT; END_VAR
VAR_IN_OUT Stamp : ARRAY[0..7] OF LINT; END_VAR
VAR_OUTPUT Position : INT; END_VAR
VAR Lo, Hi, Middle, Physical : INT; END_VAR
Position := -1;
IF Head < 0 OR Head > 7 OR Count <= 0 OR Count > 8 THEN
    RETURN;
END_IF;
IF FromMs >= ToMs THEN RETURN; END_IF;
Lo := 0;
Hi := Count;
WHILE Lo < Hi DO
    Middle := Lo + (Hi - Lo) / 2;
    Physical := (Head + Middle) MOD 8;
    IF Stamp[Physical] < FromMs THEN
        Lo := Middle + 1;
    ELSE
        Hi := Middle;
    END_IF;
END_WHILE;
IF Lo < Count THEN
    Physical := (Head + Lo) MOD 8;
    IF Stamp[Physical] < ToMs THEN Position := Physical; END_IF;
END_IF;
END_FUNCTION_BLOCK
```

**기억할 점.** 같은 호출 동안 Head, Count와 이력 배열의 갱신을 멈추거나 같은 스냅숏으로 전달한다.

### PLC-09-027 — 여러 스캔에 걸친 검색·정렬 (Scan-Sliced Search and Sort)

#### 핵심 개념

한 스캔에서 검색과 정렬을 끝내기 어려우면 지금까지 진행한 위치를 함수 블록에 저장한다. 다음 스캔에서는 이전 위치에서 한 단계만 처리한다.

#### 예제로 이해하기

SearchSort를 FbSliced8 인스턴스로 선언한다. Start 펄스에서 입력을 복사하고 Busy 중 새 시작을 무시한다. Cancel이 우선하며 재시도는 Cancel을 내리고 새 Start를 준다. Done에서 정렬 결과와 Position을 읽는다. 미발견 위치는 −1이다.

![검색과 정렬을 여러 주기 호출에 나누는 흐름](figures/scan-budget.svg)

**그림 6.** 위치 2에서 찾는 경우 검색은 3회, 정렬은 28회다. 마지막 호출에서 정렬 결과를 공개한다.

**스캔 비용.** 검색은 최악 8회, 선택 정렬은 28회 키 비교다. 진행 중에는 호출당 키 비교 1회와 교환 최대 1회로 제한한다. 시작과 완료의 8칸 복사까지 포함해 최악 38회 호출이다.

![LD 027 여러 스캔에 걸친 검색·정렬의 회로](figures/ld-027.svg)

**LD 027.** N1은 SearchSort 인스턴스를 매 스캔 호출한다. 선언부와 다음 쪽의 실행 본문을 한 함수 블록에 둔다.

```iecst
FUNCTION_BLOCK FbSliced8
VAR_INPUT Start, Cancel : BOOL; Key : DINT; END_VAR
VAR_IN_OUT Data : ARRAY[0..7] OF DINT; END_VAR
VAR_OUTPUT Busy, Done : BOOL; Position : INT; Sorted : ARRAY[0..7] OF DINT;
    END_VAR
VAR Work : ARRAY[0..7] OF DINT;
    Phase, I, Index, Prefix, Best, Probe : INT;
    Saved, SavedKey : DINT; END_VAR
```

<!-- 다음 페이지 -->
#### ST와 스캔 결과

```iecst
Done := FALSE;
IF Cancel THEN Busy := FALSE; RETURN; END_IF;
IF NOT Busy THEN
    IF NOT Start THEN RETURN; END_IF;
    FOR I := 0 TO 7 DO Work[I] := Data[I]; END_FOR;
    SavedKey := Key;
    Position := -1;
    Index := 0; Prefix := 0;
    Best := 0; Probe := 1;
    Phase := 1; Busy := TRUE;
    RETURN;
END_IF;
CASE Phase OF
    1:
        IF Work[Index] = SavedKey THEN Position := Index; END_IF;
        Index := Index + 1;
        IF Position >= 0 OR Index = 8 THEN Phase := 2; END_IF;
    2:
        IF Work[Probe] < Work[Best] THEN Best := Probe; END_IF;
        Probe := Probe + 1;
        IF Probe < 8 THEN RETURN; END_IF;
        Saved := Work[Prefix];
        Work[Prefix] := Work[Best];
        Work[Best] := Saved;
        Prefix := Prefix + 1;
        IF Prefix = 7 THEN Phase := 3; RETURN; END_IF;
        Best := Prefix;
        Probe := Prefix + 1;
    3:
        FOR I := 0 TO 7 DO Sorted[I] := Work[I]; END_FOR;
        Busy := FALSE;
        Done := TRUE;
END_CASE;
END_FUNCTION_BLOCK
```

## 제조사 문서 확인 지점

**알고리즘을 고르는 기준**

| 상황 | 고를 수 있는 방법 | 스캔 예산을 잡을 때 확인할 점 |
| :-- | :-- | :-- |
| 짧은 목록에서 가끔 검색 | 선형 검색 | 일치가 없을 때 전체를 읽는 비용 |
| 미리 정렬한 표에서 반복 검색 | 이진 검색, 하한·상한 검색 | 정렬된 표를 준비하는 시점과 최대 비교 횟수 |
| 같은 키 레코드의 순서 유지 | 작은 배열은 삽입 정렬, 큰 배열은 병합 정렬 | 이동 횟수 또는 병합용 임시 배열의 크기 |
| 좁은 범위의 정수 키 정렬 | 계수 정렬 또는 기수 정렬 | 카운터 초기화, 자리별 순회와 복사 비용 |
| 한 스캔 안에 처리하기 어려운 작업 | 스캔 분할 | 호출당 작업 한도와 결과가 나오는 데 필요한 호출 수 |

| 플랫폼 | 확인할 항목 |
| :-- | :-- |
| Schneider Electric Control Expert | 배열 인덱스, DINT·LINT 산술, 사용자 DFB 파라미터와 MAST 주기 |
| Siemens SIMATIC STEP 7 | 배열 전달 방식과 경계, 문자열 비교, 순환 인터럽트 주기 |
| Rockwell Studio 5000 | 배열 주소, 반복 대상의 범위, 태스크 주기와 워치독 |
| CODESYS | FOR·WHILE·EXIT·RETURN, VAR_IN_OUT, 문자열 비교와 태스크 모니터 |

원본·결과·임시 버퍼의 크기와 최대 배열 길이를 기록한다. 정수 나눗셈은 0 방향으로 잘리는지 확인한다. 기수 정렬에서는 19/10의 결과가 1이어야 한다. 이미 정렬된 배열, 역순, 중복, 미발견을 시험하고 I/O와 통신 부하가 높을 때 실행 시간을 측정한다.

- IEC 61131-3, *Programmable controllers — Part 3: Programming languages*.
- Schneider Electric, *EcoStruxure Control Expert — Standard Block Library*, 33002519.
- Siemens, *SIMATIC S7-1200 Programmable Controller System Manual*.
- Rockwell Automation, *Logix 5000 Controllers General Instructions Reference Manual*, 1756-RM003.
- Thomas H. Cormen 외, *Introduction to Algorithms*, 4판, MIT Press.
