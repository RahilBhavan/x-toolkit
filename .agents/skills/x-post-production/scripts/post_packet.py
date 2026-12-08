"""Offline packet validation; records checks, never confers release authority."""
import hashlib
import json
import re
from datetime import datetime
from pathlib import Path

from check_x_design import RENDERER, validate_route

ROLES = {'copy', 'source', 'visual_source', 'media', 'alt', 'feed_360', 'feed_390'}
VISUALS = {'none', 'numeric', 'diagram', 'screenshot', 'illustration', 'video'}
COPY_SCORES = {'specific_opening', 'one_takeaway', 'concrete_mechanism', 'closed_payoff',
               'fluent_voice', 'evidence_calibration'}
VISUAL_SCORES = {'visual_contribution', 'feed_hierarchy'}
UNCERTAINTY = re.compile(r'\b(within (?:the )?error|within (?:the )?noise|statistically significant|'
                         r'not statistically significant|margin of error)\b', re.I)


def load(path):
    return json.loads(Path(path).read_text())


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, ensure_ascii=False,
                                     separators=(',', ':')).encode()).hexdigest()


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def text(value, label):
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f'{label}: expected nonempty text')
    return value


def local(root, value):
    name = text(value, 'artifact/receipt path')
    path = root / name
    if Path(name).is_absolute() or '..' in Path(name).parts or not path.resolve().is_relative_to(root.resolve()):
        raise ValueError(f'Path must stay inside packet: {name}')
    if not path.is_file():
        raise ValueError(f'Missing packet file: {name}')
    return path


def items(value, label):
    if not isinstance(value, list):
        raise ValueError(f'{label}: expected list')
    return value


def subject(packet):
    """Checks/reviews can be added without changing the content they attest to."""
    return digest({k: v for k, v in packet.items() if k not in {'stage', 'checks', 'reviews'}})


def date(value):
    datetime.fromisoformat(text(value, 'observed_at').replace('Z', '+00:00'))


def inspect(path):
    path = Path(path)
    root, packet = path.parent, load(path)
    if not isinstance(packet, dict) or type(packet.get('schema_version')) is not int or packet['schema_version'] != 1:
        raise ValueError('Expected packet schema_version 1')
    for key in ('id', 'producer', 'reader', 'takeaway'):
        text(packet.get(key), key)
    if packet.get('stage') not in ('draft', 'review'):
        raise ValueError('stage must be draft or review')
    if packet.get('account') not in ('personal', 'strategy'):
        raise ValueError('account must be personal or strategy')
    expected = 'rahil-design' if packet['account'] == 'personal' else 'strategy-software-social'
    identity = packet.get('identity')
    if not isinstance(identity, dict) or identity.get('owner') != expected:
        raise ValueError(f'Identity owner must be {expected}')
    text(identity.get('version'), 'identity.version (version or dated brand evidence)')
    if packet['account'] == 'personal' and packet.get('design_route') is not None:
        validate_route(packet['design_route'])
        tokens = Path(__file__).resolve().parents[4] / RENDERER / 'design/series.json'
        if identity['version'] != 'X Poster' or identity.get('tokens_sha256') != sha(tokens):
            raise ValueError('Bind the personal X visual to the current Poster identity and tokens')
    elif packet['account'] == 'personal':
        bundle = Path(__file__).resolve().parents[2] / 'rahil-design'
        if identity['version'] != (bundle / 'VERSION').read_text().strip():
            raise ValueError('Personal identity version is stale')
        if identity.get('tokens_sha256') != sha(bundle / 'assets/tokens.json'):
            raise ValueError('Personal identity tokens changed; repeat design checks/review')
    if packet.get('format') not in ('text', 'thread', 'visual') or packet.get('visual_kind') not in VISUALS:
        raise ValueError('Invalid format/visual_kind')
    visual = packet['visual_kind'] != 'none'
    if visual != (packet['format'] == 'visual'):
        raise ValueError('Visual format and visual_kind disagree')
    artifacts, roles, names, holds = {}, set(), set(), []
    for artifact in items(packet.get('artifacts'), 'artifacts'):
        role, name = artifact['role'], artifact['path']
        if role not in ROLES or name in names:
            raise ValueError('Invalid artifact role or duplicate artifact path')
        file = local(root, name)
        if artifact.get('sha256') != sha(file):
            raise ValueError(f'Changed artifact: {name}; refresh hash and repeat affected checks/review')
        names.add(name)
        roles.add(role)
        artifacts.setdefault(role, []).append(file)
    if 'copy' not in roles:
        raise ValueError('A packet needs exact copy')
    if len(artifacts['copy']) != 1:
        raise ValueError('Use one canonical copy file (root and replies)')
    if not visual and roles & {'media', 'alt', 'visual_source', 'feed_360', 'feed_390'}:
        raise ValueError('Text-only packet cannot carry visual artifacts')
    if visual and packet['account'] == 'personal' and packet.get('design_route') is None:
        holds.append('Personal X media needs a design_route before review')
    if visual and packet['account'] == 'personal' and packet.get('design_route') is not None:
        route = packet['design_route']
        manifest_name = route.get('render_manifest')
        if manifest_name not in names or root / manifest_name not in artifacts.get('visual_source', []):
            holds.append('Personal X Poster media needs its actual render manifest as a visual source')
        else:
            render = load(root / manifest_name)
            if (render.get('theme') != route['theme'] or render.get('series') != route['frame']
                    or render.get('passed') is not True):
                holds.append('Render manifest must pass for the declared X Poster frame')
            rendered_card = render.get('artifacts', {}).get('card.png')
            media_roles = ['visual_source'] if packet['visual_kind'] == 'video' else ['media']
            if not rendered_card or not any(
                sha(path) == rendered_card for role in media_roles for path in artifacts.get(role, [])
            ):
                holds.append('The exact rendered Poster card must be included in the packet')
    required = {'media', 'visual_source', 'alt', 'feed_360', 'feed_390'} if visual else set()
    holds.extend(f'Missing visual artifact: {r}' for r in sorted(required - roles))
    media_suffixes = {'.png', '.jpg', '.jpeg', '.webp', '.svg', '.mp4', '.webm', '.gif'}
    for file in root.rglob('*'):
        if file.is_file() and file.suffix.lower() in media_suffixes and file.relative_to(root).as_posix() not in names:
            holds.append(f'Unregistered media: {file.relative_to(root)}')
    claims = items(packet.get('claims'), 'claims')
    for claim in claims:
        for key in ('statement', 'source', 'basis', 'limit'):
            text(claim.get(key), f'claim.{key}')
        if claim.get('kind') not in ('factual', 'numeric', 'personal', 'illustrative'):
            raise ValueError('Invalid claim kind')
        date(claim.get('observed_at'))
        source = claim['source']
        if not source.startswith('https://') and source not in {p.relative_to(root).as_posix() for p in artifacts.get('source', [])}:
            raise ValueError('Claim source must be https URL or a declared source artifact')
        if type(claim.get('quantitative')) is not bool:
            raise ValueError('Every claim needs quantitative true/false, independently of evidence kind')
        if claim['kind'] == 'numeric' and not claim['quantitative']:
            raise ValueError('Numeric kind requires quantitative true')
        if claim['quantitative']:
            for key in ('unit', 'denominator', 'window'):
                text(claim.get(key), f'numeric claim.{key}')
    strings = [packet['takeaway']]
    for role in ('copy', 'alt', 'visual_source'):
        strings.extend(file.read_text(errors='replace') for file in artifacts.get(role, []))
    if UNCERTAINTY.search('\n'.join(strings)):
        uncertainty = packet.get('uncertainty', {})
        if not isinstance(uncertainty, dict) or not uncertainty.get('basis'):
            holds.append('Uncertainty wording needs a recorded method/basis; small change is not error')
        elif visual and not uncertainty.get('visible_in'):
            holds.append('Uncertainty basis must be visible on the visual; identify its annotation')
    current = subject(packet)
    required_checks = {'preflight'} if packet['account'] == 'personal' else {'client_copy'}
    if visual:
        required_checks |= {'layout', 'palette', 'feed'}
    if packet['visual_kind'] == 'numeric':
        required_checks.add('figure')
    if packet['visual_kind'] == 'video':
        required_checks.add('motion')
    checks = receipts(root, packet.get('checks', []), current, 'check', holds)
    for name in sorted(required_checks - checks.keys()):
        holds.append(f'Missing check receipt: {name}')
    for name, row in checks.items():
        if type(row.get('passed')) is not bool or not row['passed']:
            holds.append(f'Check did not pass: {name}')
        text(row.get('command'), f'{name}.command')
        evidence = local(root, row.get('evidence'))
        if row.get('evidence_sha256') != sha(evidence):
            holds.append(f'Changed evidence for {name}')
    reviews = receipts(root, packet.get('reviews', []), current, 'review', holds)
    required_reviews = {'copy'} | ({'sources'} if claims else set()) | ({'visual'} if visual else set())
    for name in sorted(required_reviews - reviews.keys()):
        holds.append(f'Missing independent review: {name}')
    for name, row in reviews.items():
        reviewer = text(row.get('reviewer'), f'{name}.reviewer')
        if reviewer == packet['producer']:
            holds.append(f'Self-review cannot satisfy independent {name} review')
        if row.get('verdict') != 'pass' or items(row.get('findings'), f'{name}.findings'):
            holds.append(f'Unresolved review: {name}')
        evidence = local(root, row.get('evidence'))
        if row.get('evidence_sha256') != sha(evidence):
            holds.append(f'Changed evidence for {name}')
        keys = COPY_SCORES if name == 'copy' else VISUAL_SCORES if name == 'visual' else set()
        scores = row.get('scores', {})
        if not isinstance(scores, dict):
            raise ValueError('Review scores must be an object')
        for key in sorted(keys):
            score = scores.get(key)
            if type(score) is not int or not 4 <= score <= 5:
                holds.append(f'{name} review needs {key} score 4–5 with rationale in evidence')
    return {'id': packet['id'], 'stage': packet['stage'], 'subject_sha256': current,
            'status': 'blocked' if holds else 'reviewable', 'holds': holds,
            'human_design_approval': 'pending' if visual else 'not_applicable',
            'publication': 'not_authorized_by_this_check'}


def receipts(root, paths, current, kind, holds):
    result = {}
    for name in items(paths, kind + ' receipts'):
        row = load(local(root, name))
        if not isinstance(row, dict):
            raise ValueError('Receipt must be an object')
        role = text(row.get('role'), 'receipt.role')
        if role in result:
            raise ValueError(f'Duplicate {kind} receipt: {role}')
        if row.get('subject_sha256') != current:
            holds.append(f'Stale {kind} receipt: {name}')
        result[role] = row
    return result
