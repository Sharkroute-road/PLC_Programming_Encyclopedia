"""Generate an editable Markdown draft from the Runbook without marking progress."""
import argparse
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]


def draft(number, runbook):
    match = re.search(rf"^### PART {number}\. (.+)$", runbook, re.M)
    entries = re.findall(rf"^- \[[ x]\] `(PLC-{number:02}-\d{{3}})` (.+)$", runbook, re.M)
    if not match or not entries or len(set(k for k, _ in entries)) != len(entries):
        raise ValueError("Check Runbook part number and unique lesson IDs")
    parts = [f"# PART {number}. {match[1]}", "TODO 적용 전제와 검증 범위",
             "## 이 파트에서 배우는 것", "TODO 수록 범위와 현장 증상별 참조 ID",
             "ST 함수 블록은 예제별로 Demo 인스턴스를 선언하고 매 스캔 한 번 호출한다. "
             "호출 후 Demo의 출력 필드에서 결과를 확인한다."]
    for index, (key, title) in enumerate(entries):
        if index % 10 == 0:
            parts.append(f"## {index // 10 + 1}. TODO 소주제")
        tag = key[-3:]
        parts.extend([f"### {key} — TODO 한글 제목 ({title})",
                      "#### 핵심 개념", "TODO 한 줄 정의와 동작 원리",
                      "#### 적용 조건", "TODO 변수·자료형·초기 상태",
                      "#### LD·ST 예제", f"![TODO 회로 설명](figures/ld-{tag}.svg)",
                      f"**LD {tag}.** TODO 회로 읽는 순서", "**ST 예제**",
                      "```iecst\n(* TODO 판단 근거와 코드 *)\n```",
                      "**동작 예.** TODO 입력과 예상 결과",
                      "**주의 사항.** TODO 경계 조건"])
    parts.extend(["## 제조사 문서 확인 지점", "TODO 확인한 자료와 미확인 항목"])
    return "\n\n".join(parts) + "\n"


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--part", type=int, required=True)
    parser.add_argument("--output-dir", type=Path)
    args = parser.parse_args()
    content = draft(args.part, (ROOT / "Runbook.md").read_text(encoding="utf-8"))
    target = (args.output_dir or ROOT / "manual") / f"part-{args.part:02}"
    target.mkdir(parents=True, exist_ok=True)
    try:
        with (target / "README.md").open("x", encoding="utf-8") as out:
            out.write(content)
    except FileExistsError:
        parser.error(f"Existing manuscript protected: {target}")
    (target / "figures").mkdir(exist_ok=True)
    print(target / "README.md")
