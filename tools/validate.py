"""Check standalone PLC source and PDF. Exit 1 for errors, optionally warnings."""
import argparse
from collections import Counter
from pathlib import Path
import re
import sys
from xml.etree import ElementTree as ET

import fitz

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from manual.build_book import read_part


def svg_warnings(svg, code):
    boxes = []
    variables = Counter()
    for label in svg.findall(".//{*}text"):
        value = "".join(label.itertext()).strip()
        if re.fullmatch(r"[A-Za-z_]\w*", value) and not re.fullmatch(
                r"N\d+|EN|ENO|IN|OUT|CLK|PT|ET|Q|CU|CV|PV|R|S|ADD|SUB|DIV|MUL|MOVE|TON|CTU", value):
            variables[value] += 1
        elif pin := re.fullmatch(r"\w+ = ([A-Za-z_]\w*)", value):
            if pin[1] != "rung":
                variables[pin[1]] += 1
        if "font-size" not in label.attrib or "transform" in label.attrib:
            continue
        size = float(label.get("font-size").removesuffix("px"))
        x, y = float(label.get("x", 0)), float(label.get("y", 0))
        width = size * sum(.51 if c.isascii() else .93 for c in value)
        x -= width * {"middle": .5, "end": 1}.get(label.get("text-anchor"), 0)
        for left, right, baseline, old in boxes:
            if abs(y-baseline) < size*.75 and min(x+width, right)-max(x, left) > 3:
                yield f"SVG overlap? {old} / {value}"
        boxes.append((x, x+width, y, value))
    if code:
        # Repeated labels often connect LD-only intermediate coils.
        tokens = set(re.findall(r"\w+", code.casefold()))
        missing = {name for name, count in variables.items()
                   if count == 1 and name.casefold() not in tokens}
        if missing:
            yield "LD/ST names? " + ", ".join(sorted(missing))


def source_checks(number, key, body, directory):
    blocks = re.findall(r"^```iecst\n(.*?)^```", body, re.M | re.S)
    code = "\n".join(blocks)
    figures = re.findall(r"!\[[^\n]*?\]\(([^)]+)\)", body)
    expected = f"figures/ld-{key[-3:]}.svg"
    if number != 1 or key.endswith(("001", "006")):
        if expected not in figures:
            yield "ERROR", "LD missing or wrong ID"
    if number != 1 or key.endswith(("001", "010", "030")):
        if not re.sub(r"\(\*.*?\*\)", "", code, flags=re.S).strip():
            yield "ERROR", "ST missing"
    for filename in figures:
        try:
            svg = ET.parse(directory / filename).getroot()
            if not svg.tag.endswith("svg"):
                raise ValueError("SVG required")
            for message in svg_warnings(svg, code if filename == expected else ""):
                yield "WARN", message
        except (OSError, ValueError, ET.ParseError) as exc:
            yield "ERROR", f"{filename} {exc}"


def compact(value):
    return re.sub(r"\s+", "", value.replace("‑", "-").replace("\xad", ""))


def pdf_checks(doc, lessons):
    toc = [page-1 for level, _, page in doc.get_toc() if level == 2]
    if len(toc) != len(lessons)+1 or not all(0 <= i < len(doc) for i in toc):
        yield "ERROR", "PDF bookmark count or page"
        return
    entries = [(link.get("page"), p.number) for p in doc[:toc[0]] for link in p.get_links()]
    directory = dict(entries)
    if [target for target, _ in entries] != toc:
        yield "ERROR", "PDF contents links"
    for (key, _, _, body), start, end in zip(lessons, toc, toc[1:]):
        label = f"{key} p.{start+1}"
        if end-start not in (1, 2) or key not in doc[start].get_text().replace("‑", "-"):
            yield "ERROR", f"{label} ID or page count ({end-start})"
            continue
        pages = [compact(doc[i].get_text()) for i in range(start, end)]
        for block in re.findall(r"^```iecst\n(.*?)^```", body, re.M | re.S):
            lines = [compact(line) for line in block.splitlines() if line.strip()]
            if any(not any(line in page for page in pages) for line in lines):
                yield "ERROR", f"{label} ST text missing"
            elif not any(all(line in page for line in lines) for page in pages):
                yield "WARN", f"{key} p.{end} ST split"
        for i in range(start, end):
            page = doc[i]
            if directory.get(start) not in [link.get("page") for link in page.get_links()]:
                yield "ERROR", f"{key} p.{i+1} missing return link to contents"
            if not page.search_for(key):
                yield "ERROR", f"{key} p.{i+1} unsearchable ID"
            if end-start == 2 and f"{i-start+1} / 2" not in page.get_text():
                yield "ERROR", f"{key} p.{i+1} continuation label"
            if any(w[0] < 0 or w[2] > page.rect.width or w[3] > page.rect.height
                   for w in page.get_text("words")):
                yield "ERROR", f"{key} p.{i+1} outside page"
            if any(s["bbox"][2] > page.rect.width-54 for b in page.get_text("dict")["blocks"]
                   for line in b.get("lines", []) for s in line["spans"] if "Mono" in s["font"]):
                yield "WARN", f"{key} p.{i+1} ST margin"


def check(part, pdf):
    lessons = [item for _, group in part.groups for item in group]
    if "TODO" in (part.directory / "README.md").read_text(encoding="utf-8"):
        yield "ERROR", "unfinished TODO"
    for key, _, _, body in lessons:
        for level, message in source_checks(part.number, key, body, part.directory):
            yield level, f"{key} {message}"
    if pdf:
        with fitz.open(pdf) as doc:
            yield from pdf_checks(doc, lessons)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--part", type=int, required=True)
    parser.add_argument("--strict", action="store_true")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--pdf", type=Path)
    mode.add_argument("--source-only", action="store_true")
    args = parser.parse_args()
    try:
        part = read_part(args.part)
        pdf = args.pdf or part.directory / f"part-{args.part:02}.pdf"
        issues = list(check(part, None if args.source_only else pdf))
    except (ValueError, OSError, RuntimeError, fitz.FileDataError) as exc:
        parser.exit(1, f"ERROR {exc}\n")
    errors = sum(level == "ERROR" for level, _ in issues)
    for level, message in issues:
        print(level, message)
    print(f"PART {part.number} lessons={sum(len(g) for _, g in part.groups)} "
          f"errors={errors} warnings={len(issues)-errors}")
    return int(bool(errors or (args.strict and issues)))


if __name__ == "__main__":
    sys.exit(main())
