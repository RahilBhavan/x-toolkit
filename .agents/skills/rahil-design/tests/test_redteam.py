"""Regression tests from the 2026-10-26 independent red-team (docs/research/design-comparison-2026-10-26/).

Every file in tests/redteam/ once passed lint while drawing off-system colours or fonts; each must now fail.
"""
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

BUNDLE = Path(__file__).resolve().parents[1]
CHECK = BUNDLE / "scripts/design_check.py"
FIXTURES = BUNDLE / "tests/redteam"


def lint(path):
    return subprocess.run([sys.executable, str(CHECK), "lint", str(path)], capture_output=True, text=True)


class RedTeamLintTests(unittest.TestCase):
    def test_every_probe_fails(self):
        probes = sorted(FIXTURES.iterdir())
        self.assertGreaterEqual(len(probes), 40)
        for probe in probes:
            with self.subTest(probe.name):
                result = lint(probe)
                self.assertEqual(result.returncode, 1, f"{probe.name} passed lint:\n{probe.read_text()[:300]}")

    def test_marker_far_into_a_file_is_still_linted(self):
        with tempfile.TemporaryDirectory() as tmp:
            late = Path(tmp) / "late.css"
            late.write_text("/*" + "x" * 25000 + "*/\n.a{color:#ff0000}\n/* Rahil Plex */\n")
            self.assertEqual(lint(late).returncode, 1)

    def test_inherited_colours_are_allowed(self):
        with tempfile.TemporaryDirectory() as tmp:
            ok = Path(tmp) / "ok.css"
            ok.write_text(".a{color:transparent;border-color:currentColor;background:var(--color-canvas)}\n")
            self.assertEqual(lint(ok).returncode, 0, lint(ok).stdout)


class RedTeamHookTests(unittest.TestCase):
    GUARD = BUNDLE.parents[2] / "scripts/hooks/design_guard.py"

    def hook(self, path, tool="Write"):
        payload = json.dumps({"tool_name": tool, "tool_input": {"file_path": str(path)}})
        return subprocess.run([sys.executable, str(self.GUARD)], input=payload, capture_output=True, text=True)

    def test_hook_refuses_a_visual_with_no_design_owner(self):
        # Oct 27, 2026: a public plan page was built in a sibling repo's blue look and no check ran.
        with tempfile.TemporaryDirectory(dir=Path.home() / "scratch") as tmp:
            cases = (("plan.html", "<style>:root{--ink:#15202b;--accent:#1652f0}</style><h1>Plan</h1>", 2),
                     ("plan_page.py", 'CSS = "body{font-family:system-ui}"\nPAGE = "<html>"', 2),
                     ("owned.html", "<!-- design-owner: Orbit because private hub page --><style>a{color:#1652f0}</style>", 0),
                     ("owner_without_reason.html", "<!-- design-owner: Orbit --><style>a{}</style>", 2),
                     # round 7 (F12): only Orbit, rahil-design or a named client brand may own a visual
                     ("draft_owner.html", "<!-- design-owner: draft because quick preview --><style>a{color:#1652f0}</style>", 2),
                     ("client_owner.html", "<!-- design-owner: client:Strategy because their brand --><style>a{color:#1652f0}</style>", 0),
                     ("logic.py", "def total(rows):\n    return sum(rows)\n", 0))
            for name, body, code in cases:
                path = Path(tmp) / name
                path.write_text(body)
                with self.subTest(name):
                    result = self.hook(path)
                    self.assertEqual(result.returncode, code, result.stderr)
                    if code:
                        self.assertIn("no design owner", result.stderr)

    def test_hook_catches_anton_only_scss_and_test_folders_outside_the_bundle(self):
        with tempfile.TemporaryDirectory(dir=Path.home() / "scratch") as tmp:
            for name, body in (("a.css", ".a{font-family:Anton;color:red}"),
                               ("b.scss", ".a{color:hotpink} /* rahil-design */"),
                               ("tests/c.css", ".a{color:#ff0000} /* rahil-design */")):
                path = Path(tmp) / name
                path.parent.mkdir(exist_ok=True)
                path.write_text(body)
                with self.subTest(name):
                    self.assertEqual(self.hook(path).returncode, 2)


if __name__ == "__main__":
    unittest.main()
