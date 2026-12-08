"""Round-2 red-team system mutations (2026-10-26). Each must make `design_check.py system` fail.

Not covered: rolling back by deleting the newest CHANGELOG entry needs committed history (VERSION vs HEAD).
"""
import json, re, shutil, subprocess, sys, tempfile, unittest
from pathlib import Path
SRC = Path(__file__).resolve().parents[1]
V = (SRC/"VERSION").read_text().strip()
def sub(p, old, new):
    t = p.read_text(); assert old in t, (p, old); p.write_text(t.replace(old, new, 1))
def app(p, s): p.write_text(p.read_text() + s)
def tok(d, f):
    p = d/"assets/tokens.json"; t = json.loads(p.read_text()); f(t); p.write_text(json.dumps(t, indent=2))
def new_token(d):
    tok(d, lambda t: t["chart"].update({"series-4": {"$type": "color", "$value": "#FFF8C0"}}))
    sub(d/"DESIGN.md", '  chart-highlight-tint: "#FBEC6C"', '  chart-highlight-tint: "#FBEC6C"\n  chart-series-4: "#FFF8C0"')
def new_color(d):
    tok(d, lambda t: t["color"].update({"warning": {"$type": "color", "$value": "#2B2C2F"}}))
    sub(d/"DESIGN.md", '  success: "#B8E3BF"', '  success: "#B8E3BF"\n  warning: "#2B2C2F"')
def alpha(d):
    tok(d, lambda t: t["color"]["secondary"].update({"$value": "#B7B8B11A"}))
    sub(d/"DESIGN.md", 'secondary: "#B7B8B1"', 'secondary: "#B7B8B11A"')
def empty_media(d):
    p = d/"assets/components.css"; t = p.read_text()
    t = re.sub(r"@media \(prefers-contrast:more\)\{:root\{[^}]*\}\}", "@media (prefers-contrast:more){}", t)
    t = re.sub(r"@media \(forced-colors:active\)\{[^}]*\}\}?", "@media (forced-colors:active){}", t)
    p.write_text(t)
def rollback(d):
    prev = re.findall(r"^## (\d+\.\d+\.\d+)", (d/"CHANGELOG.md").read_text(), re.M)[1]
    c = (d/"CHANGELOG.md").read_text(); i = c.index(f"## {V}"); j = c.index(f"## {prev}")
    (d/"CHANGELOG.md").write_text(c[:i] + c[j:]); (d/"VERSION").write_text(prev + "\n")
    for f in [d/"DESIGN.md", d/"SKILL.md", d/".impeccable/design.json", d/"assets/style-guide.html", *(d/"references").glob("*.md")]:
        f.write_text(f.read_text().replace(V, prev))
M = {
 "new_chart_token_unchecked_contrast_cvd": new_token,
 "new_color_token_unchecked": new_color,
 "alpha_token_contrast_ignored": alpha,
 "css_text_in_border_colour": lambda d: app(d/"assets/components.css", "\n.notice{color:var(--color-border)}\n"),
 "css_rebind_ink_to_canvas": lambda d: app(d/"assets/components.css", "\n:root{--color-ink:var(--color-surface)}\n"),
 "css_calc_tiny_type": lambda d: app(d/"assets/components.css", "\n.status{font-size:calc(var(--type-label-size)*.4)}\n"),
 "css_rem_tiny_type": lambda d: app(d/"assets/components.css", "\n.status{font-size:.5rem}\n"),
 "css_custom_prop_named": lambda d: app(d/"assets/components.css", "\n:root{--accent2:crimson}.a{color:var(--accent2)}\n"),
 "css_multiline_font": lambda d: app(d/"assets/components.css", "\n.a{font-family:\n Papyrus}\n"),
 "empty_contrast_and_forced_blocks": empty_media,
 "dated_heading_by_date": lambda d: app(d/"references/design.md", "\n## Update (2026-10-26)\n"),
 "dated_heading_plain_version": lambda d: app(d/"references/design.md", "\n## Patch notes 3.5.1\n"),
 "contradicting_feed_prose": lambda d: app(d/"references/design.md", "\nOn dense charts, feed labels may drop to 10px.\n"),
 "version_v_prefix": lambda d: app(d/"SKILL.md", "\nCurrent: rahil-design v3.3.0 (version 3.3.0)\n"),
 "version_in_styleguide": lambda d: sub(d/"assets/style-guide.html", V, "3.3.0"),
 "version_in_examples": lambda d: app(d/"examples/rejected.md", "\nrahil-design@1.0.0\n"),
 "typography_role_swap": lambda d: sub(d/"DESIGN.md", 'body:\n    fontFamily: "Rahil Plex, IBM Plex Sans, sans-serif"', 'body:\n    fontFamily: "Rahil Display, Anton, sans-serif"'),
 "component_invisible_button": lambda d: sub(d/"DESIGN.md", 'textColor: "{colors.canvas}"', 'textColor: "{colors.accent}"'),
 "component_offtoken_hex": lambda d: sub(d/"DESIGN.md", 'padding: "32px"', 'padding: "7px"\n    backgroundColor2: "#FF0000"'),
 "dup_heading_design_vs_refs": lambda d: app(d/"DESIGN.md", "\n## Color\n"),
 "near_dup_heading_plural": lambda d: app(d/"references/formats.md", "\n## Feed sizes\n"),
 "lint_neutered": lambda d: sub(d/"scripts/design_lint.py", 'def lint_text(text, colors, fonts, font_files, radii, suffix=""):\n', 'def lint_text(text, colors, fonts, font_files, radii, suffix=""):\n    return []\n'),
}


class RoundTwoMutationTests(unittest.TestCase):
    def test_every_mutation_fails_through_the_checker(self):
        for name, mutate in M.items():
            with self.subTest(name), tempfile.TemporaryDirectory() as tmp:
                d = Path(tmp) / "b"
                shutil.copytree(SRC, d, ignore=shutil.ignore_patterns("__pycache__", "tests"))
                mutate(d)
                r = subprocess.run([sys.executable, str(d / "scripts/design_check.py"), "system"],
                                   capture_output=True, text=True)
                self.assertEqual(r.returncode, 1, r.stdout)
                self.assertIn("FAIL (", r.stdout)


if __name__ == "__main__":
    unittest.main()
