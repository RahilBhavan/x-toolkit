#!/usr/bin/env python3
"""Write one week's 14 "Series · topic" titles into the live X schedule (dry run unless --apply).

The content plan takes each episode's series and topic from the schedule's items, indexed by slot ordinal.
Any revision changes the plan revision and stales every served package, so this only runs between the
previous Sunday's last slot and the week's first slot, when no upcoming package exists yet."""
from __future__ import annotations

import argparse
import hashlib
import json
import sqlite3
import sys
import urllib.request
from datetime import date, datetime, timedelta
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _common import ROOT, RHYTHM, SERIES_ORDER, TZ, current, load_json  # noqa: E402

if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
from hub.series import slots_for  # noqa: E402

SERIES_ID = 'series:9004f53f-c4b3-41e7-8a01-9d2ce9b1b9e6'
SETTLE = timedelta(minutes=15)


def current_schedule(db, series_id):
    con = sqlite3.connect(f'file:{db}?mode=ro', uri=True)
    con.row_factory = sqlite3.Row
    row = con.execute('SELECT * FROM series_schedules WHERE series_id=? ORDER BY revision DESC LIMIT 1',
                      (series_id,)).fetchone()
    con.close()
    if not row or row['status'] != 'active':
        raise SystemExit('No active schedule for this series.')
    schedule = dict(row)
    for key in ('slots', 'items', 'milestones'):
        schedule[key] = json.loads(schedule[key])
    return schedule


def local_start(day, clock):
    return datetime.combine(day, datetime.strptime(clock, '%H:%M').time(), tzinfo=TZ)


def topic(slot):
    text = (slot.get('topic') or (slot.get('post') or {}).get('text') or '').strip().split('\n')[0]
    return text[:150].rstrip()


def item(series, title_topic, start, week, readiness):
    return {'title': f'{series} · {title_topic}'[:200],
            'summary': f'{start:%Y-%m-%d %H:%M} · x-weekly-pack week of {week}. Planned post, not a published post.',
            'readiness': readiness[:1000],
            'evidence': f'docs/specs/x-weekly-pack.md · exports/content-weekly/{week}/weekly-manifest.json'}


def plan_body(schedule, manifest, now, end_date=None):
    week = manifest['from']
    days = {date.fromisoformat(week) + timedelta(days=i) for i in range(7)}
    shape = dict(schedule, end_date=max(end_date or schedule['end_date'], schedule['end_date']))
    occurrences = [(o, local_start(d, s['time'])) for o, d, s in slots_for(shape)]
    week_slots = [(o, start) for o, start in occurrences if start.date() in days]
    if len(week_slots) != 14:
        raise SystemExit(f'The schedule has {len(week_slots)} slots in the week of {week}; extend end_date first.')
    first = week_slots[0][1]
    previous = [start for _, start in occurrences if start < first]
    if now >= first or (previous and now < previous[-1] + SETTLE):
        raise SystemExit('Run only after the previous slot has passed by 15 minutes and before the first slot of the week.')
    by_start = {datetime.fromisoformat(s['start']): s for s in manifest['slots']}
    items = list(schedule['items'])
    for ordinal, start in occurrences[len(items):]:
        items.append(item(RHYTHM[start.weekday()], 'not yet planned', start, week,
                          'Placeholder until the Sunday run plans this week.'))
    problems = []
    for ordinal, start in week_slots:
        slot = by_start.get(start)
        if slot is None:
            problems.append(f'{start.isoformat()}: no manifest slot')
        elif current(slot.get('series')) not in SERIES_ORDER:
            problems.append(f"{slot['slot_id']}: series {slot.get('series')!r} is not an active series")
        elif not topic(slot):
            problems.append(f"{slot['slot_id']}: no topic or post text")
        else:
            items[ordinal - 1] = item(current(slot['series']), topic(slot), start, week,
                                      f"{slot['kind']}, {slot['media']}, state {slot['state']}")
    if problems:
        raise SystemExit('\n'.join(problems))
    body = {'items': items}
    if end_date and end_date > schedule['end_date']:
        body['end_date'] = end_date
    return body, [(o, items[o - 1]['title']) for o, _ in week_slots]


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--week-dir', required=True)
    ap.add_argument('--db', default=str(ROOT / 'data' / 'hub.sqlite3'))
    ap.add_argument('--series-id', default=SERIES_ID)
    ap.add_argument('--end-date', help='extend the schedule end date (revision 4: 2026-12-05)')
    ap.add_argument('--hub', default='http://127.0.0.1:8791')
    ap.add_argument('--now', help='ISO datetime, for tests')
    ap.add_argument('--apply', action='store_true', help='POST the revision; without it, print the plan only')
    a = ap.parse_args(argv)
    now = datetime.fromisoformat(a.now) if a.now else datetime.now(TZ)
    manifest_path = Path(a.week_dir) / 'weekly-manifest.json'
    if not manifest_path.exists():
        sys.exit(f'FAIL: {manifest_path} is missing. The coming week was never planned; do not report the finalize '
                 'as successful. Run the planner for this week first.')
    schedule = current_schedule(a.db, a.series_id)
    manifest = load_json(manifest_path)
    body, titles = plan_body(schedule, manifest, now, a.end_date)
    for ordinal, title in titles:
        print(f'{ordinal:4} {title}')
    key = f"x-weekly-pack-items-{manifest['from']}-" + hashlib.sha256(
        json.dumps(body, sort_keys=True).encode()).hexdigest()[:12]
    if not a.apply:
        print(f'dry run: revision {schedule["revision"]} -> next, Idempotency-Key {key}')
        return 0
    request = urllib.request.Request(
        f"{a.hub}/api/series/schedules/{schedule['id']}/revise", data=json.dumps(body).encode(), method='POST',
        headers={'Content-Type': 'application/json', 'X-Hub-Request': '1', 'Idempotency-Key': key})
    with urllib.request.urlopen(request, timeout=30) as response:
        print(json.dumps(json.load(response)))
    return 0


if __name__ == '__main__':
    sys.exit(main())
