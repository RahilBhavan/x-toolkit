#!/usr/bin/env python3
"""Sunday retro: count what happened to one Monday-to-Sunday week from stored records only, and name the most
frequent failure as the candidate for next week's single fix. Report-only: it reads, it never selects or posts.

    python retro.py --monday YYYY-MM-DD [--week-dir DIR] [--out RETRO.md]

Sources: the live plan (episode status), RELEASED-*.json in the week directory (gate refusals), Post Coach
receipts in the connector's packages, exports/content-weekly/metrics/posts.csv (URLs, 48-hour metrics) and Proof
Desk's uphill decision.tsv. Missing data is reported as missing, never inferred."""
from __future__ import annotations

import argparse
import csv
import json
import re
import statistics
import sys
from collections import Counter
from datetime import date, datetime, timedelta
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _common import ROOT, TZ, WEEKLY_DIR, load_json  # noqa: E402

UPHILL = Path.home() / 'projects/proof-desk/exports/uphill/decision.tsv'
METRICS = WEEKLY_DIR / 'metrics/posts.csv'
CONFIG = ROOT / 'data/content-connector/config.json'


def in_week(value, monday):
    day = datetime.fromisoformat(value).astimezone(TZ).date() if 'T' in value else date.fromisoformat(value[:10])
    return monday <= day < monday + timedelta(days=7)


def check_names(reason):
    """'release gate: numbers: x; cold read: y' -> ['numbers', 'cold read']."""
    reason = re.sub(r'^release gate:\s*', '', reason)
    return [m.group(1) for part in reason.split('; ') if (m := re.match(r'([a-z][a-z ]{1,20}):', part))] or ['other']


def gate_counts(week):
    """Released and refused counts and refusals by check, from new-style and Oct 26-style RELEASED files."""
    released, refused, checks = 0, 0, Counter()
    for path in sorted(week.glob('RELEASED-*.json')):
        record = load_json(path)
        if isinstance(record, dict):
            released += len(record.get('released', []))
            for r in record.get('refused', []):
                refused += 1
                checks.update(check_names(r['reason']))
            continue
        for entry in record:
            if 'errors' in entry:
                refused += 1
                checks.update(n for e in entry['errors'] for n in check_names(e))
            elif 'package_revision' in entry:
                released += 1
    return released, refused, checks


def coach_counts(packages, monday):
    """Post Coach decisions and the checks it failed, for packages of this week's episodes."""
    decisions, failed = Counter(), Counter()
    for package in packages.glob('*/package.json'):
        if not in_week(load_json(package)['episode']['start'], monday):
            continue
        for receipt in (package.parent / 'reviews').glob('*.json'):
            r = load_json(receipt)
            decisions[r.get('decision', 'unknown')] += 1
            failed.update(k for k, ok in (r.get('checks') or {}).items() if ok is False)
    return decisions, failed


def metric_lines(monday):
    if not METRICS.exists():
        return ['No metrics file.']
    rows = list(csv.DictReader(METRICS.open()))
    week = [r for r in rows if r.get('date') and in_week(r['date'], monday)]
    before = [r for r in rows if r.get('date') and date.fromisoformat(r['date'][:10]) < monday]
    lines = [f"Posts with an X URL in posts.csv: {sum(1 for r in week if r.get('x_url'))}."]
    normal = [float(r['impressions']) for r in before if r.get('impressions')]
    if len(normal) < 3:
        return lines + [f'48-hour results: insufficient data ({len(normal)} earlier posts with impressions).']
    median = statistics.median(normal)
    for r in week:
        if r.get('impressions'):
            lines.append(f"{r['date']} {r['slot']} {r['series']}: {float(r['impressions']) / median:.2f}x usual impressions")
    return lines


def uphill_lines(monday):
    if not UPHILL.exists():
        return ['Uphill decision log not found.']
    rows = list(csv.DictReader(UPHILL.open(), delimiter='\t'))
    dated = [r for r in rows if any(in_week(d, monday) for d in re.findall(r'20\d\d-\d\d-\d\d', r.get('note', '')))]
    verdicts = Counter(r['verdict'] for r in dated)
    return [f"Uphill iterations this week: {len(dated)} ({', '.join(f'{k} {v}' for k, v in verdicts.most_common()) or 'none'})."]


def retro(monday, week, plan, packages, now=None):
    now = now or datetime.now(TZ)
    episodes = [e for e in plan['episodes'] if in_week(e['start'], monday)]
    status = Counter(e['status'] for e in episodes)
    released, refused, checks = gate_counts(week)
    decisions, failed = coach_counts(packages, monday) if packages else (Counter(), Counter())
    failures = checks + Counter({f'Post Coach {k}': v for k, v in failed.items()})
    # A slot whose time has passed while its topic is still the placeholder was never planned.
    unplanned = sum(1 for e in episodes if e.get('topic') == 'not yet planned'
                    and datetime.fromisoformat(e['start']) <= now)
    if unplanned:
        failures['unplanned'] = unplanned
    fmt = lambda c: ', '.join(f'{k} {v}' for k, v in c.most_common()) or 'none'
    lines = [f'# Retro: week of {monday}', '', 'Counts from stored records only.', '',
             f"- Scheduled episodes: {len(episodes)} ({fmt(status)}).",
             f'- Gate: {released} released, {refused} refused. Refusals by check: {fmt(checks)}.',
             f'- Unplanned (past due, topic still "not yet planned"): {unplanned}.',
             f'- Post Coach decisions: {fmt(decisions)}. Failed checks: {fmt(failed)}.',
             *[f'- {x}' for x in metric_lines(monday)], *[f'- {x}' for x in uphill_lines(monday)], '',
             '## Candidate for the one fix', '']
    if failures:
        top, n = failures.most_common(1)[0]
        lines.append(f'Most frequent failure: **{top}** ({n}). Confirm it with the records above, then pick one fix: an '
                     'uphill hypothesis or a process repair proved with skill-step-eval and kept with a regression test.')
    else:
        lines.append('No recorded failures. Pick nothing, or the weakest step by Rahil\'s judgment.')
    return '\n'.join(lines) + '\n'


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--monday', required=True, type=date.fromisoformat)
    ap.add_argument('--week-dir')
    ap.add_argument('--out')
    a = ap.parse_args(argv)
    if a.monday.weekday() != 0:
        sys.exit(f'{a.monday} is not a Monday')
    week = Path(a.week_dir) if a.week_dir else WEEKLY_DIR / a.monday.isoformat()
    config = load_json(CONFIG)
    sys.path.insert(0, str(ROOT))
    from hub.content_handoff import current_plan
    text = retro(a.monday, week, current_plan(config['db'], config['series_id']), Path(config['packages']))
    out = Path(a.out) if a.out else week / 'RETRO.md'
    out.write_text(text)
    print(text)
    return 0


if __name__ == '__main__':
    sys.exit(main())
