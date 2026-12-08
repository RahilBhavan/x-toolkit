#!/usr/bin/env python3
"""Write or extend the 14-slot weekly-manifest.json skeleton for one Monday to Sunday week."""
from __future__ import annotations

import argparse
import sys
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _common import (EVENT, RHYTHM, TZ_NAME, load_json, parse_day, slot_start,  # noqa: E402
                     week_days, write_json)


def new_slot(d: date, part: str, series: str | None, episodes: dict, revision) -> dict:
    start = slot_start(d, part)
    ep = episodes.get(start)
    return {
        "slot_id": f"{d.isoformat()}-{part}",
        "episode_id": ep,
        "start": start,
        "kind": "anchor" if part == "am" else "note",
        "media": "card" if part == "am" else "text",
        "series": series,
        "project": None,
        "state": "planned",
        "ready": False,
        "post": None,
        "advice": None,
        "release_checks": [],
        "skip_criteria": [],
        "visual_brief": None,
    }


def anchor_series(days: list[date], event_day: date | None) -> dict[date, str]:
    return {d: EVENT if d == event_day else RHYTHM[d.weekday()] for d in days}


def build(monday: date, plan: dict | None, event_day: date | None, existing: dict | None) -> dict:
    days = week_days(monday)
    if event_day is not None and event_day not in days:
        raise SystemExit(f"--event-day {event_day} is outside the week")
    episodes = {e["start"]: e["episode_id"] for e in (plan or {}).get("episodes", [])}
    revision = (plan or {}).get("revision")
    series = anchor_series(days, event_day)
    manifest = existing or {
        "from": days[0].isoformat(), "through": days[-1].isoformat(),
        "timezone": TZ_NAME, "plan_revision": revision, "slots": [],
    }
    if manifest.get("plan_revision") is None and revision:
        manifest["plan_revision"] = revision
    have = {s["slot_id"]: s for s in manifest["slots"]}
    for d in days:
        for part in ("am", "pm"):
            slot = have.get(f"{d.isoformat()}-{part}")
            if slot is None:
                slot = new_slot(d, part, series[d] if part == "am" else None, episodes, revision)
                manifest["slots"].append(slot)
            elif slot.get("episode_id") is None and slot["start"] in episodes:
                slot["episode_id"] = episodes[slot["start"]]
    manifest["slots"].sort(key=lambda s: s["slot_id"])
    return manifest


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--monday", required=True, help="YYYY-MM-DD, must be a Monday")
    ap.add_argument("--plan", help="live-plan.json to bind episode_id and plan_revision from")
    ap.add_argument("--event-day", help="date whose anchor is an event slot instead of its rhythm series")
    ap.add_argument("--out", required=True, help="week directory")
    a = ap.parse_args(argv)
    monday = parse_day(a.monday)
    if monday.weekday() != 0:
        ap.error("--monday must be a Monday")
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    path = out / "weekly-manifest.json"
    existing = load_json(path) if path.exists() else None
    before = len(existing["slots"]) if existing else 0
    manifest = build(monday, load_json(Path(a.plan)) if a.plan else None,
                     parse_day(a.event_day) if a.event_day else None, existing)
    write_json(path, manifest)
    print(f"{path}: {len(manifest['slots'])} slots ({len(manifest['slots']) - before} added)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
