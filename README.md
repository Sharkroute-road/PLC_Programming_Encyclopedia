# PLC LD & ST Programming Techniques Encyclopedia

PLC 프로그래밍 기법과 알고리즘을 조사해 한국어 실무 백과사전을 만드는 프로젝트입니다. 산업자동화 설비에서 마주치는 문제를 바탕으로 각 기법의 동작 원리, 구현 방법, 적용 조건을 설명합니다. 초급 프로그래머는 기본 회로를 학습하고, 현장 엔지니어는 기존 로직을 개선하거나 설비에 맞는 구현을 비교할 수 있도록 구성합니다.

IEC 61131-3의 LD(Ladder Diagram)와 ST(Structured Text)를 중심으로 다룹니다. ST 예제는 범용 IEC 문법을 우선하고, Schneider Electric Modicon M580 구현을 중점적으로 살펴봅니다. Mitsubishi Electric, Siemens, Rockwell Automation, Omron, LS Electric, Beckhoff, CODESYS 등은 명령어, 데이터 타입, 메모리 및 실행 방식의 차이를 확인할 수 있는 범위에서 비교합니다.

## 수록 범위

사전 기획에서 정한 26개 주제를 조사해 다음 7권으로 구성할 예정입니다.

| 권 | 주요 내용 |
| --- | --- |
| 1. PLC 논리회로 및 기본 테크닉 | 스캔 주기, 접점·코일, 자기유지, 에지 검출, 타이머와 카운터 |
| 2. ST 및 비트 연산 | ST 문법, XOR 변경 감지, 비트 마스크, 배열, 검색과 정렬 |
| 3. 순차제어 및 설비 제어 | 상태 머신, 인터록, 최초 고장 기록(First-Out), 컨베이어 제품 추적과 복구 |
| 4. 산업용 통신 및 분산 제어 | PLC 간 핸드셰이크, 데이터 일관성, 이중화, 통신 감시(Watchdog) |
| 5. 센서, 필터링 및 제어공학 | 아날로그 스케일링, 디지털 필터, PID, 모션 제어 |
| 6. 고급 알고리즘 및 최적화 | 자원 스케줄링, 경로 탐색, 스캔 시간과 메모리 사용량 최적화 |
| 7. PLC 소프트웨어 설계 및 실무 노하우 | 소프트웨어 아키텍처, 안티패턴, 안전과 검증, 구형 프로그램 마이그레이션 |

부록에는 기술·용어 색인, 제조사별 명령어 및 데이터 타입 비교표, LD 회로와 ST 예제 모음, 현장 문제 해결 및 코드 리뷰 체크리스트를 담을 예정입니다.

## 기술 항목 작성 및 검증

- 각 기술에 고유 식별번호를 부여하고, 해결하려는 현장 문제와 동작 원리를 설명합니다. 기존 구현과 개선안을 비교해 어떤 조건에서 각 방식이 적합한지 정리합니다.
- 기법에 맞춰 LD 회로도와 ST 코드를 제공합니다. ST는 가능한 경우 원리 설명용 최소 예제와 초기화·오류 처리를 포함한 실무 예제로 구성합니다.
- 스캔별 입력, 내부 상태, 출력을 표나 타이밍 차트로 보여줍니다. 필요한 경우 비정상 입력 순서, 전원 재투입, 통신 단절 등에서의 동작도 검토합니다.
- IEC 표준, PLCopen 지침, 제조사 공식 매뉴얼을 근거로 표준 문법과 제조사별 구현을 구분합니다. 컴파일 여부, 실제 PLC에서의 실행 검증 여부, 제조사별 호환성 확인 상태를 각각 기록합니다. 실행 시간과 메모리 사용량은 실측값과 이론적 비교를 구분합니다.

## 매뉴얼 및 진행 상황

매뉴얼은 `manual/part-XX/`에 파트별로 구성합니다. 각 폴더의 `README.md`에서 본문을 바로 읽을 수 있으며, 그림 원본은 `figures/`에 있습니다.

- **PART 1. PLC 스캔 및 실행 구조** · [본문](manual/part-01/README.md) · [PDF](manual/part-01/part-01.pdf)
- **PART 2. 래더 논리회로 및 접점 조합 테크닉** · [본문](manual/part-02/README.md) · [PDF](manual/part-02/part-02.pdf)
- **PART 3. 에지 검출 및 신호 처리** · [본문](manual/part-03/README.md) · [PDF](manual/part-03/part-03.pdf)
- **PART 4. 타이머 및 시간 제어 테크닉** · [본문](manual/part-04/README.md) · [PDF](manual/part-04/part-04.pdf)
- **PART 5. 카운터 및 숫자 처리** · [본문](manual/part-05/README.md) · [PDF](manual/part-05/part-05.pdf)
- **PART 6. 비트 연산 및 비트 조작** · [본문](manual/part-06/README.md) · [PDF](manual/part-06/part-06.pdf)
- **PART 7. 수학 및 데이터 연산 최적화** · [본문](manual/part-07/README.md) · [PDF](manual/part-07/part-07.pdf)
- **PART 8. 배열, 데이터 구조 및 메모리 관리** · [본문](manual/part-08/README.md) · [PDF](manual/part-08/part-08.pdf)
- **PART 9. 검색 및 정렬 알고리즘** · [본문](manual/part-09/README.md) · [PDF](manual/part-09/part-09.pdf)
- **PART 10. 순차제어 및 상태 머신** · [본문](manual/part-10/README.md) · [PDF](manual/part-10/part-10.pdf)
- **PART 11. 인터록, 고장 및 상태 감시** · [본문](manual/part-11/README.md) · [PDF](manual/part-11/part-11.pdf)
- [PART 1–9 통합 편집본 PDF](manual/plc-programming-encyclopedia.pdf)
- [Runbook](Runbook.md)에서 기술별 작성 진행 상황을 확인할 수 있습니다.
- [사전 기획 문서](Pre_Planning.md)에는 전체 수록 범위와 항목별 작성 양식이 있습니다.

PDF 빌드에는 Python, Pandoc, Inkscape, XeLaTeX, Noto Sans CJK KR 및 Noto Sans Mono CJK KR 글꼴이 필요합니다. 각 파트의 원고가 준비되면 저장소 루트에서 `python3 manual/build_book.py --part 10`처럼 번호를 지정해 단독 PDF를 만듭니다. 여러 파트의 결과를 합칠 때 `python3 manual/build_book.py --combined`로 통합 편집본을 갱신합니다. 여러 페이지가 필요한 기술은 Markdown의 `<!-- 다음 페이지 -->`로 PDF의 다음 페이지 시작 위치를 지정합니다.

## 편집 견본

[매뉴얼 V2 견본 5개 · 7쪽](manual/samples-v2/samples-v2.pdf) · [기술별 PDF와 지면 원본](manual/samples-v2/README.md)

## 제작 도구

[작업 순서](AGENTS.md) · [원고 틀](standards/writing.md) · [래더와 도표](standards/ladder.md) · [ST 예제](standards/structured-text.md) · [빌드와 검증](standards/validation.md) · [개선 계획 및 측정 기록](Workflow_Improvements.md)
