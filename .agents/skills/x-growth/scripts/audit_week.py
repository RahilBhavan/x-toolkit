#!/usr/bin/env python3
"""Validate a prepared weekly batch without rendering, packaging or publishing."""
import argparse
import hashlib
import importlib.util
import json
import sys
from pathlib import Path

from check_alt import check as check_alt, normal
from preflight import check as check_posts
from weekly_check import check as check_coverage

REPO = Path(__file__).resolve().parents[4]


def read(path):
    return json.loads(path.read_text())


def audit(root):
    root = root.resolve()
    packet = read(root / 'weekly-manifest.json')
    coverage = check_coverage(packet, read(root / 'live-plan.json'))
    errors = list(coverage['errors'])
    cards = read(root / 'cards.json')
    posts = {p['id']: p for p in read(root / 'final-drafts.json')}
    ids = [c['id'] for c in cards]
    if len(set(ids)) != len(ids) or set(ids) != set(posts):
        errors.append('card and copy identities differ or repeat')
    for card in cards:
        key = card['id']
        brief = read(root / 'briefs' / (key + '.json'))
        errors.extend(f'{key}: {e}' for e in check_alt(brief)['errors'])
        if normal(brief['title']) != normal(card['title']) or normal(brief['alt']) != normal(card['alt']):
            errors.append(f'{key}: card and brief title/alt differ')
        if brief.get('displayed_values') != [r['value'] for r in card['rows']]:
            errors.append(f'{key}: declared values differ from card data')
        post = posts[key]
        if check_posts([post['copy'], *post['replies']]).failed:
            errors.append(f'{key}: text preflight failed')
    by_id = {c['id']: c for c in cards}
    drafts = [s for s in packet['slots'] if s['state'] == 'draft']
    for slot in drafts:
        key = slot['candidate_id']
        post = posts[key]
        if slot['copy'] != post['copy'] or slot['replies'] != post['replies'] or normal(slot['alt']) != normal(by_id[key]['alt']):
            errors.append(f'{key}: weekly copy/replies/alt differ from canonical inputs')
    spec = importlib.util.spec_from_file_location('palette_audit', REPO / '.agents/skills/dataviz/scripts/check_palette.py')
    palette = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(palette)
    colors = palette.check(read(REPO / '.agents/skills/rahil-design/assets/tokens.json'),
                           [root / 'cards' / (key + '.html') for key in ids])
    errors.extend(colors['errors'])
    # Approval stays attributed to the existing reviewer; code verifies only its exact image binding.
    image_proofs = {}
    receipts = {Path(s['design_review']).with_suffix('.json') for s in drafts if s.get('design_state') == 'passed'}
    for path in receipts:
        receipt = read(path)
        if receipt['overall'].get('blockers_remaining') != 0:
            errors.append(f'{path.name}: unresolved design blockers')
        for item in receipt['files']:
            if not item['path'].endswith('.png'):
                continue
            image = path.parent / item['path']
            image_proofs[image.resolve()] = item['sha256']
            if hashlib.sha256(image.read_bytes()).hexdigest() != item['sha256']:
                errors.append(f'{image.name}: changed since image review')
    for card in cards:
        image = (root / 'cards' / (card['id'] + '-square.png')).resolve()
        if image not in image_proofs:
            errors.append(f'{card["id"]}: no exact image review proof')
    sys.path.insert(0, str(REPO))
    from hub.content_handoff import verify_package
    catalog = read(root / 'package-catalog.json')
    slots = {s['episode_id']: s for s in drafts}
    if len(catalog) != len(slots) or {p['episode_id'] for p in catalog} != set(slots):
        errors.append('review package coverage differs from drafted slots')
    for entry in catalog:
        package = verify_package(Path(entry['path']))
        slot = slots[entry['episode_id']]
        if package['posts'] != [slot['copy'], *slot['replies']] or normal(package['alt_text'][slot['candidate_id']]) != normal(slot['alt']):
            errors.append(f'{slot["candidate_id"]}: review package copy/alt is stale')
    return {'passed': not errors, 'errors': errors, 'slots': coverage['slots'],
            'cards': len(cards), 'review_packages': len(catalog), 'reviewed_images': len(image_proofs),
            'packet_identity': coverage['packet_identity'], 'release_approval': False}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('week', nargs='?', type=Path,
                        help='Batch directory; defaults to the current-week pointer.')
    args = parser.parse_args()
    try:
        root = args.week
        if root is None:
            pointer = read(REPO / 'exports/content-weekly/two-a-day-2026-10-20/current-week.json')
            root = Path(pointer['manifest']).parent
        result = audit(root)
    except (OSError, ValueError, KeyError, TypeError) as exc:
        parser.error(str(exc))
    print(json.dumps(result, indent=2))
    return 0 if result['passed'] else 1


if __name__ == '__main__':
    raise SystemExit(main())
