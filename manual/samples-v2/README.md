# PLC 매뉴얼 V2 · 편집 견본

[견본 5개를 한 번에 보기 · A4 15쪽](samples-v2.pdf)

표지 → [내용 요약과 활용 방법](summary.tex) → [전체 목차](contents.tex) → 파트별 요약과 세부 목차 → 해당 본문 순서다. 전체 목차에는 파트명과 주제만 표시한다. 본문 위의 **전체 목차**와 **세부 목차**로 각각 돌아갈 수 있다.

견본에서는 한 파트에 기술 하나만 발췌해 파트 표지와 요약, 세부 목차를 한 쪽에 모았다. 각 파트의 요약과 분류는 단독본 원고에서 가져왔다. 아래 링크의 개별 PDF는 본문만 담으며 견본집 쪽번호를 유지한다.

| 단독 견본 | 확인할 내용 | 지면 원본 |
|---|---|---|
| [02 · 스캔 주기](PLC-01-001.pdf) | 입력을 복사한 직후 센서가 켜지는 순간 | [scan.tex](scan.tex) |
| [04 · 자기유지](PLC-02-001.pdf) | 시작 버튼을 놓은 뒤에도 닫혀 있는 병렬 경로 | [latch.tex](latch.tex) |
| [06 · TON](PLC-04-001.pdf) | Sensor, Ready, ET를 같은 시간축에서 읽는 법 | [timer.tex](timer.tex) |
| [08 · 배열 인덱싱](PLC-08-001.pdf) | 채널 번호 2와 세 번째 칸, 범위 밖의 번호 4 | [array.tex](array.tex) |
| [10–11 · 하트비트](PLC-11-038.pdf) | 변화 감지 회로와 경보가 켜지는 시각을 두 쪽에 나눠 설명 | [heartbeat.tex](heartbeat.tex) |

## 다시 만들기

저장소 루트에서 `python3 manual/samples-v2/build.py`를 실행한다. XeLaTeX, TikZ, Noto Sans CJK KR, Noto Sans Mono CJK KR, Noto Serif CJK KR, PyMuPDF가 필요하다. [공통 지면](layout.tex)과 [표지](cover.tex)는 다섯 견본이 공유한다. 회로와 도표는 TikZ 벡터 도형이다. 이 명령은 이 폴더의 견본 PDF만 갱신한다.

스캔 결과는 모의 입력에 대한 예상값이다. 제조사 개발 도구의 컴파일과 실제 PLC 실행은 수행하지 않았다.
