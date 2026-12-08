"""Needs Playwright: uv run --with playwright==1.63.0 python -m unittest discover -s .agents/skills/present-data/scripts
Set INSPECT_BROWSER=firefox where Chromium cannot start."""
import os, subprocess, sys, unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
BROWSER = os.environ.get("INSPECT_BROWSER", "chromium")
try:
    import playwright  # noqa: F401
    HAVE = True
except ImportError:
    HAVE = False


def run(name):
    return subprocess.run([sys.executable, str(HERE / "inspect_render.py"), str(HERE / "fixtures" / name), "--size", "400x300",
                           "--browser", BROWSER], capture_output=True, text=True)


@unittest.skipUnless(HAVE, "playwright not installed; run with uv run --with playwright==1.63.0")
class InspectRender(unittest.TestCase):
    def test_broken_page_fails_on_each_problem(self):
        r = run("broken.html")
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        for kind in ("text-on-mark", "text-overlap", "clipped", "contrast", "size"):
            self.assertIn(f"FAIL: {kind}", r.stdout, r.stderr)

    def test_clean_page_passes(self):
        r = run("clean.html")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertNotIn("FAIL", r.stdout)

    def test_stacked_rects_use_the_topmost_fill(self):
        r = run("stacked-rects.html")
        self.assertIn("lowest contrast 14.69:1", r.stdout, r.stderr)
        self.assertNotIn("FAIL: contrast", r.stdout)
        # the text still sits on filled shapes; the flag names the one it is read on
        self.assertIn('FAIL: text-on-mark: "1" sits on a rect (fill #FFE500, text inside it, over 1 more mark)', r.stdout, r.stderr)

    def test_stacked_rects_in_reverse_order_fail(self):
        r = run("stacked-rects-reversed.html")
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertIn('FAIL: contrast: "1" 1.16:1 < 3:1 (#111214 on #202124)', r.stdout, r.stderr)

    def test_z_index_beats_dom_order(self):
        r = run("z-index.html")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("lowest contrast 14.69:1", r.stdout, r.stderr)

    def test_same_colour_gradient_reads_as_solid(self):
        r = run("gradient-solid.html")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("lowest contrast 14.69:1", r.stdout, r.stderr)

    def test_mixed_gradient_fails_on_its_worst_stop(self):
        r = run("gradient-mixed.html")
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertIn('FAIL: contrast: "highlighted" 1.00:1 < 3:1 (#111214 on #111214)', r.stdout, r.stderr)

    def test_svg_gradient_fill_fails_on_its_worst_stop(self):
        r = run("gradient-svg.html")
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertIn('FAIL: contrast: "1" 1.16:1 < 3:1 (#111214 on #202124)', r.stdout, r.stderr)

    def test_partial_highlighter_counts_the_card_around_it(self):
        r = run("highlighter-partial.html")
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertIn('FAIL: contrast: "highlighted" 1.00:1 < 3:1', r.stdout, r.stderr)

    def test_low_contrast_on_a_solid_background_still_fails(self):
        r = run("solid-fail.html")
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertIn('FAIL: contrast: "grey on grey" 1.66:1 < 4.5:1 (#777777 on #555555)', r.stdout, r.stderr)

    def test_translucent_band_is_composited(self):
        r = run("translucent-band.html")
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertIn('FAIL: contrast: "1" 1.99:1 < 3:1 (#FFFFFF on #B8B8B9)', r.stdout, r.stderr)


if __name__ == "__main__":
    unittest.main()
