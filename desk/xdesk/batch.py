"""Scheduled batches: checked bank takes -> dated, timed posts Rahil schedules in X himself.

Nothing here posts or schedules. A batch is out/batches/<start>/ with BATCH.md (paste order), batch.json (the
record) and any lane cards. A take goes into one batch only. Takes whose facts go stale are placed before they do:
  - "latest" / "last report" / "this week" takes: before the next Monday after their source date (Strategy's 8-K day)
  - rwa takes read from a live data page (rwa.xyz, DefiLlama, issuer pages) "as of" / "retrieved" a date: within
    SNAPSHOT_DAYS of that date. Docs and law text don't go stale this way.
Takes with [REFRESH] markers, held or used takes, and takes reserved for a later made day are never batched. A made
day that needs writing on the day (Sat Math, a template, a [REFRESH] take) stays a LIVE slot for Rahil.
"""
import datetime as dt, json, re, subprocess, sys
from .core import CFG, HERE, OUT, bank, take, write_json
from .plan import days as made_days, made_for

BATCHES = OUT / 'batches'
SLOTS = CFG.get('batch', {}).get('slots', ['08:30', '12:00', '16:00', '20:00'])
SNAPSHOT_DAYS = CFG.get('batch', {}).get('snapshot_days', 7)
LANES = ('btc', 'rwa', 'ai')
PERISH = re.compile(r'\b(latest|last report|this week|most recent)\b', re.I)
LIVE_DATA = re.compile(r'app\.rwa\.xyz|llama\.fi|ondo\.finance/usdy\b|superstate\.com|api\.circle\.com|rpc', re.I)   # pages whose numbers move
AS_OF = re.compile(r'\b(?:as of|retrieved|read)\s+(20\d\d-\d\d-\d\d)', re.I)
ISO = re.compile(r'\b(20\d\d)-(\d\d)-(\d\d)\b')
LONG = re.compile(r'\b(Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]* (\d{1,2}), (20\d\d)\b')
MON = {m: i for i, m in enumerate('Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec'.split(), 1)}


def source_date(src):
    """Latest date named in a source line (ISO or 'Nov 23, 2026'), or None."""
    ds = [dt.date(int(y), int(m), int(d)) for y, m, d in ISO.findall(src)]
    ds += [dt.date(int(y), MON[m], int(d)) for m, d, y in LONG.findall(src)]
    return max(ds) if ds else None


def expires(t):
    """Last day the take may go out, or None if it doesn't go stale."""
    sd = source_date(t.get('source', ''))
    if not sd: return None
    if PERISH.search(t['text']): return sd + dt.timedelta(days=(7 - sd.weekday()) % 7 or 7) - dt.timedelta(days=1)
    snap = AS_OF.findall(t.get('source', ''))
    if t['lane'] == 'rwa' and snap and LIVE_DATA.search(t.get('source', '')):
        return min(map(dt.date.fromisoformat, snap)) + dt.timedelta(days=SNAPSHOT_DAYS)
    return None


def batched_ids():
    """Takes reserved by a batch. A held slot (failed preflight) reserves nothing."""
    out = set()
    for p in BATCHES.glob('*/batch.json'):
        out |= {s['id'] for s in json.loads(p.read_text())['slots'] if s.get('id') and not s.get('held')}
    return out


def _norm(t): return re.sub(r'\s+', ' ', (t or '').lower()).strip()[:240]


def _likeness(a, b):
    """2.0 for the same text in full (normalized), else the similarity of the first 240 characters (0-1)."""
    fa, fb = re.sub(r'\s+', ' ', (a or '').lower()).strip(), re.sub(r'\s+', ' ', (b or '').lower()).strip()
    if fa and fa == fb: return 2.0
    import difflib
    return difflib.SequenceMatcher(None, _norm(a), _norm(b)).ratio()


def slot_for(text, date, with_score=False):
    """The batch slot dated `date` whose post text this is (a card post's text is its teaser, not the take), or None.
    with_score=True returns (slot, similarity) so callers can rank it against other matches."""
    best, score = None, 0.0
    for p in BATCHES.glob('*/batch.json'):
        for s in json.loads(p.read_text())['slots']:
            if s.get('date') != date.isoformat() or not s.get('id') or s.get('held') or not s.get('text'): continue
            r = _likeness(text, s['text'])
            if r > score: best, score = s, r
    hit = best if score >= 0.6 else None
    return (hit, score if hit else 0.0) if with_score else hit


def made_problem(t, d):
    """Why a made day's take cannot be scheduled ahead for day d (None = it can)."""
    if not t: return 'not a bank take'
    if t.get('status') != 'ready': return f"take is {t.get('status')}"
    if t.get('used'): return 'take already used'
    if '[REFRESH' in t['text']: return 'needs [REFRESH] numbers on the day'
    if t['id'] in batched_ids(): return 'already in another batch'
    e = expires(t)
    if e and e < d: return f'went stale after {e}'
    return None


def pool(start, end):
    """Ready takes free for this window, per lane, soonest-to-expire first."""
    made = {x['id'] for x in made_days() if x['kind'] == 'bank'}      # made takes keep their own day
    skip = batched_ids() | made
    out = {l: [] for l in LANES}
    for b in bank():
        if b.get('status') != 'ready' or b.get('used') or b['id'] in skip or '[REFRESH' in b['text']: continue
        e = expires(b)
        if e and e < start: continue
        out[b['lane']].append((e or dt.date.max, b['id'], e))
    return {l: sorted(v, key=lambda x: x[0]) for l, v in out.items()}


def _pick(q, d):
    for i, (_, bid, e) in enumerate(q):
        if not e or e >= d: return q.pop(i)[1], e
    return None, None


def plan(start, n_days, per_day=None):
    per_day = per_day or len(SLOTS)
    end = start + dt.timedelta(days=n_days - 1)
    q, slots, total = pool(start, end), [], {l: 0 for l in LANES}
    for k in range(n_days):
        d = start + dt.timedelta(days=k); used_lanes = []
        m = made_for(d)
        if m:
            t = take(m['id']) if m['kind'] == 'bank' else None
            why = made_problem(t, d)
            s = {'date': d.isoformat(), 'time': SLOTS[0], 'lane': m.get('lane', ''), 'made': True}
            if why:
                if m['kind'] == 'bank':   # never print the take's (possibly stale) copy as if it could go out
                    s.update(live=True, live_reason=why, title=m['id'],
                             text=f"Refresh {m['id']} against its source on the day, or post another take.")
                else: s.update(live=True, title=m['title'], text=m.get('text', ''))
            else:
                s.update(id=t['id'])
                if expires(t): s['expires'] = expires(t).isoformat()
            slots.append(s); used_lanes.append(s['lane']); total[s['lane']] = total.get(s['lane'], 0) + 1
        for time in SLOTS[len(used_lanes):per_day]:
            order = sorted(LANES, key=lambda l: (used_lanes.count(l), total[l], LANES.index(l)))
            for lane in order:
                bid, e = _pick(q[lane], d)
                if bid:
                    slots.append({'date': d.isoformat(), 'time': time, 'lane': lane, 'id': bid,
                                  **({'expires': e.isoformat()} if e else {})}); used_lanes.append(lane); total[lane] += 1; break
    return slots


def preflight(text):
    r = subprocess.run([sys.executable, CFG['preflight'], '--json', '--text', text], capture_output=True, text=True)
    try: return json.loads(r.stdout)
    except ValueError: return {'result': 'ERROR', 'findings': [r.stderr.strip()[-300:]]}


def build(start, n_days, per_day=None, cards=True):
    folder = BATCHES / start.isoformat()
    if (folder / 'batch.json').exists(): raise ValueError(f'{folder.name} already exists; remove it to rebuild')
    slots = plan(start, n_days, per_day)
    for s in slots:
        if s.get('live'): continue
        t = take(s['id']); s['text'], s['source'] = t['text'], t.get('source', '')
        spec = HERE / 'cards' / f'{s["id"]}.json'
        if cards and spec.exists():
            from . import card
            r = card.render(s['id'], str(folder / 'cards'))
            if not r['problems']:
                s['card'] = str((folder / 'cards' / f'{s["id"]}.png').relative_to(folder))
                s['text'] = json.loads(spec.read_text())['post']
            else: s['card_problems'] = r['problems']
        pf = preflight(s['text']); s['preflight'] = pf['result']
        from .voice import violations                      # warn only: bank posts were already fact-checked
        voice = [f'WARN reads machine-written ({v}): rewrite in your words' for v in violations(s['text'])]
        if pf['findings'] or voice: s['findings'] = list(pf['findings']) + voice
        if pf['result'] != 'PASS': s['held'] = True   # not in the paste order and reserves nothing; fix and rebuild
    write_json(folder / 'batch.json', {'built': dt.date.today().isoformat(), 'start': start.isoformat(),
                                       'days': n_days, 'timezone': CFG['timezone'], 'slots': slots})
    for p in (folder / 'cards').glob('*.html'): p.unlink()
    (folder / 'BATCH.md').write_text(markdown(slots, start, n_days))
    return folder, slots


def markdown(slots, start, n_days):
    sched = [s for s in slots if not s.get('live') and not s.get('held')]
    held = [s for s in slots if s.get('held')]
    out = [f'# X batch from {start:%a %b %-d}, {n_days} days', '',
           f'{len(sched)} posts to schedule in X (times {CFG["timezone"]}), {len(slots) - len(sched) - len(held)} LIVE slots you write on the day'
           + (f', {len(held)} HELD (failed preflight; not scheduled, take not reserved).' if held else '.'),
           'Schedule each one in the X composer (clock icon). Attach the card where one is listed.',
           'Nothing here is posted for you. The nightly log matches what went out against this batch.', '']
    day = None
    for s in slots:
        if s['date'] != day:
            day = s['date']; out += [f'## {dt.date.fromisoformat(day):%a %b %-d}', '']
        tag = s['lane'] or 'any'
        if s.get('live'):
            out += [f'### {s["time"]} · {tag} · LIVE: {s["title"]}', '']
            if s.get('live_reason'): out += [f'**Why LIVE:** {s["live_reason"]}', '']
            out += [s.get('text') or '(write on the day)', '']; continue
        if s.get('held'):
            out += [f'### {s["time"]} · {tag} · HELD `{s["id"]}`: preflight {s["preflight"]}, do not schedule', '',
                    '; '.join(map(str, s.get('findings', []))), '']; continue
        out += [f'### {s["time"]} · {tag} · `{s["id"]}`' + (' · made' if s.get('made') else ''), '']
        if s.get('card'): out += [f'Card: `{s["card"]}` (design review pending)', '']
        if s.get('expires'): out += [f'Goes stale after {s["expires"]}: don\'t move it later.', '']
        if s['preflight'] != 'PASS': out += [f'**Preflight {s["preflight"]}:** ' + '; '.join(map(str, s.get('findings', []))), '']
        elif any(str(f).startswith('WARN reads machine') for f in s.get('findings', [])):
            out += ['**Voice:** ' + '; '.join(str(f)[5:] for f in s['findings'] if str(f).startswith('WARN reads machine')), '']
        out += ['```', s['text'], '```', '', f'Source: {s["source"]}', '']
    return '\n'.join(out)

