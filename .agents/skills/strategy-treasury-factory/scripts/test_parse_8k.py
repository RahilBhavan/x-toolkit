# design-owner: client:Strategy because this tests extraction of its treasury filings.
"""Parser regression test: every archived weekly 8-K must reproduce the hand-checked 2026 rows exactly.

Usage: test_parse_8k.py PACKAGE [FACTORY]   (a package with sources.json, evidence/analysis.json, evidence/atm-inputs.csv)
Exit 0 only when holdings, USD Reserve/Cash and ATM rows all match and no block is unreadable.
"""
import csv, json, sys
from decimal import Decimal
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from parse_8k import parse

def run(pkg):
    a = json.loads((pkg / 'evidence/analysis.json').read_text())
    srcs = [s for s in json.loads((pkg / 'sources.json').read_text()) if 'sec.gov' in s['url']]
    got, cash, atm, problems = {}, {}, set(), []
    for s in srcs:
        p = parse((pkg / s['cached_path']).read_text(), s['url'])
        for r in p['holdings']: got[(r['period_start'], r['period_end'])] = r
        for c in p['cash']: cash[c['as_of']] = c
        for r in p['atm']: atm.add((r['period_start'], r['period_end'], r['security'], Decimal(str(r['net_proceeds_m'])), Decimal(str(r['shares_sold']))))
        problems += [f"{s['id']}: {x}" for x in p['problems']]
    fails = []
    for t in a['holdings']:
        g = got.get((t['period_start'], t['period_end']))
        if not g: fails.append(f"missing holdings {t['period_start']}–{t['period_end']}"); continue
        exp = {'btc_purchased': t['btc_purchased'], 'btc_sold': t['btc_sold'], 'btc_held': int(t['btc_held']), 'cost_usd_b': float(t['cost_usd_b']), 'avg_cost_usd': float(t['avg_cost_usd'])}
        if t['btc_purchased']: exp.update(purchase_usd_m=float(t['purchase_usd']), avg_purchase_price_usd=float(t['avg_purchase_price_usd']))
        bad = {k: (g[k], v) for k, v in exp.items() if abs(float(g[k] or 0) - float(v)) > 1e-6}
        if bad: fails.append(f"holdings {t['period_start']}: {bad}")
    for c in a['cash']:
        g = cash.get(c['as_of'])
        if not g or abs(g['usd_reserve'] - float(c['usd_reserve'])) > 1e-9 or (g['usd_cash'] is not None and abs(g['usd_cash'] - float(c['usd_cash'])) > 1e-9):
            fails.append(f"cash {c['as_of']}: {g}")
    truth_atm = {(r['period_start'], r['period_end'], r['security'], Decimal(r['net_proceeds_m']), Decimal(r['shares_sold'])) for r in csv.DictReader((pkg / 'evidence/atm-inputs.csv').open())}
    missing_atm = [x for x in truth_atm if x not in atm and x[0] >= '2026-01-01']
    if missing_atm: fails.append(f'{len(missing_atm)} ATM rows not reproduced, e.g. {missing_atm[:2]}')
    in_window = [p for p in problems if '2025-12-29' not in p]  # the Jan 5 8-K also reports Dec 29-31, outside the checked set
    return {'holdings_checked': len(a['holdings']), 'cash_checked': len(a['cash']), 'atm_checked': len([x for x in truth_atm if x[0] >= '2026-01-01']),
            'fails': fails, 'problems': in_window, 'pass': not fails and not in_window}

# Wordings the first parser missed (found by the Nov 10 2026 fact check), values read from the filings themselves:
# 'Billion' capitalised (Jun 7, Jun 14) and a bulleted balance list (Aug 23).
WORDING_CASES = {'SEC-000119312526260709': ('2026-06-07', 1.0), 'SEC-000119312526270311': ('2026-06-14', 1.1), 'SEC-000119312526361845': ('2026-08-23', 5.10)}

def wording(factory):
    reg = {s['id']: s for s in json.loads((factory / 'sources.json').read_text())}; fails = []
    for sid, (as_of, v) in WORDING_CASES.items():
        got = {c['as_of']: c['usd_reserve'] for c in parse((factory / reg[sid]['cached_path']).read_text(), reg[sid]['url'])['cash']}
        if got.get(as_of) != v: fails.append(f'{sid}: expected {as_of} {v}, got {got}')
    return fails

if __name__ == '__main__':
    if len(sys.argv) > 2:  # optional: FACTORY archive for the wording cases
        f = wording(Path(sys.argv[2]).resolve()); print('wording cases:', 'pass' if not f else f)
        if f: sys.exit(1)
    r = run(Path(sys.argv[1]).resolve())
    print(json.dumps({k: v for k, v in r.items() if k not in ('fails', 'problems')}), '\n'.join(r['fails'][:20] + r['problems'][:20]))
    sys.exit(0 if r['pass'] else 1)
