"""Regression tests from the round-7 red team (2026-10-28, docs/research/design-comparison-2026-10-26/).

F1: a card marked data-exhibit skipped every 3.10 hidden-text check at the review gate.
F4: a signed number passed the receipt rule against data of the opposite sign.
F7: lint refused genuine 4.0 exhibits (class='c' read as a colour; 'Plex Mono' not a known family).
"""
import argparse
import copy
import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

BUNDLE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(BUNDLE / "scripts"))
import exhibit_card  # noqa: E402
from card_rules import rule_errors  # noqa: E402

EXAMPLE = exhibit_card.PROOF_DESK / "examples" / "exhibits" / "001-strategy-eight-weeks.exhibit.json"
CHECK = BUNDLE / "scripts/design_check.py"


def lint_text(text, suffix):
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp) / f"probe{suffix}"
        path.write_text(text)
        return subprocess.run([sys.executable, str(CHECK), "lint", str(path)], capture_output=True, text=True)


@unittest.skipUnless(EXAMPLE.exists(), "Proof Desk with its example exhibits is not installed")
class ExhibitSignTests(unittest.TestCase):
    def setUp(self):
        ex = json.loads(EXAMPLE.read_text())
        # Exhibit 001 printed "1,665 vs 1,551"; the next three weeks sum to 851 (round-7 F3). Use the corrected line.
        ex["params"]["compare"] = "1,665 vs 851 BTC"
        ex["derived"].append({"value": "851", "expr": "334 + 250 + 267"})
        self.spec = {"id": ex["id"], "kind": "exhibit", "title": ex["title"], "alt": "Exhibit 001: one filing.",
                     "source": ex["source"], "scale": [0, 500, 1000, 1500, 2000], "exhibit": ex}

    def test_a_sign_flipped_hero_is_refused(self):
        self.assertEqual(rule_errors(self.spec), [])
        for hero in ("-48%", "−48%"):
            bad = copy.deepcopy(self.spec)
            bad["exhibit"]["hero"][0] = hero
            with self.subTest(hero):
                self.assertTrue(any("same sign" in e for e in rule_errors(bad)), rule_errors(bad))

    def test_a_signed_number_with_a_signed_receipt_passes(self):
        good = copy.deepcopy(self.spec)
        good["exhibit"]["hero"][0] = "−48%"
        good["exhibit"]["derived"][0] = {"value": "−48%", "expr": "-100 * 1665 / 3466", "digits": 0}
        self.assertFalse(any("same sign" in e for e in rule_errors(good)), rule_errors(good))

    def test_receipts_come_from_data_not_from_typed_text(self):
        cases = {  # round-7 F3, F5, F6: each passed R5 before
            "circular compare": lambda ex: ex["params"].update(compare="1,665 vs 9,999 BTC"),
            "title borrows the compare": lambda ex: (ex["params"].update(compare="vs 9,999 BTC"),
                                                     ex.update(title="One filing carried 9,999 BTC", key="9,999 BTC")),
            "year-shaped number": lambda ex: ex.update(title="One filing carried 2048 BTC", key="2048 BTC"),
            "hero is not the finding": lambda ex: ex["hero"].__setitem__(0, "950"),
            "hero is a list length": lambda ex: ex["hero"].__setitem__(0, "8"),
        }
        for name, mutate in cases.items():
            bad = copy.deepcopy(self.spec)
            mutate(bad["exhibit"])
            bad["title"] = bad["exhibit"]["title"]
            with self.subTest(name):
                self.assertTrue(any(r in e for e in rule_errors(bad) for r in ("exhibit R5", "exhibit R4")), rule_errors(bad))

    def test_a_year_in_the_title_is_still_a_year(self):
        ok = copy.deepcopy(self.spec)
        ok["exhibit"]["title"] = ok["title"] = "In 2026 one filing carried nearly half the bitcoin buying"
        self.assertEqual(rule_errors(ok), [])

    def test_a_character_archivo_cannot_draw_is_refused_from_the_spec(self):
        bad = copy.deepcopy(self.spec)
        bad["exhibit"]["hero"][1] = "of 3,466 \u20bf, in the Sep 28 filing"
        self.assertTrue(any("cannot draw" in e for e in rule_errors(bad)), rule_errors(bad))

    def test_a_genuine_exhibit_card_passes_lint(self):
        html = exhibit_card.card_html({"exhibit": json.loads(EXAMPLE.read_text())})
        result = lint_text(html, ".html")
        self.assertEqual(result.returncode, 0, result.stdout)


class LintR7Tests(unittest.TestCase):
    def test_class_c_after_a_token_colour_is_not_a_colour(self):
        ok = "<div class='c' style=\"color:#F5F5EF;font-family:'Plex Mono'\">x</div><p class='c'>y</p>\n"
        self.assertEqual(lint_text(ok, ".html").returncode, 0, lint_text(ok, ".html").stdout)

    def test_colour_keys_still_bite(self):
        for text, suffix in (("plt.plot(x, c='red'); y = 1\n", ".py"), ("ax.bar(x, color='tomato')\n", ".py"),  # design-lint: allow lint probe strings
                             (".a{color:red}\n", ".css"), ("<p style='font-family:Papyrus'>x</p>\n", ".html")):  # design-lint: allow lint probe strings
            with self.subTest(text):
                self.assertEqual(lint_text(text, suffix).returncode, 1)


@unittest.skipUnless(EXAMPLE.exists() and shutil.which("uv") and exhibit_card.FIREFOX.exists(),
                     "needs Proof Desk, uv and Playwright's Firefox")
class ExhibitGuardTests(unittest.TestCase):
    def test_attacks_are_flagged_and_the_genuine_exhibit_is_clean(self):
        run = subprocess.run(["uv", "run", "--quiet", "--with", "playwright==1.63.0", "--with", "fonttools", "python",
                              str(BUNDLE / "tests/exhibit_guard_probe.py")], capture_output=True, text=True, timeout=900)
        self.assertEqual(run.returncode, 0, run.stderr[-2000:])
        results = json.loads(run.stdout.strip().splitlines()[-1])
        self.assertEqual(results.pop("genuine"), [])
        for name, problems in results.items():
            with self.subTest(name):
                self.assertTrue(problems and problems != ["probe anchor missing"], f"{name}: {problems}")



LEGACY_CARD = BUNDLE.parents[2] / "exports/content-weekly/2026-10-26/design-r5/cards/wed28-am-mev.html"


@unittest.skipUnless(LEGACY_CARD.exists(), "the released 3.x card is not on this machine")
class AntonLegacyTests(unittest.TestCase):
    def test_only_frozen_3x_sources_may_use_anton(self):
        import review_record
        self.assertTrue(review_record.uses_anton(LEGACY_CARD))
        self.assertIn(review_record.digest(LEGACY_CARD), review_record.legacy_sources())
        with tempfile.TemporaryDirectory() as tmp:
            new = Path(tmp) / "new.html"
            new.write_text(LEGACY_CARD.read_text().replace("</h1>", " again</h1>", 1))
            png = Path(tmp) / "new.png"
            png.write_bytes(b"")
            args = argparse.Namespace(file=str(png), status="passed", reviewer="test", feed="probe", source=str(new),
                                      checks="", note="test, not a review", brief=None)
            with self.assertRaises(SystemExit) as refusal:
                review_record.run_checks(args)
            self.assertIn("retired 3.x face", str(refusal.exception))


class ScriptFreeSourceTests(unittest.TestCase):
    """Round 8 (N1/N2): a body onload handler ran script in the gate's browser and blinded the guard."""

    def test_event_handlers_and_javascript_urls_are_refused(self):
        import review_record
        for name, body in (("onload", "<body onload=\"x()\"><h1>a</h1>"), ("svg", "<svg onbegin='x()'></svg>"),
                           ("url", "<a href='javascript:x()'>a</a>"), ("upper", "<BODY ONLOAD=x()>")):
            with self.subTest(name), tempfile.TemporaryDirectory() as tmp:
                page = Path(tmp) / "card.html"
                page.write_text(f"<!doctype html><html>{body}</html>")
                self.assertTrue(any("event handler" in e for e in review_record.source_errors(page)))

    def test_a_static_card_is_not_flagged(self):
        import review_record
        with tempfile.TemporaryDirectory() as tmp:
            page = Path(tmp) / "card.html"
            page.write_text("<!doctype html><html><body><h1>Once upon a time</h1><p data-online='1'>on = off</p></body></html>")
            self.assertFalse(any("event handler" in e for e in review_record.source_errors(page)))


if __name__ == "__main__":
    unittest.main()
