import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from card_rules import rule_errors, rule_warnings  # noqa: E402

TABLE = {"kind": "table", "title": "26/30 correct. 16/30 baseline.", "context": "x", "source": "s",
         "rows": [{"label": "Haiku", "value": "26/30", "highlight": "26/30"}, {"label": "Base", "value": "16/30"}]}
UNITS = {"kind": "units", "title": "26 right. The rest: abstained.", "named": "26 right", "total": 30,
         "rows": [{"text": "Haiku: 26 right, 4 abstained", "highlight": "26 right", "units": [["right", 26], ["abstained", 4]]},
                  {"text": "No model: 16 right", "units": [["right", 16], ["wrong", 14]]}]}
BARS = {"title": "Which profit? It asks first.", "accent": "none", "accent_reason": "three equal readings",
        "rows": [{"label": "Gross", "value": 225, "text": "225"}, {"label": "Net", "value": 134, "text": "134"}]}


class CardRuleTests(unittest.TestCase):
    def test_two_number_table_restating_title_fails_twice(self):
        errors = rule_errors(TABLE)
        self.assertTrue(any("two-number table" in e for e in errors))
        self.assertTrue(any("restates every value" in e for e in errors))

    def test_table_reason_allows_a_short_table(self):
        spec = {**TABLE, "title": "Haiku beat the baseline.", "table_reason": "lookup card", "rows": [
            {**TABLE["rows"][0], "highlight": "Haiku"}, TABLE["rows"][1]]}
        spec["rows"][0]["value"] = "Haiku 26/30"
        self.assertEqual(rule_errors(spec), [])

    def test_finding_title_with_named_accent_passes(self):
        self.assertEqual(rule_errors(UNITS), [])

    def test_accent_must_be_named_by_title(self):
        self.assertTrue(rule_errors({**UNITS, "named": "16 right"}))
        self.assertTrue(rule_errors({**UNITS, "title": "Haiku did well."}))

    def test_no_accent_needs_a_reason_and_no_highlight(self):
        self.assertEqual(rule_errors(BARS), [])
        self.assertTrue(rule_errors({**BARS, "accent_reason": ""}))
        rows = [{**BARS["rows"][0], "highlight": True}, BARS["rows"][1]]
        self.assertTrue(rule_errors({**BARS, "rows": rows}))


class BudgetTests(unittest.TestCase):
    def test_long_title_and_wordy_body_fail(self):
        long_title = {**UNITS, "title": "26 right answers and the rest were all abstained"}
        self.assertTrue(any("title has" in e for e in rule_errors(long_title)))
        wordy = {**UNITS, "axis": " ".join(["word"] * 20)}
        self.assertTrue(any("words outside the title" in e for e in rule_errors(wordy)))

    def test_alt_over_x_limit_fails(self):
        self.assertTrue(any("alt text has 1001" in e for e in rule_errors({**UNITS, "alt": "a" * 1001})))
        self.assertFalse(any("alt text" in e for e in rule_errors({**UNITS, "alt": "a" * 1000})))


class NewFormTests(unittest.TestCase):
    def test_bridge_totals_must_reconcile(self):
        from social_figures import bridge_figure
        steps = [{"label": "Start", "total": 100, "text": "100"}, {"label": "Cut", "delta": -38, "text": "-38"},
                 {"label": "End", "total": 70, "text": "70"}]
        with self.assertRaises(ValueError):
            bridge_figure({"steps": steps})
        steps[-1]["total"] = 62
        bridge_figure({"steps": steps})

    def test_change_title_direction_must_match(self):
        spec = {"kind": "change", "title": "Scores fell after fixes.", "named": "Scores", "scale": [0, 20],
                "rows": [{"label": "Scores", "from": 13, "to": 18, "from_text": "13", "to_text": "18", "highlight": True}]}
        self.assertTrue(any("title says down" in e for e in rule_errors(spec)))
        spec["title"] = "Scores rose after fixes."
        self.assertEqual(rule_errors(spec), [])

    def test_dots_must_add_up_to_n(self):
        from social_figures import dots_figure
        with self.assertRaises(ValueError):
            dots_figure({"n": 10, "scale": ["lo", "hi"], "bins": [{"count": 4}, {"count": 5, "highlight": True}]})


BREAK = {"kind": "break_even", "title": "Cache pays back at 140 runs", "named": "140 runs", "origin": "$0 · 0 runs",
         "source": "Illustrative numbers.", "x": {"from": 0, "to": 300, "unit": "runs"}, "y": {"from": 0, "to": 60, "prefix": "$"},
         "lines": [{"label": "Saved", "from": 0, "to": 60, "end": "Saved $60"}, {"label": "Cost", "from": 28, "to": 28, "end": "Cost $28"}],
         "cross": {"text": "140 runs"}}
TIMELINE = {"kind": "timeline", "title": "Fix landed after three weeks", "named": "three weeks",
            "source": "Illustrative dates.", "span": {"from": "2026-03-02", "to": "2026-03-23"}, "events": [
                {"iso": "2026-03-02", "text": "Mar 2", "label": "Report"}, {"iso": "2026-03-09", "text": "Mar 9", "label": "Repro"},
                {"iso": "2026-03-23", "text": "Mar 23", "label": "Fix"},
                {"iso": "2026-04-20", "text": "Apr 20", "label": "Release"}]}


class PortedFormTests(unittest.TestCase):
    def test_break_even_valid_renders_and_passes(self):
        from social_figures import card_html
        self.assertEqual(rule_errors(BREAK), [])
        self.assertIn("140 runs", card_html(BREAK))

    def test_break_even_printed_crossing_must_match_computed(self):
        self.assertTrue(any("does not state the drawn value" in e for e in rule_errors({**BREAK, "cross": {"text": "150 runs"}})))

    def test_break_even_axis_starts_must_be_stated(self):
        self.assertTrue(any("where each axis starts" in e for e in rule_errors({**BREAK, "origin": "start"})))
        self.assertTrue(any("where each axis starts" in e for e in rule_errors({**BREAK, "origin": "$0", "axis": "Both axes"})))

    def test_break_even_origin_or_axis_note_states_the_starts(self):
        self.assertEqual(rule_errors({k: v for k, v in {**BREAK, "axis": "Starts: $0 and 0 runs"}.items() if k != "origin"}), [])

    def test_break_even_direct_labels_replace_the_legend(self):
        from social_figures import card_html
        html = card_html(BREAK)
        self.assertNotIn("legend", html)
        self.assertEqual(html.count('class="el"'), 2)
        self.assertIn("Saved $60", html)
        self.assertIn("Cost $28", html)
        self.assertIn("$0 · 0 runs", html)
        self.assertIn("grid-template-rows:repeat(120,1px)", html)

    def test_break_even_overlapping_end_labels_refused(self):
        from social_figures import card_html
        close = {**BREAK, "lines": [{"label": "Saved", "from": 0, "to": 60, "end": "Saved $60"},
                                    {"label": "Cost", "from": 50, "to": 55, "end": "Cost $55"}]}
        with self.assertRaises(ValueError):
            card_html(close)
        self.assertTrue(any("overlap" in e for e in rule_errors(close)))

    def test_break_even_parallel_or_missing_crossing_refused(self):
        from social_figures import card_html
        parallel = {**BREAK, "lines": [{"label": "A", "from": 10, "to": 20}, {"label": "B", "from": 20, "to": 30}]}
        self.assertTrue(any("break_even crossing" in e for e in rule_errors(parallel)))
        with self.assertRaises(ValueError):
            card_html(parallel)

    def test_timeline_valid_renders_and_passes(self):
        from social_figures import card_html
        self.assertEqual(rule_errors(TIMELINE), [])
        self.assertIn("Mar 23", card_html(TIMELINE))

    def test_timeline_is_spaced_by_real_time(self):
        import re
        from social_figures import card_html
        html = card_html(TIMELINE)
        self.assertIn("grid-template-columns:repeat(50,minmax(0,1fr))", html)  # Mar 2 .. Apr 20 is 49 days; minmax keeps labels from widening a day
        dots = [int(c) for c in re.findall(r'class="dot" style="grid-column:(\d+)', html)]
        self.assertEqual(dots, [1, 8, 22, 50])
        self.assertEqual(re.search(r'class="sp" style="grid-column:(\d+)/(\d+)', html).groups(), ("1", "23"))
        above = re.findall(r'class="tlab \w+" style="grid-column:\d+;grid-row:(\d)', html)
        self.assertEqual(above, ["1", "5", "1", "5"])  # labels alternate above and below

    def test_timeline_span_is_the_one_accent(self):
        ev = [{**e} for e in TIMELINE["events"]]
        ev[2]["highlight"] = True
        errors = rule_errors({**TIMELINE, "events": ev})
        self.assertTrue(any("one accent" in e for e in errors))
        no_span = {k: v for k, v in TIMELINE.items() if k != "span"}
        self.assertEqual(rule_errors({**no_span, "named": "Fix", "events": ev}), [])
        self.assertTrue(rule_errors({**TIMELINE, "span": {"from": "2026-03-02", "to": "2026-03-24"}}))

    def test_timeline_colliding_labels_refused(self):
        from social_figures import card_html
        ev = [{"iso": "2026-03-02", "text": "Mar 2", "label": "Report"}, {"iso": "2026-03-04", "text": "Mar 4", "label": "Repro"},
              {"iso": "2026-03-06", "text": "Mar 6", "label": "Patch"}, {"iso": "2026-04-20", "text": "Apr 20", "label": "Release"}]
        crowded = {**TIMELINE, "events": ev, "span": {"from": "2026-03-02", "to": "2026-03-06"}}
        self.assertTrue(any("collide" in e for e in rule_errors(crowded)))
        with self.assertRaises(ValueError):
            card_html(crowded)

    def test_timeline_count_order_and_label_rules(self):
        ev = TIMELINE["events"]
        self.assertTrue(any("3 to 6" in e for e in rule_errors({**TIMELINE, "events": ev[:2]})))
        self.assertTrue(any("sorted" in e for e in rule_errors({**TIMELINE, "events": ev[::-1]})))
        long = [{**ev[0], "label": "A very long event label"}] + ev[1:]
        self.assertTrue(any("would wrap" in e for e in rule_errors({**TIMELINE, "events": long})))

    def test_timeline_needs_no_not_to_scale_note(self):
        self.assertEqual(rule_errors({**TIMELINE, "axis": "Dates"}), [])


if __name__ == "__main__":
    unittest.main()


class WarningTests(unittest.TestCase):
    def test_break_even_headroom_warns_only_off_zero(self):
        spec = {"kind": "break_even", "y": {"from": 50, "to": 150},
                "lines": [{"label": "a", "from": 55, "to": 140}, {"label": "b", "from": 100, "to": 100}]}
        self.assertTrue(rule_warnings(spec))
        spec["lines"][0]["from"] = 90
        self.assertEqual(rule_warnings(spec), [])
        spec["y"]["from"], spec["lines"][0]["from"] = 0, 1
        self.assertEqual(rule_warnings(spec), [])


class ChangeLayoutTests(unittest.TestCase):
    def test_three_rows_go_on_one_line_each(self):
        from social_figures import change_figure
        row = lambda n: {"label": n, "from": 5, "to": 9, "from_text": "5", "to_text": "9"}
        _, css = change_figure({"scale": [0, 10], "rows": [row("A"), row("B"), row("C")]})
        self.assertRegex(css, r"grid-template-columns:\d+px 1fr \d+px")  # fixed outer columns share one scale
        _, css = change_figure({"scale": [0, 10], "rows": [row("A"), row("B")]})
        self.assertIn("flex-direction:column", css)


CHANGE = {"kind": "change", "title": "Caching cut A's latency most", "named": "A", "scale": [0, 450], "scale_text": ["0", "450 ms"],
          "source": "Illustrative numbers.", "rows": [
              {"label": "A", "from": 420, "to": 180, "delta_text": "−240 ms", "highlight": True},
              {"label": "B", "from": 300, "to": 210, "delta_text": "−90"}, {"label": "C", "from": 250, "to": 240, "delta_text": "−10"}]}


class ChangeDeltaTests(unittest.TestCase):
    def test_delta_text_replaces_from_to_and_carries_the_one_accent(self):
        from social_figures import change_figure
        figure, _ = change_figure(CHANGE)
        self.assertIn('<span class="focus">−240 ms</span>', figure)
        self.assertNotIn("→", figure)
        self.assertNotIn("end1 hi", figure)  # the dot is not also yellow
        self.assertEqual(figure.count("focus"), 1)
        self.assertEqual(rule_errors(CHANGE), [])

    def test_scale_end_labels_and_faint_track(self):
        from social_figures import change_figure
        figure, css = change_figure(CHANGE)
        self.assertIn("<span>0</span><span>450 ms</span>", figure)
        self.assertEqual(figure.count('class="trk0"'), 3)
        self.assertIn(".trk0{", css)

    def test_rows_share_one_scale(self):
        from social_figures import change_figure
        _, css = change_figure(CHANGE)
        self.assertNotIn("auto 1fr auto", css)  # fixed label and value columns, so every row's track is the same width

    def test_delta_must_state_the_drawn_change(self):
        bad = {**CHANGE, "rows": [{**CHANGE["rows"][0], "delta_text": "−200 ms"}] + CHANGE["rows"][1:]}
        self.assertTrue(any("does not state the drawn value" in e for e in rule_errors(bad)))

    def test_rows_without_delta_still_print_from_to(self):
        from social_figures import change_figure
        row = {"label": "A", "from": 5, "to": 9, "from_text": "5", "to_text": "9", "highlight": True}
        figure, _ = change_figure({"scale": [0, 10], "rows": [row]})
        self.assertIn('5 → <span class="focus">9</span>', figure)
        self.assertIn("end1 hi", figure)


class UnitsWrapTests(unittest.TestCase):
    def test_thirty_units_wrap_to_two_lines_of_fifteen(self):
        from social_figures import units_figure
        figure, css = units_figure(UNITS | {"rows": [{"text": "A", "units": [["right", 26], ["abstained", 4]]}]})
        self.assertIn("repeat(15,1fr)", css)
        self.assertEqual(figure.count('class="u '), 30)

    def test_marks_under_18px_refused(self):
        from social_figures import units_figure
        with self.assertRaises(ValueError):
            units_figure(UNITS | {"per_row": 30})

    def test_few_units_stay_on_one_line_and_hollow_is_outlined_in_charcoal(self):
        from chart_theme import T
        from social_figures import units_figure
        _, css = units_figure({"total": 10, "rows": [{"text": "A", "units": [["right", 10]]}]})
        self.assertIn("repeat(10,1fr)", css)
        self.assertIn(f"border:2px solid {T['chart-series-1']}", css)
