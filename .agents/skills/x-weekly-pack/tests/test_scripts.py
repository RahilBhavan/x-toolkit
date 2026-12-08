import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parents[1] / "scripts"
sys.path.insert(0, str(SCRIPTS))
from _common import content_advice  # noqa: E402

HAS_ADVICE = content_advice() is not None


def run(script, *args):
    p = subprocess.run([sys.executable, str(SCRIPTS / script), *map(str, args)],
                       capture_output=True, text=True)
    return p.returncode, p.stdout, p.stderr


def build(out, monday="2026-11-02", *extra):
    code, o, e = run("build_week.py", "--monday", monday, "--out", out, *extra)
    assert code == 0, e
    return json.loads((Path(out) / "weekly-manifest.json").read_text())


def save(out, m):
    (Path(out) / "weekly-manifest.json").write_text(json.dumps(m))


def draft(slot, sources=("s1",), text="Strategy held 100 BTC as of Oct 26.", project=None):
    slot.update(state="drafted", project=project,
                post={"text": text, "replies": ["Source: https://example.com/8k"], "sources": list(sources)})


class BuildWeek(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.dir = Path(self.tmp.name)

    def tearDown(self):
        self.tmp.cleanup()

    def test_dst_week_offsets(self):
        m = build(self.dir, "2026-10-26")
        starts = {s["slot_id"]: s["start"] for s in m["slots"]}
        self.assertEqual(starts["2026-10-31-am"], "2026-10-31T10:30:00-04:00")
        self.assertEqual(starts["2026-11-01-am"], "2026-11-01T10:30:00-05:00")
        self.assertEqual(starts["2026-11-01-pm"], "2026-11-01T17:00:00-05:00")
        m2 = build(self.dir / "b", "2026-11-02")
        starts = {s["slot_id"]: s["start"] for s in m2["slots"]}
        self.assertEqual(starts["2026-11-02-am"], "2026-11-02T09:30:00-05:00")
        self.assertEqual(starts["2026-11-08-pm"], "2026-11-08T17:00:00-05:00")
        self.assertEqual(len(m2["slots"]), 14)
        self.assertEqual([s["media"] for s in m2["slots"][:2]], ["card", "text"])
        self.assertEqual([s["series"] for s in m2["slots"] if s["kind"] == "anchor"],
                         ["Sat Math", "Wei Math", "Receipts", "Requested", "Held Out", "One Lever", "Receipts"])
        m3 = build(self.dir / "c", "2026-11-02", "--event-day", "2026-11-04")
        self.assertEqual([s["series"] for s in m3["slots"] if s["kind"] == "anchor"][2], "event")
        self.assertEqual(m2["plan_revision"], None)

    def test_plan_binds_episode(self):
        plan = self.dir / "plan.json"
        plan.write_text(json.dumps({"revision": "rev9", "episodes": [
            {"episode_id": "occurrence:abc", "start": "2026-11-03T09:30:00-05:00"}]}))
        m = build(self.dir / "w", "2026-11-02", "--plan", plan)
        by = {s["slot_id"]: s for s in m["slots"]}
        self.assertEqual(by["2026-11-03-am"]["episode_id"], "occurrence:abc")
        self.assertIsNone(by["2026-11-03-pm"]["episode_id"])
        self.assertEqual(m["plan_revision"], "rev9")

    def test_rerun_preserves_edits_and_adds_missing(self):
        m = build(self.dir)
        m["slots"][3]["state"] = "drafted"
        m["slots"][3]["post"] = {"text": "mine"}
        removed = m["slots"].pop()
        save(self.dir, m)
        m2 = build(self.dir)
        self.assertEqual(len(m2["slots"]), 14)
        self.assertEqual(m2["slots"][3]["post"], {"text": "mine"})
        self.assertEqual(m2["slots"][-1]["slot_id"], removed["slot_id"])

    def test_event_day_option(self):
        m = build(self.dir, "2026-11-02", "--event-day", "2026-11-04")
        ev = [s["slot_id"] for s in m["slots"] if s["series"] == "event"]
        self.assertEqual(ev, ["2026-11-04-am"])


class CheckWeek(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.dir = Path(self.tmp.name)
        self.m = build(self.dir)
        (self.dir / "sources.json").write_text(json.dumps({"sources": [{"id": "s1"}]}))

    def tearDown(self):
        self.tmp.cleanup()

    def check(self, m=None):
        if m is not None:
            save(self.dir, m)
        code, out, _ = run("check_week.py", self.dir, "--json")
        r = json.loads(out)
        self.assertEqual(code, 0 if r["ok"] else 1)
        return r

    def assertFails(self, m, needle):
        r = self.check(m)
        self.assertFalse(r["ok"], r)
        self.assertTrue(any(needle in f for f in r["failures"]), r["failures"])

    def test_skeleton_passes_with_planned_warnings(self):
        r = self.check()
        self.assertTrue(r["ok"], r)
        self.assertEqual(len(r["warnings"]), 14)

    def test_valid_drafted_slot_passes(self):
        draft(self.m["slots"][0])
        self.assertTrue(self.check(self.m)["ok"])

    def test_slot_count(self):
        self.m["slots"].pop()
        self.assertFails(self.m, "14 unique")

    def test_duplicate_slot(self):
        self.m["slots"][1]["slot_id"] = self.m["slots"][0]["slot_id"]
        self.assertFails(self.m, "duplicate")

    def test_wrong_time(self):
        self.m["slots"][0]["start"] = "2026-11-02T10:30:00-05:00"
        self.assertFails(self.m, "should be")

    def test_wrong_offset(self):
        self.m["slots"][0]["start"] = "2026-11-02T09:30:00-04:00"
        self.assertFails(self.m, "should be")

    def test_gap_too_small(self):
        self.m["slots"][1]["start"] = "2026-11-02T17:00:00-05:00"
        r = self.check(self.m)
        self.assertTrue(any("apart" in f for f in r["failures"]), r["failures"])

    def test_same_project_one_date(self):
        draft(self.m["slots"][0], project="dat-accretion")
        draft(self.m["slots"][1], project="dat-accretion")
        self.assertFails(self.m, "project")

    def test_media_mismatch(self):
        self.m["slots"][0]["media"] = "text"
        self.assertFails(self.m, "anchor media")
        self.m["slots"][0]["media"] = "card"
        self.m["slots"][1]["media"] = "card"
        self.assertFails(self.m, "note media")

    def test_preflight_failure(self):
        draft(self.m["slots"][0], text="Strategy is a buy — 100 BTC")
        r = self.check(self.m)
        self.assertTrue(any("preflight" in f for f in r["failures"]), r["failures"])

    def test_drafted_without_sources(self):
        draft(self.m["slots"][0], sources=())
        self.assertFails(self.m, "no sources")

    def test_unknown_source_id(self):
        draft(self.m["slots"][0], sources=("s9",))
        self.assertFails(self.m, "s9")

    def test_ready_true(self):
        self.m["slots"][2]["ready"] = True
        self.assertFails(self.m, "ready")

    def test_skipped_needs_reason(self):
        self.m["slots"][0]["state"] = "skipped"
        self.assertFails(self.m, "skip_reason")
        self.m["slots"][0]["skip_reason"] = "no filing this week"
        self.assertTrue(self.check(self.m)["ok"])


@unittest.skipUnless(HAS_ADVICE, "hub.content_advice not present")
class Advice(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.dir = Path(self.tmp.name) / "week"
        self.advice = Path(self.tmp.name) / "advice"
        self.m = build(self.dir)

    def tearDown(self):
        self.tmp.cleanup()

    def ask(self, *args):
        return run("grok_ask.py", *args, "--advice-dir", self.advice, "--now", "2026-11-01T15:00:00-05:00")

    def test_trends_publishes_and_writes_fallback(self):
        code, out, err = self.ask("trends", "--monday", "2026-11-02", "--week-dir", self.dir)
        self.assertEqual(code, 0, err)
        txt = (self.dir / "GROK-ASK-trends.txt").read_text()
        self.assertIn("2026-11-02-trends", txt)
        self.assertIn('"run_reference_status": "not_exposed"', txt)
        req = json.loads((self.advice / "requests" / "2026-11-02-trends.json").read_text())
        self.assertEqual(req["respond_by"], "2026-11-01T14:00:00-05:00")
        self.assertEqual(self.ask("trends", "--monday", "2026-11-02", "--week-dir", self.dir)[0], 0)

    def test_critique_includes_drafts_and_default_deadline(self):
        draft(self.m["slots"][0])
        save(self.dir, self.m)
        code, out, err = self.ask("critique", "--week-dir", self.dir)
        self.assertEqual(code, 0, err)
        req = json.loads((self.advice / "requests" / "2026-11-02-critique.json").read_text())
        self.assertEqual([d["slot_id"] for d in req["drafts"]], ["2026-11-02-am"])
        self.assertEqual(req["respond_by"], "2026-11-01T16:30:00-05:00")
        self.assertIn("Strategy held 100 BTC", (self.dir / "GROK-ASK-critique.txt").read_text())

    def test_critique_without_drafts_fails(self):
        self.assertNotEqual(self.ask("critique", "--week-dir", self.dir)[0], 0)

    def test_import_replay_is_duplicate(self):
        self.ask("trends", "--monday", "2026-11-02", "--week-dir", self.dir)
        answer = self.dir / "answer.json"
        answer.write_text(json.dumps({"answers": [
            {"question_id": "q1", "text": "MSTR news", "sources": ["https://example.com/a"]}]}))
        args = ["--request-id", "2026-11-02-trends", "--file", answer, "--advice-dir", self.advice,
                "--now", "2026-11-01T13:00:00-05:00"]
        code, out, err = run("import_advice.py", *args)
        self.assertEqual(code, 0, err)
        self.assertIn("duplicate=False", out)
        self.assertIn("late=False", out)
        code, out, err = run("import_advice.py", *args)
        self.assertEqual(code, 0, err)
        self.assertIn("duplicate=True", out)
        code, out, _ = run("import_advice.py", "--request-id", "2026-11-02-trends", "--list",
                           "--advice-dir", self.advice)
        self.assertEqual(json.loads(out)["run_reference_status"], "not_exposed")

    def test_import_rejects_bad_answer(self):
        self.ask("trends", "--monday", "2026-11-02", "--week-dir", self.dir)
        answer = self.dir / "answer.json"
        answer.write_text(json.dumps({"answers": [{"question_id": "q1", "text": "x", "sources": ["ftp://x"]}]}))
        code, _, err = run("import_advice.py", "--request-id", "2026-11-02-trends", "--file", answer,
                           "--advice-dir", self.advice)
        self.assertEqual(code, 1)
        self.assertIn("Invalid", err)


class FallbackWithoutConnector(unittest.TestCase):
    def test_trends_text_written_even_if_publish_fails(self):
        with tempfile.TemporaryDirectory() as t:
            code, _, _ = run("grok_ask.py", "trends", "--monday", "2026-11-02", "--week-dir", t,
                             "--advice-dir", Path(t) / "a", "--respond-by", "not-a-date")
            self.assertEqual(code, 2)
            self.assertTrue((Path(t) / "GROK-ASK-trends.txt").exists())


class ScheduleItems(unittest.TestCase):
    """Titles reach the live schedule only in the quiet window, and every slot keeps an active series."""

    SCHEDULE = {"id": "s", "revision": 3, "start_date": "2026-10-20", "end_date": "2026-11-02",
                "timezone": "America/Detroit", "items": [{"title": f"Eval Log · trial {n}"} for n in range(28)],
                "slots": [{"key": "a", "days": ["MO", "TU", "WE", "TH", "FR"], "time": "09:30"},
                          {"key": "b", "days": ["MO", "TU", "WE", "TH", "FR"], "time": "18:00"},
                          {"key": "c", "days": ["SA", "SU"], "time": "10:30"},
                          {"key": "d", "days": ["SA", "SU"], "time": "17:00"}]}

    def setUp(self):
        import schedule_items
        self.si = schedule_items
        with tempfile.TemporaryDirectory() as t:
            self.m = build(t)
        for i, slot in enumerate(self.m["slots"]):
            slot["series"] = ["Sats per Share", "One Lever"][i % 2]
            slot["topic"] = f"topic {slot['slot_id']}"

    def at(self, text):
        from datetime import datetime
        return datetime.fromisoformat(text)

    def test_writes_week_titles_and_placeholders_through_new_end(self):
        body, titles = self.si.plan_body(self.SCHEDULE, self.m, self.at("2026-11-01T17:20:00-05:00"), "2026-12-05")
        self.assertEqual(body["end_date"], "2026-12-05")
        self.assertEqual([o for o, _ in titles], list(range(27, 41)))
        self.assertEqual(titles[0][1], "Sat Math · topic 2026-11-02-am")
        self.assertEqual(len(body["items"]), 94)
        self.assertEqual(body["items"][0]["title"], "Eval Log · trial 0")
        self.assertEqual(body["items"][-1]["title"], "One Lever · not yet planned")  # Sat Dec 5

    def test_refuses_outside_quiet_window(self):
        for now in ("2026-11-01T17:10:00-05:00", "2026-11-02T09:30:00-05:00"):
            with self.assertRaises(SystemExit):
                self.si.plan_body(self.SCHEDULE, self.m, self.at(now), "2026-12-05")

    def test_refuses_event_or_empty_series(self):
        self.m["slots"][3]["series"] = "event"
        with self.assertRaises(SystemExit) as caught:
            self.si.plan_body(self.SCHEDULE, self.m, self.at("2026-11-01T17:20:00-05:00"), "2026-12-05")
        self.assertIn("not an active series", str(caught.exception))

    def test_missing_manifest_exits_nonzero_with_message(self):
        with tempfile.TemporaryDirectory() as t:
            code, out, err = run("schedule_items.py", "--week-dir", t, "--db", "/nonexistent.sqlite3")
        self.assertNotEqual(code, 0)
        self.assertIn("weekly-manifest.json is missing", out + err)

    def test_refuses_week_beyond_schedule(self):
        with self.assertRaises(SystemExit):
            self.si.plan_body(self.SCHEDULE, self.m, self.at("2026-11-01T17:20:00-05:00"))


if __name__ == "__main__":
    unittest.main()

