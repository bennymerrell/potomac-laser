"""Tests for tools/build_framework.py. Run: python3 -m unittest tools/test_build_framework.py"""
import json
import re
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_framework as bf  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
FW = ROOT / "framework/gf2027"


class BuildFrameworkTests(unittest.TestCase):
    def setUp(self):
        self.data = json.loads(bf.SOURCE.read_text())
        self.css = bf.build(self.data)

    def test_committed_theme_is_current(self):
        self.assertEqual(bf.main(["--check"]), 0, "run tools/build_framework.py")

    def test_references_resolve_to_literals(self):
        self.assertIn("--color-cta: #1760ac;", self.css)
        self.assertIn("--color-cta-hover: #1d4159;", self.css)
        theme_body = self.css.split("@theme {", 1)[1].split("\n}", 1)[0]
        self.assertNotRegex(theme_body, r"\{[a-z0-9-]+\}")

    def test_retired_aliases_get_no_utility(self):
        theme = self.css.split(":root {")[0]
        for name in ("logo-teal", "logo-sky", "gf-blue", "gf-red", "brand-brightblue"):
            self.assertNotIn(f"--color-{name}:", theme)
        self.assertIn("--logo-teal:", self.css)  # still defined as a DS variable

    def test_reference_cycle_is_reported(self):
        with self.assertRaisesRegex(ValueError, "cycle"):
            bf.resolve({"a": "{b}", "b": "{a}"})

    def test_every_canvas_colour_has_a_token(self):
        canvas = (FW / "source/canvas-shared.css").read_text()
        tokens = set(re.findall(r"--color-[a-z0-9-]+:\s*(#[0-9a-f]{6})", self.css))
        missing = {h.lower() for h in re.findall(r"#[0-9A-Fa-f]{6}", canvas)} - tokens
        self.assertEqual(missing, set())

    def test_components_use_no_literal_hex(self):
        self.assertEqual(re.findall(r"#[0-9A-Fa-f]{3,6}\b", (FW / "components.css").read_text()), [])


if __name__ == "__main__":
    unittest.main()
