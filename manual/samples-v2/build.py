"""Build only the five STEP 2 specimens. Run with Python 3 and PyMuPDF."""
import os
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory

import fitz

HERE = Path(__file__).resolve().parent
# ID, title, English term, lookup cue, number of content pages
SAMPLES = [
    ("PLC-01-001", "PLC 스캔 주기", "PLC Scan Cycle", "센서와 출력의 시차", 1),
    ("PLC-02-001", "기본 자기유지 회로", "Basic Latching Circuit", "버튼을 놓아도 출력 유지", 1),
    ("PLC-04-001", "켜짐 지연 타이머", "On-Delay Timer · TON", "짧은 감지 신호 제외", 1),
    ("PLC-08-001", "배열 인덱싱", "Array Indexing", "채널 번호와 센서값 불일치", 1),
    ("PLC-11-038", "하트비트 변화 감시", "Heartbeat Monitoring", "통신 비트가 한 값에 멈춤", 2),
]
FRONT = ["표지", "내용 요약", "목차"]


def build(work):
    entries, targets = [], []
    first = len(FRONT)
    for index, (key, title, english, cue, count) in enumerate(SAMPLES):
        last = first + count - 1
        row = 105 + 32 * index
        pages = f"{first-len(FRONT)+1:02}"
        if count > 1:
            pages += f"–{last-len(FRONT)+1:02}"
        entries.append(r"\entry" + "".join(f"{{{v}}}" for v in (row, key, title, english, cue, pages)))
        targets.append((key, title, first, last, row))
        first = last + 1
    (work / "entries.tex").write_text("\n".join(entries), encoding="utf-8")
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
            y = row * book[2].rect.height / 297
            book[2].insert_link({"kind": fitz.LINK_GOTO, "page": first,
                                 "from": fitz.Rect(46, y-44, 550, y+44)})
        book.set_toc([[1, title, n] for n, title in enumerate(FRONT, 1)] +
                     [[1, title, start+1] for _, title, start, _, _ in targets])
        book.set_metadata({"title": "PLC 프로그래밍 기술 백과사전 · V2 견본"})
        outputs.append("samples-v2.pdf")
        book.save(work / outputs[-1], garbage=4, deflate=True)
    with fitz.open(work / outputs[-1]) as result:
        assert "내용요약" in result[1].get_text().replace(" ", "")
        assert "목차" in result[2].get_text()
        for key, _, start, end, _ in targets:
            assert result[2].search_for(key), key
            for page in result[start:end+1]:
                assert page.search_for(key), key
        assert [link["page"] for link in result[2].get_links()] == [t[2] for t in targets]
    for name in outputs:
        (HERE / name).write_bytes((work / name).read_bytes())
        print(name)


if __name__ == "__main__":
    with TemporaryDirectory() as directory:
        build(Path(directory))
