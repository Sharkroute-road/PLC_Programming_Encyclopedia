"""Build only the five STEP 2 specimens. Run with Python 3 and PyMuPDF."""
from pathlib import Path
import os
import sys

import subprocess
from tempfile import TemporaryDirectory

import fitz

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from manual.build_book import read_part, PART_META, tex

HERE = Path(__file__).resolve().parent
# Technology ID, source stem and length of each excerpt.
SAMPLES = [
    ("PLC-01-001", "scan", 1),
    ("PLC-02-001", "latch", 1),
    ("PLC-04-001", "timer", 1),
    ("PLC-08-001", "array", 1),
    ("PLC-11-038", "heartbeat", 2),
]
FRONT = ["표지", "내용 요약", "매뉴얼 활용 방법", "전체 목차"]


def link(page, dest, left, top, right, bottom):
    rect = fitz.Rect(left, top, right, bottom) * (page.rect.height / 297)
    page.insert_link({"kind": fitz.LINK_GOTO, "page": dest, "from": rect})



def build(work):
    entries, targets = [], []
    chapters = [r"\setcounter{page}{1}"]
    first = len(FRONT)
    outline = [[1, title, n] for n, title in enumerate(FRONT, 1)]
    for index, (key, stem, count) in enumerate(SAMPLES):
        number = int(key[4:6])
        part = read_part(number)
        group, title = next((name, item[1]) for name, items in part.groups
                            for item in items if item[0] == key)
        row = 105 + 35 * index
        part_page = first - len(FRONT) + 1
        part_name = f"PART {number:02} · {part.title}"
        entry = (row, f"{number:02}", part.title, PART_META[number][1], f"{part_page:02}")
        entries.append(r"\entry" + "".join("{" + tex(str(v)) + "}" for v in entry))
        span = f"{part_page+1:02}" + (f"–{part_page+count:02}" if count > 1 else "")
        summary = part.guide.split("\n\n")[0].replace("**", "").replace("`", "")
        chapter = (f"{number:02}", part.title, PART_META[number][0], summary, group,
                   key[-3:], title, span, f"{part_page:02}")
        chapters.append(r"\sectionpage" + "".join("{" + tex(v) + "}" for v in chapter))
        chapters.append(r"\input{" + stem + "}")
        outline.extend([[1, part_name, first+1], [2, title, first+2]])
        targets.append((key, title, first+1, first+count, row))
        first += count + 1
    (work / "entries.tex").write_text("\n".join(entries), encoding="utf-8")
    (work / "chapters.tex").write_text("\n".join(chapters), encoding="utf-8")
    env = os.environ | {"XDG_CACHE_HOME": str(work), "TEXINPUTS": str(work) + os.pathsep}
    for _ in range(2):  # TikZ resolves absolute page positions on the second pass.
        result = subprocess.run(
            ["xelatex", "-halt-on-error", "-interaction=nonstopmode",
             f"-output-directory={work}", "layout.tex"],
            cwd=HERE, env=env, text=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
        if result.returncode or "Missing character:" in result.stdout:
            raise RuntimeError(result.stdout)

    outputs = []
    with fitz.open(work / "layout.pdf") as book:
        # XeTeX maps the shared hyphen glyph to a nonbreaking hyphen in Noto CJK.
        # Keep printed glyphs intact but make keyboard-entered IDs searchable.
        for font in {item[0] for page in book for item in page.get_fonts()}:
            kind, ref = book.xref_get_key(font, "ToUnicode")
            if kind == "xref":
                cmap = int(ref.split()[0])
                data = book.xref_stream(cmap)
                if b" <2011>" in data:
                    book.update_stream(cmap, data.replace(b" <2011>", b" <002D>"))
        assert len(book) == first
        for key, title, first, last, row in targets:
            for i in range(first, last + 1):
                page = book[i]
                assert key in page.get_text().replace("‑", "-") and "주의" in page.get_text()
                assert all(38 < w[0] and w[2] < 557 and w[3] < 825
                           for w in page.get_text("words")), key
            with fitz.open() as single:
                single.insert_pdf(book, from_page=first, to_page=last)
                single.set_metadata({"title": title + " · " + key})
                single.set_toc([[1, title, 1]])
                outputs.append(key + ".pdf")
                single.save(work / outputs[-1], garbage=4, deflate=True)
            link(book[3], first-1, 18, row-15, 191, row+15)
            link(book[first-1], 3, 17, 11, 50, 25)
            link(book[first-1], first, 17, 213, 193, 239)
            for i in range(first, last+1):
                page = book[i]
                for x, label, dest in [(88, "전체 목차", 3), (115, "세부 목차", first-1)]:
                    page.insert_text((x*72/25.4, 14.2*72/25.4), label, fontsize=9,
                                     fontname="korea", color=(0, .41, .37))
                    link(page, dest, x-2, 8, x+21, 18)
        book.set_toc(outline)
        book.set_metadata({"title": "PLC 프로그래밍 기술 백과사전 · V2 견본"})
        outputs.append("samples-v2.pdf")
        book.save(work / outputs[-1], garbage=4, deflate=True)
    with fitz.open(work / outputs[-1]) as result:
        assert "내용요약" in result[1].get_text().replace(" ", "")
        assert "전체목차" in result[3].get_text().replace(" ", "")
        for key, _, start, end, _ in targets:
            assert [a["page"] for a in result[start-1].get_links()] == [3, start]
            for page in result[start:end+1]:
                assert page.search_for(key), key
                assert [a["page"] for a in page.get_links()] == [3, start-1]
        assert [a["page"] for a in result[3].get_links()] == [t[2]-1 for t in targets]
    for name in outputs:
        (HERE / name).write_bytes((work / name).read_bytes())
        print(name)


if __name__ == "__main__":
    with TemporaryDirectory() as directory:
        build(Path(directory))
