"""Render named figures from a part's JSON specifications."""
import argparse
import json
from pathlib import Path
import re

from . import render_chart, render_ladder


def generate(source, output):
    specs = json.loads(source.read_text(encoding="utf-8"))
    output.mkdir(parents=True, exist_ok=True)
    for name, spec in specs.items():
        if not re.fullmatch("[a-z0-9-]+", name):
            raise ValueError(name)
        if name.startswith("ld-"):
            svg = render_ladder.render(name[3:], spec)
        else:
            svg = render_chart.render(**spec)
        path = output / (name + ".svg")
        if not path.exists() or path.read_text(encoding="utf-8") != svg:
            path.write_text(svg, encoding="utf-8")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    generate(args.source, args.output or args.source.parent / "figures")
