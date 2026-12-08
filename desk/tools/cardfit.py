#!/usr/bin/env python3
"""Stress a card design with changed data: does the layout still fit and stay exact when the numbers change?

usage: cardfit.py <module> <bank-id>... [--n 4] [--seed 1] [--long] [--out DIR]
Renders each card N times with the numbers changed (each row value and prior x0.55-1.6, daily counts reshuffled,
percentages kept under 100, displays reformatted in the original style) and, with --long, longer row names. The
words of the system key stay as they are. The number check and post check are switched off (the numbers are fake);
every layout, proportion and text-pixel check stays on. A form that cannot draw the changed data must raise
ValueError('unsupported: ...'); that is reported as a skip, not a failure. Exit 1 if any variant has a problem.
Run on the box through workload_budget.py (it opens Firefox once per variant).
"""
import argparse, copy, datetime as dt, json, random, re, sys
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))
from xdesk import card  # noqa: E402

NUM = re.compile(r'\d[\d,]*(?:\.\d+)?')


def reformat(display, old, new):
    """The display scaled by new/old in its own style: same prefix/suffix, decimals and thousands separators
    (a display may use another unit than the value, e.g. value 1750 shown as $1.75B). old=0 means: print new."""
    m = NUM.search(display or '')
    if not m: return display
    s = m.group(0)
    dec = len(s.split('.')[1]) if '.' in s else 0
    v = new if not old else float(s.replace(',', '')) * new / old
    txt = f'{v:,.{dec}f}' if ',' in s else f'{v:.{dec}f}'
    return display[:m.start()] + txt + display[m.end():]


def mutate(s, rnd, long=False):
    s = copy.deepcopy(s)
    rows = s.get('rows', [])
    pct = all('%' in r.get('display', '') for r in rows) and rows
    desc = all(a['value'] >= b['value'] for a, b in zip(rows, rows[1:]))
    for r in rows:
        for k in ('value', 'prior'):
            if k in r:
                old = r[k]; r[k] = round(old * rnd.uniform(.55, 1.6), 2 if isinstance(old, float) else 0)
                if isinstance(old, int): r[k] = max(1, int(r[k]))
                if k == 'value': r['display'] = reformat(r.get('display'), old, r[k])
                else: r['prior_display'] = reformat(r.get('prior_display'), old, r[k])
    if pct:
        for k in ('value', 'prior'):
            tot = sum(r.get(k, 0) for r in rows)
            if len(rows) > 3 and tot > 92:
                for r in rows:
                    if k in r: r[k] = round(r[k] * 88 / tot, 2)
            for r in rows:
                if k in r and r[k] > 99: r[k] = 99
        for r in rows: r['display'] = reformat(r['display'], 0, r['value'])
    if desc: rows.sort(key=lambda r: -r['value'])
    if s.get('rest_share') and pct:
        rs = s['rest_share']
        rs['value'] = round(100 - sum(r['value'] for r in rows), 2); rs['display'] = reformat(rs['display'], 0, rs['value'])
        if 'prior' in rs: rs['prior'] = round(100 - sum(r.get('prior', 0) for r in rows), 2)
    if s.get('series'):   # reshuffle the days; dated rows and "Other days" follow the new counts
        c = s['series']['counts']; rnd.shuffle(c)
        d0 = dt.datetime.strptime(s['series']['start'] + ' 2026', '%b %d %Y')
        idx = {}
        for r in rows:
            try: idx[id(r)] = (dt.datetime.strptime(r['label'] + ' 2026', '%b %d %Y') - d0).days % 365
            except ValueError: pass
        c[:] = [max(0, round(v * rnd.uniform(.5, 1.5))) for v in c]   # new counts, then the dated (hot) days take the biggest
        for r in [r for r in rows if id(r) in idx]:
            k = idx[id(r)]
            rest = [j for j in range(len(c)) if j not in idx.values()]
            j = max(rest, key=lambda j: c[j])
            if c[j] > c[k]: c[j], c[k] = c[k], c[j]
        hot = 0
        for r in rows:
            if id(r) in idx: k = idx[id(r)]; r['value'] = c[k]; r['display'] = str(c[k]); hot += c[k]
        for r in rows:
            if r['label'].lower().startswith('other'): r['value'] = sum(c) - hot; r['display'] = str(r['value'])
    if long:
        for r in rows:
            for k in ('short', 'label'):
                if k in r: r[k] += ' Fund'
    return s


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('module'); ap.add_argument('ids', nargs='+')
    ap.add_argument('--n', type=int, default=4); ap.add_argument('--seed', type=int, default=1)
    ap.add_argument('--long', action='store_true'); ap.add_argument('--out', default=str(Path.home() / 'scratch/x-series/cardfit'))
    a = ap.parse_args()
    base_spec, bad = card.spec, 0
    card.check_numbers = lambda *a, **k: []
    card.check_post = lambda s: []
    for i in a.ids:
        orig = base_spec(i)
        for k in range(a.n):
            rnd = random.Random(f'{a.seed}-{i}-{k}')
            v = mutate(orig, rnd, a.long)
            card.spec = lambda _id, v=v: v
            out = Path(a.out) / a.module / f'{i}-v{k}'
            try:
                r = card.render(i, str(out), 'd:' + a.module)
            except ValueError as e:
                if str(e).startswith('unsupported'): print(f'{i} v{k}: skip ({e})'); continue
                print(f'{i} v{k}: CRASH {e}'); bad += 1; continue
            except (Exception, SystemExit) as e:  # a crash on changed data is a failure of the form
                print(f'{i} v{k}: CRASH {type(e).__name__}: {e}'); bad += 1; continue
            probs = r['problems']
            vals = ', '.join(f"{x.get('short') or x.get('label')}={x['value']}" for x in v.get('rows', []))
            print(f"{i} v{k}: {'ok' if not probs else 'FAIL'}  [{vals}]  {r['png']}")
            for p in probs: print('   ', p)
            bad += bool(probs)
    sys.exit(1 if bad else 0)


if __name__ == '__main__':
    main()
