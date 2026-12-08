#!/usr/bin/env python3
"""Offline review packets: blind two-order comparisons and hash-bound selection.

prepare DRAFTS OUT; select DRAFTS OUT --forward FILE --reverse FILE
DRAFTS is a list of {id, incumbent, challenger, facts, limits}. Each version is
{copy, replies, visual_headline}. Reviewers return {packet_sha256, results}, with
one {id, winner: A|B|tie, a_truth_ok, b_truth_ok, reason} per draft.
Nothing here approves media, changes a connector index, or publishes.
"""
import argparse
import hashlib
import json
from pathlib import Path

from preflight import check


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, ensure_ascii=False).encode()).hexdigest()


def load(path):
    return json.loads(Path(path).read_text())


def write(path, value):
    Path(path).write_text(json.dumps(value, ensure_ascii=False, indent=2) + '\n')


def validate(drafts):
    if not isinstance(drafts, list) or not drafts:
        raise ValueError('Expected a nonempty draft list')
    ids = set()
    for row in drafts:
        if not isinstance(row.get('id'), str) or row['id'] in ids:
            raise ValueError('Missing or duplicate draft identity')
        ids.add(row['id'])
        if not row.get('facts') or not row.get('limits'):
            raise ValueError('Every comparison needs recorded facts and limits')
        for name in ('incumbent', 'challenger'):
            version = row[name]
            posts = [version['copy'], *version.get('replies', [])]
            if not all(isinstance(p, str) and p.strip() for p in posts):
                raise ValueError('Empty or invalid post')
            # An unsafe incumbent stays visible so a judge can veto it. Challengers
            # must pass the mechanical gate before spending a review call.
            if name == 'challenger' and check(posts).failed:
                raise ValueError(f"{row['id']}: challenger failed X preflight")
    return drafts


def packets(drafts):
    outputs = []
    for reverse in (False, True):
        rows = []
        for row in drafts:
            # Deterministic per-item shuffling; no incumbent/challenger labels go
            # into the blind packets. Reverse swaps every comparison exactly.
            flip = bool(int(hashlib.sha256(row['id'].encode()).hexdigest()[0], 16) % 2) ^ reverse
            names = ('challenger', 'incumbent') if flip else ('incumbent', 'challenger')
            rows.append({'id': row['id'], 'facts': row['facts'], 'limits': row['limits'],
                         'A': row[names[0]], 'B': row[names[1]]})
        packet = {'schema_version': 1, 'comparisons': rows}
        outputs.append({**packet, 'packet_sha256': digest(packet)})
    return outputs


def reviewed(packet, receipt):
    if receipt.get('packet_sha256') != packet['packet_sha256']:
        raise ValueError('Review does not bind the exact packet')
    results = receipt.get('results', [])
    if len(results) != len(packet['comparisons']):
        raise ValueError('Incomplete or duplicated review')
    by_id = {r['id']: r for r in results}
    if set(by_id) != {r['id'] for r in packet['comparisons']}:
        raise ValueError('Review identities differ')
    for r in results:
        if r.get('winner') not in ('A', 'B', 'tie') or not r.get('reason'):
            raise ValueError('Invalid judgement')
        if any(type(r.get(k)) is not bool for k in ('a_truth_ok', 'b_truth_ok')):
            raise ValueError('Truth checks must be booleans')
    return by_id


def select(drafts, forward, reverse):
    pairs = packets(validate(drafts))
    reviews = [reviewed(p, r) for p, r in zip(pairs, (forward, reverse))]
    selected = []
    for row in drafts:
        wins, incumbent_truth, challenger_truth = [], [], []
        for order, review in enumerate(reviews):
            result = review[row['id']]
            # Packet construction orders complete version objects; derive side
            # from the same identity hash (identical versions are harmless ties).
            flip = bool(int(hashlib.sha256(row['id'].encode()).hexdigest()[0], 16) % 2) ^ bool(order)
            challenger_side = 'A' if flip else 'B'
            incumbent_side = 'B' if flip else 'A'
            wins.append(result['winner'] == challenger_side)
            challenger_truth.append(result[challenger_side.lower() + '_truth_ok'])
            incumbent_truth.append(result[incumbent_side.lower() + '_truth_ok'])
        winner = 'challenger' if all(wins) and all(challenger_truth) else 'incumbent'
        # A false incumbent is never silently retained after a tie. It remains
        # blocked until separately logged as a truth correction and reviewed.
        safe = all(challenger_truth if winner == 'challenger' else incumbent_truth)
        version = row[winner]
        safe = safe and not check([version['copy'], *version.get('replies', [])]).failed
        selected.append({'id': row['id'], 'selected': winner, 'version': version,
                         'editorial_pass': safe, 'two_order_win': winner == 'challenger',
                         'design_status': 'pending', 'publication_status': 'not_authorized_by_this_tool'})
    return {'drafts_sha256': digest(drafts), 'packet_sha256': [p['packet_sha256'] for p in pairs], 'selections': selected}


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('command', choices=('prepare', 'select'))
    ap.add_argument('drafts', type=Path)
    ap.add_argument('out', type=Path)
    ap.add_argument('--forward', type=Path)
    ap.add_argument('--reverse', type=Path)
    a = ap.parse_args()
    try:
        drafts = validate(load(a.drafts))
        a.out.mkdir(parents=True, exist_ok=True)
        if a.command == 'prepare':
            for name, packet in zip(('forward', 'reverse'), packets(drafts)):
                write(a.out / (name + '.json'), packet)
        else:
            if not a.forward or not a.reverse:
                raise ValueError('Both independent order receipts are required')
            write(a.out / 'selection.json', select(drafts, load(a.forward), load(a.reverse)))
    except (ValueError, KeyError, TypeError, OSError) as error:
        ap.exit(1, f'Review blocked: {error}\n')


if __name__ == '__main__':
    main()
