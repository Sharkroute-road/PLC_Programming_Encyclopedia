"""Build only the five STEP 2 specimens. Run with Python 3 and PyMuPDF."""
import os
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory

import fitz

HERE = Path(__file__).resolve().parent
# Source order includes the shared index at page zero.
SAMPLES = [
    ("PLC-01-001", "PLC 스캔 주기", 1, 1),
    ("PLC-02-001", "기본 자기유지 회로", 2, 2),
    ("PLC-04-001", "켜짐 지연 타이머", 3, 3),
    ("PLC-08-001", "배열 인덱싱", 4, 4),
    ("PLC-11-038", "하트비트 변화 감시", 5, 6),
]


def build(work):
    env = os.environ | {"XDG_CACHE_HOME": str(work)}
    for _ in range(2):  # TikZ resolves absolute page positions on the second pass.
        result = subprocess.run(
            ["xelatex", "-halt-on-error", "-interaction=nonstopmode",
             f"-output-directory={work}", "layout.tex"],
            cwd=HERE, env=env, text=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
        if result.returncode or "Missing character:" in result.stdout:
            raise RuntimeError(result.stdout)

    outputs = []
    with fitz.open(work / "layout.pdf") as book:
        assert len(book) == 7
        for index, (key, title, first, last) in enumerate(SAMPLES):
            for i in range(first, last + 1):
                page = book[i]
                assert key in page.get_text().replace("‑", "-") and "정답" in page.get_text()
                assert all(38 < w[0] and w[2] < 557 and w[3] < 825
                           for w in page.get_text("words")), key
            with fitz.open() as single:
                single.insert_pdf(book, from_page=first, to_page=last)
                single.set_metadata({"title": title + " · " + key})
                single.set_toc([[1, title, 1]])
                outputs.append(key + ".pdf")
                single.save(work / outputs[-1], garbage=4, deflate=True)
            y = (192 + index * 17) * book[0].rect.height / 297
            book[0].insert_link({"kind": fitz.LINK_GOTO, "page": first,
                                 "from": fitz.Rect(46, y-21, 550, y+21)})
        book.set_toc([[1, "실습 목차", 1]] +
                     [[1, title, start+1] for _, title, start, _ in SAMPLES])
        book.set_metadata({"title": "PLC 프로그래밍 기술 백과사전 · V2 견본"})
        outputs.append("samples-v2.pdf")
        book.save(work / outputs[-1], garbage=4, deflate=True)
    with fitz.open(work / outputs[-1]) as result:
        assert [link["page"] for link in result[0].get_links()] == [1, 2, 3, 4, 5]
    for name in outputs:
        (HERE / name).write_bytes((work / name).read_bytes())
        print(name)


if __name__ == "__main__":
    with TemporaryDirectory() as directory:
        build(Path(directory))
