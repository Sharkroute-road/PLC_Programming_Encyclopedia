import hashlib
import json
from itertools import product
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
from xml.etree import ElementTree as ET

from manual.build_book import Part, convert_svg
from tools.create_part import draft
from tools.figures import generate
from tools.render_ladder import render
from tools.render_chart import render as chart
from tools.validate import source_checks, svg_warnings

ROOT = Path(__file__).resolve().parents[1]


class Workflow(unittest.TestCase):
    def test_comparison_contacts(self):
        for op in ("=", "<>", "<", "<=", ">", ">="):
            with self.subTest(operator=op):
                diagram = render("001", [{"pre": [f"{op}Votes M"], "coil": "Pass"}])
                labels = list(ET.fromstring(diagram).itertext())
                self.assertIn("Votes", labels)
                self.assertIn(f"{op} M", labels)

    def test_template(self):
        with tempfile.TemporaryDirectory() as path:
            folder = Path(path) / "part-12"
            folder.mkdir()
            book = (ROOT / "Runbook.md").read_text()
            (folder / "README.md").write_text(draft(12, book))
            part = Part.read(folder)
            self.assertEqual(sum(len(g) for _, g in part.groups), book.count("`PLC-12-"))
            with self.assertRaises(ValueError):
                draft(99, book)

    def test_figures(self):
        with tempfile.TemporaryDirectory() as path:
            source = ROOT / "tests/figures.json"
            names = ["ld-001.svg", "scan.svg", "timing.svg"]
            generate(source, Path(path))
            before = [(Path(path) / name).read_bytes() for name in names]
            for data in before:
                self.assertEqual(list(svg_warnings(ET.fromstring(data), "")), [])
            generate(source, Path(path))
            self.assertEqual(before, [(Path(path) / name).read_bytes() for name in names])
        with self.assertRaises(ValueError):
            chart("timing", "test", [1, 2], [["test", [1]]])
        xml = render("002", [{"pre": ["LongVariableNameForSensorInput", "SecondInput"],
                              "coil": "VeryLongOutputName"}])
        self.assertEqual(list(svg_warnings(ET.fromstring(xml), "")), [])

    def test_warnings(self):
        svg = ET.fromstring('<svg><text x="10" font-size="14">Motor</text>'
                            '<text x="11" font-size="14">Fault</text></svg>')
        warnings = list(svg_warnings(svg, "Motor := Alarm;"))
        self.assertEqual(len(warnings), 2)
        self.assertIn("Fault", warnings[-1])
        errors = list(source_checks(12, "PLC-12-001", "", ROOT))
        self.assertEqual(len(errors), 2)

    def test_self_hold(self):
        # Compare the fixture's LD paths to the PLC-02-001 ST reference formula.
        rung = json.loads((ROOT / "tests/figures.json").read_text())["ld-001"][0]
        for stop_ok, start, previous in product([False, True], repeat=3):
            state = {"StopOK": stop_ok, "StartPB": start, "RunCmd": previous}
            power = all(state[v] for v in rung["pre"])
            result = power and any(all(state[v] for v in row) for row in rung["branches"])
            self.assertEqual(result, stop_ok and (start or previous))

    def test_cache(self):
        with tempfile.TemporaryDirectory() as path:
            root = Path(path)
            svg, target = root / "in.svg", root / "out.pdf"
            def convert(*args, **kwargs):
                target.write_bytes(b"%PDF-1.4\n%%EOF")
                return type("Success", (), {"returncode": 0})
            def run(context=b"fonts"):
                return convert_svg(svg, target, {}, root, hashlib.sha256(context))
            with patch("manual.build_book.subprocess.run", side_effect=convert):
                svg.write_text("<svg/>")
                self.assertTrue(run())
                self.assertFalse(run())
                svg.write_text("<svg> </svg>")
                self.assertTrue(run())
                self.assertTrue(run(b"other fonts"))
                self.assertTrue(convert_svg(svg, target, {}, None, hashlib.sha256()))
