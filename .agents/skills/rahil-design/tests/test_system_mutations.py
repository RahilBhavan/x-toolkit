"""The red-team's 25 system-check mutations (2026-10-26). Each must make `design_check.py system` fail."""
import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SRC = Path(__file__).resolve().parents[1]
V = (SRC / "VERSION").read_text().strip()
RESULTS = {}


def run(name, mutate):
    with tempfile.TemporaryDirectory() as tmp:
        d = Path(tmp) / "bundle"
        shutil.copytree(SRC, d, ignore=shutil.ignore_patterns("__pycache__", "tests"))
        mutate(d)
        r = subprocess.run([sys.executable, str(d / "scripts/design_check.py"), "system"], capture_output=True, text=True)
        RESULTS[name] = (r.returncode, r.stdout)


def sub(p, old, new):
    t = p.read_text()
    assert old in t, (p, old)
    p.write_text(t.replace(old, new, 1))


def tok(d, f):
    p = d / "assets/tokens.json"
    t = json.loads(p.read_text())
    f(t)
    p.write_text(json.dumps(t))


class SystemMutationTests(unittest.TestCase):
    def test_every_mutation_fails_through_the_checker(self):
        run("design_chart_series_drift", lambda d: sub(d/"DESIGN.md", 'chart-series-2: "#45474C"', 'chart-series-2: "#FF0000"'))
        run("design_chart_highlight_drift", lambda d: sub(d/"DESIGN.md", 'chart-highlight: "#FFE500"', 'chart-highlight: "#00FF00"'))
        run("design_spacing_drift", lambda d: sub(d/"DESIGN.md", '"5": "24px"', '"5": "20px"'))
        run("design_rounded_flat_extra", lambda d: sub(d/"DESIGN.md", 'flat: "0"', 'flat: "3px"'))
        run("success_low_contrast", lambda d: tok(d, lambda t: t["color"]["success"].update({"$value": "#2A2B2E"})))
        run("error_on_canvas_low", lambda d: tok(d, lambda t: t["color"]["error"].update({"$value": "#3A3A3A"})) or sub(d/"DESIGN.md", 'error: "#FFB5B5"', 'error: "#3A3A3A"'))
        run("grid_invisible", lambda d: tok(d, lambda t: t["chart"]["grid"].update({"$value": "#F5F5EF"})) or sub(d/"DESIGN.md", 'chart-grid: "#C6C7BF"', 'chart-grid: "#F5F5EF"'))
        run("feed_floor_token_8px", lambda d: tok(d, lambda t: t["feed"]["label-floor"]["$value"].update({"value": 8})))
        run("css_unquoted_font", lambda d: (d/"assets/components.css").write_text((d/"assets/components.css").read_text()+'\n.x{font-family:Comic Sans MS}\n'))
        run("css_dquote_font", lambda d: (d/"assets/components.css").write_text((d/"assets/components.css").read_text()+'\n.x{font-family:"Comic Sans MS"}\n'))
        run("css_named_color", lambda d: (d/"assets/components.css").write_text((d/"assets/components.css").read_text()+'\n.x{color:hotpink;background:rgb(255,0,0)}\n'))
        run("css_shadow_typevar", lambda d: (d/"assets/components.css").write_text((d/"assets/components.css").read_text()+'\n:root{--type-body-size:11px}\n'))
        run("css_radius_rem", lambda d: (d/"assets/components.css").write_text((d/"assets/components.css").read_text()+'\n.x{border-radius:2rem}\n'))
        run("css_tiny_font_size", lambda d: (d/"assets/components.css").write_text((d/"assets/components.css").read_text()+'\n.x{font-size:9px}\n'))
        run("version_word_drift", lambda d: sub(d/"DESIGN.md", f'Rahil Bhavan Research public system {V}', 'Rahil Bhavan Research public system v3.3.0') )
        run("version_in_skillmd", lambda d: (d/"SKILL.md").write_text((d/"SKILL.md").read_text()+'\nCurrent: rahil-design@1.0.0\n'))
        run("version_in_formats", lambda d: (d/"references/formats.md").write_text((d/"references/formats.md").read_text()+'\nrahil-design@2.0.0 system 2.0.0\n'))
        run("version_backwards", lambda d: ((d/"VERSION").write_text("0.0.1\n"), sub(d/"CHANGELOG.md", f"## {V}", "## 0.0.1"), sub(d/"DESIGN.md",f"system {V}","system 0.0.1")))
        run("dated_heading_ascii", lambda d: (d/"references/design.md").write_text((d/"references/design.md").read_text()+"\n## Update (3.4.1)\n"))
        run("dup_heading_case", lambda d: (d/"references/design.md").write_text((d/"references/design.md").read_text()+"\n## feed size\n"))
        run("dup_across_files", lambda d: (d/"references/formats.md").write_text((d/"references/formats.md").read_text()+"\n## Feed size\n"))
        run("styleguide_offtoken", lambda d: (d/"assets/style-guide.html").write_text((d/"assets/style-guide.html").read_text()+'<p style="color:#FF0000;font-family:Papyrus">x</p>'))
        run("chart_theme_hardcode", lambda d: (d/"scripts/chart_theme.py").write_text((d/"scripts/chart_theme.py").read_text()+'\nSERIES = ["#1f77b4","#ff7f0e","#2ca02c"]\n'))
        run("success_low_both_files", lambda d: (tok(d, lambda t: t["color"]["success"].update({"$value": "#2A2B2E"})), sub(d/"DESIGN.md", 'success: "#B8E3BF"', 'success: "#2A2B2E"')))
        run("selection_low_both", lambda d: (tok(d, lambda t: t["color"]["selection"].update({"$value": "#151617"})), sub(d/"DESIGN.md", 'selection: "#FFE500"', 'selection: "#151617"')))
        self.assertEqual(len(RESULTS), 25)
        for name, (code, out) in RESULTS.items():
            with self.subTest(name):
                self.assertEqual(code, 1, out)
                self.assertIn("FAIL (", out)


if __name__ == "__main__":
    unittest.main()
