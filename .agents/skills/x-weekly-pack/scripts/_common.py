"""Shared constants and helpers for the x-weekly-pack scripts."""
from __future__ import annotations

import json
import sys
from datetime import date, datetime, time, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parents[4]
TZ = ZoneInfo("America/Detroit")
TZ_NAME = "America/Detroit"
DEFAULT_ADVICE_DIR = ROOT / "data" / "content-connector" / "advice"
WEEKLY_DIR = ROOT / "exports" / "content-weekly"

# (anchor time, note time) by weekday kind, from docs/specs/x-weekly-pack.md.
CADENCE = {"weekday": (time(9, 30), time(18, 0)), "weekend": (time(10, 30), time(17, 0))}
# Minimum am to pm gap: 8.5 h on weekdays; the weekend cadence itself is 6.5 h.
MIN_GAP_HOURS = {"weekday": 8.5, "weekend": 6.5}

if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
from hub.x_series import ACTIVE as SERIES_ORDER, RHYTHM, current  # noqa: E402,F401
EVENT = "event"
STATES = {"planned", "drafted", "source_hold", "design_pending", "ready_for_package", "skipped"}
POST_STATES = {"drafted", "design_pending", "ready_for_package"}


def day_kind(d: date) -> str:
    return "weekend" if d.weekday() >= 5 else "weekday"


def slot_start(d: date, part: str) -> str:
    t = CADENCE[day_kind(d)][0 if part == "am" else 1]
    return datetime.combine(d, t, tzinfo=TZ).isoformat()


def parse_day(s: str) -> date:
    return date.fromisoformat(s)


def week_days(monday: date) -> list[date]:
    return [monday + timedelta(days=i) for i in range(7)]


def load_json(path: Path):
    return json.loads(Path(path).read_text())


def write_json(path: Path, data) -> None:
    Path(path).write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n")


def content_advice():
    """Import hub.content_advice from the repo root; None when it is not present yet."""
    if str(ROOT) not in sys.path:
        sys.path.insert(0, str(ROOT))
    try:
        from hub import content_advice
    except ImportError:
        return None
    return content_advice
