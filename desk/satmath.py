#!/usr/bin/env python3
"""Sat Math Monday report: Strategy's weekly 8-K turned into a post, a reply and a table.

Reads the hub's strategy-treasury-factory ledger (every row carries its 8-K link). With --refresh it first runs the
factory's intake for the week (read-only EDGAR fetch). Share count: the latest 10-Q/10-K cover (class A + class B)
plus MSTR ATM shares sold in later 8-K weeks; it is labelled an estimate. Facts only: no verdicts, no forecasts.

  satmath.py [--week-end YYYY-MM-DD] [--refresh]
Writes desk/out/satmath/<week-end>/{facts.json,post.md} and out/satmath/latest.md, then runs the hub preflight.
"""
import argparse, datetime as dt, json, re, subprocess, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
CFG = json.loads((HERE / 'config.json').read_text())
FACT = Path(CFG['factory'])


def last_sunday(today=None):
    t = today or dt.date.today(); return t - dt.timedelta(days=(t.weekday() + 1) % 7)


def refresh(week_end):
    r = subprocess.run([sys.executable, str(Path(CFG['factory_scripts']) / 'factory.py'), 'run', '--week-end', week_end],
                       cwd=CFG['hub'], capture_output=True, text=True, timeout=600)
    lines = dict(l.split(None, 1) for l in r.stdout.splitlines() if len(l.split(None, 1)) == 2)
    if lines.get('ledger', '').strip() != 'done':
        raise SystemExit(f'Ledger not updated for {week_end} (8-K not filed yet?).\n{r.stdout[-800:]}{r.stderr[-400:]}')


def cover_shares(ledger):
    """Class A + B shares from the newest 10-Q/10-K cover in the factory archive."""
    for f in sorted((x for x in ledger['filings'] if x['form'] in ('10-Q', '10-K')), key=lambda x: x['filed'], reverse=True):
        p = FACT / 'archive' / f'{f["id"]}.txt'
        if not p.exists(): continue
        t = p.read_text(errors='ignore')
        m = re.search(r'As of ([A-Z][a-z]+)(?:&#160;|\s)+(\d{1,2}), (\d{4}), the registrant had', t)
        vals = re.findall(r'name="dei:EntityCommonStockSharesOutstanding"[^>]*>([\d,]+)<', t)
        if m and len(vals) >= 2:
            as_of = dt.datetime.strptime(f'{m.group(1)} {m.group(2)} {m.group(3)}', '%B %d %Y').date()
            return {'as_of': as_of.isoformat(), 'class_a': int(vals[0].replace(',', '')), 'class_b': int(vals[1].replace(',', '')),
                    'source_url': f['url']}
    raise SystemExit('No 10-Q/10-K cover share count found in the factory archive')


def one(rows, week_end, key='period_end'):
    return [r for r in rows if r.get(key) == week_end]


def build(week_end):
    L = json.loads(Path(CFG['ledger']).read_text())
    h = one(L['holdings'], week_end, 'as_of')
    if not h: raise SystemExit(f'No holdings row for week ending {week_end}. Run with --refresh after the 8-K.')
    h = h[0]
    atm = one(L['atm'], week_end); rep = one(L['repurchases'], week_end); res = one(L['reserve_used'], week_end)
    cash = [c for c in L['cash'] if c['as_of'] == week_end]; cash = cash[-1] if cash else None  # only this week's figure; older ones go stale
    cov = cover_shares(L)
    later_atm = sum(a['shares_sold'] or 0 for a in L['atm'] if a['security'] == 'MSTR' and a['period_start'] > cov['as_of'] and a['period_end'] <= week_end)
    shares = cov['class_a'] + cov['class_b'] + int(later_atm)
    prev = [x for x in L['holdings'] if x['as_of'] < week_end]; prev = prev[-1] if prev else None
    below = [x['as_of'] for x in L['holdings'] if x['as_of'][:4] == week_end[:4] and x['avg_purchase_price_usd'] and x['avg_purchase_price_usd'] < x['avg_cost_usd']]
    facts = {
        'week_end': week_end, 'filing': h['source_url'],
        'btc_bought': h['btc_purchased'], 'spent_usd_m': h['purchase_usd_m'], 'avg_price': h['avg_purchase_price_usd'],
        'btc_sold': h['btc_sold'], 'btc_held': h['btc_held'], 'avg_cost': h['avg_cost_usd'], 'cost_usd_b': h['cost_usd_b'],
        'mstr_sold_shares': sum(a['shares_sold'] or 0 for a in atm if a['security'] == 'MSTR'),
        'mstr_net_m': round(sum(a['net_proceeds_m'] or 0 for a in atm if a['security'] == 'MSTR'), 1),
        'pref_net_m': round(sum(a['net_proceeds_m'] or 0 for a in atm if a['security'] != 'MSTR'), 1),
        'strc_bought_back_m': round(sum(r['usd_m'] for r in rep), 1), 'reserve_used_m': sum(r['reserve_used_m'] for r in res),
        'usd_reserve_b': cash and cash['usd_reserve'], 'usd_reserve_as_of': cash and cash['as_of'],
        'shares_est': shares, 'shares_basis': {**cov, 'mstr_atm_since': int(later_atm), 'atm_from': (dt.date.fromisoformat(cov['as_of']) + dt.timedelta(days=1)).isoformat()},
        'sats_per_share_est': round(h['btc_held'] * 1e8 / shares),
        'prev_sats_per_share_est': None, 'below_cost_weeks_ytd': len(below),
    }
    if prev:
        prev_atm = sum(a['shares_sold'] or 0 for a in L['atm'] if a['security'] == 'MSTR' and a['period_start'] > cov['as_of'] and a['period_end'] <= prev['as_of'])
        if prev['as_of'] >= cov['as_of']:
            facts['prev_sats_per_share_est'] = round(prev['btc_held'] * 1e8 / (cov['class_a'] + cov['class_b'] + prev_atm))
    return facts


def money(m): return f'${m / 1000:.2f}B' if m >= 1000 else f'${m:,.1f}M'


def render(f):
    d = dt.date.fromisoformat(f['week_end'])
    lines = [f'Strategy, week ending {d:%b} {d.day}:']
    if f['btc_bought']: lines.append(f'+{f["btc_bought"]:,} BTC for {money(f["spent_usd_m"])} (avg ${f["avg_price"]:,.0f})')
    else: lines.append('No bitcoin bought')
    if f['btc_sold']: lines.append(f'{f["btc_sold"]:,} BTC sold')
    if f['mstr_net_m']: lines.append(f"{money(f['mstr_net_m'])} net from MSTR stock sales")
    if f['strc_bought_back_m']: lines.append(f'Bought back {money(f["strc_bought_back_m"])} of STRC preferred')
    lines.append(f'Holds {f["btc_held"]:,} BTC at an average cost of ${f["avg_cost"]:,.0f}')
    sps = f'{f["sats_per_share_est"]:,}'
    if f['prev_sats_per_share_est']: sps += f' (prior week {f["prev_sats_per_share_est"]:,})'
    lines.append(f'Sats per share: {sps}, est.')
    post = '\n'.join(lines)
    b = f['shares_basis']
    reply = (f'Source: Strategy 8-K {f["filing"]}\n'
             f'Share count: {b["class_a"] + b["class_b"]:,} class A+B outstanding on {b["as_of"]} (10-Q cover) plus '
             f'{b["mstr_atm_since"]:,} MSTR shares sold under the ATM {b["atm_from"]} to {f["week_end"]}, per weekly 8-Ks. '
             'Estimate; excludes other issuance.')
    return post, reply


def preflight(post, reply):
    tmp = HERE / 'out' / 'satmath' / '.preflight.txt'; tmp.write_text(post + '\n---\n' + reply + '\n')
    r = subprocess.run([sys.executable, CFG['preflight'], str(tmp)], capture_output=True, text=True)
    return r.returncode, (r.stdout + r.stderr).strip()


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--week-end'); ap.add_argument('--refresh', action='store_true'); a = ap.parse_args()
    we = a.week_end or last_sunday().isoformat()
    if a.refresh: refresh(we)
    f = build(we); post, reply = render(f)
    out = HERE / 'out' / 'satmath' / we; out.mkdir(parents=True, exist_ok=True)
    (out / 'facts.json').write_text(json.dumps(f, indent=1) + '\n')
    code, pf = preflight(post, reply)
    md = (f'# Sat Math draft, week ending {we}\n\nStatus: draft. Check every number against the 8-K before posting.\n\n'
          f'## Post 1\n```\n{post}\n```\n\n## Reply 1\n```\n{reply}\n```\n\n'
          f'Context (not for the post): {f["below_cost_weeks_ytd"]} weeks this year bought below average cost; '
          f'reserve used {money(f["reserve_used_m"])}; preferred ATM net {money(f["pref_net_m"])}; '
          + (f'USD Reserve ${f["usd_reserve_b"]}B.' if f['usd_reserve_b'] else 'USD Reserve: not parsed for this week; read it from the 8-K.')
          + f'\n\n## Preflight (exit {code})\n```\n{pf}\n```\n')
    (out / 'post.md').write_text(md); (HERE / 'out' / 'satmath' / 'latest.md').write_text(md)
    print(md)


if __name__ == '__main__':
    main()
