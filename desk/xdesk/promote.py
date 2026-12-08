"""Keep the queue full without Rahil: checked finds go into the bank, and the next days get a batch.

- Bank promoter: project suggestions (kind text) and standalone angles (kind post) that passed the code gate AND the
  separate fact check become ready takes in bank/<lane>.md. Quotes stay out: they belong to one conversation.
- Auto-batcher: if any of the next `ahead_days` days has no batch, build one (text only; cards stay a manual step).
"""
import datetime as dt, json
from .core import CFG, HERE, OUT, bank
from . import health, suggest


def _block(i, source, checked, text):
    return f'\n## {i}\nstatus: ready\nsource: {source}\nchecked: {checked}\n{text.strip()}\n'


def candidates(date):
    out = []
    for s in suggest.accepted(date, 'text'):
        out.append((s['id'], s.get('lane', ''), f"project {s['project']}: {s.get('reply1', '')}".strip(),
                    f"out/suggest/{date.isoformat()}/suggestions.json (pass)", s['draft']))
    p = OUT / 'angles' / f'{date.isoformat()}.json'
    for rec in json.loads(p.read_text()) if p.exists() else []:
        for a in rec.get('accepted', []):
            if a.get('kind') == 'post':
                out.append((a['id'], a.get('lane', ''), a.get('source', ''), f"out/angles/{date.isoformat()}.json (pass)", a['draft']))
    return out


def bank_in(date):
    """Append today's checked finds to the bank. Returns the ids added (idempotent: known ids are skipped)."""
    have = {b['id'] for b in bank()}; added = []
    for i, lane, source, checked, text in candidates(date):
        if i in have or lane not in CFG['lanes']: continue
        with (HERE / 'bank' / f'{lane}.md').open('a') as f: f.write(_block(i, source, checked, text))
        have.add(i); added.append(i)
    return added


def autobatch(date):
    """Build a batch from the first uncovered day in the next ahead_days. Returns a one-line note, or ''."""
    from . import batch
    bc = CFG.get('batch', {}); ahead, n = bc.get('ahead_days', 3), bc.get('auto_days', 3)
    end = dt.date.fromisoformat(CFG['sprint']['end'])
    for k in range(1, ahead + 1):
        d = date + dt.timedelta(days=k)
        if d > end: return ''
        if health.batch_covers(d): continue
        days = min(n, (end - d).days + 1)
        _, slots = batch.build(d, days, bc.get('per_day'), cards=False)
        ok = sum(not s.get('live') and not s.get('held') for s in slots)
        return f'Queued {ok} posts for {d:%a %b %d} to {d + dt.timedelta(days=days - 1):%a %b %d} (batch {d.isoformat()}).'
    return ''
