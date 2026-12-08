import json
import sys
import tempfile
import unittest
from datetime import date, datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import retro  # noqa: E402

MONDAY = date(2026, 11, 2)


class Retro(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.week, self.packages = Path(self.tmp.name) / "week", Path(self.tmp.name) / "packages"
        self.week.mkdir()
        self.packages.mkdir()
        self.plan = {"episodes": [
            {"start": "2026-11-02T09:30:00-05:00", "status": "published"},
            {"start": "2026-11-02T18:00:00-05:00", "status": "missed"},
            {"start": "2026-11-09T09:30:00-05:00", "status": "planned"}]}

    def package(self, start, *receipts):
        root = self.packages / start.replace(":", "")
        (root / "reviews").mkdir(parents=True)
        (root / "package.json").write_text(json.dumps({"episode": {"start": start}}))
        for i, r in enumerate(receipts):
            (root / "reviews" / f"{i}.json").write_text(json.dumps(r))

    def test_counts_both_released_formats_and_names_the_top_failure(self):
        (self.week / "RELEASED-2026-11-02.json").write_text(json.dumps({"released": [{}], "refused": [
            {"reason": "release gate: numbers: 12% missing; cold read: misread"},
            {"reason": "preflight FAIL"}], "warnings": {}}))
        (self.week / "RELEASED-old.json").write_text(json.dumps([
            {"package_revision": "a"}, {"errors": ["numbers: 4 missing"]}, {"warnings": {}}]))
        self.package("2026-11-03T09:30:00-05:00",
                     {"decision": "changes_requested", "checks": {"media": False, "facts": True}})
        self.package("2026-10-27T09:30:00-04:00", {"decision": "changes_requested", "checks": {"facts": False}})
        text = retro.retro(MONDAY, self.week, self.plan, self.packages)
        self.assertIn("Scheduled episodes: 2 (published 1, missed 1)", text)
        self.assertIn("2 released, 3 refused", text)
        self.assertIn("numbers 2", text)
        self.assertIn("Post Coach decisions: changes_requested 1. Failed checks: media 1.", text)
        self.assertIn("Most frequent failure: **numbers** (2)", text)

    def test_unplanned_past_due_is_top_failure_for_week_of_nov_9(self):
        # Fixture mirrors the live plan for Nov 9: 14 slots, all still "not yet planned", 13 missed + 1 planned.
        days = [f"2026-11-{d:02d}" for d in range(9, 16)]
        episodes = [{"start": f"{d}T{t}:00-05:00", "topic": "not yet planned", "status": "missed"}
                    for d in days for t in ("09:30", "18:00")]
        episodes[-1]["status"] = "planned"
        (self.week / "RELEASED-x.json").write_text(json.dumps({"released": [], "refused": [
            {"reason": "release gate: numbers: x"}], "warnings": {}}))
        now = datetime.fromisoformat("2026-11-16T07:45:00-05:00")
        text = retro.retro(date(2026, 11, 9), self.week, {"episodes": episodes}, self.packages, now=now)
        self.assertIn("Most frequent failure: **unplanned** (14)", text)
        early = datetime.fromisoformat("2026-11-09T12:00:00-05:00")  # only the first slot is past due
        text = retro.retro(date(2026, 11, 9), self.week, {"episodes": episodes}, self.packages, now=early)
        self.assertIn("**numbers** (1)", text)

    def test_no_records_says_so(self):
        text = retro.retro(MONDAY, self.week, {"episodes": []}, self.packages)
        self.assertIn("0 released, 0 refused", text)
        self.assertIn("No recorded failures", text)

    def test_check_names(self):
        self.assertEqual(retro.check_names("release gate: dates: Oct 3 missing; gate: the shipped image differs"),
                         ["dates", "gate"])
        self.assertEqual(retro.check_names("preflight FAIL"), ["other"])
