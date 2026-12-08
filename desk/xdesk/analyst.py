"""Reach by target account, format, lane and reply speed: the X analytics export joined with the desk log.

Parsing reuses the hub's x-growth metrics.py (alias map + "x normal"), so both read exports the same way.
"""
import csv, datetime as dt, importlib.util, statistics, sys
from .core import CFG, OUT, POSTS, private_dir, rows, status_time, parse_status

MIN_N = 4  # fewer replies than this to an account: shown, never ranked


def _metrics():
    spec = importlib.util.spec_from_file_location('xg_metrics', CFG['metrics_script'])
    m = importlib.util.module_from_spec(spec); sys.modules['xg_metrics'] = m  # dataclasses need the module registered
    spec.loader.exec_module(m); return m


def roster():
    p = private_dir() / 'targets.csv'
    if not p.exists(): return {}
    with p.open() as f: return {r['handle'].lstrip('@').lower(): r for r in csv.DictReader(f) if r.get('handle')}


def _med(v):
    v = [x for x in v if x is not None]
    return statistics.median(v) if v else None


def _f(x, d=0): return '-' if x is None else f'{x:,.{d}f}'


def analyze(paths):
    M = _metrics(); posts, notes = M.load(paths, {}); M.set_baselines(posts, dt.timedelta(hours=48))
    log = {r['status_id']: r for r in rows(POSTS)}; ros = roster()
    joined, unlogged = [], 0
    for p in posts:
        r = log.get(p.id)
        if not r: unlogged += 1
        joined.append((p, r or {}))
    def group(keyf):
        g = {}
        for p, r in joined:
            k = keyf(p, r)
            if k: g.setdefault(k, []).append((p, r))
        return g
    out = [f'# X desk analysis · {dt.date.today():%b %d, %Y}', '', f'{len(posts)} rows in the export, {len(posts) - unlogged} matched to the desk log. '
           'Medians; "x normal" is impressions over his normal original post when it went out (needs 5 settled earlier posts).']
    out += [f'- note: {n}' for n in notes]
    out += ['', '## By format', '| Format | n | Median impressions | Median x normal | Profile visits | Follows |', '| --- | --- | --- | --- | --- | --- |']
    fmt = group(lambda p, r: r.get('tier') or ('reply' if p.is_reply else 'unlogged post'))
    for k, v in sorted(fmt.items(), key=lambda x: -len(x[1])):
        out.append(f'| {k} | {len(v)} | {_f(_med([p.m["impressions"] for p, _ in v]))} | {_f(_med([p.x_normal for p, _ in v]), 2)} | '
                   f'{_f(sum(p.m["profile_visits"] or 0 for p, _ in v))} | {_f(sum(p.m["follows"] or 0 for p, _ in v))} |')
    out += ['', '## By lane', '| Lane | n | Median impressions | Profile visits | Follows |', '| --- | --- | --- | --- | --- |']
    for k, v in sorted(group(lambda p, r: r.get('lane')).items()):
        out.append(f'| {CFG["lanes"].get(k, k)} | {len(v)} | {_f(_med([p.m["impressions"] for p, _ in v]))} | '
                   f'{_f(sum(p.m["profile_visits"] or 0 for p, _ in v))} | {_f(sum(p.m["follows"] or 0 for p, _ in v))} |')
    acc = group(lambda p, r: r.get('target'))
    rank = []
    for h, v in acc.items():
        n = len(v); pv = sum(p.m['profile_visits'] or 0 for p, _ in v); fo = sum(p.m['follows'] or 0 for p, _ in v)
        rank.append((h, n, _med([p.m['impressions'] for p, _ in v]), pv / n, fo / n, ros.get(h, {}).get('lane', '')))
    out += ['', '## By target account (replies and quotes)', f'Ranked by follows, then profile visits, per reply; accounts with fewer than {MIN_N} are listed unranked.',
            '| Account | Lane | n | Median impressions | Profile visits / reply | Follows / reply |', '| --- | --- | --- | --- | --- | --- |']
    ranked = sorted([r for r in rank if r[1] >= MIN_N], key=lambda r: (-r[4], -r[3]))
    for h, n, mi, pv, fo, lane in ranked + sorted([r for r in rank if r[1] < MIN_N], key=lambda r: -r[1]):
        out.append(f'| @{h} | {lane or "-"} | {n}{"" if n >= MIN_N else " (small)"} | {_f(mi)} | {pv:.2f} | {fo:.2f} |')
    if len(ranked) >= 6:
        out.append('\nDrop candidates (lowest return, 4+ replies): ' + ', '.join(f'@{r[0]}' for r in ranked[-3:]))
    if ros:
        silent = sorted(h for h in ros if h not in acc)
        if silent: out.append('On the lists but not replied to in this export: ' + ', '.join(f'@{h}' for h in silent))
    out += ['', '## Reply speed', 'Minutes from their post to his reply, from the status ids (exact).', '| Speed | n | Median impressions |', '| --- | --- | --- |']
    buckets = {'under 15 min': [], '15 to 30 min': [], '30 to 120 min': [], 'over 2 h': []}
    for p, r in joined:
        par = parse_status(r.get('parent_url', ''))
        if not par or not p.id.isdigit() or r.get('tier') not in ('reply', 'quote'): continue
        mins = (status_time(p.id) - status_time(par[1])).total_seconds() / 60
        k = 'under 15 min' if mins < 15 else '15 to 30 min' if mins < 30 else '30 to 120 min' if mins < 120 else 'over 2 h'
        buckets[k].append(p.m['impressions'])
    for k, v in buckets.items(): out.append(f'| {k} | {len(v)} | {_f(_med(v))} |')
    out += ['', 'Small samples: no decision on fewer than 5 posts in a row of any table. Change one thing a week.']
    text = '\n'.join(out); p = OUT / 'analysis' / f'{dt.date.today().isoformat()}.md'; p.parent.mkdir(parents=True, exist_ok=True); p.write_text(text + '\n')
    return text
