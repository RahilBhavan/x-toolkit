"""The made-post calendar: one planned thing a day for the sprint, built from the checked bank."""
import datetime as dt, json
from .core import HERE, SCHED, bank, take, write_json
from .contract import sprint_bounds

PLAN = HERE / 'made.json'
COMMITMENT = ("Posting daily for 30 days on three things: Bitcoin treasuries, tokenization and AI engineering.\n\n"
              "Numbers from filings and chain data, sourced in the replies.\n\nEvery Monday: what Strategy's 8-K changed.")
WEEK3 = ("This week in three numbers:\n\nBitcoin: [number + what]\nTokenized funds: [number + what]\n"
         "My agents: [number + what]\n\nSources in the replies.")
FIXED_SERIES = {'Tue': ['rwa-020', 'rwa-021', 'rwa-022', 'rwa-023'], 'Wed': ['ai-022', 'ai-023', 'ai-024', 'ai-025'],
                'Sun': ['btc-018', 'btc-019', 'btc-020', 'btc-021']}
FIRST = {'2026-11-28': 'btc-006'}                         # preferreds explainer, planned Nov 24
RWA_EVERGREEN = {f'rwa-{i:03d}' for i in range(24, 47)} - {'rwa-045'}


def build():
    start, end = sprint_bounds()
    ready = [b for b in bank() if b.get('status') == 'ready' and not b.get('used')]
    ids = {b['id'] for b in ready}
    reserved = {i for v in FIXED_SERIES.values() for i in v} | set(FIRST.values())
    pool = {l: [b['id'] for b in ready if b['lane'] == l and b['id'] not in reserved] for l in ('btc', 'rwa', 'ai')}
    series = {k: [i for i in v if i in ids] for k, v in FIXED_SERIES.items()}
    ship = {p['ship']: p for p in SCHED['products']}
    out, rot, d = [], 0, start
    while d <= end:
        k, wd = d.isoformat(), d.strftime('%a')
        if k == start.isoformat(): e = {'kind': 'text', 'lane': '', 'title': 'Commitment post (pin it)', 'text': COMMITMENT}
        elif wd == 'Mon': e = {'kind': 'satmath', 'lane': 'btc', 'title': 'Sat Math: Strategy 8-K, within an hour of filing'}
        elif k in ship: e = {'kind': 'product', 'lane': 'btc', 'title': f'Release post: {ship[k]["name"]}', 'what': ship[k]['what'],
                             'fallback': {'kind': 'text', 'title': 'Week in three numbers', 'text': WEEK3}}
        elif wd == 'Fri': e = {'kind': 'text', 'lane': '', 'title': 'Week in three numbers', 'text': WEEK3}
        elif k in FIRST and FIRST[k] in ids: e = {'kind': 'bank', 'id': FIRST[k]}
        elif wd in series and series[wd]: e = {'kind': 'bank', 'id': series[wd].pop(0)}
        else:
            e = None
            for _ in range(3):
                lane = ('btc', 'rwa', 'ai')[rot % 3]; rot += 1; q = pool[lane]
                if lane == 'rwa' and d > dt.date(2026, 12, 1): q.sort(key=lambda i: i not in RWA_EVERGREEN)
                if q: e = {'kind': 'bank', 'id': q.pop(0)}; break
            e = e or {'kind': 'text', 'lane': '', 'title': 'Fresh take from today\'s news', 'text': ''}
        if e['kind'] == 'bank': e['lane'] = take(e['id'])['lane']
        out.append({'date': k, **e}); d += dt.timedelta(days=1)
    write_json(PLAN, {'built': dt.date.today().isoformat(), 'days': out})
    return out


def days():
    return json.loads(PLAN.read_text())['days'] if PLAN.exists() else build()


def made_for(date):
    """Today's planned made thing with its text resolved, or None outside the sprint."""
    e = next((x for x in days() if x['date'] == date.isoformat()), None)
    if not e: return None
    e = dict(e)
    if e['kind'] == 'bank':
        t = take(e['id']) or {}
        e.update(title=f'`{e["id"]}`', text=t.get('text', ''), source=t.get('source', ''), used=bool(t.get('used')))
    return e


def reserved_from(date):
    return {x['id'] for x in days() if x['kind'] == 'bank' and x['date'] >= date.isoformat()}


def ammo(date, n=12):
    """Ready takes not reserved for a made slot: the checked facts Grok may use in quick drafts."""
    from .batch import batched_ids
    res = reserved_from(date) | batched_ids(); out, lanes = [], {}
    for b in bank():
        if b.get('status') != 'ready' or b.get('used') or b['id'] in res or '[REFRESH' in b['text']: continue
        lanes.setdefault(b['lane'], []).append(b)
    while len(out) < n and any(lanes.values()):
        for l in ('btc', 'rwa', 'ai'):
            if lanes.get(l) and len(out) < n: out.append(lanes[l].pop(0))
    return out
