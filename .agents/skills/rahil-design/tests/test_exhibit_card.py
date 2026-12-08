"""kind "exhibit": rahil-design 4.0 research exhibits inside the weekly pack (rules, highlights, source safety)."""
import copy
import json
import os
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import exhibit_card  # noqa: E402
from card_rules import highlights, rule_errors  # noqa: E402
from cold_read_score import accented_texts  # noqa: E402
from review_record import source_errors  # noqa: E402

EXAMPLE = exhibit_card.PROOF_DESK / "examples" / "exhibits" / "001-strategy-eight-weeks.exhibit.json"


@unittest.skipUnless(EXAMPLE.exists(), "Proof Desk with its example exhibits is not installed")
class ExhibitCardTests(unittest.TestCase):
    def setUp(self):
        ex = json.loads(EXAMPLE.read_text())
        # Exhibit 001 printed "1,665 vs 1,551"; the next three weeks sum to 851 (round-7 F3). Use the corrected line.
        ex["params"]["compare"] = "1,665 vs 851 BTC"
        ex["derived"].append({"value": "851", "expr": "334 + 250 + 267"})
        self.spec = {"id": ex["id"], "kind": "exhibit", "title": ex["title"], "alt": "Exhibit 001: one filing.",
                     "source": ex["source"], "scale": [0, 500, 1000, 1500, 2000], "exhibit": ex}

    def test_a_valid_exhibit_passes_the_card_rules(self):
        self.assertEqual(rule_errors(self.spec), [])

    def test_exhibit_rules_replace_the_word_counts_and_still_bite(self):
        bad = copy.deepcopy(self.spec)
        bad["exhibit"]["hero"][0] = "52%"  # a number with no receipt
        self.assertTrue(any("exhibit R5" in e for e in rule_errors(bad)))
        bad = copy.deepcopy(self.spec)
        bad["title"] = "Something else"
        self.assertIn("the card title must equal the exhibit title", rule_errors(bad))
        bad = copy.deepcopy(self.spec)
        bad["alt"] = "x" * 1001
        self.assertTrue(any("alt text has 1001" in e for e in rule_errors(bad)))

    def test_one_accent_named_by_the_key(self):
        self.assertEqual(highlights(self.spec), (1, "nearly half"))
        self.assertEqual(accented_texts(self.spec), ["nearly half", "48%"])

    def test_source_safety_allows_inline_svg_but_nothing_else(self):
        html = exhibit_card.card_html(self.spec)
        self.assertNotIn("<script", html)  # static: the release gate reads the page text
        with tempfile.TemporaryDirectory() as d:
            path = Path(d) / "card.html"
            path.write_text(html)
            self.assertEqual(source_errors(path), [])
            for bad in ("<img src='x.png'>", "<script>1</script>", "<svg><image href='x.png'/></svg>", "<style>a{background:url(x.png)}</style>"):
                path.write_text(html.replace("</body>", bad + "</body>"))
                self.assertTrue(source_errors(path), bad)
            plain = "<html><body><svg></svg></body></html>"  # a non-exhibit card still may not use SVG
            path.write_text(plain)
            self.assertTrue(source_errors(path))


if __name__ == "__main__":
    unittest.main()
