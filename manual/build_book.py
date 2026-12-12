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
        overview, sections = body.split("## 이 파트에서 배우는 것\n\n", 1)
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
            if match[1] == "LD 회로":
                return rf"\circuitheading{{{lesson_id}\quad {tex(title)}}}"
            return rf"\carryheading{{{lesson_id} \quad {tex(title)}}}{{{heading}}}"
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


def contents_page(part, groups, subtitle, ordinal, last):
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
        rf"\pdfbookmark[0]{{{subtitle}}}{{contents-{part.number}-{ordinal}}}",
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
    title = f"목차 · PART {part.number}" if combined else "목차"
    pages = []
    for index, groups in enumerate(chunks, 1):
        subtitle = f"{title} ({index}/{len(chunks)})" if len(chunks) > 1 else title
        pages.extend(contents_page(part, groups, subtitle, index, index == len(chunks)))
    return pages


def manuscript(parts):
    combined = len(parts) > 1
    suffix = "통합본" if combined else f"PART {parts[0].number}"
    pages = [
        rf"\hypersetup{{pdftitle={{PLC 프로그래밍 기술 백과사전 · {suffix}}}}}",
        r"\pagenumbering{roman}",
        r"\maincover",
        r"\pdfbookmark[0]{내용 안내}{guide}",
        r"\frontheading{읽기 전에}{내용 안내}",
    ]
    if combined:
        for part in parts:
            pages.extend([rf"\lessonlabel{{PART {part.number}. {tex(part.title)}}}", part.guide.split("\n\n", 1)[0]])
        pages.extend([
            r"\lessonlabel{예제의 범위}",
            "스캔 흐름과 논리식은 예제 모델에서 검토했다. 제조사 개발 도구에서의 컴파일과 실제 PLC 실행은 미실행이다. 제조사별 설정과 기기 동작은 해당 파트 끝의 참고자료에서 확인한다.",
        ])
    else:
        pages.extend([parts[0].guide, r"\lessonlabel{예제의 범위}", parts[0].overview])
    for part in parts:
        pages.extend(contents(part, combined))

    for index, part in enumerate(parts):
        english, strap, first_line = PART_META.get(part.number, ("", "", None))
        title = tex(part.title)
        cover_title = title
        if first_line:
            cover_title = title.replace(tex(first_line) + " ", tex(first_line) + r"\par ", 1)
        pages.append(rf"\partcover{{{part.number}}}{{{title}}}{{{tex(english)}}}{{{tex(strap)}}}{{{cover_title}}}")
        if index == 0:
            pages.append(r"\pagenumbering{arabic}")
        for name, lessons in part.groups:
            for lesson_id, title, english_title, lesson in lessons:
                pages.append(rf"\lessonheading{{{lesson_id}}}{{{tex(title)}}}{{{tex(english_title)}}}{{{tex(name)}}}")
                pages.append(format_lesson(part, lesson_id, title, lesson))
        reference_heading = "제조사 문서 및 참고자료"
        pages.extend([
            r"\clearpage\markboth{참고자료}{}",
            rf"\phantomsection\label{{{part.reference_id}}}"
            rf"\pdfbookmark[1]{{{reference_heading}}}{{{part.reference_id}}}",
            rf"\frontheading{{PART {part.number}}}{{{reference_heading}}}",
            part.references,
        ])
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
        output.write_bytes(candidate.read_bytes())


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
