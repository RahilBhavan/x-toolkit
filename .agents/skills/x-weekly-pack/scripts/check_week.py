#!/usr/bin/env python3
"""Check a week directory's weekly-manifest.json. Exit 1 on any failure."""
from __future__ import annotations

import argparse
import json
import sys
from datetime import datetime, timedelta
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parents[1] / "x-growth" / "scripts"))
from _common import MIN_GAP_HOURS, POST_STATES, STATES, day_kind, load_json, parse_day, slot_start, week_days  # noqa: E402
import preflight  # noqa: E402


def find_ready(node, path="$"):
    if isinstance(node, dict):
        for k, v in node.items():
            if k == "ready" and v is True:
                yield f"{path}.ready"
            yield from find_ready(v, f"{path}.{k}")
    elif isinstance(node, list):
        for i, v in enumerate(node):
            yield from find_ready(v, f"{path}[{i}]")


def source_ids(path: Path):
    if not path.exists():
        return None
    data = load_json(path)
    if isinstance(data, dict) and isinstance(data.get("sources"), (list, dict)):
        data = data["sources"]
    if isinstance(data, dict):
        return set(data)
    return {s.get("id") for s in data if isinstance(s, dict)}


def check(week_dir: Path) -> tuple[list[str], list[str]]:
    fails: list[str] = []
    warns: list[str] = []
    mpath = week_dir / "weekly-manifest.json"
    if not mpath.exists():
        return [f"missing {mpath}"], warns
    m = load_json(mpath)
    slots = m.get("slots", [])
    ids = [s.get("slot_id") for s in slots]
    if len(ids) != len(set(ids)):
        fails.append("duplicate slot_id")
    try:
        monday = parse_day(m["from"])
        expected = {f"{d.isoformat()}-{p}" for d in week_days(monday) for p in ("am", "pm")}
    except (KeyError, ValueError):
        return fails + ["manifest 'from' is missing or not a date"], warns
    if len(slots) != 14 or set(ids) != expected:
        fails.append(f"need exactly 14 unique slot_ids (7 days am+pm from {monday}); "
                     f"missing {sorted(expected - set(ids))}, extra {sorted(set(ids) - expected)}")
    known = source_ids(week_dir / "sources.json")

    by_date: dict[str, dict] = {}
    for s in slots:
        sid = s.get("slot_id", "?")
        date_s, _, part = sid.rpartition("-")
        if part not in ("am", "pm"):
            fails.append(f"{sid}: slot_id must end in -am or -pm")
            continue
        by_date.setdefault(date_s, {})[part] = s
        try:
            d = parse_day(date_s)
            want = datetime.fromisoformat(slot_start(d, part))
            got = datetime.fromisoformat(s.get("start", ""))
            if got != want or got.utcoffset() != want.utcoffset() or got.isoformat() != want.isoformat():
                fails.append(f"{sid}: start {s.get('start')} should be {want.isoformat()}")
        except (ValueError, TypeError):
            fails.append(f"{sid}: bad slot_id date or start")
        media = s.get("media")
        if part == "am" and media != "card":
            fails.append(f"{sid}: anchor media must be 'card', got {media!r}")
        if part == "pm" and media != "text":
            fails.append(f"{sid}: note media must be 'text', got {media!r}")
        state = s.get("state")
        if state not in STATES:
            fails.append(f"{sid}: unknown state {state!r}")
        if state == "planned":
            warns.append(f"{sid}: still planned")
        if state == "skipped" and not str(s.get("skip_reason") or "").strip():
            fails.append(f"{sid}: skipped without skip_reason")
        if state in POST_STATES:
            post = s.get("post") or {}
            text = post.get("text")
            if not text:
                fails.append(f"{sid}: {state} but no post text")
            else:
                report = preflight.check([text, *post.get("replies", [])])
                for f in report.findings:
                    line = f"{sid}: preflight post {f.post}: {f.message}"
                    (fails if f.level == "FAIL" else warns).append(line)
            refs = post.get("sources") or []
            if not refs:
                fails.append(f"{sid}: {state} with no sources")
            elif known is None:
                fails.append(f"{sid}: sources.json missing")
            else:
                for r in refs:
                    if r not in known:
                        fails.append(f"{sid}: source {r} not in sources.json")
    for date_s, parts in by_date.items():
        am, pm = parts.get("am"), parts.get("pm")
        if not (am and pm):
            continue
        try:
            gap = datetime.fromisoformat(pm["start"]) - datetime.fromisoformat(am["start"])
            need = MIN_GAP_HOURS[day_kind(parse_day(date_s))]
            if gap < timedelta(hours=need):
                fails.append(f"{date_s}: am/pm are {gap} apart, need at least {need} h")
        except (ValueError, KeyError, TypeError):
            pass
        pa, pp = am.get("project"), pm.get("project")
        if pa and pa == pp:
            fails.append(f"{date_s}: project {pa!r} used by both slots")
    for p in find_ready(m):
        fails.append(f"{p} is true; only the release owner sets ready")
    return fails, warns


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("dir")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args(argv)
    fails, warns = check(Path(a.dir))
    if a.json:
        print(json.dumps({"ok": not fails, "failures": fails, "warnings": warns}, indent=2))
    else:
        for w in warns:
            print("WARN", w)
        for f in fails:
            print("FAIL", f)
        print("PASS" if not fails else f"{len(fails)} failure(s)")
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
