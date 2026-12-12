"""Isolated integration test. Does not modify published PDFs or the project cache."""
from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory
from time import monotonic

ROOT = Path(__file__).resolve().parents[1]


def smoke(work):
    def run(*args):
        return subprocess.check_output([sys.executable, *args], cwd=work, text=True)

    for folder in ("manual/layout", "manual/part-11", "tools"):
        shutil.copytree(ROOT / folder, work / folder, ignore=shutil.ignore_patterns("*.pdf", "__pycache__"))
    for file in ("Runbook.md", "manual/build_book.py", "tests/figures.json"):
        (work / file).parent.mkdir(exist_ok=True)
        shutil.copy(ROOT / file, work / file)
    run("-m", "tools.figures", "tests/figures.json")
    part = work / "manual/part-11"
    count = len(list((part / "figures").glob("*.svg")))

    def build(expected):
        start = monotonic()
        log = run("manual/build_book.py", "--part", "11")
        print(log.strip(), f"{monotonic()-start:.2f}s", flush=True)
        if f"converted={expected} reused={count-expected}" not in log:
            raise RuntimeError(log)
        print(run("tools/validate.py", "--part", "11").strip(), flush=True)

    build(count)
    source = part / "README.md"
    source.write_text(source.read_text().replace("## 이 파트에서 배우는 것",
                                                "## 이 파트에서 배우는 것\n\n실습 안내입니다.", 1))
    build(0)
    with (part / "figures/ld-001.svg").open("a") as figure:
        figure.write("\n<!-- changed -->\n")
    build(1)


if __name__ == "__main__":
    with TemporaryDirectory() as temp:
        smoke(Path(temp))
