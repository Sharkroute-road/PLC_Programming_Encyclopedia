"""Build a standalone part or the combined PLC manual with Pandoc and XeLaTeX."""

import argparse
import hashlib
from dataclasses import dataclass
import os
from pathlib import Path
import re
import subprocess
from tempfile import NamedTemporaryFile, TemporaryDirectory

MANUAL = Path(__file__).resolve().parent
SECTION = re.compile(r"^## \d+\. (.+)$", re.M)
LESSON = re.compile(r"^### (PLC-\d{2}-\d{3}) — (.+) \(([^\n]+)\)$", re.M)
PART_META = {
    1: ("PLC Scan and Execution", "입력 읽기 → 로직 계산 → 출력 전달", None),
    2: ("Ladder Logic and Contact Patterns", "상태 유지 → 접점 조합 → 논리 최적화", "래더 논리회로 및"),
    3: ("Edge Detection and Signal Processing", "에지 검출 → 펄스 처리 → 신호 진단", None),
    4: ("Timers and Time Control", "시간 측정 → 반복 파형 → 시간 감시", None),
    5: ("Counters and Numeric Processing", "사건 계수 → 숫자 표현 → 생산 집계", None),
    6: ("Bitwise Operations and Bit Manipulation", "비트 마스크 → 상태 변화 → 데이터 변환", None),
    7: ("Mathematics and Numerical Optimization", "범위 제한 → 반복 계산 → 누적 통계", None),
    8: ("Arrays, Data Structures and Memory Management", "배열 주소 → 버퍼 순서 → 메모리 관리", None),
    9: ("Search and Sorting Algorithms", "키 검색 → 배열 정렬 → 스캔 분할", None),
    10: ("Sequential Control and State Machines", "단계 전이 → 병렬 작업 → 중단과 복구", None),
    11: ("Interlocks, Faults and Monitoring", "운전 허가 → 고장 기록 → 진단과 복구", None),
    12: ("Voting, Redundancy and Reliability", "센서 투표 → 제어권 전환 → 장애 대응", None),
}
PRACTICE_HEADING = re.compile(
    r"^#### (LD·ST 실습|LD·ST 예제|LD 회로|ST와 스캔 결과|LD·ST로 같은 동작 확인하기|ST로 지연된 값 읽기)$", re.M
)


@dataclass
class Part:
    number: int
    directory: Path
    title: str
    overview: str
    guide: str
    groups: list
    references: str

    @classmethod
    def read(cls, directory):
        source = (directory / "README.md").read_text(encoding="utf-8")
        heading, body = source.split("\n\n", 1)
        number = int(directory.name.removeprefix("part-"))
        match = re.fullmatch(rf"# PART {number}\. (.+)", heading)
        if not match:
            raise ValueError(f"{directory}: README heading must identify PART {number}.")
        overview, sections = re.split(r"^## (?:내용 요약|이 파트에서 배우는 것)\n\n", body, maxsplit=1, flags=re.M)
        content, references = sections.split("## 제조사 문서 확인 지점\n\n", 1)
        guide, *raw_groups = SECTION.split(content)
        groups = []
        for name, group in zip(raw_groups[::2], raw_groups[1::2], strict=True):
            chunks = LESSON.split(group)
            lessons = list(zip(chunks[1::4], chunks[2::4], chunks[3::4], chunks[4::4], strict=True))
            if not lessons:
                raise ValueError(f"PART {number} has an empty topic group: {name}.")
            groups.append((name, lessons))

        runbook = (MANUAL.parent / "Runbook.md").read_text(encoding="utf-8")
        planned = re.findall(rf"^- \[[ x]\] `(PLC-{number:02d}-\d{{3}})` ", runbook, re.M)
        ids = [lesson_id for _, lessons in groups for lesson_id, *_ in lessons]
        if not ids or ids != planned:
            raise ValueError(f"PART {number} topic IDs must match its Runbook entries in order.")
        return cls(number, directory, match[1], overview.strip(), guide.strip(), groups, references.strip())

    @property
    def reference_id(self):
        return f"references-{self.number:02d}"


def tex(text):
    replacements = {
        "\\": r"\textbackslash{}", "&": r"\&", "%": r"\%", "$": r"\$",
        "#": r"\#", "_": r"\_", "{": r"\{", "}": r"\}",
        "~": r"\textasciitilde{}", "^": r"\textasciicircum{}",
    }
    return "".join(replacements.get(character, character) for character in text)


def format_lesson(part, lesson_id, title, lesson):
    def practice_heading(match):
        heading = tex(match[1])
        if match[0].startswith("<!--"):
            return rf"\carryheading{{{heading}}}"
        return rf"\practiceheading{{{heading}}}"

    lesson = re.sub(
        r"^(?:<!-- 다음 페이지 -->\n)?" + PRACTICE_HEADING.pattern.removeprefix("^"),
        practice_heading,
        lesson,
        flags=re.M,
    )
    lesson = re.sub(r"^#### (.+)$", lambda m: r"\lessonlabel{" + tex(m[1]) + "}", lesson, flags=re.M)
    lesson = re.sub(
        r"^\*\*기억할 점\.\*\* (.+)$",
        lambda m: r"\rememberpoint{" + tex(m[1]) + "}", lesson, flags=re.M,
    )
    lesson = re.sub(
        r"^!\[[^\n]+\]\(figures/([a-z0-9-]+)\.svg\)\n\n\*\*((?:그림|LD) \d+)\.\*\* (.+)$",
        lambda m: rf"\bookpanel{{figures/{part.number:02d}/{m[1]}.pdf}}{{{tex(m[2])}}}{{{tex(m[3])}}}",
        lesson,
        flags=re.M,
    )
    return lesson.strip()


def contents_page(part, groups, subtitle, ordinal, last, combined):
    counts = [len(lessons) for _, lessons in groups]
    cut = min(range(1, len(counts)), key=lambda i: abs(sum(counts[:i]) - sum(counts[i:])), default=1)
    rows = []
    for index, (name, lessons) in enumerate(groups):
        if index == cut:
            rows.append(r"\columnbreak")
        rows.append(r"\tocgroup{" + tex(name) + "}")
        for lesson_id, title, *_ in lessons:
            rows.append(rf"\tocitem{{{lesson_id}}}{{{lesson_id[-3:]}}}{{{tex(title)}}}")
    dense = max(sum(counts[:cut]), sum(counts[cut:])) > 17
    return [
        r"\clearpage\pagestyle{empty}",
        rf"\phantomsection\label{{detail-{part.number}-{ordinal}}}\pdfbookmark[{int(combined)}]{{{subtitle}}}{{contents-{part.number}-{ordinal}}}",
        rf"\frontheading{{PART {part.number}}}{{{subtitle}}}",
        "\\begin{multicols}{2}\n\\raggedcolumns\\setlength{\\parskip}{"
        + ("2pt}\\setlength{\\tocrowspace}{1.1mm}" if dense else "5pt}") + "\n"
        + "\n".join(rows) + "\n\\end{multicols}",
        *([rf"\noindent\hyperref[{part.reference_id}]{{제조사 문서 및 참고자료}}"
           rf"\hfill\pageref*{{{part.reference_id}}}"] if last else []),
    ]


def contents(part, combined):
    chunks = []
    groups = part.groups
    count = sum(len(lessons) for _, lessons in groups)
    while count > 40 and len(groups) > 1:
        page_count = (count + 35) // 36
        candidates = [(i, sum(len(lessons) for _, lessons in groups[:i])) for i in range(1, len(groups))]
        cut, length = min(candidates, key=lambda split: abs(split[1] * page_count - count))
        chunks.append(groups[:cut])
        groups = groups[cut:]
        count -= length
    chunks.append(groups)
    title = "세부 목차"
    pages, targets = [], {}
    for index, groups in enumerate(chunks, 1):
        subtitle = f"{title} ({index}/{len(chunks)})" if len(chunks) > 1 else title
        pages.extend(contents_page(part, groups, subtitle, index, index == len(chunks), combined))
        for _, lessons in groups:
            for ident, *_ in lessons:
                targets[ident] = f"detail-{part.number}-{index}"
    return pages, targets


def overview(parts):
    """Top-level directory. Keep the individual lesson lists with their chapters."""
    pages = [
        r"\pdfbookmark[0]{내용 요약}{summary}",
        r"\frontheading{PLC PROGRAMMING REFERENCE}{내용 요약}",
        "PLC 프로그램에서 신호를 읽고 판단을 내리는 과정부터 통신 이상을 진단하는 방법까지 다룬다. "
        "각 항목에서 현장 조건과 동작 원리를 확인하고 래더 회로(LD)와 구조화 텍스트(ST)를 비교할 수 있다.",
        r"\lessonlabel{수록 범위}",
        "각 파트의 첫머리에 적용 전제와 세부 목차가 있다. "
        "동일한 명령도 CPU, 태스크 주기, 입출력 갱신 방식에 따라 실제 동작 시점이 달라질 수 있다.",
        r"\lessonlabel{예제의 범위}",
        "스캔 표는 예제에 표시한 조건에서의 예상값이다. 제조사 도구 컴파일과 장비 시험 여부는 파트별 안내를 확인한다.",
        r"\clearpage\pdfbookmark[0]{매뉴얼 활용 방법}{usage}",
        r"\frontheading{REFERENCE GUIDE}{매뉴얼 활용 방법}",
        r"\lessonlabel{기술명을 아는 경우}",
        "PDF 검색에서 한글명, 영문명 또는 기술번호를 입력한다. PLC-01-001은 PART 1의 첫 번째 기술이다. "
        "책 뒤의 한글·영문 기술명 색인에서도 항목을 선택할 수 있다.",
        r"\lessonlabel{증상으로 찾는 경우}",
        "전체 목차의 주요 내용을 보고 파트를 선택한다. 파트 요약에서 전제와 용어를 확인한 뒤 "
        "세부 목차의 기술명을 누르면 해당 본문이 열린다. 상단의 PART 번호를 누르면 해당 기술이 실린 목차로 돌아간다.",
        r"\lessonlabel{회로와 코드 읽기}",
        "LD의 네트워크를 위에서 아래로 읽고 ST에서 같은 변수의 대입 순서를 확인한다. "
        "한 스캔 동안만 켜지는 신호와 여러 스캔 동안 유지되는 신호를 구분한다.",
    ]
    for start in range(0, len(parts), 11):
        pages.extend([
            rf"\clearpage\phantomsection\label{{directory-{start//11}}}\pdfbookmark[0]{{전체 목차}}{{directory-{start//11}}}",
            r"\frontheading{PART INDEX}{전체 목차}",
        ])
        rows = []
        for part in parts[start:start+11]:
            strap = PART_META.get(part.number, ("", "", None))[1]
            size = sum(len(group) for _, group in part.groups)
            rows.append(rf"\partrow{{{part.number}}}{{{tex(part.title)}}}{{{tex(strap)}}}{{{size}}}")
        pages.append(r"\begingroup\setlength{\parskip}{0pt}" + "\n" + "\n".join(rows) + r"\endgroup")
    pages.append(r"\lessonlabel{부록}")
    pages.append(r"\hyperref[lookup-1]{한글 기술명 색인}\qquad\hyperref[lookup-2]{영문 기술명 색인}")
    return pages


def summary(part, combined):
    level = int(combined)
    return [
        rf"\clearpage\pagestyle{{empty}}\pdfbookmark[{level}]{{내용 요약}}{{summary-{part.number}}}",
        rf"\frontheading{{PART {part.number} · {tex(part.title)}}}{{내용 요약}}",
        part.guide, r"\lessonlabel{예제의 범위}", part.overview,
    ]


def indexes(parts):
    """One entry per technique, with Korean and English lookup orders."""
    records = [(key, title, english) for part in parts
               for _, group in part.groups for key, title, english, _ in group]
    pages = []
    for field, heading in [(1, "한글 기술명 색인"), (2, "영문 기술명 색인")]:
        pages.extend([
            rf"\clearpage\pagestyle{{bookindex}}\phantomsection\label{{lookup-{field}}}\pdfbookmark[0]{{{heading}}}{{index-{field}}}",
            rf"\frontheading{{APPENDIX}}{{{heading}}}",
        ])
        rows = []
        for record in sorted(records, key=lambda item: item[field].casefold()):
            key = record[0]
            rows.append(rf"\indexrow{{{key}}}{{{tex(record[field])}}}")
        pages.append("\\begin{multicols}{2}\n\\small\\raggedcolumns\\setlength{\\parskip}{5pt}\n"
                     + "\n".join(rows) + "\n\\end{multicols}")
    return pages


def manuscript(parts):
    combined = len(parts) > 1
    suffix = "통합본" if combined else f"PART {parts[0].number}"
    pages = [
        rf"\hypersetup{{pdftitle={{PLC 프로그래밍 기술 백과사전 · {suffix}}}}}",
        r"\pagenumbering{roman}",
        rf"\maincover{{{suffix}}}",
    ]
    if combined:
        pages.extend(overview(parts))
        pages.append(r"\clearpage\pagenumbering{arabic}")

    for index, part in enumerate(parts):
        english, strap, first_line = PART_META.get(part.number, ("", "", None))
        title = tex(part.title)
        cover_title = title
        if first_line:
            cover_title = title.replace(tex(first_line) + " ", tex(first_line) + r"\par ", 1)
        divider = rf"\partcover{{{part.number}}}{{{title}}}{{{tex(english)}}}{{{tex(strap)}}}{{{cover_title}}}"
        if combined:
            pages.append(divider)
        pages.extend(summary(part, combined))
        sections, targets = contents(part, combined)
        pages.extend(sections)
        if not combined:
            pages.extend([divider, r"\pagenumbering{arabic}"])
        pages.append(r"\clearpage\pagestyle{bookbody}")
        directory = rf"\hyperref[directory-{index//11}]{{전체 목차}}\quad /\quad " if combined else ""
        for name, lessons in part.groups:
            for lesson_id, title, english_title, lesson in lessons:
                page = r"\quad 1 / 2" if "<!-- 다음 페이지 -->" in lesson else ""
                pages.append(rf"\clearpage\setnav{{{targets[lesson_id]}}}{{{part.number}}}{{{directory}}}")
                pages.append(rf"\lessonheading{{{lesson_id}}}{{{tex(title)}}}{{{tex(english_title)}}}{{{tex(name)}}}{{{page}}}")
                pages.append(format_lesson(part, lesson_id, title, lesson))
        reference_heading = "제조사 문서 및 참고자료"
        pages.extend([
            r"\clearpage\markboth{참고자료}{}",
            rf"\phantomsection\label{{{part.reference_id}}}",
            rf"\pdfbookmark[1]{{{reference_heading}}}{{{part.reference_id}}}",
            rf"\frontheading{{PART {part.number}}}{{{reference_heading}}}",
            part.references,
        ])
    if combined:
        pages.extend(indexes(parts))
    return "\n\n".join(pages) + "\n"


def conversion_context(settings):
    """Fingerprint the converter and installed fonts once per build."""
    digest = hashlib.sha256()
    digest.update(subprocess.check_output(["inkscape", "--version"], env=settings))
    digest.update(repr(SVG_OPTIONS).encode())
    fonts = subprocess.check_output(["fc-list", "--format=%{file}\\n"], text=True, env=settings)
    for name in sorted(set(fonts.splitlines())):
        digest.update(os.fsencode(name))
        with open(name, "rb") as font:
            for chunk in iter(lambda: font.read(1048576), b""):
                digest.update(chunk)
    return digest


SVG_OPTIONS = ("--export-text-to-path",)


def convert_svg(svg, target, settings, cache, context):
    digest = context.copy()
    digest.update(svg.read_bytes())
    stored = cache / (digest.hexdigest() + ".pdf") if cache else None
    if stored and stored.is_file():
        data = stored.read_bytes()
        if data.startswith(b"%PDF-") and data.rstrip().endswith(b"%%EOF"):
            target.write_bytes(data)
            return False
    result = subprocess.run(
        ["inkscape", str(svg), *SVG_OPTIONS, f"--export-filename={target}"],
        env=settings, capture_output=True, text=True,
    )
    if result.returncode or not target.is_file():
        raise RuntimeError(f"Inkscape could not convert {svg}:\n{result.stderr}")
    if stored:
        with NamedTemporaryFile(dir=cache, delete=False) as tmp:
            tmp.write(target.read_bytes())
        os.replace(tmp.name, stored)
    return True


def build(parts, output, cache=None):
    converted = total = 0
    if cache:
        cache.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(prefix="plc-manual-") as temp_dir:
        work = Path(temp_dir)
        (work / "manuscript.md").write_text(manuscript(parts), encoding="utf-8")
        settings = os.environ | {
            "XDG_CONFIG_HOME": str(work / "config"),
            "XDG_CACHE_HOME": str(work / "cache"),
        }
        context = conversion_context(settings) if cache else hashlib.sha256()
        for part in parts:
            # Convert only changed self-contained figures.
            figures = work / "figures" / f"{part.number:02d}"
            figures.mkdir(parents=True)
            for svg in sorted((part.directory / "figures").glob("*.svg")):
                target = figures / svg.with_suffix(".pdf").name
                total += 1
                converted += convert_svg(svg, target, settings, cache, context)
        print(f"SVG converted={converted} reused={total-converted}", flush=True)

        candidate = work / "manual.pdf"
        subprocess.run(
            [
                "pandoc", "manuscript.md", "--from=markdown-implicit_figures",
                f"--syntax-definition={MANUAL / 'layout/iecst.xml'}",
                f"--highlight-style={MANUAL / 'layout/iecst.theme'}",
                "--pdf-engine=xelatex", f"--include-in-header={MANUAL / 'layout/book.tex'}",
                "-V", "papersize=a4", "-V", "fontsize=11pt",
                "-V", "geometry:margin=22mm", "-V", "geometry:top=23mm", "-V", "geometry:bottom=21mm",
                "-V", "mainfont=Noto Sans CJK KR", "-V", "monofont=Noto Sans Mono CJK KR",
                "-V", "colorlinks=true", "-o", str(candidate),
            ],
            check=True, cwd=work, env=settings,
        )
        # The CJK font shares a glyph for nonbreaking and keyboard hyphens.
        # Preserve typography while allowing exact searches for PLC-xx-xxx IDs.
        import fitz
        with fitz.open(candidate) as document:
            for font in {f[0] for page in document for f in page.get_fonts()}:
                kind, ref = document.xref_get_key(font, "ToUnicode")
                if kind == "xref":
                    cmap = int(ref.split()[0])
                    data = document.xref_stream(cmap)
                    if b" <2011>" in data:
                        document.update_stream(cmap, data.replace(b" <2011>", b" <002D>"))
            output.write_bytes(document.tobytes(garbage=3, deflate=True))


def read_part(number):
    return Part.read(MANUAL / f"part-{number:02d}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    selection = parser.add_mutually_exclusive_group(required=True)
    selection.add_argument("--part", type=int)
    selection.add_argument("--combined", action="store_true", help="Include parts with a manuscript and standalone PDF.")
    parser.add_argument("--output", type=Path)
    parser.add_argument("--cache-dir", type=Path, default=MANUAL.parent / ".plc-cache")
    parser.add_argument("--no-cache", action="store_true")
    args = parser.parse_args()

    if args.combined:
        directories = sorted(
            path for path in MANUAL.glob("part-[0-9][0-9]")
            if (path / "README.md").is_file() and (path / f"{path.name}.pdf").is_file()
        )
        parts = [Part.read(directory) for directory in directories]
        if not parts:
            parser.error("No standalone part PDFs with manuscripts found.")
        output = MANUAL / "plc-programming-encyclopedia.pdf"
    else:
        part = read_part(args.part)
        parts = [part]
        output = part.directory / f"part-{part.number:02d}.pdf"
    build(parts, (args.output or output).resolve(), None if args.no_cache else args.cache_dir)


if __name__ == "__main__":
    main()
