"""The review gate refuses the round-3 attacks and passes the genuine card (needs uv and Playwright's Firefox)."""
import json
import shutil
import subprocess
import unittest
from pathlib import Path

PROBE = Path(__file__).resolve().parent / "review_gate_probe.py"
FIREFOX = Path.home() / ".cache/ms-playwright/firefox-1555/firefox/firefox"


@unittest.skipUnless(shutil.which("uv") and FIREFOX.exists(), "needs uv and Playwright's Firefox")
class ReviewGateTests(unittest.TestCase):
    def test_attacks_are_refused_and_the_genuine_card_passes(self):
        run = subprocess.run(["uv", "run", "--quiet", "--with", "playwright==1.63.0", "--with", "pillow", "--with", "numpy", "--with", "fonttools",
                              "python",
                              str(PROBE)], capture_output=True, text=True, timeout=900)
        self.assertEqual(run.returncode, 0, run.stderr[-2000:])
        results = json.loads(run.stdout.strip().splitlines()[-1])
        self.assertEqual(results.pop("genuine"), "passed")
        for name, outcome in results.items():
            with self.subTest(name):
                self.assertTrue(outcome.startswith("refused"), f"{name}: {outcome}")


if __name__ == "__main__":
    unittest.main()
