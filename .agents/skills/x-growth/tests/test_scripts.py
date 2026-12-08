import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SKILL = Path(__file__).resolve().parent.parent
FIXTURES = SKILL / "tests" / "fixtures"
sys.path.insert(0, str(SKILL / "scripts"))

import check_weights  # noqa: E402
import metrics  # noqa: E402
import preflight  # noqa: E402


def run(script, *args):
    return subprocess.run([sys.executable, "-I", str(SKILL / "scripts" / script), *args],
                          capture_output=True, text=True)


class PreflightTests(unittest.TestCase):
    def levels(self, posts, **kw):
        return [(f.level, f.message) for f in preflight.check(posts, **kw).findings]

    def test_clean_thread_passes(self):
        posts = ["Week ending Oct 11: STRC closed at $99.65; the rotation adds net sats per share below $119.07.",
                 "Filing: https://www.sec.gov/example"]
        self.assertEqual(self.levels(posts), [])

    def test_framing_words_fail(self):
        for text in ["STRC looks cheap at 99", "MSTR is undervalued", "Bullish on ETH per share",
                     "STRC will hit 110 by Friday", "Net mNAV 1.2 — a clear case"]:
            report = preflight.check([text])
            self.assertTrue(report.failed, text)

    def test_buyback_is_not_a_banned_word(self):
        self.assertFalse(preflight.check(["Strategy bought back 1,932,145 STRC in the buyback, Oct 12."]).failed)

    def test_bait_and_placeholders_fail(self):
        self.assertTrue(preflight.check(["RT if you track 8-Ks. 3 filings this week"]).failed)
        self.assertTrue(preflight.check(["STRC break-even is [NEEDS SOURCE] this week"]).failed)

    def test_length_counts_links_as_23(self):
        url = "https://example.com/" + "a" * 200
        self.assertEqual(preflight.weighted_length("x " + url), 2 + 23)
        long = "1" * 281
        self.assertTrue(preflight.check([long]).failed)
        self.assertFalse(preflight.check([long], premium=True).failed)

    def test_root_link_and_no_number_warn(self):
        msgs = [m for lvl, m in self.levels(["Built a tool https://x.example"]) if lvl == "WARN"]
        self.assertTrue(any("link in the first post" in m for m in msgs))
        self.assertTrue(any("no number" in m for m in msgs))
        msgs = [m for _, m in self.levels(["Tool, 3 firms https://x.example"], allow_root_link=True)]
        self.assertFalse(any("link in the first post" in m for m in msgs))

    def test_reads_package_and_separated_text(self):
        with tempfile.TemporaryDirectory() as d:
            pkg = Path(d) / "package.json"
            pkg.write_text(json.dumps({"posts": ["A 1", "B https://e.example"]}))
            self.assertEqual(preflight.load_posts(str(pkg), None), ["A 1", "B https://e.example"])
            txt = Path(d) / "draft.txt"
            txt.write_text("First 1\n---\nSecond\n")
            self.assertEqual(preflight.load_posts(str(txt), None), ["First 1", "Second"])

    def test_generic_phrasing_warns_but_token_unlock_does_not(self):
        msgs = self.levels(["STRC closed at $99.65 on Oct 11. Let that sink in."])
        self.assertIn("WARN", [lvl for lvl, _ in msgs])
        self.assertFalse(preflight.check(["STRC closed at $99.65. Thoughts?"]).failed)
        self.assertEqual(self.levels(["The token unlock on Oct 11 was 3% of supply."]), [])

    def test_cli_exit_codes(self):
        self.assertEqual(run("preflight.py", "--text", "STRC closed at $99.65 on Oct 11.").returncode, 0)
        self.assertEqual(run("preflight.py", "--text", "MSTR is cheap").returncode, 1)


class MetricsTests(unittest.TestCase):
    def test_aliases_duplicates_and_replies(self):
        smap = json.loads((FIXTURES / "series-map.json").read_text())
        posts, notes = metrics.load([str(FIXTURES / "synthetic-export.csv")], smap)
        self.assertEqual(len(posts), 4)  # duplicate row 1001 dropped
        self.assertEqual(notes, [])
        reply = [p for p in posts if p.is_reply]
        self.assertEqual(len(reply), 1)
        first = next(p for p in posts if p.id == "1001")
        self.assertEqual(first.series, "Sats per Share")
        self.assertAlmostEqual(first.per_k("follows"), 2.5)

    def test_old_header_names_map(self):
        with tempfile.TemporaryDirectory() as d:
            f = Path(d) / "old.csv"
            f.write_text("Tweet id,time,Tweet text,impressions,retweets,user profile clicks\n"
                         "9,2026-10-01 18:00 +0000,hello 1,100,2,5\n")
            posts, notes = metrics.load([str(f)], {})
            self.assertEqual(posts[0].m["reposts"], 2)
            self.assertEqual(posts[0].m["profile_visits"], 5)
            self.assertTrue(any("follows" in n for n in notes))

    def test_young_posts_not_judged(self):
        out = run("metrics.py", str(FIXTURES / "synthetic-export.csv"), "--as-of", "2026-10-17")
        self.assertEqual(out.returncode, 0)
        self.assertIn("under 48 h, not judged", out.stdout)

    def baseline_csv(self, d):
        # Seven posts three days apart; the last two are package posts with an Origin column.
        rows = ["Post id,Date,Post text,Impressions,Origin"]
        for i, imp in enumerate([100, 200, 300, 400, 500, 1200, 150]):
            origin = "package" if i >= 5 else "own"
            rows.append(f"{i},2026-10-{1 + 3 * i:02d},Post {i} 1,{imp},{origin}")
        f = Path(d) / "base.csv"
        f.write_text("\n".join(rows) + "\n")
        return f

    def test_own_baseline_uses_only_earlier_settled_posts(self):
        with tempfile.TemporaryDirectory() as d:
            posts, _ = metrics.load([str(self.baseline_csv(d))], {})
            metrics.set_baselines(posts, metrics.timedelta(hours=48))
            ratios = {p.id: p.x_normal for p in posts}
            self.assertIsNone(ratios["4"])  # only 4 earlier posts
            self.assertAlmostEqual(ratios["5"], 1200 / 300)  # median of 100..500
            self.assertAlmostEqual(ratios["6"], 150 / 350)  # the hit raises the next baseline

    def test_report_compares_package_and_own_posts(self):
        with tempfile.TemporaryDirectory() as d:
            out = run("metrics.py", str(self.baseline_csv(d)), "--as-of", "2026-10-30")
            self.assertEqual(out.returncode, 0, out.stderr)
            self.assertIn("## Package posts vs own posts", out.stdout)
            self.assertIn("| package | 2 | 2.21 |", out.stdout)

    def test_missing_required_column_errors(self):
        with tempfile.TemporaryDirectory() as d:
            f = Path(d) / "bad.csv"
            f.write_text("a,b\n1,2\n")
            self.assertEqual(run("metrics.py", str(f)).returncode, 2)


class WeightsTests(unittest.TestCase):
    SAMPLE = '''param!(FavoriteWeight, f64, "rust_home_mixer_favorite_weight", 0.66);
param!(
    ColdStartFollowerCap,
    i64,
    "rust_home_mixer_cold_start_follower_cap",
    50_000
);'''

    def test_parse_and_compare(self):
        got = check_weights.parse_params(self.SAMPLE)
        self.assertEqual(got, {"FavoriteWeight": "0.66", "ColdStartFollowerCap": "50000"})
        drift = check_weights.compare({"FavoriteWeight": "0.66", "ReplyWeight": "5.0"},
                                      {"FavoriteWeight": "0.5"})
        self.assertEqual(drift, [("FavoriteWeight", "0.66", "0.5"), ("ReplyWeight", "5.0", "missing")])

    def test_pinned_file_is_complete(self):
        pin = json.loads((SKILL / "references" / "weights-pinned.json").read_text())
        self.assertEqual(len(pin["commit"]), 40)
        self.assertIn("ShareViaCopyLinkWeight", pin["params"])


if __name__ == "__main__":
    unittest.main()
