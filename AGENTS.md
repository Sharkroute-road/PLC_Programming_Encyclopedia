# PLC 매뉴얼 작업 순서

1. 요청한 파트의 [Runbook](Runbook.md) 구간과 필요한 [작성 규칙](standards/writing.md)만 먼저 확인한다. 기술별 보완 이력은 Improvement_Notes.md, 제작 절차 개선은 Workflow_Improvements.md에 날짜순으로 추가한다.
2. 새 파트만 `python3 tools/create_part.py --part 12`로 시작한다. 번호는 대상에 맞춘다. 기존 원고는 직접 편집하고 공통 안내는 도입부에 한 번만 쓴다.
3. [LD·도표](standards/ladder.md)와 [ST](standards/structured-text.md)를 대조한다. 그림 명세가 있으면 `python3 -m tools.figures manual/part-12/figures.json`을 실행한다.
4. [검증 기준](standards/validation.md)에 따라 원고 검사 → 단독 PDF 제작 → PDF 검사 → 대표 지면과 경고 확인 순서로 진행한다. 통합본은 명시적으로 요청받을 때만 만든다.
5. 검증한 기술만 Runbook에서 완료 처리한다. 새 파트는 README와 Runbook에 링크한다. 중단 시 미완료 ID와 다음 작업을 남긴다.
6. 변경 범위와 `git diff --cached --check`를 확인하고 해당 작업만 커밋한다. 게시 시 원격 main의 커밋을 확인한다. 미실행 시험과 남은 경고를 보고한다.
