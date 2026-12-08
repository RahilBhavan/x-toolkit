"""Integrity helpers: bounded arithmetic, exact number matching and render verification."""
import ast
import hashlib
import json
import math
import operator
import re
from pathlib import Path

NUMBER = re.compile(r'(?<![\d.])\d+(?:,\d{3})*(?:\.\d+)?(?![\d.])')
OPS = {ast.Add: operator.add, ast.Sub: operator.sub, ast.Mult: operator.mul, ast.Div: operator.truediv}
REQUIRED_ARTIFACTS = ('alt.txt', 'card.html', 'card.png', 'decision.json', 'feed-360.png', 'post.txt')


def arithmetic(expr, limit=1e9):
    """Evaluate + - * / and unary minus on plain numbers. Raises ValueError on anything else."""
    expr = expr.replace('−', '-').replace('×', '*').replace('÷', '/')
    if len(expr) > 60:
        raise ValueError('derivation longer than 60 characters')
    try:
        tree = ast.parse(expr, mode='eval')
    except SyntaxError:
        raise ValueError('derivation is not valid arithmetic')

    def ev(node):
        if isinstance(node, ast.Expression):
            return ev(node.body)
        if isinstance(node, ast.Constant) and type(node.value) in (int, float):
            return float(node.value)
        if isinstance(node, ast.UnaryOp) and isinstance(node.op, ast.USub):
            return -ev(node.operand)
        if isinstance(node, ast.BinOp) and type(node.op) in OPS:
            a, b = ev(node.left), ev(node.right)
            if isinstance(node.op, ast.Div) and b == 0:
                raise ValueError('derivation divides by zero')
            value = OPS[type(node.op)](a, b)
            if not math.isfinite(value) or abs(value) > limit:
                raise ValueError('derivation result out of range')
            return value
        raise ValueError('only + - * / on plain numbers are allowed')
    return ev(tree)


def numbers_in(text):
    return {float(n.replace(',', '')) for n in NUMBER.findall(text)}


def evidence_numbers(ep):
    """Every number stated in the evidence or card copy, plus computed summaries (pass counts)."""
    found = set()

    def walk(v):
        if isinstance(v, bool):
            return
        if isinstance(v, (int, float)):
            found.add(float(v))
        elif isinstance(v, str):
            found.update(numbers_in(v))
        elif isinstance(v, dict):
            for x in v.values():
                walk(x)
        elif isinstance(v, list):
            for x in v:
                walk(x)
    walk(ep['evidence'])
    for key in ('headline', 'dek', 'hook'):
        found.update(numbers_in(ep.get(key, '')))
    for b in ep['evidence']:
        if b['kind'] == 'cases':
            n = len(b['rows'])
            found.add(float(n))
            found.add(float(len(b['subjects'])))
            for s in b['subjects']:
                found.add(float(sum(r['results'][s]['verdict'] == 'pass' for r in b['rows'])))
            found.add(float(sum(all(r['results'][s]['verdict'] == 'pass' for r in b['rows']) for s in b['subjects'])))
        if b['kind'] == 'values' and b.get('of'):
            found.add(float(b['of']))
    return found


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def verify_render(out):
    """Return (manifest, problems). A render is valid only if its manifest is complete, every
    required artifact exists with its recorded hash, and the recorded verdict matches its checks."""
    out = Path(out)
    try:
        man = json.loads((out / 'manifest.json').read_text())
    except (OSError, ValueError):
        return None, ['manifest missing or unreadable']
    problems = []
    arts = man.get('artifacts') if isinstance(man, dict) else None
    if not isinstance(arts, dict):
        return man, ['manifest has no artifacts map']
    for name in REQUIRED_ARTIFACTS:
        if name not in arts:
            problems.append(f'manifest lacks {name}')
    for name, digest in arts.items():
        p = out / name
        if Path(name).name != name or not re.fullmatch('[0-9a-f]{64}', str(digest)):
            problems.append(f'invalid artifact entry {name}')
        elif not p.is_file():
            problems.append(f'{name} missing')
        elif sha(p) != digest:
            problems.append(f'{name} modified after render')
    checks = man.get('checks')
    if not isinstance(checks, dict) or not checks:
        problems.append('manifest has no checks')
    elif man.get('passed') != all(isinstance(c, dict) and c.get('passed') is True for c in checks.values()):
        problems.append('recorded verdict disagrees with its checks')
    return man, problems
