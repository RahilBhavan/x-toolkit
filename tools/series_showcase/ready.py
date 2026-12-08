"""Scaffold real episodes and check whether one is ready for Rahil's approval.

`ready` never publishes and never edits HQ reservations. A pass means "ready to hand to Rahil",
not "approved" or "posted".
"""
import json
import re
from pathlib import Path

from . import card, copy
from .integrity import verify_render
from .render import load_episode, plan, sha

HQ = Path('/home/rahil/.t3/projects/x-series-hq/operations/episode-reservations.json')
HQ_SERIES = {'asset': 'behind-the-asset', 'fde': 'built-for-the-job', 'test': 'break-the-model',
             'paper': 'paper-to-playground', 'play': 'can-you-run-it'}
TODO = 'TODO'

TEMPLATES = {
    'asset': {'point': 'sequence', 'evidence': [{'id': 'clock', 'kind': 'timeline', 'unit': 'h', 'lanes': ['Transfer', 'Redeem'],
              'events': [{'lane': 'Transfer', 'at': 0, 'label': 'TODO event'}, {'lane': 'Redeem', 'at': 24, 'until': 48, 'label': 'TODO', 'emphasis': True}]}]},
    'fde': {'point': 'verdict', 'evidence': [{'id': 'rows', 'kind': 'record_change', 'record': 'TODO model',
            'rows': [{'field': 'TODO field', 'source': 'TODO', 'current': 'TODO', 'action': 'hold', 'reason': 'TODO reason'}]}]},
    'test': {'point': 'verdict', 'evidence': [{'id': 'runs', 'kind': 'cases', 'subjects': ['TODO'], 'rule': 'TODO pass rule',
             'rows': [{'case': 'TODO case', 'expected': 'TODO', 'results': {'TODO': {'verdict': 'fail', 'said': 'TODO'}}}]}]},
    'paper': {'point': 'compare', 'evidence': [{'id': 'est', 'kind': 'series', 'x_label': 'run', 'y_label': 'TODO (unit)',
              'zero_baseline': False, 'x_names': ['Paper', 'My rerun'], 'lines': [{'name': 'TODO', 'points': [[0, 1], [1, 1]], 'emphasis': True}]}]},
    'play': {'point': 'threshold', 'evidence': [{'id': 'curve', 'kind': 'series', 'x_label': 'TODO', 'y_label': 'TODO',
             'zero_baseline': False, 'lines': [{'name': 'TODO', 'points': [[0, 0], [1, 1], [2, 2]], 'emphasis': True}],
             'threshold': {'y': 1, 'label': 'TODO'}}]},
}


def reservation(series, rid):
    if not HQ.is_file():
        return None, 'HQ reservation file not found'
    d = json.loads(HQ.read_text())
    for e in d.get('episodes', []):
        if e.get('episode_id') == rid:
            if e.get('series') != HQ_SERIES[series]:
                return None, f"reservation {rid} belongs to {e.get('series')}, not {HQ_SERIES[series]}"
            return e, None
    return None, f'reservation {rid} not found in HQ'


def new(series, episode_id, rid, out_dir):
    if series not in TEMPLATES:
        raise ValueError('series must be one of ' + ', '.join(TEMPLATES))
    if not re.fullmatch('[a-z0-9][a-z0-9-]{0,63}', episode_id):
        raise ValueError('episode_id must be a lowercase slug')
    res, err = reservation(series, rid)
    if err:
        raise ValueError(err + ' (the HQ coordinator owns reservations; ask it to reserve the question first)')
    target = Path(out_dir) / episode_id / 'episode.json'
    if target.exists():
        raise ValueError(f'{target} exists; edit it instead')
    target.parent.mkdir(parents=True)
    ep = {'schema': 'showcase/1', 'series': series, 'episode_id': episode_id, 'is_fixture': False, 'number': 0,
          'reservation_id': rid, 'question': res.get('question'),
          'hook': 'TODO: the question or stake, <=64 chars (goes in the post)',
          'headline': 'TODO: the finding, <=72 chars, no hero number repeated',
          'hero': [{'value': 'TODO', 'label': 'TODO'}], 'caveat': 'TODO one short sentence',
          'post': 'TODO: sets up, never repeats the headline, <=280 chars',
          'source': {'label': 'TODO source title', 'date': 'YYYY-MM-DD', 'url': 'https://TODO'}, **TEMPLATES[series]}
    target.write_text(json.dumps(ep, indent=1, ensure_ascii=False) + '\n')
    return target


def ready(path, renders=None):
    """Return (passed, checklist). Each item: name, passed, detail."""
    path = Path(path).resolve()
    raw = path.read_text()
    items = []

    def add(name, ok, detail=''):
        items.append({'check': name, 'passed': bool(ok), 'detail': detail})

    add('no TODO placeholders', TODO not in raw, 'fill every TODO field')
    try:
        ep = load_episode(path)
    except ValueError as exc:
        add('episode validates', False, str(exc))
        return False, items
    add('episode validates', True)
    add('real episode (is_fixture false)', not ep['is_fixture'], 'fixtures can never be ready')
    rid = ep.get('reservation_id')
    res, err = reservation(ep['series'], rid) if rid else (None, 'missing reservation_id')
    add('HQ reservation matches series', res is not None, err or res.get('question', ''))
    if res is not None:
        add('reservation not already published', not res.get('publication_url'), str(res.get('publication_url') or ''))
    src = ep['source']
    has_src = bool(src.get('url', '').startswith('https://')) or bool(src.get('path') and (path.parent / src['path']).is_file())
    add('primary source pinned (https URL or local file)', has_src, json.dumps(src)[:120])
    add('source date set', bool(re.fullmatch(r'\d{4}-\d{2}-\d{2}', str(src.get('date', '')))))
    _, decision, problems = plan(ep)
    add('copy rules pass', not problems, '; '.join(problems))
    add('post written (sets up, <=280 chars)', bool(ep.get('post')) and len(ep['post']) <= 280)
    add('caveat present', bool(ep.get('caveat')))
    # Latest render for this exact episode file.
    root = Path(renders) if renders else path.parent / 'renders'
    candidates = []
    for m in root.glob('*/manifest.json'):
        try:
            if json.loads(m.read_text()).get('episode_sha256') == sha(path):
                candidates.append(m.parent)
        except (OSError, ValueError):
            continue
    add('rendered from this exact episode file', bool(candidates), f'render into {root} first')
    if candidates:
        out = sorted(candidates, key=lambda d: d.stat().st_mtime)[-1]
        man, bad = verify_render(out)
        add('render artifacts intact (hashes re-verified)', not bad, '; '.join(bad))
        if man and not bad:
            add('all render gates pass', man['passed'] is True,
                ', '.join(k for k, c in man['checks'].items() if not c.get('passed')))
            card_sha = sha(out / 'card.png')
            rev = path.parent / 'review.json'
            try:
                review = json.loads(rev.read_text()) if rev.is_file() else {}
            except ValueError:
                review = {}
            add('independent review passed on this exact card',
                isinstance(review, dict) and review.get('card_sha256') == card_sha and review.get('verdict') == 'pass'
                and str(review.get('reviewer', '')).strip() not in ('', 'author'),
                'write review.json {reviewer, model, card_sha256, verdict:"pass", notes} from a reviewer who did not make the card')
    passed = all(i['passed'] for i in items)
    return passed, items
