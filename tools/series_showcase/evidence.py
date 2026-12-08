"""Typed evidence blocks. Each kind describes what the data *is*; forms decide how to show it."""
import math
import re

KINDS = ('cases', 'record_change', 'timeline', 'series', 'values', 'excerpt', 'stat')
VERDICTS = ('pass', 'fail')
ACTIONS = ('write', 'hold', 'flag', 'keep')


class EvidenceError(ValueError):
    pass


def _text(value, name, limit):
    if not isinstance(value, str) or not value.strip() or len(value) > limit or '\n' in value:
        raise EvidenceError(f'{name}: single-line text up to {limit} characters required')
    return value.strip()


def _num(value, name):
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value):
        raise EvidenceError(f'{name}: finite number required')
    return value


def _list(value, name, low, high):
    if not isinstance(value, list) or not low <= len(value) <= high:
        raise EvidenceError(f'{name}: list of {low}..{high} items required')
    return value


def validate_block(block):
    if not isinstance(block, dict) or block.get('kind') not in KINDS:
        raise EvidenceError('evidence block needs kind: ' + ', '.join(KINDS))
    kind, bid = block['kind'], block.get('id', '?')
    if not isinstance(block.get('id'), str) or not re.fullmatch('[a-z0-9-]{1,32}', block['id']):
        raise EvidenceError('evidence block id must be a short lowercase slug')
    p = f'{bid}.'
    if kind == 'cases':
        subjects = [_text(s, p + 'subjects', 8) for s in _list(block.get('subjects'), p + 'subjects', 1, 8)]
        _text(block.get('rule'), p + 'rule', 90)
        for i, row in enumerate(_list(block.get('rows'), p + 'rows', 1, 40)):
            _text(row.get('case'), f'{p}rows[{i}].case', 40)
            if 'expected' in row:
                _text(row['expected'], f'{p}rows[{i}].expected', 40)
            results = row.get('results')
            if not isinstance(results, dict) or set(results) != set(subjects):
                raise EvidenceError(f'{p}rows[{i}].results must cover exactly the subjects')
            for s, r in results.items():
                if r.get('verdict') not in VERDICTS:
                    raise EvidenceError(f'{p}rows[{i}].{s}: verdict pass|fail')
                if 'said' in r:
                    _text(r['said'], f'{p}rows[{i}].{s}.said', 24)
    elif kind == 'record_change':
        _text(block.get('record'), p + 'record', 40)
        for i, row in enumerate(_list(block.get('rows'), p + 'rows', 1, 40)):
            for f in ('field', 'source', 'current'):
                _text(row.get(f), f'{p}rows[{i}].{f}', 22)
            if row.get('action') not in ACTIONS:
                raise EvidenceError(f'{p}rows[{i}].action: ' + '|'.join(ACTIONS))
            if 'reason' in row:
                _text(row['reason'], f'{p}rows[{i}].reason', 40)
    elif kind == 'timeline':
        _text(block.get('unit'), p + 'unit', 12)
        lanes = [_text(s, p + 'lanes', 20) for s in _list(block.get('lanes'), p + 'lanes', 1, 6)]
        for i, e in enumerate(_list(block.get('events'), p + 'events', 1, 30)):
            if e.get('lane') not in lanes:
                raise EvidenceError(f'{p}events[{i}].lane must name a lane')
            _num(e.get('at'), f'{p}events[{i}].at')
            if 'until' in e and _num(e['until'], f'{p}events[{i}].until') <= e['at']:
                raise EvidenceError(f'{p}events[{i}].until must be after at')
            _text(e.get('label'), f'{p}events[{i}].label', 26)
    elif kind == 'series':
        for f in ('x_label', 'y_label'):
            _text(block.get(f), p + f, 30)
        if not isinstance(block.get('zero_baseline'), bool):
            raise EvidenceError(p + 'zero_baseline must be explicit true/false')
        names = []
        for i, line in enumerate(_list(block.get('lines'), p + 'lines', 1, 8)):
            names.append(_text(line.get('name'), f'{p}lines[{i}].name', 18))
            pts = _list(line.get('points'), f'{p}lines[{i}].points', 2, 400)
            xs = [_num(pt[0], 'x') for pt in pts]
            [_num(pt[1], 'y') for pt in pts]
            if xs != sorted(xs) or len(set(xs)) != len(xs):
                raise EvidenceError(f'{p}lines[{i}].points need strictly increasing x')
        if 'threshold' in block:
            _num(block['threshold'].get('y'), p + 'threshold.y')
            _text(block['threshold'].get('label'), p + 'threshold.label', 26)
        for i, m in enumerate(block.get('marks', [])):
            if m.get('line') not in names:
                raise EvidenceError(f'{p}marks[{i}].line must name a line')
            _num(m.get('x'), f'{p}marks[{i}].x')
            _text(m.get('label'), f'{p}marks[{i}].label', 18)
    elif kind == 'values':
        if not isinstance(block.get('zero_baseline'), bool):
            raise EvidenceError(p + 'zero_baseline must be explicit true/false')
        for i, item in enumerate(_list(block.get('items'), p + 'items', 1, 40)):
            _text(item.get('label'), f'{p}items[{i}].label', 26)
            _num(item.get('value'), f'{p}items[{i}].value')
        if 'of' in block and (not isinstance(block['of'], int) or block['of'] < max(i['value'] for i in block['items'])):
            raise EvidenceError(p + 'of must be an integer at least every value')
        if 'unit_label' in block:
            _text(block['unit_label'], p + 'unit_label', 40)
        if 'reference' in block:
            _num(block['reference'].get('value'), p + 'reference.value')
            _text(block['reference'].get('label'), p + 'reference.label', 22)
    elif kind == 'excerpt':
        _text(block.get('source'), p + 'source', 70)
        text = _text(block.get('text'), p + 'text', 600)
        for h in _list(block.get('highlights'), p + 'highlights', 1, 3):
            if h not in text:
                raise EvidenceError(f'{p}highlight not found verbatim in text: {h!r}')
        if 'note' in block:
            _text(block['note'], p + 'note', 80)
    elif kind == 'stat':
        for i, item in enumerate(_list(block.get('items'), p + 'items', 1, 2)):
            _text(item.get('value'), f'{p}items[{i}].value', 10)
            if 'fraction' in item:
                k, n = item['fraction']
                if not (isinstance(k, int) and isinstance(n, int) and 0 <= k <= n <= 100):
                    raise EvidenceError(f'{p}items[{i}].fraction must be [k, n] with 0<=k<=n<=100')
            _text(item.get('label'), f'{p}items[{i}].label', 60)
    return block


def fmt(value, block=None):
    block = block or {}
    pre, suf = block.get('unit_prefix', ''), block.get('unit_suffix', '')
    if block.get('decimals') is not None:
        body = f'{value:,.{block["decimals"]}f}'
    elif isinstance(value, float) and not value.is_integer():
        body = f'{value:,.1f}' if abs(value) < 1000 else f'{value:,.0f}'
    else:
        body = f'{int(value):,}'
    if body.startswith('-'):
        return '−' + pre + body[1:] + suf
    return pre + body + suf
