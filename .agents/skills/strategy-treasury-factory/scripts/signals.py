# design-owner: client:Strategy because this finds candidate stories in its treasury filings.
"""Compute the week's candidate facts from the ledger: deterministic, sourced, no prose judgement.

Usage: signals.py --root FACTORY --week-end YYYY-MM-DD [--out FILE]
Each signal: id, kind, statement (plain, numbers exact), values, source_urls, strength 1-5, chart (suggested form).
The story-scout agent turns signals into post ideas; signals never become posts without drafting and fact check.
"""
import argparse, json, statistics
from pathlib import Path

def fmt(v, d=0): return f'{v:,.{d}f}'

def run(root, week_end):
    led = json.loads((Path(root) / 'ledger.json').read_text())
    H = [r for r in led['holdings'] if r['period_end'] <= week_end]
    if not H: raise SystemExit('no holdings rows on or before ' + week_end)
    year = week_end[:4]; ytd = [r for r in H if r['period_start'] >= f'{year}-01-01']
    wk = [r for r in H if r['period_end'] == H[-1]['period_end'] or r['as_of'] == H[-1]['as_of']]
    latest = H[-1]; sig = []
    def add(kind, statement, values, urls, strength, chart=None):
        sig.append({'id': f'{kind}-{len(sig) + 1:02d}', 'kind': kind, 'statement': statement, 'values': values,
                    'source_urls': sorted(set(urls)), 'strength': strength, 'chart': chart})
    # Holdings this week
    bought = sum(r['btc_purchased'] for r in wk); sold = sum(r['btc_sold'] for r in wk)
    if bought:
        usd = sum(r['purchase_usd_m'] or 0 for r in wk)
        buys = [r['btc_purchased'] for r in ytd if r['btc_purchased']]
        rank = sorted(buys, reverse=True).index(max(r['btc_purchased'] for r in wk)) + 1
        add('purchase', f"Week ended {latest['period_end']}: bought {fmt(bought)} BTC for ${usd:,.1f}M; holdings {fmt(latest['btc_held'])} BTC. "
            f"That week ranks #{rank} of {len(buys)} buying weeks in {year}.", {'btc': bought, 'usd_m': usd, 'rank': rank, 'buying_weeks': len(buys)},
            [r['source_url'] for r in wk], 4 if rank <= 5 else 2, 'weekly-bars:btc_purchased')
        last4 = [r['btc_purchased'] for r in H[-5:-1]]
        if last4:
            add('pace', f"This week's {fmt(bought)} BTC vs an average of {fmt(statistics.mean(last4))} over the prior 4 reported periods.",
                {'this': bought, 'prior4_avg': statistics.mean(last4)}, [r['source_url'] for r in H[-5:]], 2, 'weekly-bars:btc_purchased')
        stated = [r['avg_purchase_price_usd'] for r in wk if r['btc_purchased']]
        price = stated[0] if len(stated) == 1 else sum(r['purchase_usd_m'] or 0 for r in wk) * 1e6 / bought  # the 8-K's stated average when one period
        add('price_vs_cost', f"This week's purchases averaged ${fmt(price)} per BTC (fees included) vs an all-holdings average cost of ${fmt(latest['avg_cost_usd'])}.",
            {'week_avg_price': price, 'avg_cost': latest['avg_cost_usd']}, [latest['source_url']], 3, 'observed-ranges')
    else:
        streak = 0
        for r in reversed(H):
            if r['btc_purchased']: break
            streak += 1
        add('pause', f"No bitcoin bought in the week ended {latest['period_end']}; {streak} reported period(s) without purchases.", {'periods_without': streak},
            [latest['source_url']], 3 if streak >= 2 else 2, 'holdings-path')
    if sold:
        add('sale', f"Week ended {latest['period_end']}: sold {fmt(sold)} BTC.", {'btc_sold': sold}, [r['source_url'] for r in wk], 5, 'holdings-path')
    # Year to date and milestones
    yb = sum(r['btc_purchased'] for r in ytd); ys = sum(r['btc_sold'] for r in ytd)
    add('ytd', f"{year} through {latest['period_end']}: {fmt(yb)} BTC bought, {fmt(ys)} sold, across {len([r for r in ytd if r['btc_purchased']])} buying periods.",
        {'bought': yb, 'sold': ys}, [r['source_url'] for r in ytd], 2, 'concentration')
    prev = H[-1 - len(wk)]['btc_held'] if len(H) > len(wk) else None
    if prev is not None:
        for step in (10000, 25000, 50000):
            if prev // step != latest['btc_held'] // step:
                add('milestone', f"Holdings crossed {fmt(latest['btc_held'] // step * step)} BTC (now {fmt(latest['btc_held'])}).", {'mark': latest['btc_held'] // step * step},
                    [latest['source_url']], 4, 'holdings-path'); break
    # ATM financing this week
    A = [r for r in led['atm'] if r['period_end'] == latest['period_end']]
    if A:
        raised = {r['security']: r['net_proceeds_m'] for r in A if r['net_proceeds_m']}
        if raised:
            add('atm', f"ATM net proceeds, week ended {latest['period_end']}: " + ', '.join(f"{k} ${v:,.1f}M" for k, v in sorted(raised.items(), key=lambda x: -x[1])) + '.',
                raised, [A[0]['source_url']], 3, 'weekly-bars:atm_net_proceeds')
        cap = {r['security']: r['available_m'] for r in A if r['available_m']}
        if cap:
            add('atm_capacity', 'Remaining ATM capacity: ' + ', '.join(f"{k} ${v / 1000:,.1f}B" for k, v in sorted(cap.items(), key=lambda x: -x[1])) + f" (as of {latest['period_end']}).",
                cap, [A[0]['source_url']], 2, 'capacity-bars')
    # USD Reserve / Cash
    C = [c for c in led['cash'] if c['as_of'] <= week_end]
    if len(C) >= 2:
        a, b = C[-2], C[-1]
        add('reserve', f"USD Reserve ${b['usd_reserve']:,.2f} {b['usd_reserve_unit']} as of {b['as_of']} (prior report ${a['usd_reserve']:,.2f} {a['usd_reserve_unit']})"
            + (f"; USD Cash ${b['usd_cash']:,.1f} {b['usd_cash_unit']}." if b.get('usd_cash') else '.'), {'prior': a, 'latest': b}, [a['source_url'], b['source_url']], 2, 'series-path:usd_reserve')
    # STRC rate, repurchases
    R = [r for r in led['strc_rate'] if r['announced'] <= week_end]
    if R and R[-1]['announced'] >= H[-1]['period_start']:
        r = R[-1]; add('strc_rate', f"STRC rate announcement {r['announced']}: {r['rate_pct']:.2f}% from {r['effective_from']}" + (' (conditional)' if r.get('conditional') else '') + '.',
                       r, [r['source_url']], 4, 'rate-path')
    P = [r for r in led['repurchases'] if r['period_end'] == latest['period_end']]
    if P:
        add('repurchase', 'Repurchases this week: ' + ', '.join(f"{r['security']} {fmt(r['shares'])} shares (${r['usd_m']:,.1f}M)" for r in P) + '.',
            {r['security']: r['usd_m'] for r in P}, [r['source_url'] for r in P], 3, 'weekly-bars:repurchases')
    # Filings that need an agent's reading (results, proxy, exhibits)
    new = [f for f in led['filings'] if H[-1]['period_start'] <= f['filed'] <= week_end and (f['form'] != '8-K' or not f.get('weekly', True))]
    for f in new:
        add('filing', f"New {f['form']} filed {f['filed']}: read for results, KPI or capital-structure news.", {'form': f['form']}, [f['url']], 4 if f['form'] in ('10-Q', '10-K') else 3, None)
    return {'week_end': week_end, 'latest_period': [latest['period_start'], latest['period_end']], 'signals': sorted(sig, key=lambda s: -s['strength'])}

if __name__ == '__main__':
    p = argparse.ArgumentParser(); p.add_argument('--root', required=True); p.add_argument('--week-end', required=True); p.add_argument('--out'); a = p.parse_args()
    out = run(a.root, a.week_end); txt = json.dumps(out, indent=1)
    if a.out: Path(a.out).write_text(txt + '\n')
    for s in out['signals']: print(s['strength'], s['kind'], '|', s['statement'])
