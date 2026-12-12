# 제작과 검증

Python 3.10 이상, Pandoc, XeLaTeX, Inkscape, Fontconfig(fc-list), Noto Sans CJK KR와 Noto Sans Mono CJK KR 글꼴이 필요하다. 빌드와 검증에 사용하는 PyMuPDF는 가상환경에서 `python3 -m pip install -r tools/requirements.txt`로 설치한다.

## 단독 파트

저장소 루트에서 실행한다. 아래 예시는 기존 PDF를 보존한다.

```sh
python3 tools/validate.py --part 11 --source-only
python3 manual/build_book.py --part 11 --output /tmp/part-11-check.pdf
python3 tools/validate.py --part 11 --pdf /tmp/part-11-check.pdf
```

- 원고 검사는 Runbook 순서, TODO, LD·ST 누락, SVG 파싱을 확인한다. PART 1은 개념 설명 중심이므로 LD 001·006과 ST 001·010·030을 필수로 검사한다.
- PDF 검사는 목차 링크, 책갈피, 항목당 1~2쪽, ST 본문 포함과 페이지 분리, 지면 경계를 확인한다. `--pdf`를 생략하면 해당 파트의 단독 PDF를 읽는다.
- ERROR는 종료 코드 1이다. WARN도 실패로 처리하려면 `--strict`를 쓴다. 변수명 검사는 LD에 한 번만 나타나는 단순 이름과 ST 단어를 비교한다. 중간 비트나 자료형 변환이 있으면 경고를 직접 판정한다. SVG 글자 위치는 근삿값이므로 배선 간섭, 그림 잘림, 흑백 대비는 직접 확인한다.
- 경고와 변경된 지면을 검토하고 [논리 시험](structured-text.md)을 마친 뒤 검증한 PDF를 해당 파트 폴더에 반영한다. PDF 검사는 컴파일이나 PLC 동작 시험을 포함하지 않는다.

## 캐시와 도구 회귀 시험

기본 캐시는 Git에서 제외된 `.plc-cache/`다. SVG 내용, 글꼴 파일, Inkscape 버전, 변환 옵션이 같으면 재사용한다. `--cache-dir 경로`로 분리하거나 `--no-cache`로 읽기와 쓰기를 모두 건너뛴다. 글꼴 대체 설정이나 외부 참조가 달라졌다면 새 캐시 경로를 사용한다.

```sh
python3 -m unittest discover -s tests
python3 tests/smoke_build.py
```

두 번째 명령은 임시 폴더에 도구와 PART 11 원고·그림을 복사한다. 단독 PDF 최초 제작, 문장 수정, SVG 하나 변경을 순서대로 시험한다. 변환 수와 시간은 각 실행에서 확인한다. 다른 컴퓨터에서의 재현 여부는 해당 환경에서 별도로 확인한다.
