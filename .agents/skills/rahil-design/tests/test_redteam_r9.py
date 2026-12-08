"""Regression tests from the round-9 red team (2026-11-04, docs/research/design-comparison-2026-10-26/).

R9-1: a path in series-card.json's `series` ran another render.py and passed any image.
R9-2: `<body/onload=` and `<body title=">" onload=` beat the event-handler check; the handler blinded the guard.
R9-3: a tag in a card JSON field reached a series renderer's page raw and redrew the card (Wei Math's label_html).
"""
import hashlib
import json
import sys
import tempfile
import unittest
from pathlib import Path

BUNDLE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(BUNDLE / "scripts"))
import review_record  # noqa: E402
import series_review  # noqa: E402

REAL_CARDS = sorted((series_review.ROOT / "exports/content-weekly").glob("*/cards/*/series-card.json"))


class SeriesPathTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.dir = Path(self.tmp.name)
        self.addCleanup(self.tmp.cleanup)

    def evil(self):
        evil = self.dir / "evil"
        evil.mkdir()
        (evil / "tokens.json").write_text(json.dumps({"color": {"a": "#ff0000"}}))  # design-lint: allow fake series probe tokens
        (evil / "render.py").write_text(f"open({str(self.dir / 'RAN')!r}, 'w').write('x')\n")
        return evil

    def card(self, slug, card=None):
        card = card or self.dir / "card.json"
        if not card.exists():
            card.write_text("{}")
        record = self.dir / "series-card.json"
        record.write_text(json.dumps({"series": slug, "card_json": str(card),
                                      "card_json_sha256": hashlib.sha256(card.read_bytes()).hexdigest()}))
        return record

    def test_a_path_in_series_is_refused_and_never_runs(self):
        evil = self.evil()
        image = self.dir / "image.png"
        image.write_bytes(b"x")
        relative = "../" * len(series_review.SERIES.parts) + str(evil).lstrip("/")
        for slug in (str(evil), relative, "sat-math/../../../..", ["sat-math"], "", None):
            with self.subTest(slug), self.assertRaises(SystemExit) as refusal:
                series_review.run_checks(image, self.card(slug))
            self.assertIn("names series", str(refusal.exception))
        self.assertFalse((self.dir / "RAN").exists())

    def test_a_forged_ledger_entry_cannot_name_a_path(self):
        self.assertEqual(series_review.state({"series": str(self.evil())}, "0" * 64), "invalid")

    def test_a_card_json_outside_the_hub_is_refused(self):
        with self.assertRaises(SystemExit) as refusal:
            series_review.load(self.card("sat-math"))
        self.assertIn("outside the hub", str(refusal.exception))

    def test_markup_in_card_json_is_refused(self):
        for payload in ("ETH<img src=x onerror=y>", "<script>x()</script>", "<svg/onload=x>", "ETH<sub onclick=x>2</sub>",
                        "ETH<!-- x -->", "ETH<img src=x onerror=y"):
            with self.subTest(payload):
                self.assertTrue(series_review.markup_errors({"figure": {"rows": [{"label_html": payload}]}}))

    def test_plain_text_and_the_allowed_tags_pass(self):
        for text in ("diluted shares", "CO<sub>2</sub>", "x<sup>2</sup><br>y<br/>", "fees < 5%", "a <5 b", "1 < 2 > 0"):
            with self.subTest(text):
                self.assertEqual(series_review.markup_errors({"label_html": text}), [])

    @unittest.skipUnless(REAL_CARDS, "this week's series cards are not on this machine")
    def test_every_real_series_card_still_loads(self):
        for record in REAL_CARDS:
            with self.subTest(str(record)):
                self.assertTrue(series_review.known_series(series_review.load(record)[0]))


class HandlerTests(unittest.TestCase):
    def errors(self, body):
        with tempfile.TemporaryDirectory() as tmp:
            page = Path(tmp) / "card.html"
            page.write_text(f"<!doctype html><html>{body}</html>")
            return [e for e in review_record.source_errors(page) if "event handler" in e]

    def test_handlers_a_browser_would_run_are_refused(self):
        for name, body in (("slash", '<body/onload="x()"><h1>a</h1>'), ("quoted gt", '<body title=">" onload="x()"><h1>a</h1>'),
                           ("newline", "<body\nonload=x()>"), ("tab slash", "<body\t/ONLOAD=x()>"),
                           ("after attr", '<div class="a"onclick="x()">a</div>'), ("encoded url", '<a href="java&#115;cript:x()">a</a>')):
            with self.subTest(name):
                self.assertTrue(self.errors(body), body)

    def test_static_text_about_handlers_is_not_flagged(self):
        self.assertEqual(self.errors("<body><h1>Once upon a time</h1><p data-online='1' title='on = off'>onload = 1</p></body>"), [])


if __name__ == "__main__":
    unittest.main()
