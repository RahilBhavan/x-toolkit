#!/usr/bin/env python3
"""Check weekly slot coverage and exact asset identity; never approve publication."""
import argparse
import hashlib
import json
from pathlib import Path


def identity(data):
    return hashlib.sha256(json.dumps(data, sort_keys=True, separators=(',', ':')).encode()).hexdigest()


def check(packet, plan):
    errors = []
    expected = {e['episode_id']: e for e in plan['episodes']
                if packet['from'] <= e['start'][:10] <= packet['through']}
    if not expected:
        errors.append('no live episodes in the selected window; verify the week and plan')
    slots = packet['slots']
    seen = set()
    for row in slots:
        key = row['episode_id']
        if key in seen:
            errors.append(f'duplicate episode: {key}')
        seen.add(key)
        source = expected.get(key)
        if not source:
            errors.append(f'episode outside selected live window: {key}')
        elif row['start'] != source['start'] or row['series'] != source['series']:
            errors.append(f'live slot mismatch: {key}')
        if row['state'] == 'source_hold':
            if not row.get('template') or not row.get('required_fields') or not row.get('skip_criteria'):
                errors.append(f'incomplete conditional preparation: {key}')
            if row.get('ready') is not False:
                errors.append(f'held slot cannot be ready: {key}')
        elif row['state'] == 'draft':
            if not row.get('copy') or not row.get('alt') or not row.get('release_checks'):
                errors.append(f'incomplete draft: {key}')
            if row.get('design_state') not in ('pending', 'passed'):
                errors.append(f'unknown design state: {key}')
            asset = row.get('asset', {})
            path = Path(asset.get('path', ''))
            if not path.is_file() or hashlib.sha256(path.read_bytes()).hexdigest() != asset.get('sha256'):
                errors.append(f'missing or altered asset: {key}')
            if row.get('ready') is not False:
                errors.append(f'draft checker cannot grant release: {key}')
        else:
            errors.append(f'unknown preparation state: {key}')
    if seen != set(expected):
        errors.append('coverage differs from live plan window')
    if packet['plan_revision'] != plan['revision']:
        errors.append('plan revision changed')
    return {'passed': not errors, 'errors': errors, 'slots': len(slots),
            'drafts': sum(r['state'] == 'draft' for r in slots),
            'holds': sum(r['state'] == 'source_hold' for r in slots),
            'packet_identity': identity(packet), 'release_approval': False}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('packet', type=Path)
    parser.add_argument('plan', type=Path)
    args = parser.parse_args()
    try:
        result = check(json.loads(args.packet.read_text()), json.loads(args.plan.read_text()))
    except (OSError, ValueError, KeyError, TypeError) as exc:
        parser.error(str(exc))
    print(json.dumps(result, indent=2))
    return 0 if result['passed'] else 1


if __name__ == '__main__':
    raise SystemExit(main())
