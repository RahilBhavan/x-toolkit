"""Exhibits meet the feed floors at the gate (2026-10-28, round-7 item 2).

The gate measures an exhibit on its 1080 canvas, so the 4.0 square exhibit (labels about 5px in a 326px feed) is
refused and the phone variant (Proof Desk `phone_card_html`, design review pending) clears the floors.
"""
import json
import shutil
import subprocess
import sys
import unittest
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parents[1] / "scripts"
sys.path.insert(0, str(SCRIPTS))
import exhibit_card  # noqa: E402

EXAMPLE = exhibit_card.PROOF_DESK / "examples" / "exhibits" / "001-strategy-eight-weeks.exhibit.json"
PROBE = r"""
import argparse, json, sys, tempfile
from pathlib import Path
sys.path.insert(0, sys.argv[1])
import exhibit_card, review_record
raw = json.loads(Path(sys.argv[2]).read_text())
cards = {"square": exhibit_card.card_html({"exhibit": raw})}
if hasattr(exhibit_card.hubcard(), "phone_card_html"):
    cards["phone"] = exhibit_card.hubcard().phone_card_html(raw)
out = {}
for name, html in cards.items():
    with tempfile.TemporaryDirectory() as tmp:
        review_record.LEDGER = Path(tmp) / "ledger"
        page, png = Path(tmp) / "card.html", Path(tmp) / "card.png"
        page.write_text(html)
        exhibit_card.render(page, png)
        args = argparse.Namespace(file=str(png), status="passed", reviewer="test", feed="probe", source=str(page),
                                  checks="", note="test, not a review", brief=None)
        try:
            review_record.record(args)
            out[name] = "passed"
        except SystemExit as refusal:
            out[name] = f"refused: {refusal}"
print(json.dumps(out))
"""


@unittest.skipUnless(EXAMPLE.exists() and shutil.which("uv") and exhibit_card.FIREFOX.exists(),
                     "needs Proof Desk, uv and Playwright's Firefox")
class PhoneFloorTests(unittest.TestCase):
    def test_square_is_refused_at_feed_size_and_phone_passes(self):
        run = subprocess.run(["uv", "run", "--quiet", "--with", "playwright==1.63.0", "--with", "pillow", "--with", "numpy",
                              "--with", "fonttools", "python", "-c", PROBE, str(SCRIPTS), str(EXAMPLE)],
                             capture_output=True, text=True, timeout=900)
        self.assertEqual(run.returncode, 0, run.stderr[-2000:])
        out = json.loads(run.stdout.strip().splitlines()[-1])
        self.assertIn("at feed size", out["square"])
        if "phone" in out:  # Proof Desk with the phone variant (branch design/round7-phone-scale)
            self.assertEqual(out["phone"], "passed")


if __name__ == "__main__":
    unittest.main()
