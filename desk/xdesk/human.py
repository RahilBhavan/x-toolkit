"""How human a draft sounds (0..1, 1 = human), from the public 3-model detector (tools/human_score.py, own venv).

A hint, never a gate on facts. Validated on Rahil's writing Nov 30, 2026 (out/detector/EVAL.md): his messages scored
median 0.90, default Opus tweets 0.08, desk drafts 0.34-0.55; more numbers did not lower the score.

  score(texts) -> [float|None]   cached by text; None when the detector is off or failed
  choose_all(drafts, check)      for each draft with "variants", keep the wordings that pass check() and pick the most
                                 human one (one detector run for the whole batch)
XDESK_HUMAN_CMD: 'off' disables; any other value replaces the scorer command (tests).
"""
import hashlib, json, os, subprocess
from pathlib import Path
from .core import HERE, private_dir, write_json

VENV_PY = Path(os.environ.get('XDESK_DETECTOR') or Path.home() / '.local/share/x-desk-detector') / 'venv/bin/python'
REWRITE_BELOW = 0.35


def _cmd():
    c = os.environ.get('XDESK_HUMAN_CMD')
    if c == 'off': return None
    if not c and os.environ.get('XDESK_PRIVATE'): return None     # a test or scratch run: never load the real models
    if c: return c.split()
    return [str(VENV_PY), str(HERE / 'tools' / 'human_score.py')] if VENV_PY.exists() else None


def _key(t): return hashlib.sha1(t.strip().encode()).hexdigest()[:16]


def score(texts):
    texts = [t if isinstance(t, str) else '' for t in texts]
    cmd = _cmd()
    if not cmd or not texts: return [None] * len(texts)
    cp = private_dir() / 'human-cache.json'
    try: cache = json.loads(cp.read_text())
    except (OSError, ValueError): cache = {}
    todo = list(dict.fromkeys(t for t in texts if t.strip() and _key(t) not in cache))
    if todo:
        try:
            r = subprocess.run(cmd, input=json.dumps(todo), capture_output=True, text=True, timeout=300)
            got = json.loads(r.stdout) if r.returncode == 0 else []
        except (OSError, ValueError, subprocess.TimeoutExpired): got = []
        for t, g in zip(todo, got):
            if isinstance(g, dict) and isinstance(g.get('p_human'), (int, float)): cache[_key(t)] = round(g['p_human'], 2)
        if len(cache) > 5000: cache = dict(list(cache.items())[-4000:])
        write_json(cp, cache)
    return [cache.get(_key(t)) if t.strip() else None for t in texts]


def label(p):
    if p is None: return ''
    return f'human {p:.2f}' + (' (rewrite it in your words)' if p < REWRITE_BELOW else '')


def choose_all(drafts, check):
    """drafts: dicts with 'draft' and optional 'variants'. check(d) -> list of reasons (empty = passes).
    Returns (chosen, refused): chosen get the most human passing wording plus 'human' and 'variants_tried'."""
    groups = []
    for d in drafts:
        if not isinstance(d, dict): continue
        cands = [d.get('draft')] + [v for v in (d.get('variants') or []) if isinstance(v, str)]
        cands = list(dict.fromkeys(c.strip() for c in cands if isinstance(c, str) and c.strip()))[:4]
        base = {k: v for k, v in d.items() if k != 'variants'}
        passed, first = [], None
        for c in cands:
            r = check({**base, 'draft': c})
            if r: first = first or r
            else: passed.append(c)
        groups.append((base, cands, passed, first))
    flat = [c for _, _, passed, _ in groups for c in passed if len(passed) > 1]
    scores = dict(zip(flat, score(flat))) if flat else {}
    chosen, refused = [], []
    for base, cands, passed, first in groups:
        if not passed: refused.append({**base, 'refused': first or ['empty draft']}); continue
        best = max(passed, key=lambda c: (scores.get(c) is not None, scores.get(c) or 0)) if len(passed) > 1 else passed[0]
        chosen.append({**base, 'draft': best, 'human': scores.get(best), 'variants_tried': len(cands)})
    return chosen, refused
