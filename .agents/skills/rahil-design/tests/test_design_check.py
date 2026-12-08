import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

BUNDLE = Path(__file__).resolve().parents[1]


def system_errors(mutate):
    """Copy the bundle, apply one mutation and return the system check's output lines."""
    with tempfile.TemporaryDirectory() as tmp:
        copy = Path(tmp) / "bundle"
        shutil.copytree(BUNDLE, copy, ignore=shutil.ignore_patterns("__pycache__"))
        mutate(copy)
        result = subprocess.run([sys.executable, str(copy / "scripts/design_check.py"), "system"],
                                capture_output=True, text=True)
        return result.returncode, result.stdout


def replace(path, old, new):
    text = path.read_text()
    assert old in text, old
    path.write_text(text.replace(old, new, 1))


class SystemCheckTests(unittest.TestCase):
    def test_current_bundle_passes(self):
        code, out = system_errors(lambda b: None)
        self.assertEqual(code, 0, out)

    def test_each_kind_of_drift_fails(self):
        def contrast(b):
            p = b / "assets/tokens.json"
            t = json.loads(p.read_text())
            t["chart"]["series-3"]["$value"] = "#B0B0B0"
            p.write_text(json.dumps(t))
        def near_grey(b):
            p = b / "assets/tokens.json"
            t = json.loads(p.read_text())
            t["chart"]["series-2"]["$value"] = "#74767B"
            p.write_text(json.dumps(t))
        cases = {
            "deuteranopia: chart.series-2 vs chart.series-3": near_grey,
            "prefers-contrast:more": lambda b: replace(b / "assets/components.css", "@media (prefers-contrast:more)", "@media print"),
            "typography.body.fontSize": lambda b: replace(b / "DESIGN.md", 'fontSize: "18px"', 'fontSize: "17px"'),
            "colors.accent": lambda b: replace(b / "DESIGN.md", 'accent: "#FFE500"', 'accent: "#FFE501"'),
            "CHANGELOG top entry": lambda b: (b / "VERSION").write_text("9.9.9\n"),
            "hard-codes a radius": lambda b: replace(b / "assets/components.css", "var(--radius-control)", "8px"),
            "--type-headline-size": lambda b: replace(b / "assets/components.css", "var(--type-headline-size)", "52px"),
            "chart.series-3": contrast,
            "duplicated heading": lambda b: (b / "references/design.md").write_text(
                (b / "references/design.md").read_text() + "\n## Feed size\n"),
            "dated patch heading": lambda b: (b / "references/design.md").write_text(
                (b / "references/design.md").read_text() + "\n## Fix · 3.4.1\n"),
        }
        for expected, mutate in cases.items():
            with self.subTest(expected):
                code, out = system_errors(mutate)
                self.assertEqual(code, 1, out)
                self.assertIn(expected, out)


class LintAndFeedTests(unittest.TestCase):
    def run_check(self, *args):
        return subprocess.run([sys.executable, str(BUNDLE / "scripts/design_check.py"), *args],
                              capture_output=True, text=True)

    def test_lint_rejects_off_token_values_and_honours_exceptions(self):
        with tempfile.TemporaryDirectory() as tmp:
            bad, good = Path(tmp) / "bad.svg", Path(tmp) / "good.html"
            bad.write_text('<text font-family="Comic Sans MS" fill="#ff0000">x</text>\n<rect fill="rgba(0,0,0,.5)"/>')
            good.write_text('<a href="#abc">x</a><text font-family="Rahil Plex, sans-serif" fill="#ffe500">y</text>\n'
                            '<rect fill="#123456"/> <!-- design-lint: allow client logo colour -->')
            out = self.run_check("lint", str(bad)).stdout
            self.assertIn("colour #ff0000", out)
            self.assertIn("'Comic Sans MS'", out)
            self.assertIn("literal colour function rgba(", out)
            self.assertEqual(self.run_check("lint", str(good)).returncode, 0)

    def test_feed_scales_canvas_but_not_displayed_measurements(self):
        with tempfile.TemporaryDirectory() as tmp:
            canvas, displayed, unknown = (Path(tmp) / n for n in ("c.json", "d.json", "u.json"))
            canvas.write_text(json.dumps({"measured_by": "inspect_render", "sizes_checked": ["1200x675"],
                                          "min_label_px": 18, "point_px": 50}))
            displayed.write_text(json.dumps({"measurement_basis": "displayed-feed", "sizes_checked": ["390x390"],
                                             "min_label_px": 18.4, "point_px": 40.1}))
            unknown.write_text(json.dumps({"sizes_checked": ["390x390"], "min_label_px": 20, "point_px": 44}))
            self.assertIn("labels 4.9px < 18px", self.run_check("feed", str(canvas)).stdout)
            self.assertEqual(self.run_check("feed", str(displayed)).returncode, 0)
            self.assertIn("record measurement_basis", self.run_check("feed", str(unknown)).stdout)


if __name__ == "__main__":
    unittest.main()
