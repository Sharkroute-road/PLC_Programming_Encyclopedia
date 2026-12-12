# PLC 매뉴얼 V2 · 편집 견본

[견본 5개를 한 번에 보기 · A4 9쪽](samples-v2.pdf)

표지, [내용 요약](summary.tex), [목차](contents.tex)가 각각 한 쪽이다. 목차에서 기술명·현장 증상·기술번호로 찾고 해당 행을 누르면 본문으로 이동한다. 본문은 파트마다 한 기술만 골랐다. 개별 PDF도 비교하기 쉽도록 본문 쪽번호를 유지했다.

| 단독 견본 | 확인할 내용 | 지면 원본 |
|---|---|---|
| [01 · 스캔 주기](PLC-01-001.pdf) | 입력을 복사한 직후 센서가 켜지는 순간 | [scan.tex](scan.tex) |
| [02 · 자기유지](PLC-02-001.pdf) | 시작 버튼을 놓은 뒤에도 닫혀 있는 병렬 경로 | [latch.tex](latch.tex) |
| [03 · TON](PLC-04-001.pdf) | Sensor, Ready, ET를 같은 시간축에서 읽는 법 | [timer.tex](timer.tex) |
| [04 · 배열 인덱싱](PLC-08-001.pdf) | 채널 번호 2와 세 번째 칸, 범위 밖의 번호 4 | [array.tex](array.tex) |
| [05–06 · 하트비트](PLC-11-038.pdf) | 변화 감지 회로와 경보가 켜지는 시각을 두 쪽에 나눠 설명 | [heartbeat.tex](heartbeat.tex) |

## 다시 만들기

저장소 루트에서 `python3 manual/samples-v2/build.py`를 실행한다. XeLaTeX, TikZ, Noto Sans CJK KR, Noto Sans Mono CJK KR, Noto Serif CJK KR, PyMuPDF가 필요하다. [공통 지면](layout.tex)과 [표지](cover.tex)는 다섯 견본이 공유한다. 회로와 도표는 TikZ 벡터 도형이다. 이 명령은 이 폴더의 견본 PDF만 갱신한다.

스캔 결과는 모의 입력에 대한 예상값이다. 제조사 개발 도구의 컴파일과 실제 PLC 실행은 수행하지 않았다.
