import csv
import datetime
import sys
import tempfile
import threading
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parents[4]
SKILL = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(SKILL / "scripts"))
sys.path.insert(0, str(REPO))
sys.path.insert(0, str(REPO / "tests"))

import metrics  # noqa: E402
import publication  # noqa: E402
import test_ops_content as fixture  # noqa: E402
from hub import ops_content_sources as src  # noqa: E402
from hub.server import create_server  # noqa: E402

URL = "https://x.com/Bhavanzim/status/1850000000000000000"
REAL_TIMEDELTA = datetime.timedelta


class FixedClock(datetime.datetime):
    @classmethod
    def now(cls, tz=None):
        return fixture.NOW.astimezone(tz)


class FixedDt:
    datetime = FixedClock
    timedelta = REAL_TIMEDELTA


class PublicationTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        self.db = self.root / "hub.sqlite3"
        fixture.build_repo(self.root / "repo")
        src._mac.update(at=0.0, value=None)
        self.real_tailscale = src.tailscale
        src.tailscale = lambda: fixture.TAILSCALE
        self.server = create_server(str(self.db), 0)
        self.server.ops.ctx.repo = self.root / "repo"
        self.server.ops.ctx.clock = lambda: fixture.NOW
        threading.Thread(target=self.server.serve_forever, daemon=True).start()
        fixture.build_schedule(str(self.db))
        self.saved = (publication.HUB, publication.METRICS, publication.DAILY, publication.REPO, publication.dt)
        publication.HUB = f"http://127.0.0.1:{self.server.server_port}"
        publication.METRICS = self.root / "metrics" / "posts.csv"
        publication.DAILY = self.root / "daily"
        publication.REPO = self.root / "repo"
        publication.dt = FixedDt

    def tearDown(self):
        (publication.HUB, publication.METRICS, publication.DAILY, publication.REPO, publication.dt) = self.saved
        self.server.shutdown()
        self.server.server_close()
        src.tailscale = self.real_tailscale
        src._mac.update(at=0.0, value=None)
        self.tmp.cleanup()

    def posted(self, url=URL, date=None, time=None):
        publication.posted(type("A", (), {"url": url, "date": date, "time": time, "yes": True}))

    def published(self):
        return [r for r in publication.hub("/api/ops/content")["rows"] if r["state"] == "published"]

    def export(self, rows):
        path = self.root / "export.csv"
        with path.open("w", newline="") as f:
            w = csv.writer(f)
            w.writerow(["Post id", "Date", "Post text", "Impressions"])
            w.writerows(rows)
        return str(path)

    def import_rows(self, rows):
        publication.import_analytics(type("A", (), {"export": self.export(rows)}))

    def test_spec1_replay_without_slot_is_a_noop(self):
        publication.METRICS.parent.mkdir()
        self.posted()
        self.posted()
        self.assertEqual(len(self.published()), 1)
        self.assertEqual(len(list(csv.DictReader(publication.METRICS.open()))), 1)

    def test_spec2_rewrite_keeps_unknown_columns(self):
        publication.METRICS.parent.mkdir()
        publication.METRICS.write_text("date,series,slot,x_url,impressions,mutes,not_interested\n"
                                       "2026-10-20,S,AM,https://x.com/Bhavanzim/status/5,100,0,3\n")
        self.import_rows([["9", "2026-10-21", "hi", "7"]])
        rows = list(csv.DictReader(publication.METRICS.open()))
        self.assertEqual([(r["mutes"], r["not_interested"]) for r in rows], [("0", "3"), ("", "")])

    def test_spec3_metrics_reads_x_url_identity(self):
        publication.METRICS.parent.mkdir()
        self.import_rows([["111", "2026-10-20", "Same text", "100"], ["222", "2026-10-21", "Same text", "200"]])
        posts, _ = metrics.load([str(publication.METRICS)], {})
        self.assertEqual(sorted(p.id for p in posts), ["111", "222"])

    def test_spec4_missing_output_directory_is_created(self):
        self.assertFalse(publication.METRICS.parent.exists())
        self.import_rows([["111", "2026-10-20", "t", "100"]])
        self.assertTrue(publication.METRICS.exists())

    def test_spec4_posted_does_not_fail_after_hub_write(self):
        self.posted()
        self.assertTrue(publication.METRICS.exists())
        self.assertEqual(len(self.published()), 1)


if __name__ == "__main__":
    unittest.main()
