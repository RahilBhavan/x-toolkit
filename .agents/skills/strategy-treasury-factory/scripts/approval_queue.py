# design-owner: client:Strategy because this orders its weekly treasury drafts for human approval.
"""Assemble the week's approval queue: 12 slots (two a day, Tuesday to Sunday), only fact-checked drafts, varied and new against history.

Usage:
  approval_queue.py build  --run RUN --factory FACTORY [--start YYYY-MM-DD]   -> RUN/QUEUE.md, RUN/queue.json, RUN/APPROVAL.json
  approval_queue.py record --run RUN --factory FACTORY                        -> appends the approvers' approve/reject decisions to FACTORY/history.json

Inputs in RUN: package/posts.json (image cards), drafts/posts.json (text posts), factcheck/*.json (verdicts, either
{id: {verdict}} or [{id, verdict}]), design.json ({id: "pass"|"fail"} from the scripted design checks).
Eligibility: fact-check verdict "pass" (a "fix" counts only after its replacement copy is applied and re-checked, so it
re-enters as "pass"), and, for images, a passing design check. A model verdict is never approval: every slot starts
"awaiting approval". Nothing is posted or scheduled by this script; slot times are suggestions.
"""
import argparse, hashlib, json, os
from datetime import date, timedelta
from pathlib import Path

THEMES = ['whiteout', 'blackout', 'orangeout']
_ROOT = Path(__file__).resolve().parents[4]
STRICT = os.environ.get('STRATEGY_STRICT', '0' if (_ROOT / 'scripts/workload_budget.py').exists() else '1') == '1'
SLOTS = ['09:30 ET', '16:00 ET']
DAYS = 6  # Tue-Sun: the next weekly 8-K lands on Monday morning and would block a Monday slot
CAP = DAYS * len(SLOTS)
REPEAT_DAYS = 21
# Image cards inherit the strength of the signals they illustrate (references/chart-catalog.md).
# Cards that make the same claim in different forms: at most one per week (blind review: N01 repeats H01's 2026 rise).
SAME_CLAIM = {'N01': 'ytd-rise', 'H01': 'ytd-rise', 'W01': 'weekly-buys', 'C06': 'buy-price'}
CARD_SIGNALS = {'W01': ['purchase', 'pace', 'pause'], 'W02': ['atm'], 'W03': ['repurchase'], 'A01': ['atm_capacity'], 'A02': ['atm', 'ytd'],
                'H01': ['milestone', 'pause', 'sale'], 'N01': ['milestone', 'ytd'], 'C01': ['purchase', 'ytd'], 'C02': ['atm'],
                'C06': ['price_vs_cost'], 'R01': ['strc_rate'], 'S01': ['reserve']}  # the same angle (card or signal kind) waits three weeks unless its numbers changed

def load(p, default):
    return json.loads(Path(p).read_text()) if Path(p).exists() else default

def theme_images(p, pkg):
    """The card in every theme it may be posted in: the round's chart plus each variant."""
    if not p.get('image'): return []
    base = Path(pkg) / p['image']; rd = base.parent.parent
    return [base] + sorted((rd / 'variants').glob(f"*/charts/{base.name}"))

def content_hash(p, pkg):
    """What a checker saw: copy, source reply, alt and, for a card, its image. Strict (publishing) installs bind every
    theme version, since any of them may be posted and the checker is told to open all three; the hub's draft queue,
    which a person reviews by hand before posting, binds the default render its checks covered."""
    h = hashlib.sha256(json.dumps([p.get('copy'), p.get('source_reply'), p.get('alt')]).encode())
    for f in (theme_images(p, pkg) if STRICT else theme_images(p, pkg)[:1]): h.update(f.read_bytes())
    return h.hexdigest()[:20]

def slot_code(files, slot, week_end, snapshot=None):
    """Approval code for one slot: exactly what will be published (text, reply, alt, image bytes), when, in which week and
    against which filings (a queue rebuilt after a new filing gets new codes, so it needs fresh approvals)."""
    h = hashlib.sha256(json.dumps([files['copy'], files['source_reply'], files['alt'], slot, week_end] + ([sorted(snapshot)] if snapshot is not None else [])).encode())
    if files['image'] is not None: h.update(files['image'])
    return h.hexdigest()[:10]

def checked_post(run, pid):
    return next(p for p in posts(run) if p['id'] == pid)

def posts(run):
    return [dict(p, format='image', _pkg=str(Path(run) / 'package')) for p in load(Path(run) / 'package/posts.json', [])] + \
           [dict(p, _pkg=str(Path(run) / 'package')) for p in load(Path(run) / 'drafts/posts.json', [])]

def request(run, name, ids=None, drafter=None):
    """Record what is sent to a checker; its verdict file factcheck/<name>.json then counts only for unchanged content.
    Strict mode: the drafter is named (the checker must differ) and a week allows one check plus one re-check."""
    fc = Path(run) / 'factcheck'; fc.mkdir(exist_ok=True)
    if STRICT:
        if not drafter: raise SystemExit('Name the drafting Bot with --drafter')
        import re
        if not re.fullmatch(rf'check-{Path(run).name}(-recheck)?', name or ''): raise SystemExit(f'Name the check check-{Path(run).name} (first) or check-{Path(run).name}-recheck')
        if len(list(fc.glob('*.request.json'))) >= 2: raise SystemExit('This week already had its check and one re-check; held posts stay held')
    sent = {p['id']: content_hash(p, p['_pkg']) for p in posts(run) if not ids or p['id'] in ids}
    body = json.dumps({'drafter': drafter, 'hashes': sent} if drafter else sent, indent=1) + '\n'
    if STRICT:  # a request is never rewritten: re-recording it would let an old verdict cover new content
        try: fd = os.open(fc / f'{name}.request.json', os.O_CREAT | os.O_EXCL | os.O_WRONLY)
        except FileExistsError: raise SystemExit(f'{name} was already requested; a new version needs the re-check request (or waits for next week)')
        with os.fdopen(fd, 'w') as fh: fh.write(body)
    else: (fc / f'{name}.request.json').write_text(body)
    return sent

def verdicts(run):
    """Verdicts bound to content: a verdict counts only if its request recorded the post's current hash."""
    now = {p['id']: content_hash(p, p['_pkg']) for p in posts(run)}; out = {}
    files = [f for f in (Path(run) / 'factcheck').glob('*.json') if not f.name.endswith('.request.json')] if (Path(run) / 'factcheck').exists() else []
    for f in sorted(files, key=lambda f: f.stat().st_mtime):  # later checks override earlier ones
        req = load(f.with_name(f.stem + '.request.json'), {}); d = json.loads(f.read_text())
        drafter = req.get('drafter') if 'hashes' in req else None; req = req.get('hashes', req)
        checker = d.get('checker') if isinstance(d, dict) else None
        if STRICT and not (drafter and checker and str(checker).strip().lower() != str(drafter).strip().lower()): continue  # self-checks never count
        if STRICT and f.stat().st_mtime < f.with_name(f.stem + '.request.json').stat().st_mtime: continue  # a verdict older than its request
        rows = d if isinstance(d, list) else [dict(v, id=k) for k, v in d.items() if isinstance(v, dict) and 'verdict' in v]
        for r in rows:
            if r['id'] in now: out[r['id']] = r['verdict'] if req.get(r['id']) == now[r['id']] else 'stale (content changed since the check)'
    return out

def dec(v): return v if isinstance(v, str) else (v or {}).get('decision', 'pending')

def copy_hash(p): return hashlib.sha256(' '.join(p['copy']).encode()).hexdigest()[:16]
# An image card's finding is its headline: weekly copy changes its dates, but an unchanged headline is the same post again.
def finding(p, heads): return hashlib.sha256(' '.join(heads.get(p['id'], p['copy'])).encode()).hexdigest()[:16] if p['format'] == 'image' else copy_hash(p)
def angle(p): return p.get('angle_key') or (p['id'] if p.get('format') == 'image' else p.get('angle') or p['id'])

def build(run, factory, start=None):
    run, factory = Path(run).resolve(), Path(factory).resolve()
    hist = load(factory / 'history.json', []); vd = verdicts(run); design = load(run / 'design.json', {})
    images = [dict(p, format='image') for p in load(run / 'package/posts.json', [])]
    specs = load(run / 'package/figure-specs.json', []); heads = {s['id']: s['headline'] for s in specs}
    form = {s['id']: s['relationship'] for s in specs}
    sig = {}
    for x in load(run / 'signals.json', {'signals': []})['signals']: sig[x['kind']] = max(sig.get(x['kind'], 0), x['strength'])
    for p in images: p.setdefault('strength', max([sig.get(k, 0) for k in CARD_SIGNALS.get(p['id'], [])] + [1]))
    texts = load(run / 'drafts/posts.json', [])
    week_end = json.loads((run / 'STATUS.json').read_text())['week_end'] if (run / 'STATUS.json').exists() else run.name
    first = date.fromisoformat(start) if start else date.fromisoformat(week_end) + timedelta(days=2)  # Tuesday after the Monday 8-K
    used_hash = {h.get('finding_hash') or h.get('copy_hash') for h in hist} - {None}  # approved and rejected alike never return unchanged
    recent = {h['angle'] for h in hist if h.get('angle') and h.get('slot_date') and h.get('decision') not in ('reject', 'posted') and date.fromisoformat(h['slot_date']) >= first - timedelta(days=REPEAT_DAYS)}
    last_theme = {h['id']: h.get('theme') for h in hist if h.get('theme') and h.get('decision') != 'reject'}
    held, pool = [], []
    for p in images + texts:
        why = [] if vd.get(p['id']) == 'pass' else [f"fact check: {vd.get(p['id'], 'not run')}"]
        if p['format'] == 'image' and design.get(p['id']) != 'pass': why.append(f"design check: {design.get(p['id'], 'not run')}")
        if finding(p, heads) in used_hash: why.append('same finding already decided in an earlier week' if p['format'] == 'image' else 'same copy already decided in an earlier week')
        elif angle(p) in recent and not (p.get('numbers_changed') or p['format'] == 'image'):  # a weekly card with a new finding may run every week
            why.append(f'same angle queued within {REPEAT_DAYS} days')
        (held if why else pool).append((p, why))
    pool = [p for p, _ in pool]
    # Strongest first (signal strength from the scout, else image cards ahead of text), then interleave images and text.
    key = lambda p: (-(p.get('strength') or (3 if p['format'] == 'image' else 2)), p['id'])
    im = sorted([p for p in pool if p['format'] == 'image'], key=key); tx = sorted([p for p in pool if p['format'] != 'image'], key=key)
    # Interleave image and text; an image may not repeat the previous image's chart form, so consecutive days differ.
    order, last_form, claims = [], None, set()
    while (im or tx) and len(order) < CAP:
        if im:
            j = next((i for i, p in enumerate(im) if form.get(p['id']) != last_form and SAME_CLAIM.get(p['id'], p['id']) not in claims), None)
            if j is not None: p = im.pop(j); order.append(p); last_form = form.get(p['id']); claims.add(SAME_CLAIM.get(p['id'], p['id']))
            elif not tx: break
        if tx and len(order) < CAP: order.append(tx.pop(0))
        if not im and not tx: break
    snapshot = sorted(x['id'] for x in load(factory / 'sources.json', []))
    slots, prev_theme, k = [], None, 0
    for i, p in enumerate(order):
        d = first + timedelta(days=i // 2); s = {'slot': f'{d.isoformat()} {SLOTS[i % 2]}', 'slot_date': d.isoformat(), 'id': p['id'], 'format': p['format'],
                                                   'pillar': p.get('pillar'), 'angle': angle(p), 'form': form.get(p['id'], 'text'), 'strength': p.get('strength'), 'copy': p['copy'], 'source_reply': p.get('source_reply'),
                                                   'alt': p.get('alt'), 'copy_hash': copy_hash(p), 'finding_hash': finding(p, heads), 'status': 'awaiting approval'}
        if p['format'] == 'image':
            # Rotate themes: never the same as the previous image slot or this card's theme last time.
            # Cycle through the three themes, skipping one that repeats the previous image or this card's last theme.
            order_t = THEMES[k % 3:] + THEMES[:k % 3]
            theme = next((t for t in order_t if t != prev_theme and t != last_theme.get(p['id'])), next(t for t in order_t if t != prev_theme))
            prev_theme = theme; k = THEMES.index(theme) + 1; ver = Path(p['image']).parts[1]
            s.update(theme=theme, image=str(run / 'package/rounds' / ver / ('charts' if theme == 'whiteout' else f'variants/{theme}/charts') / f"{p['id']}.png"))
        files = {'copy': '\n\n'.join(s['copy']).strip(), 'source_reply': (s.get('source_reply') or '').strip() or None, 'alt': (s.get('alt') or '').strip() or None if s.get('image') else None,
                 'image': Path(s['image']).read_bytes() if s.get('image') and Path(s['image']).exists() else None}
        s['code'] = slot_code(files, s['slot'], week_end, snapshot); slots.append(s)
    missing = [s['image'] for s in slots if s.get('image') and not Path(s['image']).exists()]
    if missing: raise SystemExit('Queued images missing (run the render stage): ' + ', '.join(missing))
    overflow = [p['id'] for p in im + tx]  # checked and new, but past the 12 slots: first in line next week
    empty = CAP - len(slots)
    q = {'week_end': week_end, 'slots': slots, 'empty_slots': empty, 'held': [{'id': p['id'], 'why': w} for p, w in held], 'overflow': overflow,
         'rule': 'Drafts only. A named approver decides each slot; nothing is posted by building this queue.'}
    q['sources_snapshot'] = snapshot  # filings known when the queue was built
    (run / 'queue.json').write_text(json.dumps(q, indent=1) + '\n')
    approval = load(run / 'APPROVAL.json', {})
    (run / 'APPROVAL.json').write_text(json.dumps({s['id']: approval.get(s['id'], 'pending') for s in slots}, indent=1) + '\n')  # kept decisions survive a rebuild
    md = [f'# Strategy queue, week ending {week_end}', '', 'Drafts only. Approve or reject each id (named person; `factory.py approve`). Nothing is posted by building this queue.', '']
    for s in slots:
        md += [f"## {s['slot']} · {s['id']} · {s['format']}" + (f" · {s['theme']}" if s.get('theme') else '') + f" · approval code {s['code']}", '', *s['copy'], '']
        if s.get('image'): md += [f"Image: `{s['image']}`", '', f"Alt: {s['alt']}", '']
        if s.get('source_reply'): md += [f"Source reply: {s['source_reply']}", '']
    if empty: md += [f'**{empty} slot(s) empty**: not enough checked, new drafts. Fill from the post bank or leave empty; never pad with unchecked posts.', '']
    if overflow: md += ['## Checked, no slot this week', '', 'Lower priority than the queued posts (signal strength, one chart form per day, one card per claim); they are first in line next week if their numbers still hold.', ''] + [f'- {i}' for i in overflow] + ['']
    if held: md += ['## Held back', ''] + [f"- {h['id']}: {'; '.join(h['why'])}" for h in q['held']]
    (run / 'QUEUE.md').write_text('\n'.join(md) + '\n')
    return q

def record(run, factory):
    run, factory = Path(run), Path(factory); q = json.loads((run / 'queue.json').read_text()); ok = json.loads((run / 'APPROVAL.json').read_text())
    hist = load(factory / 'history.json', []); have = {(h['week_end'], h['id']) for h in hist}
    # Approvals and rejections are both history: a rejected draft must not return unchanged next week.
    add = [dict({k: s.get(k) for k in ('id', 'slot_date', 'angle', 'copy_hash', 'finding_hash', 'theme', 'pillar', 'format')}, week_end=q['week_end'], decision=dec(ok[s['id']]), decided_by=(ok[s['id']].get('by') if isinstance(ok[s['id']], dict) else 'APPROVAL.json'))
           for s in q['slots'] if dec(ok.get(s['id'])) in ('approve', 'reject') and (q['week_end'], s['id']) not in have]
    (factory / 'history.json').write_text(json.dumps(hist + add, indent=1) + '\n')
    return add

if __name__ == '__main__':
    p = argparse.ArgumentParser(); p.add_argument('cmd', choices=['build', 'record', 'request']); p.add_argument('--name'); p.add_argument('--ids'); p.add_argument('--drafter'); p.add_argument('--run', required=True); p.add_argument('--factory', required=True); p.add_argument('--start')
    a = p.parse_args()
    if a.cmd == 'request':
        print(json.dumps(request(a.run, a.name, set(a.ids.split(',')) if a.ids else None, a.drafter))); raise SystemExit
    if a.cmd == 'build':
        q = build(a.run, a.factory, a.start); print(json.dumps({'slots': len(q['slots']), 'empty': q['empty_slots'], 'held': q['held'], 'overflow': q['overflow']}))
    else:
        print(json.dumps({'recorded': [h['id'] for h in record(a.run, a.factory)]}))
