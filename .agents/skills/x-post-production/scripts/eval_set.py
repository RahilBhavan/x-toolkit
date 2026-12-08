#!/usr/bin/env python3
"""Fixed eval set for the copy step of x-post-production. Offline: no network, models or approval.

freeze   copy briefs (reader, takeaway, claims, local source files, incumbent copy and its review
         status) out of real packets into a private directory; pin their hashes in a tracked manifest.
verify   report whether every frozen brief still matches its pinned hash.
prompt   write the producer's input per case: the brief without the incumbent copy.
check    run the narrow mechanical lint on one candidate copy per case.
judge    write blind A/B packets (both orders) for the rubric review; the mapping goes to a sibling file.
"""
import argparse
import hashlib
import json
import os
import random
import re
import sys
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from post_packet import COPY_SCORES, UNCERTAINTY, subject  # noqa: E402

ROOT = Path(__file__).resolve().parents[4]
MANIFEST = ROOT / '.agents/skills/x-post-production/references/eval-cases.json'
PRIVATE = ROOT / 'exports/evals/x-post-production'
BRIEF_FIELDS = ('account', 'reader', 'takeaway', 'format', 'visual_kind', 'claims', 'uncertainty')
PRODUCER_FIELDS = BRIEF_FIELDS + ('source_excerpts',)
# Dates are left out: their day, month and year parts would otherwise count as support for any number.
EVIDENCE_FIELDS = ('statement', 'basis', 'limit', 'unit', 'denominator')
MAX_SOURCE_BYTES = 64_000
URL = re.compile(r'https?://\S+')
# A month is a whole word ("Dec", "Dec.", "December"), never the start of "decisions" or "margin".
MONTHS = (r'(?:(?:January|February|March|April|May|June|July|August|September|October|November|December)'
          r'|(?:Jan|Feb|Mar|Apr|Jun|Jul|Aug|Sep|Sept|Oct|Nov|Dec)\.?)(?![a-z])')
# A time only counts after "T", or after a space when it has hours and minutes: "2026-11-20 23 users" keeps 23.
ISO = r'\d{4}-\d{2}-\d{2}(?:[T ]\d{2}:\d{2}(?::\d{2}(?:\.\d+)?)?(?:Z|[+-]\d{2}:?\d{2})?|T\d{2})?'
DATE = re.compile(rf'\b{ISO}(?![\d:])|\b{MONTHS}\s+\d{{1,2}}(?:,?\s+\d{{4}})?\b'
                  rf'|\b\d{{1,2}}\s+{MONTHS}(?:\s+\d{{4}})?\b', re.I)
NUMBER = re.compile(r'(?<![\w.])-?(?:\d[\d,]*(?:\.\d+)?|\.\d+)')


def canonical(value):
    return json.dumps(value, sort_keys=True, ensure_ascii=False, separators=(',', ':'))


def sha_text(value):
    return hashlib.sha256(value.encode()).hexdigest()


def numbers(text):
    """Normalized numbers outside URLs and dates: '$44,690' -> '44690', '02' -> '2', '.50' -> '0.5'."""
    found = set()
    for raw in NUMBER.findall(DATE.sub(' ', URL.sub(' ', text))):
        sign = '-' if raw.startswith('-') else ''
        value = raw.lstrip('-').replace(',', '')
        whole, _, fraction = value.partition('.')
        whole = whole.lstrip('0') or '0'
        fraction = fraction.rstrip('0')
        found.add(sign + whole + ('.' + fraction if fraction else ''))
    return found


def evidence_text(brief):
    parts = []
    for claim in brief.get('claims') or []:
        parts.extend(str(claim.get(field, '')) for field in EVIDENCE_FIELDS)
    return '\n'.join(parts)


def review_status(packet_dir, packet, copy_path, declared_sha):
    """'pass' only when the copy file still has its declared bytes and the latest copy review bound to
    the packet's current subject passed with no findings and every copy score at 4 or above."""
    if hashlib.sha256(copy_path.read_bytes()).hexdigest() != declared_sha:
        return 'copy_changed'  # the file is not the copy the subject (and any review) attests to
    current = subject(packet)
    rows = []
    for name in packet.get('reviews') or []:
        path = packet_dir / name
        if path.exists():
            row = json.loads(path.read_text())
            if row.get('role') == 'copy':
                rows.append(row)
    bound = [row for row in rows if row.get('subject_sha256') == current]
    if not bound:
        return 'stale' if rows else 'none'
    row = bound[-1]  # receipts are appended, so the last bound one is the latest review of this content
    if row.get('verdict') != 'pass':
        return str(row.get('verdict'))
    if row.get('findings'):
        return 'pass_with_findings'
    scores = row.get('scores') or {}
    if any(not isinstance(scores.get(name), int) or scores[name] < 4 for name in COPY_SCORES):
        return 'pass_below_4'  # the rubric's handoff bar: every copy dimension at 4 or above
    return 'pass'


def brief_from_packet(packet_dir):
    packet = json.loads((packet_dir / 'post-review.json').read_text())
    copies = [a for a in packet.get('artifacts', []) if a.get('role') == 'copy']
    if len(copies) != 1:
        raise ValueError(f'{packet_dir}: expected one copy artifact, found {len(copies)}')
    brief = {field: packet.get(field) for field in BRIEF_FIELDS if field in packet}
    brief['id'] = packet['id']
    copy_path = packet_dir / copies[0]['path']
    brief['incumbent_copy'] = copy_path.read_text()
    excerpts = {}
    for claim in brief.get('claims') or []:
        source = str(claim.get('source', ''))
        if not source or source.startswith('http') or source in excerpts:
            continue
        path = (packet_dir / source).resolve()
        if packet_dir.resolve() not in path.parents or not path.is_file():
            raise ValueError(f'{packet_dir}: claim source {source!r} is not a file inside the packet')
        if path.stat().st_size > MAX_SOURCE_BYTES:
            raise ValueError(f'{packet_dir}: claim source {source!r} is over {MAX_SOURCE_BYTES} bytes')
        excerpts[source] = path.read_text()
    brief['source_excerpts'] = excerpts
    return brief, review_status(packet_dir, packet, copy_path, copies[0].get('sha256'))


def load_manifest(path):
    if path.exists():
        return json.loads(path.read_text())
    return {'schema_version': 1, 'loop': 'x-post-production copy step', 'cases': []}


def save_json(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, indent=2, ensure_ascii=False) + '\n')


def replace_text(path, text):
    """Write next to the target, then rename over it, so a reader sees the old or new file, never half."""
    path.parent.mkdir(parents=True, exist_ok=True)
    temp = path.with_name(f'.{path.name}.tmp')
    temp.write_text(text)
    os.replace(temp, path)


CONTROL = {'pass': 'positive', 'pass_below_4': 'known_weak', 'pass_with_findings': 'known_weak',
           'changes_requested': 'known_weak'}


def freeze(args):
    manifest = load_manifest(args.manifest)
    known = {case['id']: case for case in manifest['cases']}
    # Read and check every packet before writing anything, so one bad packet leaves the set unchanged.
    staged = []
    for packet_dir in args.packets:
        brief, status = brief_from_packet(packet_dir)
        if brief['id'] in known and not args.replace:
            raise SystemExit(f"{brief['id']}: already frozen; pass --replace to re-freeze on purpose")
        if any(brief['id'] == other['id'] for other, _ in staged):
            raise SystemExit(f"{brief['id']}: given twice")
        staged.append((brief, status))
    for brief, status in staged:
        body = canonical(brief)
        known[brief['id']] = {
            'id': brief['id'], 'account': brief.get('account'), 'format': brief.get('format'),
            'visual_kind': brief.get('visual_kind'), 'claims': len(brief.get('claims') or []),
            'quantitative': any(c.get('quantitative') for c in brief.get('claims') or []),
            'local_sources': sorted(brief['source_excerpts']),
            'incumbent_copy_review': status,
            'control': CONTROL.get(status, 'unreviewed'),
            'brief_sha256': sha_text(body),
            'frozen_at': datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ'),
            'why': args.why or known.get(brief['id'], {}).get('why', ''),
        }
    manifest['cases'] = sorted(known.values(), key=lambda case: case['id'])
    for brief, _ in staged:
        replace_text(args.private / 'briefs' / f"{brief['id']}.json", canonical(brief) + '\n')
    # The manifest goes last: if a brief write fails, verify reports the case 'changed' instead of passing.
    replace_text(args.manifest, json.dumps(manifest, indent=2, ensure_ascii=False) + '\n')
    print(json.dumps({'frozen': [p.name for p in args.packets], 'cases': len(manifest['cases'])}))
    return 0


def read_briefs(manifest, private):
    """Return ({id: brief}, [problems]). A changed or missing brief is a frozen-input problem."""
    briefs, problems = {}, []
    for case in manifest['cases']:
        path = private / 'briefs' / f"{case['id']}.json"
        if not path.exists():
            problems.append({'id': case['id'], 'status': 'missing'})
            continue
        body = path.read_text().rstrip('\n')
        if sha_text(body) != case['brief_sha256']:
            problems.append({'id': case['id'], 'status': 'changed'})
            continue
        briefs[case['id']] = json.loads(body)
    if not manifest['cases']:
        problems.append({'id': None, 'status': 'no cases in manifest'})
    return briefs, problems


def verify(args):
    manifest = load_manifest(args.manifest)
    briefs, problems = read_briefs(manifest, args.private)
    print(json.dumps({'cases': len(manifest['cases']), 'intact': len(briefs), 'problems': problems}))
    return int(bool(problems))


def prompt(args):
    briefs, problems = read_briefs(load_manifest(args.manifest), args.private)
    if problems:
        print(json.dumps({'frozen_input_problems': problems}))
        return 1
    written = []
    for case_id, brief in sorted(briefs.items()):
        out = args.out / f'{case_id}.json'
        save_json(out, {'case': case_id, **{key: brief.get(key) for key in PRODUCER_FIELDS},
                        'task': 'Write the post copy for this brief with the x-post-production skill. '
                                'Save it as <case-id>.txt. Use only these facts and sources.'})
        written.append(str(out))
    print(json.dumps({'producer_inputs': written}))
    return 0


def lint(brief, copy):
    """Return (vetoes, warnings). A narrow number and wording lint, not a truth check."""
    if not copy.strip():
        return [{'veto': 'empty', 'detail': 'no candidate copy'}], []
    vetoes, warnings = [], []
    claimed = numbers(evidence_text(brief))
    incumbent = numbers(brief.get('incumbent_copy', ''))
    used = numbers(copy)
    unsupported = sorted(used - claimed - incumbent)
    if unsupported:
        vetoes.append({'veto': 'number_not_in_frozen_inputs', 'detail': unsupported})
    incumbent_only = sorted((used & incumbent) - claimed)
    if incumbent_only:
        warnings.append({'warning': 'number_only_in_incumbent_copy', 'detail': incumbent_only})
    match = UNCERTAINTY.search(copy)
    if match and not (brief.get('uncertainty') or {}).get('basis'):
        vetoes.append({'veto': 'uncertainty_without_basis', 'detail': match.group(0)})
    return vetoes, warnings


def check(args):
    manifest = load_manifest(args.manifest)
    briefs, problems = read_briefs(manifest, args.private)
    controls = {case['id']: case.get('control', 'unreviewed') for case in manifest['cases']}
    results = []
    for case_id, brief in sorted(briefs.items()):
        path = args.candidates / f'{case_id}.txt'
        found, warned = lint(brief, path.read_text() if path.exists() else '')
        results.append({'id': case_id, 'control': controls[case_id], 'passed': not found,
                        'vetoes': found, 'warnings': warned})
    report = {'candidates': str(args.candidates), 'frozen_input_problems': problems, 'results': results,
              'passed': sum(r['passed'] for r in results), 'total': len(results),
              'note': 'Narrow lint only. Truth and rubric scores need the judge packets and an independent review.'}
    print(json.dumps(report, ensure_ascii=False))
    return int(bool(problems) or any(not r['passed'] for r in results))


def judge(args):
    manifest = load_manifest(args.manifest)
    briefs, problems = read_briefs(manifest, args.private)
    if problems:
        print(json.dumps({'frozen_input_problems': problems}))
        return 1
    rng = random.Random(args.seed)
    mapping, staged = {}, []
    for case_id, brief in sorted(briefs.items()):
        paths = {'baseline': args.baseline / f'{case_id}.txt', 'candidate': args.candidate / f'{case_id}.txt'}
        missing = [str(path) for path in paths.values() if not path.exists()]
        if missing:
            print(json.dumps({'missing_copy': missing}))
            return 1
        versions = {name: path.read_text() for name, path in paths.items()}
        first = rng.choice(['baseline', 'candidate'])
        second = 'candidate' if first == 'baseline' else 'baseline'
        mapping[case_id] = {'ab': {'A': first, 'B': second}, 'ba': {'A': second, 'B': first}}
        facts = {key: brief.get(key) for key in PRODUCER_FIELDS if key != 'visual_kind'}
        for order, (a, b) in (('ab', (first, second)), ('ba', (second, first))):
            staged.append((args.out / 'packets' / f'{case_id}-{order}.json', {
                'case': case_id, 'order': order, 'facts': facts, 'A': versions[a], 'B': versions[b],
                'instructions': 'Score A and B separately with references/rubric.md, copy dimensions only '
                                '(no visual is supplied). Check every claim against facts.claims and '
                                'facts.source_excerpts; https sources may have changed since the claim\'s '
                                'observed_at. Give truth pass/fail for each, per-dimension scores with quoted '
                                'evidence, then A, B or tie.'}))
    for out, packet in staged:
        save_json(out, packet)
    mapping_path = args.out.parent / f'{args.out.name}.mapping.private.json'
    save_json(mapping_path, {'seed': args.seed, 'cases': mapping})
    print(json.dumps({'packets': [str(out) for out, _ in staged], 'mapping': str(mapping_path)}))
    return 0


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('--manifest', type=Path, default=MANIFEST)
    parser.add_argument('--private', type=Path, default=PRIVATE)
    sub = parser.add_subparsers(dest='command', required=True)
    one = sub.add_parser('freeze')
    one.add_argument('packets', type=Path, nargs='+')
    one.add_argument('--why', default='')
    one.add_argument('--replace', action='store_true')
    sub.add_parser('verify')
    one = sub.add_parser('prompt')
    one.add_argument('--out', type=Path, required=True)
    one = sub.add_parser('check')
    one.add_argument('candidates', type=Path, help='directory with <case-id>.txt per case')
    one = sub.add_parser('judge')
    one.add_argument('baseline', type=Path)
    one.add_argument('candidate', type=Path)
    one.add_argument('--out', type=Path, required=True)
    one.add_argument('--seed', type=int, required=True)
    args = parser.parse_args(argv)
    return {'freeze': freeze, 'verify': verify, 'prompt': prompt, 'check': check, 'judge': judge}[args.command](args)


if __name__ == '__main__':
    raise SystemExit(main())
