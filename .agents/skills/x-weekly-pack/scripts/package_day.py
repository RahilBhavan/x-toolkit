#!/usr/bin/env python3
"""Package one day's slots from a weekly-manifest.json for Grok Bot and select them on the content connector.

Anchors bundle their rendered cards; notes become text-only packages. A slot that is not
`ready_for_package`, or that carries `release_holds`, is packaged with those as evidence gaps, so Grok Bot
cannot pass it. Anchor cards must pass release_gate.py. A slot that is not packaged is also unselected, so an older
package never stays live, and the day's outcome is written to RELEASED-<date>.json. Identical inputs reuse the
existing package. Nothing here publishes."""
from __future__ import annotations

import argparse
import fcntl
import hashlib
import json
import re
import shutil
import subprocess
import sys
from datetime import datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _common import ROOT, TZ, load_json  # noqa: E402

sys.path.insert(0, str(ROOT / '.agents/skills/x-growth/scripts'))
import preflight  # noqa: E402
from release_gate import slot_errors  # noqa: E402

SERIES_ID = 'series:9004f53f-c4b3-41e7-8a01-9d2ce9b1b9e6'
STATE_GAPS = {'planned': 'Not drafted.', 'drafted': 'Source and design checks not recorded.',
              'source_hold': 'Source hold: required facts not yet confirmed.',
              'design_pending': 'Design review pending.'}


FINAL = {'published', 'missed'}  # episodes whose selection is history; a rerun leaves them alone


class Refused(Exception):
    """A slot that fails a release check."""


def handoff(*args, db=None):
    extra = ['--db', db] if db and args[0] == 'plan' else []
    r = subprocess.run([sys.executable, '-m', 'hub.content_handoff', *args, *extra], cwd=ROOT,
                       capture_output=True, text=True)
    if r.returncode:
        raise RuntimeError(f'content_handoff {args[0]} failed: {r.stderr.strip()}')
    return json.loads(r.stdout)


def sources_by_id(week):
    path = week / 'sources.json'
    if not path.exists():
        return {}
    data = load_json(path)
    rows = data.get('sources', data) if isinstance(data, dict) else data
    if isinstance(rows, dict):
        return {k: dict(v, id=k) for k, v in rows.items()}
    return {r['id']: r for r in rows}


def bundle(week, slot, sources):
    root = week / 'render' / slot['slot_id']
    shutil.rmtree(root, ignore_errors=True)
    root.mkdir(parents=True)
    post = slot['post']
    posts = [post['text'], *post.get('replies', [])]
    cited = [sources[s] for s in post.get('sources', []) if s in sources]
    brief = {'voice_status': 'agent', 'posts': posts,
             'sources': [{'title': s.get('title') or s.get('claim', 'Source')[:120], 'url': s['url']} for s in cited]}
    if slot['media'] == 'card':
        (root / 'images').mkdir()
        cards = []
        for card in slot.get('cards', []):
            card_id = re.sub(r'[^a-z0-9-]', '-', card['id'].lower())
            for kind in ('square', 'landscape'):
                if card.get(kind):
                    shutil.copyfile(week / card[kind], root / 'images' / f'{card_id}-{kind}.png')
            cards.append({'id': card_id, 'series': slot['series'], 'alt': card['alt']})
        brief['cards'] = cards
    (root / 'brief.json').write_text(json.dumps(brief, indent=2, ensure_ascii=False))
    files = {p.relative_to(root).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest()
             for p in sorted(root.rglob('*')) if p.is_file()}
    manifest = {'render_state': 'complete', 'files': files,
                'revision': 'x-weekly-pack-' + hashlib.sha256(json.dumps(sorted(files.items())).encode()).hexdigest()[:16]}
    if slot['media'] == 'card':
        manifest['card_ids'] = [c['id'] for c in brief['cards']]
    else:
        manifest['text_only'] = True
    (root / 'manifest.json').write_text(json.dumps(manifest, indent=2))
    return root, posts


def preflight_failed(posts):
    return preflight.check(posts).failed


def with_fallback(slot):
    """The slot as it will ship: its own post, or its reviewed fallback when the event post is not there yet.
    A failing event post is refused, not swapped, so a fallback never replaces an event post."""
    fallback = slot.get('fallback')
    if not fallback or (slot.get('post') and slot.get('state') != 'source_hold'):
        return slot
    return {**slot, 'post': fallback['post'], 'cards': fallback.get('cards', []),
            'state': fallback.get('state', 'ready_for_package'), 'release_holds': fallback.get('release_holds', [])}


def served_revision(config, episode_id, db=None):
    """The package revision the content connector actually serves for this episode."""
    sys.path.insert(0, str(ROOT))
    from hub.content_connector import ContentBackend
    return ContentBackend(db or config['db'], SERIES_ID, config['packages'], config['index']).package(episode_id)['package_revision']


def package_day(week, day, *, config, db=None, fetch=True, out=sys.stdout):
    """Hold an exclusive lock on the connector index for the whole run, so two runs cannot overwrite each other."""
    lock_path = Path(config['index']).with_name('.index.lock')
    with open(lock_path, 'w') as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        return locked_package_day(week, day, config=config, db=db, fetch=fetch, out=out)


def locked_package_day(week, day, *, config, db, fetch, out):
    manifest = load_json(week / 'weekly-manifest.json')
    plan_path = week / 'live-plan.json'
    handoff('plan', '--series-id', SERIES_ID, '--out', str(plan_path), db=db)
    plan = load_json(plan_path)
    by_start = {datetime.fromisoformat(e['start']): e for e in plan['episodes']}
    by_id = {e['episode_id']: e for e in plan['episodes']}
    sources = sources_by_id(week)
    packages, index_path = Path(config['packages']), Path(config['index'])
    index = {k: v for k, v in (load_json(index_path) if index_path.exists() else {}).items() if k in by_id}
    rows, released, refused, warnings = [], [], [], {}

    def refuse(slot_id, episode, reason):
        rows.append((slot_id, f'not packaged: {reason}'))
        if episode is not None:
            previous = index.pop(episode['episode_id'], None)
            refused.append({'slot_id': slot_id, 'episode_id': episode['episode_id'], 'reason': reason,
                            'unselected': previous})
            if previous:
                rows.append((slot_id, f'unselected {previous[:12]}'))

    def release(slot, episode):
        """Package and verify one slot; returns (revision, gaps) or raises Refused."""
        if datetime.fromisoformat(episode['start']) != datetime.fromisoformat(slot['start']):
            raise Refused(f"the episode moved to {episode['start']}; rebuild the slot")
        if episode['series'] != slot.get('series'):
            raise Refused('schedule title missing or series differs; run schedule_items.py')
        if slot.get('state') == 'skipped' or not slot.get('post'):
            raise Refused(str(slot.get('state')))
        if slot['media'] == 'card' and not slot.get('cards'):
            raise Refused('anchor has no rendered card')
        ids = [re.sub(r'[^a-z0-9-]', '-', c['id'].lower()) for c in slot.get('cards', [])]
        if len(set(ids)) != len(ids):
            raise Refused('two cards share a file name')
        root, posts = bundle(week, slot, sources)
        if preflight_failed(posts):
            raise Refused('preflight FAIL')
        notes = []
        errors = slot_errors(week, slot, fetch=fetch, warnings=notes) if slot['media'] == 'card' else []
        if notes:
            warnings[slot['slot_id']] = notes
        if errors:
            raise Refused('release gate: ' + '; '.join(errors))
        gaps = list(slot.get('release_holds', []))
        if slot.get('state') != 'ready_for_package':
            gaps.insert(0, STATE_GAPS.get(slot.get('state'), f"State {slot.get('state')}."))
        made = handoff('package', '--plan', str(plan_path), '--episode-id', episode['episode_id'], '--render',
                       str(root), '--out', str(packages), *[x for g in gaps for x in ('--evidence-gap', g)])
        return handoff('verify', '--package', made['output'])['package_revision'], gaps

    for slot in manifest['slots']:
        if not slot['slot_id'].startswith(day):
            continue
        slot = with_fallback(slot)
        episode = by_id.get(slot.get('episode_id')) or by_start.get(datetime.fromisoformat(slot['start']))
        if episode is not None and episode.get('status') in FINAL:
            rows.append((slot['slot_id'], f"left as is: {episode['status']}"))
            continue
        if episode is None:
            refuse(slot['slot_id'], None, 'no scheduled episode for this slot')
            continue
        try:
            revision, gaps = release(slot, episode)
        except Exception as error:  # any failure refuses this slot; the run still records the others
            refuse(slot['slot_id'], episode, str(error) if isinstance(error, (Refused, RuntimeError))
                   else f'error: {type(error).__name__}: {error}')
            continue
        index[episode['episode_id']] = revision
        released.append({'slot_id': slot['slot_id'], 'episode_id': episode['episode_id'],
                         'package_revision': revision, 'evidence_gaps': gaps})
        rows.append((slot['slot_id'], f"{revision[:12]} {slot['media']}, "
                     f"{'gaps: ' + '; '.join(gaps) if gaps else 'no gaps'}"))
    done = {e['episode_id'] for e in released}
    for episode in plan['episodes']:
        local_day = datetime.fromisoformat(episode['start']).astimezone(TZ).date().isoformat()
        if local_day == day and episode['episode_id'] not in done and episode.get('status') not in FINAL \
                and episode['episode_id'] in index:
            refuse(episode['episode_id'], episode, 'no slot in this week was packaged for this episode')
    tmp = index_path.with_name(index_path.name + '.tmp')
    tmp.write_text(json.dumps(index, indent=2))
    tmp.replace(index_path)
    record = {'released': released, 'refused': refused, 'warnings': warnings, 'served_check': 'pending'}
    record_path = week / f'RELEASED-{day}.json'
    record_path.write_text(json.dumps(record, indent=2, ensure_ascii=False) + '\n')
    try:
        for entry in released:
            served = served_revision(config, entry['episode_id'], db)
            if served != entry['package_revision']:
                raise RuntimeError(f"{entry['slot_id']}: the connector serves {served[:12]}, not {entry['package_revision'][:12]}")
        record['served_check'] = 'ok'
    except Exception as error:
        record['served_check'] = f'failed: {error}'
        raise RuntimeError(f'served check failed: {error}') from error
    finally:
        record_path.write_text(json.dumps(record, indent=2, ensure_ascii=False) + '\n')
    for row in rows:
        print(' | '.join(row), file=out)
    return rows


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--week-dir', required=True)
    ap.add_argument('--date', help='YYYY-MM-DD (default: today in Detroit)')
    ap.add_argument('--config', default=str(ROOT / 'data/content-connector/config.json'))
    ap.add_argument('--db', help='hub database (default: the live one)')
    ap.add_argument('--no-fetch', action='store_true', help='compare evidence pins with the last fetched origin/main')
    a = ap.parse_args(argv)
    day = a.date or datetime.now(TZ).date().isoformat()
    package_day(Path(a.week_dir).resolve(), day, config=load_json(Path(a.config)), db=a.db, fetch=not a.no_fetch)
    return 0


if __name__ == '__main__':
    sys.exit(main())
