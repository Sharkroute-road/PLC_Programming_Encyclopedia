"""Compatibility entry point for rebuilding the standalone PART 1 PDF."""

import argparse
from pathlib import Path
import sys

sys.dont_write_bytecode = True

from build_book import build, read_part


if __name__ == "__main__":
    part = read_part(1)
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=part.directory / "part-01.pdf")
    build([part], parser.parse_args().output.resolve())
