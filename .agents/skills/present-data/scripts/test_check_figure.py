"""python -m unittest discover -s .agents/skills/present-data/scripts -v"""
import copy, json, unittest
from pathlib import Path

import check_figure as cf

EXAMPLE = json.loads((Path(__file__).resolve().parents[1] / "examples" / "figure-brief.json").read_text())


def levels(b):
    return [l for l, _ in cf.check(b)]


def with_(**kw):
    b = copy.deepcopy(EXAMPLE)
    b.update(kw)
    return b


class Brief(unittest.TestCase):
    def test_example_passes(self):
        self.assertNotIn("FAIL", levels(EXAMPLE))

    def test_bar_must_start_at_zero(self):
        self.assertIn("FAIL", levels(with_(form="bar", encodings=[{"mark": "bar", "baseline": 95}])))

    def test_truncated_line_needs_label(self):
        b = with_(encodings=[{"mark": "line", "axis_min": 9.0}])
        self.assertIn("FAIL", levels(b))
        b["encodings"][0]["axis_min_labeled"] = True
        self.assertNotIn("FAIL", levels(b))

    def test_source_date_must_be_iso(self):
        self.assertIn("FAIL", levels(with_(sources=[{"title": "x", "as_of": "x"}])))
        self.assertNotIn("FAIL", levels(with_(sources=[{"title": "x", "as_of": "2026-10-17"}])))

    def test_verdict_word_and_em_dash_fail(self):
        self.assertIn("FAIL", levels(with_(title="A massive gap")))
        self.assertIn("FAIL", levels(with_(subtitle="Vault — Base")))
        self.assertIn("FAIL", levels(with_(title="ETH surges")))

    def test_verdict_allow_is_per_word_with_reason(self):
        b = with_(caption="Sell orders on Aerodrome. Source: x, Oct 17.")
        self.assertIn("FAIL", levels(b))
        b["verdict_allow"] = [{"word": "sell", "reason": "names the order side"}]
        self.assertNotIn("FAIL", levels(b))
        b["verdict_allow"] = [{"word": "sell"}]
        self.assertIn("FAIL", levels(b))

    def test_small_labels_fail(self):
        self.assertIn("FAIL", levels(with_(min_label_px=9)))

    def test_accents_must_be_counted(self):
        self.assertIn("FAIL", levels(with_(accents=0)))
        self.assertIn("FAIL", levels(with_(accents=3)))

    def test_estimates_need_a_treatment(self):
        self.assertIn("FAIL", levels(with_(estimates={"present": True, "labeled": True})))

    def test_must_be_viewed_at_feed_width(self):
        self.assertIn("FAIL", levels(with_(feed_width_viewed=False)))
        self.assertIn("FAIL", levels(with_(sizes_checked=["no"])))

    def test_strings_for_bools_and_numbers_are_malformed(self):
        for bad in ({"dual_axis": "false"}, {"min_label_px": "16"}, {"sources": "x"}):
            with self.assertRaises(cf.Malformed):
                cf.check(with_(**bad))
        with self.assertRaises(cf.Malformed):
            cf.check(with_(encodings=[{"mark": "bar", "baseline": "0"}]))
        with self.assertRaises(cf.Malformed):
            cf.check([1, 2])

    def test_failed_reader_test_blocks(self):
        self.assertIn("FAIL", levels(with_(five_second_test={"by": "a classmate", "said": "about gas", "result": "fail"})))

    def test_topic_title_warns(self):
        msgs = [m for _, m in cf.check(with_(title="ETH per share 2026"))]
        self.assertTrue(any("title shares no number" in m for m in msgs))

    def test_warn_reasons_mark_accepted(self):
        b = with_(min_label_px=16, warn_reasons={"smallest label": "footer only, read when opened"})
        self.assertIn("WARN*", levels(b))

    def test_attached_in_must_name_image(self):
        import tempfile
        with tempfile.NamedTemporaryFile("w", suffix=".md", delete=False) as f:
            f.write("Main image: media/break-even-curve-square.png\n")
        self.assertIn("FAIL", levels(with_(attached_in={"post": f.name, "image": "two-answers-square.png"})))
        self.assertNotIn("FAIL", levels(with_(attached_in={"post": f.name, "image": "break-even-curve-square.png"})))
        self.assertIn("FAIL", levels(with_(attached_in={"post": "/no/such/post.md", "image": "x.png"})))
        Path(f.name).unlink()


class Set(unittest.TestCase):
    def pair(self):
        a, b = copy.deepcopy(EXAMPLE), copy.deepcopy(EXAMPLE)
        a["id"], b["id"] = "a", "b"
        return a, b

    def fails(self, briefs):
        return any(l == "FAIL" for l, _ in cf.check_set(briefs))

    def test_template_and_accent_meaning_must_match(self):
        a, b = self.pair()
        b["template"] = "dat-accretion-social"
        self.assertTrue(self.fails([a, b]))

    def test_compared_figures_need_shared_scale(self):
        a, b = self.pair()
        a["compare_with"] = ["b"]
        self.assertTrue(self.fails([a, b]))           # no scale_id
        a["scale_id"], b["scale_id"] = "s1", "s2"
        self.assertTrue(self.fails([a, b]))
        b["scale_id"] = "s1"
        self.assertFalse(self.fails([a, b]))
        a["compare_with"] = ["ghost"]
        self.assertTrue(self.fails([a, b]))


if __name__ == "__main__":
    unittest.main()
