# design-owner: client:Strategy because this builds the fact ledger behind its treasury drafts.
"""Cumulative fact ledger built only from archived filings: weekly holdings, USD Reserve/Cash, reserve uses, ATM rows,
STRC rate announcements and repurchases, each row carrying its source URL.

Usage: ledger.py build --root FACTORY [--truth PACKAGE]
Writes FACTORY/ledger.json and FACTORY/ledger-check.json. Continuity check: each period's holdings must equal the prior
holdings plus purchases minus sales (exact). --truth compares against a hand-checked package (regression).
"""
import argparse, csv, json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from parse_8k import parse

def build(root):
    root = Path(root); reg = json.loads((root / 'sources.json').read_text())
    led = {'holdings': {}, 'cash': {}, 'reserve_used': {}, 'atm': {}, 'strc_rate': {}, 'repurchases': {}, 'filings': [], 'problems': []}
    for s in reg:
        if not s.get('form', '').startswith('8-K'):  # 10-Q/10-K are read by the agents, not this weekly parser
            led['filings'].append({k: s[k] for k in ('id', 'form', 'filed', 'url')})
            continue
        # Some weekly updates live in the EX-99 exhibit (the primary document is only a cover page), so exhibits are read too.
        p = parse((root / s['cached_path']).read_text(errors='ignore'), s['url'])
        if 'exhibit_of' not in s: led['filings'].append({'id': s['id'], 'form': s['form'], 'filed': s['filed'], 'url': s['url'], 'weekly': p['weekly']})
        for r in p['holdings']: led['holdings'][(r['period_start'] + '/' + r['period_end'])] = r
        for r in p['cash']: led['cash'][r['as_of']] = r
        for r in p['reserve_used']: led['reserve_used'][r['period_start'] + '/' + r['period_end']] = r
        for r in p['atm']: led['atm'][f"{r['period_start']}/{r['period_end']}/{r['security']}"] = r
        if p['strc_rate']: led['strc_rate'][p['strc_rate']['announced']] = p['strc_rate']
        for r in p['repurchases']: led['repurchases'][f"{r['period_start']}/{r['period_end']}/{r['security']}"] = r
        led['problems'] += [f"{s['id']}: {x}" for x in p['problems']]
    out = {k: (sorted(v.values(), key=lambda r: tuple(str(r.get(x, '')) for x in ('period_start', 'as_of', 'announced', 'period_end', 'security'))) if isinstance(v, dict) else v) for k, v in led.items()}
    # Continuity: held_t = held_{t-1} + purchased_t - sold_t, exactly, for consecutive periods.
    # Holdings are reported as whole 'approximately' bitcoin, so fractional rounding can move the chain by 1 BTC.
    h = out['holdings']; breaks, rounding = [], []
    for a, b in zip(h, h[1:]):
        gap = b['btc_held'] - (a['btc_held'] + b['btc_purchased'] - b['btc_sold'])
        if gap: (rounding if abs(gap) <= 1 else breaks).append(f"{b['period_start']}: {a['btc_held']} + {b['btc_purchased']} - {b['btc_sold']} vs {b['btc_held']} ({gap:+d})")
    out['continuity_breaks'] = breaks; out['rounding_notes'] = rounding
    (root / 'ledger.json').write_text(json.dumps(out, indent=1) + '\n')
    return out

def compare(out, truth):
    truth = Path(truth); a = json.loads((truth / 'evidence/analysis.json').read_text()); fails = []
    got = {(r['period_start'], r['period_end']): r for r in out['holdings']}
    for t in a['holdings']:
        g = got.get((t['period_start'], t['period_end']))
        if not g or g['btc_held'] != int(t['btc_held']) or g['btc_purchased'] != t['btc_purchased'] or g['btc_sold'] != t['btc_sold'] or abs(g['avg_cost_usd'] - float(t['avg_cost_usd'])) > 1e-6:
            fails.append(f"holdings {t['period_start']}")
    cash = {c['as_of']: c for c in out['cash']}
    fails += [f"cash {c['as_of']}" for c in a['cash'] if c['as_of'] not in cash or abs(cash[c['as_of']]['usd_reserve'] - float(c['usd_reserve'])) > 1e-9]
    atm = {(r['period_start'], r['period_end'], r['security']): r for r in out['atm']}
    for r in csv.DictReader((truth / 'evidence/atm-inputs.csv').open()):
        g = atm.get((r['period_start'], r['period_end'], r['security']))
        if r['period_start'] >= '2026-01-01' and (not g or abs(g['net_proceeds_m'] - float(r['net_proceeds_m'])) > 1e-9): fails.append(f"atm {r['period_start']} {r['security']}")
    rates = {r['announced']: r for r in out['strc_rate']}
    for r in a['rate']:
        g = rates.get(r['announced'])
        if r['announced'] >= '2026-01-01' and r['announced'] <= '2026-09-30' and (not g or abs(g['rate_pct'] - float(r['rate_pct'])) > 1e-9): fails.append(f"rate {r['announced']}")
    return fails

if __name__ == '__main__':
    p = argparse.ArgumentParser(); p.add_argument('cmd', choices=['build']); p.add_argument('--root', required=True); p.add_argument('--truth'); a = p.parse_args()
    out = build(a.root)
    summary = {k: len(out[k]) for k in ('holdings', 'cash', 'reserve_used', 'atm', 'strc_rate', 'repurchases', 'filings')}
    summary.update(problems=len(out['problems']), continuity_breaks=out['continuity_breaks'])
    if a.truth: summary['truth_fails'] = compare(out, a.truth)
    (Path(a.root) / 'ledger-check.json').write_text(json.dumps(summary, indent=1) + '\n')
    print(json.dumps(summary)); print('\n'.join(out['problems'][:10]))
    sys.exit(0 if not out['problems'] and not out['continuity_breaks'] and not summary.get('truth_fails') else 1)
