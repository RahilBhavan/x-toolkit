import io
import json
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parents[1] / "scripts"
sys.path.insert(0, str(SCRIPTS))


def save(out, m):
    (Path(out) / "weekly-manifest.json").write_text(json.dumps(m))


class PackageDay(unittest.TestCase):
    """package_day selects only gated slots and unselects any slot it does not package."""
    DAY = "2026-11-03"

    def setUp(self):
        import package_day
        self.pd = package_day
        self.tmp = tempfile.TemporaryDirectory()
        self.week = Path(self.tmp.name)
        (self.week / "cards").mkdir()
        (self.week / "cards" / "c.png").write_bytes(b"png")
        self.index = self.week / "index.json"
        self.index.write_text(json.dumps({"ep-am": "a" * 64, "ep-pm": "b" * 64}))
        self.config = {"packages": str(self.week / "packages"), "index": str(self.index), "db": "unused"}
        self.slots = [
            {"slot_id": f"{self.DAY}-am", "start": f"{self.DAY}T09:30:00-05:00", "series": "Eval Log", "media": "card",
             "state": "ready_for_package", "post": {"text": "Strategy held 100 BTC as of Oct 26.", "replies": []},
             "cards": [{"id": "c", "square": "cards/c.png", "alt": "alt"}]},
            {"slot_id": f"{self.DAY}-pm", "start": f"{self.DAY}T18:00:00-05:00", "series": "Spec It", "media": "text",
             "state": "ready_for_package", "post": {"text": "Strategy held 100 BTC as of Oct 26.", "replies": []}}]
        self.episodes = [
            {"episode_id": "ep-am", "start": self.slots[0]["start"], "series": "Eval Log", "status": "planned"},
            {"episode_id": "ep-pm", "start": self.slots[1]["start"], "series": "Spec It", "status": "planned"}]
        self.revisions = iter(["c" * 64, "d" * 64])
        self.served = {}
        patches = [("handoff", self.fake_handoff),
                   ("served_revision", lambda config, eid, db=None: self.served.get(eid, json.loads(self.index.read_text())[eid]))]
        for name, fake in patches:
            original = getattr(package_day, name)
            setattr(package_day, name, fake)
            self.addCleanup(setattr, package_day, name, original)
        self.addCleanup(self.tmp.cleanup)

    def fake_handoff(self, *args, db=None):
        if args[0] == "plan":
            out = Path(args[args.index("--out") + 1])
            out.write_text(json.dumps({"episodes": self.episodes}))
            return {}
        if args[0] == "package":
            return {"output": "pkg"}
        return {"package_revision": next(self.revisions)}

    def run_day(self, gate=None):
        save(self.week, {"slots": self.slots})
        if gate is not None:
            original = self.pd.slot_errors
            self.pd.slot_errors = gate
            self.addCleanup(setattr, self.pd, "slot_errors", original)
        self.pd.package_day(self.week, self.DAY, config=self.config, fetch=False, out=io.StringIO())
        return (json.loads(self.index.read_text()),
                json.loads((self.week / f"RELEASED-{self.DAY}.json").read_text()))

    def test_gated_card_and_note_are_selected(self):
        index, record = self.run_day(gate=lambda week, slot, **kw: [])
        self.assertEqual(index, {"ep-am": "c" * 64, "ep-pm": "d" * 64})
        self.assertEqual([r["slot_id"] for r in record["released"]], [f"{self.DAY}-am", f"{self.DAY}-pm"])

    def test_card_without_spec_dir_is_refused_and_unselected(self):
        index, record = self.run_day()
        self.assertNotIn("ep-am", index)
        self.assertEqual(record["refused"][0]["unselected"], "a" * 64)
        self.assertIn("needs spec_dir", record["refused"][0]["reason"])
        self.assertIn("ep-pm", index)

    def test_gate_refusal_unselects_previous_package(self):
        index, record = self.run_day(gate=lambda week, slot, **kw: ["numbers: 12% is on the card but not in the post"])
        self.assertNotIn("ep-am", index)
        self.assertIn("release gate: numbers", record["refused"][0]["reason"])

    def test_skipped_slot_is_unselected(self):
        self.slots[1]["state"] = "skipped"
        index, record = self.run_day(gate=lambda week, slot, **kw: [])
        self.assertNotIn("ep-pm", index)
        self.assertEqual(record["refused"][0]["unselected"], "b" * 64)

    def test_gate_warnings_are_recorded(self):
        def gate(week, slot, warnings=None, **kw):
            warnings.append("numbers: 88 is on the card and in the alt but not in the post or replies")
            return []
        _, record = self.run_day(gate=gate)
        self.assertEqual(list(record["warnings"]), [f"{self.DAY}-am"])

    def test_connector_serving_another_revision_fails_loudly_and_keeps_the_record(self):
        self.served = {"ep-pm": "e" * 64}
        with self.assertRaises(RuntimeError):
            self.run_day(gate=lambda week, slot, **kw: [])
        record = json.loads((self.week / f"RELEASED-{self.DAY}.json").read_text())
        self.assertTrue(record["served_check"].startswith("failed"))
        self.assertEqual(len(record["released"]), 2)

    def test_moved_episode_is_unselected(self):
        self.slots[0]["episode_id"] = "ep-am"
        self.episodes[0]["start"] = f"{self.DAY}T15:00:00-05:00"
        index, record = self.run_day(gate=lambda week, slot, **kw: [])
        self.assertNotIn("ep-am", index)
        self.assertIn("moved", record["refused"][0]["reason"])

    def test_scheduled_episode_without_a_matching_slot_is_unselected(self):
        self.episodes[0]["start"] = f"{self.DAY}T11:00:00-05:00"
        index, record = self.run_day(gate=lambda week, slot, **kw: [])
        self.assertNotIn("ep-am", index)
        self.assertEqual(record["refused"][-1]["episode_id"], "ep-am")
        self.assertIn("ep-pm", index)

    def test_published_episode_keeps_its_selection(self):
        self.episodes[0]["status"] = "published"
        index, record = self.run_day(gate=lambda week, slot, **kw: [])
        self.assertEqual(index["ep-am"], "a" * 64)
        self.assertEqual(record["refused"], [])

    def test_gate_crash_refuses_that_slot_and_records_the_rest(self):
        def gate(week, slot, **kw):
            raise FileNotFoundError("card.html")
        index, record = self.run_day(gate=gate)
        self.assertNotIn("ep-am", index)
        self.assertIn("FileNotFoundError", record["refused"][0]["reason"])
        self.assertEqual(index["ep-pm"], "c" * 64)

    def test_fallback_ships_when_the_event_post_is_on_source_hold(self):
        fallback = {"post": {"text": "Strategy held 100 BTC as of Oct 26.", "replies": []},
                    "cards": [{"id": "f", "square": "cards/c.png", "alt": "alt"}]}
        self.slots[0].update(state="source_hold", fallback=fallback)
        seen = []
        index, record = self.run_day(gate=lambda week, slot, **kw: seen.append(slot["cards"][0]["id"]) or [])
        self.assertEqual(seen, ["f"])
        self.assertEqual(index["ep-am"], "c" * 64)

    def test_failing_event_post_is_refused_not_swapped_for_its_fallback(self):
        self.slots[0]["fallback"] = {"post": {"text": "x", "replies": []}, "cards": []}
        index, record = self.run_day(gate=lambda week, slot, **kw: ["numbers: 4 missing"])
        self.assertNotIn("ep-am", index)
        self.assertIn("release gate", record["refused"][0]["reason"])
