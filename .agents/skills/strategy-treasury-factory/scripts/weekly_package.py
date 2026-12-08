# design-owner: client:Strategy because this assembles its weekly treasury infographic drafts.
"""Build one week's infographic package from the fact ledger, so the treasury skill can render and check it.

Usage: weekly_package.py --factory FACTORY --template PACKAGE --week-end YYYY-MM-DD --out DIR --version NAME

The template is the last reviewed package (assets, reviewed evidence rows, spec and post shells). Rows the template already
holds are kept as reviewed; rows after its last period come from ledger.json (each with its archived filing), and every
row after --week-end is dropped, so an earlier week can be replayed. Seven ledger-driven cards are produced:
  C01 concentration, C02 timing, C06 observed-ranges, H01 holdings-path, R01 rate-path, W01/W02/W03 weekly-bars (BTC, ATM
  net proceeds, repurchases), A01/A02 capacity-bars (ATM capacity, ATM proceeds year to date), S01 series-path (USD Reserve),
  N01 hero-stat (BTC held).
Quarterly cards (C03 ratio, WEB06 definitions) stay in the post bank; they change with 10-Qs, not weeks.
Data comes from derive.py, wording from the copy profiles, lineage from the fact ledger. Nothing is posted.
"""
import argparse, copy, csv, hashlib, json, shutil, sys
from datetime import date, timedelta
from pathlib import Path

HERE = Path(__file__).resolve().parent
K = HERE.parents[1] / 'strategy-treasury-social/scripts/infographics'
sys.path.insert(0, str(K))
from derive import expected, monthly_rows, months  # noqa: E402
from copy_contract import render  # noqa: E402

CARDS = ['C01', 'C02', 'C06', 'H01', 'R01', 'W01', 'A01', 'W02', 'W03', 'A02', 'S01', 'N01']
WEEKS = 13  # weekly-bars: the latest week and the twelve before it

def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def save(p, v): p.write_text(json.dumps(v, indent=2) + '\n')
def fnum(v, d=1): return format(v, f'.{d}f') if v is not None else ''
# Stated figures keep the filing's own precision ($3.225B stays 3.225): rounding here once misplotted a balance (Nov 10 2026).
def exact(v): return '' if v is None else format(v, 'f').rstrip('0').rstrip('.') if '.' in format(v, 'f') else format(v, 'f')

def intake(led, factory, out, week_end):
    """Extend the template's reviewed evidence with ledger rows after its last period, then cut at week_end."""
    a = json.loads((out / 'evidence/analysis.json').read_text())
    cut = max(r['period_end'] for r in a['holdings'])  # last period the template reviewed
    sources = json.loads((out / 'sources.json').read_text()); have = {s['url'] for s in sources}
    reg = json.loads((Path(factory) / 'sources.json').read_text())
    acc = lambda url: url.split('/')[-2]
    def cite(url):
        if url in have: return
        s = next(x for x in reg if x['url'] == url); dst = out / 'evidence/raw-sources' / Path(s['cached_path']).name
        shutil.copyfile(Path(factory) / s['cached_path'], dst)
        sources.append({'id': s['id'], 'title': s['title'], 'url': url, 'as_of': s['as_of'], 'publisher': s['publisher'],
                        'cached_path': str(dst.relative_to(out)), 'sha256': sha(dst), 'retrieved': s['retrieved']}); have.add(url)
    filed = {f['url']: f['filed'] for f in led['filings']}
    # Exhibit rows carry the exhibit URL; its filing date is the parent filing's.
    for s in reg:
        if 'exhibit_of' in s: filed[s['url']] = s['filed']
    def accn(url): a0 = acc(url); return f'{a0[:10]}-{a0[10:12]}-{a0[12:]}'
    new_h = [r for r in led['holdings'] if cut < r['period_end'] <= week_end]
    for r in new_h:
        cite(r['source_url'])
        a['holdings'].append({'as_of': r['as_of'], 'period_start': r['period_start'], 'period_end': r['period_end'], 'btc_purchased': r['btc_purchased'],
                              'purchase_usd': exact(r['purchase_usd_m']) or '0', 'purchase_usd_unit': 'million', 'avg_purchase_price_usd': r['avg_purchase_price_usd'] or 0.0,
                              'btc_sold': r['btc_sold'], 'sale_usd': exact(r['sale_usd_m']) or '0', 'avg_sale_price_usd': str(r['avg_sale_price_usd'] or 0),
                              'btc_held': str(r['btc_held']), 'cost_usd_b': exact(r['cost_usd_b']), 'avg_cost_usd': r['avg_cost_usd'], 'accession': accn(r['source_url']),
                              'filed': filed.get(r['source_url'], ''), 'source_url': r['source_url'], 'purchase_m': r['purchase_usd_m'] or 0.0})
    a['holdings'] = [r for r in a['holdings'] if r['period_end'] <= week_end]
    have_cash = {c['as_of'] for c in a['cash']}
    for c in [c for c in led['cash'] if c['as_of'] not in have_cash and c['as_of'] <= week_end]:
        cite(c['source_url'])
        a['cash'].append({'as_of': c['as_of'], 'usd_reserve': exact(c['usd_reserve']), 'usd_reserve_unit': c['usd_reserve_unit'], 'usd_cash': exact(c['usd_cash']),
                          'usd_cash_unit': c['usd_cash_unit'] or '', 'reserve_used_dividends_m': '', 'source_form': 'weekly 8-K', 'accession': accn(c['source_url']),
                          'filed': filed.get(c['source_url'], ''), 'source_url': c['source_url'], 'cash_m': c['usd_cash'] or 0.0})
    a['cash'] = sorted([c for c in a['cash'] if c['as_of'] <= week_end], key=lambda c: c['as_of'])
    a['repurchases'] = []
    for r in [r for r in led['repurchases'] if r['period_end'] <= week_end]:
        cite(r['source_url']); a['repurchases'].append({k: r[k] for k in ('period_start', 'period_end', 'security', 'shares', 'usd_m', 'source_url')})
    last_rate = max(r['announced'] for r in a['rate'])
    for r in [r for r in led['strc_rate'] if last_rate < r['announced'] <= week_end]:
        cite(r['source_url'])
        a['rate'].append({'announced': r['announced'], 'effective_from': r['effective_from'], 'effective_through': r.get('effective_through', ''), 'rate_pct': f"{r['rate_pct']:.2f}",
                          'prior_rate_pct': f"{r['prior_rate_pct']:.2f}" if r.get('prior_rate_pct') else '', 'cadence': '', 'contingent': 'yes' if r.get('conditional') else 'no',
                          'accession': accn(r['source_url']), 'filed': filed.get(r['source_url'], ''), 'source_url': r['source_url']})
    a['rate'] = [r for r in a['rate'] if r['announced'] <= week_end]
    rows = list(csv.DictReader((out / 'evidence/atm-inputs.csv').open())); fields = list(rows[0])
    for r in [r for r in led['atm'] if cut < r['period_end'] <= week_end]:
        cite(r['source_url'])
        rows.append(dict(zip(fields, [r['period_end'], r['period_start'], r['period_end'], r['security'], *[format(r[k], 'f') for k in ('shares_sold', 'notional_m', 'net_proceeds_m', 'available_m')],
                                      accn(r['source_url']), filed.get(r['source_url'], ''), r['source_url']])))
    rows = [r for r in rows if r['period_end'] <= week_end]
    with (out / 'evidence/atm-inputs.csv').open('w', newline='') as f:
        w = csv.DictWriter(f, fieldnames=fields); w.writeheader(); w.writerows(rows)
    W = [f'{week_end[:4]}-01-01', week_end]
    a['monthly_atm_m'] = {m: {k: float(v) for k, v in sec.items()} for m, sec in monthly_rows(rows, W).items()}
    h = [r for r in a['holdings'] if W[0] <= r['period_start'] and r['period_end'] <= W[1]]
    a['purchased'] = sum(r['btc_purchased'] for r in h); a['sold'] = sum(r['btc_sold'] for r in h)
    a['total_atm_m'] = {k: sum(v.get(k, 0) for v in a['monthly_atm_m'].values()) for k in next(iter(a['monthly_atm_m'].values()))}
    a['bps'] = [r for r in a['bps'] if r['filed'] <= week_end]
    save(out / 'evidence/analysis.json', a)
    cov = [r for r in json.loads((out / 'evidence/reporting-period-coverage.json').read_text()) if r['end'] <= min(cut, week_end)]
    cov += [{'start': r['period_start'], 'end': r['period_end'], 'source_url': r['source_url'], 'locator': 'SEC8K ATM/BTC table reporting-period dates; analysis.json holdings row'} for r in new_h]
    save(out / 'evidence/reporting-period-coverage.json', cov)
    save(out / 'sources.json', sources)
    return a, rows, sources

def weekly_window(a, week_end):
    """Last WEEKS full weekly 8-Ks ending week_end (shorter if a partial week intervenes)."""
    by = {}
    for r in a['holdings']: by.setdefault(r['source_url'], []).append(r)
    g = sorted(by.values(), key=lambda rs: max(r['period_end'] for r in rs))
    g = [rs for rs in g if max(r['period_end'] for r in rs) <= week_end][-WEEKS:]
    full = lambda rs: 4 <= (date.fromisoformat(max(r['period_end'] for r in rs)) - date.fromisoformat(min(r['period_start'] for r in rs))).days <= 8  # 8-K weeks run 5-9 days around holidays
    while g and not all(full(rs) for rs in g): g = g[1:]
    return [min(r['period_start'] for r in g[0]), max(r['period_end'] for r in g[-1])]

def best_run(values, k=3):
    """Contiguous k months with the largest total: the timing card's highlighted span."""
    k = min(k, len(values)); i = max(range(len(values) - k + 1), key=lambda i: sum(values[i:i + k])); return list(range(i, i + k))

def fit_scale(scale, lo, hi, step):
    """Keep the reviewed scale when the data fits; otherwise widen to the next step, keeping the tick spacing."""
    d0, d1 = scale['domain']
    if d0 <= lo and hi <= d1: return scale
    d0 = min(d0, (lo // step) * step); d1 = max(d1, -(-hi // step) * step)
    return {'domain': [d0, d1], 'ticks': [t for t in scale['ticks'] if d0 <= t <= d1]}

def build(factory, template, week_end, out, version):
    out = Path(out); template = Path(template)
    if out.exists(): raise SystemExit(f'{out} exists; packages are immutable per run')
    out.mkdir(parents=True)
    for d in ['assets', 'evidence']: shutil.copytree(template / d, out / d)
    for f in ['sources.json', 'figure-specs.json', 'posts.json']: shutil.copyfile(template / f, out / f)
    led = json.loads((Path(factory) / 'ledger.json').read_text())
    a, rows, sources = intake(led, factory, out, week_end)
    byurl = {s['url']: s for s in sources}
    def ref(u, as_of=None): s = byurl[u]; return {'title': s['title'], 'url': u, 'as_of': as_of or s['as_of']}
    specs = [s for s in json.loads((out / 'figure-specs.json').read_text()) if s['id'] in CARDS]; by = {s['id']: s for s in specs}
    posts = [p for p in json.loads((out / 'posts.json').read_text()) if p['id'] in CARDS]
    facts = {k: v for k, v in json.loads((out / 'evidence/facts.json').read_text()).items() if k in CARDS}
    deriv = {k: v for k, v in json.loads((out / 'evidence/derivations.json').read_text()).items() if k in CARDS}
    W = [f'{week_end[:4]}-01-01', week_end]; covsha = sha(out / 'evidence/reporting-period-coverage.json')
    def period_refs(win): return list({x['url']: x for x in (ref(r['source_url'], r['period_end']) for r in a['holdings'] if win[0] <= r['period_start'] and r['period_end'] <= win[1])}.values())
    def seed(pid, kind, extra, fields, pillar, why):
        if pid not in by:
            t = copy.deepcopy(by['C01']); t.update(id=pid, relationship=kind, data={}, **extra)
            for k in ['measure', 'part_label', 'rest_label', 'notes']: t.pop(k, None)
            t['fact_bindings']['fields'] = {f: {'path': [pid, f], 'unit': u} for f, u in fields.items()}; t['text_bindings'] = {}
            specs.append(t); by[pid] = t
            tp = copy.deepcopy(next(x for x in posts if x['id'] == 'C01')); tp.update(id=pid, pillar=pillar, baseline_reference=None, design_revision={'round': 'factory ' + version})
            posts.append(tp)
            facts[pid] = {f: {'value': None, 'unit': u, 'locator': 'analysis.json / atm-inputs.csv rows', 'source_urls': [],
                              'derivation': 'See evidence/derivations.json; values computed from frozen extraction, not an independent source-truth certification'} for f, u in fields.items()}
            facts[pid]['copy'] = {}
        next(x for x in posts if x['id'] == pid)['why_this_earns_a_post'] = why
        return by[pid]
    seed('W01', 'weekly-bars', {}, {'values': 'BTC', 'days': 'days from window start', 'prior_avg': 'BTC'}, 'holdings',
         "The latest week's purchase beside the twelve before it shows whether this week was large, small or typical.")
    seed('A01', 'capacity-bars', {}, {'available': 'USD million'}, 'financing',
         'Shows how much each ATM program still allows Strategy to issue, and where most of it sits.')
    seed('W02', 'weekly-bars', {'series': 'atm'}, {'values': 'USD million', 'days': 'days from window start', 'prior_avg': 'USD million'}, 'financing',
         "This week's ATM net proceeds beside the twelve weeks before show whether issuance sped up or slowed.")
    seed('W03', 'weekly-bars', {'series': 'repurchase'}, {'values': 'USD million', 'days': 'days from window start', 'prior_avg': 'USD million'}, 'credit',
         "This week's stock repurchases beside the twelve weeks before show the pace of buybacks.")
    seed('A02', 'capacity-bars', {'series': 'atm_ytd', 'highlight': 1}, {'available': 'USD million'}, 'financing',
         "Where this year's ATM money came from, program by program.")
    seed('S01', 'series-path', {'scale': {'domain': [0, 6], 'ticks': [0, 3, 6]}}, {'days': 'days from window start', 'values': 'USD billion'}, 'cash',
         'The USD Reserve line shows when the reserve was built and how it has been drawn down.')
    seed('N01', 'hero-stat', {}, {'value': 'BTC', 'ytd': 'BTC'}, 'holdings',
         'One number readers recognise, with the week and year changes for scale.')
    for s in by.values(): s.pop('metric_window', None) if s['relationship'] not in ('rate-path',) else None
    for pid in ['C01', 'C02', 'C06', 'H01']:
        s = by[pid]; s['sources'] = period_refs(W); s['observation_as_of'] = W[1]; s['source_coverage'] = {'file': 'evidence/reporting-period-coverage.json', 'sha256': covsha, 'window': W}
    skipped = {}
    wk = weekly_window(a, week_end); w = by['W01']
    w['sources'] = period_refs(wk); w['observation_as_of'] = week_end; w['source_coverage'] = {'file': 'evidence/reporting-period-coverage.json', 'sha256': covsha, 'window': wk}
    for pid in ['W02', 'W03']:
        x = by[pid]; x['sources'] = w['sources']; x['observation_as_of'] = week_end; x['source_coverage'] = dict(w['source_coverage'])
    x = by['A02']; x.pop('source_coverage', None); x['metric_window'] = W; x['observation_as_of'] = week_end; x['source_tokens'] = ['8-K']
    x['sources'] = list({r['source_url']: ref(r['source_url'], r['period_end']) for r in rows if W[0] <= r['period_start'] and r['period_end'] <= W[1]}.values())
    cash = [c for c in a['cash'] if c['as_of'] >= f'{week_end[:4]}-05-01']  # weekly Reserve reports start in late May 2026
    x = by['S01']; x.pop('source_coverage', None); x['metric_window'] = [cash[0]['as_of'], week_end]; x['observation_as_of'] = week_end; x['source_tokens'] = ['8-K']
    x['sources'] = list({c['source_url']: ref(c['source_url'], c['as_of']) for c in cash}.values())
    hs = [r for r in a['holdings'] if r['period_start'] >= W[0]]
    x = by['N01']; x.pop('source_coverage', None); x['observation_as_of'] = week_end; x['source_tokens'] = ['8-K']
    x['sources'] = list({u: ref(u) for u in (hs[0]['source_url'], hs[-1]['source_url'])}.values())
    atm_now = [r for r in rows if r['period_end'] == week_end]
    if atm_now:
        c = by['A01']; c.pop('source_coverage', None); c['observation_as_of'] = week_end; c['sources'] = [ref(atm_now[0]['source_url'], week_end)]; c['source_tokens'] = ['8-K']
    else:  # no ATM table in this week's 8-K: no capacity card, rather than an older week's figures under this week's date
        skipped['A01'] = 'no ATM table in the 8-K for the week ending ' + week_end
        specs[:] = [s for s in specs if s['id'] != 'A01']; posts[:] = [p for p in posts if p['id'] != 'A01']; by.pop('A01'); facts.pop('A01', None)
    # Stated (unconditional) STRC rates announced from the prior year end; conditional announcements are a different claim.
    rr = [r for r in a['rate'] if f'{int(week_end[:4]) - 1}-12-31' <= r['announced'] and r['contingent'] != 'yes']
    r01 = by['R01']; r01['metric_window'] = [f'{int(week_end[:4]) - 1}-12-31', rr[-1]['announced']]; r01['observation_as_of'] = rr[-1]['announced']
    r01.pop('source_coverage', None); r01['sources'] = [ref(r['source_url'], r['announced']) for r in rr]
    r01['period_labels'] = [date.fromisoformat(r['effective_from']).strftime('%b') for r in rr]
    for s in specs:
        if s['relationship'] == 'timing':
            s['period_labels'] = [date.fromisoformat(m + '-01').strftime('%b') for m in months(W)]; s['tick_indices'] = list(range(len(s['period_labels'])))
            s['highlight_indices'] = list(range(len(s['period_labels'])))  # provisional, replaced from the derived values below
            s['highlight_indices'] = best_run(expected(s, out)['values'])
        d = expected(s, out)
        if d is not None: s['data'] = d
    for pid in ['W01', 'W02', 'W03']:
        dd = by[pid]['data']; r = dd['values'][-1] / dd['prior_avg'] if dd['prior_avg'] else None
        if r is not None and dd['values'][-1] and 0.8 < r < 1.25:  # blind feed review: "in line with average" is not a finding
            skipped[pid] = f"no finding: latest week {r:.2f}x its prior average"; specs[:] = [x for x in specs if x['id'] != pid]; posts[:] = [x for x in posts if x['id'] != pid]; by.pop(pid); facts.pop(pid, None)
    h = by['H01']['data']['held']; by['H01']['scale'] = fit_scale(by['H01']['scale'], min(h), max(h), 50000)
    rts = by['R01']['data']['rates'] + [by['R01']['data']['prior']]; by['R01']['scale'] = fit_scale(by['R01']['scale'], min(rts), max(rts), 0.25)
    sv = by['S01']['data']['values']; by['S01']['scale'] = fit_scale(by['S01']['scale'], min(sv), max(sv), 1)
    c6 = by['C06']['data']; by['C06']['scale'] = fit_scale(by['C06']['scale'], min(c6['purchase'] + c6['holding']), max(c6['purchase'] + c6['holding']), 10000)
    for s in specs:
        r = render(s, out); s.update(r['spec']); post = next(p for p in posts if p['id'] == s['id']); post.update(r['post']); s['alt'] = post['alt']
        urls = [x['url'] for x in s['sources']]; win = ' to '.join(s.get('metric_window') or s.get('source_coverage', {}).get('window') or [s['observation_as_of']])
        for field in s['fact_bindings']['fields']:
            node = facts[s['id']][field]; node['value'] = s['data'][field]; node['source_urls'] = urls
        for key in r['spec']:
            s['text_bindings'].setdefault(key, {'value': None, 'source': 'sources.json', 'basis': ''}); facts[s['id']].setdefault('copy', {}).setdefault(key, {'value': None, 'source_urls': [], 'basis': ''})
        for key in list(s['text_bindings']):
            if key not in r['spec']: s['text_bindings'].pop(key); facts[s['id']]['copy'].pop(key, None); continue
            b = s['text_bindings'][key]; b['value'] = s[key]
            b['basis'] = f"Rendered by the reviewed '{s['relationship']}' copy profile from derived data, {win}; sources: {len(urls)} cited filing(s)"
            facts[s['id']]['copy'][key].update(value=s[key], basis=b['basis'], source_urls=urls)
    D = {k: by[k]['data'] for k in CARDS if k in by}
    _get = lambda k: D.get(k)
    deriv.update({
        'C01': {'formula': f"sum(top {D['C01']['k']} btc_purchased)/sum(all btc_purchased), {W[0]} to {W[1]}", 'numerator': D['C01']['part'], 'denominator': D['C01']['whole']},
        'C02': {'formula': f"preferred ATM net proceeds by period-end month, {W[0]} to {W[1]}; highlighted {by['C02']['highlight_indices']} (largest 3-month run)", 'numerator': D['C02']['part'], 'denominator': D['C02']['whole']},
        'C06': {'formula': f'min/max period purchase averages over buying periods and min/max all-holdings average cost, {W[0]} to {W[1]}', 'values': D['C06']},
        'H01': {'formula': f"BTC held at each 8-K reported period end from {(date.fromisoformat(W[0]) - timedelta(days=1)).isoformat()} to {W[1]}; mark = first reported period end with at least 90% of the net rise", 'values': D['H01']},
        'R01': {'formula': f"STRC stated annual rate from each unconditional rate 8-K announced {r01['metric_window'][0]} to {r01['metric_window'][1]}, with the first announcement's prior rate", 'values': D['R01']},
        'W02': {'formula': f'ATM net proceeds (all programs) per weekly 8-K, weeks {wk[0]} to {wk[1]}; prior_avg = mean of all but the latest week', 'values': _get('W02')},
        'W03': {'formula': f'Stock repurchase aggregate price per weekly 8-K, weeks {wk[0]} to {wk[1]}; prior_avg = mean of all but the latest week', 'values': _get('W03')},
        'A02': {'formula': f'Sum of weekly 8-K ATM net proceeds by program, {W[0]} to {W[1]}', 'values': _get('A02')},
        'S01': {'formula': f"USD Reserve balance stated in each weekly 8-K, {by['S01']['metric_window'][0]} to {week_end} (million rows converted to billion)", 'values': _get('S01')},
        'N01': {'formula': f'BTC held at {week_end}; ytd = held minus the {int(week_end[:4]) - 1}-12-31 holding (change in reported holdings)', 'values': _get('N01')},
        'W01': {'formula': f'BTC purchased per weekly 8-K (periods filed together summed), weeks {wk[0]} to {wk[1]}; prior_avg = mean of all but the latest week', 'values': _get('W01')},
        **({'A01': {'formula': f"'Available for Issuance and Sale' per ATM program, 8-K ATM table as of {week_end}, largest first", 'values': D['A01']}} if 'A01' in D else {})})
    for k in skipped: deriv.pop(k, None)
    save(out / 'evidence/derivations.json', deriv)
    facts['__inputs__'] = {str(p.relative_to(out)): sha(p) for p in sorted((out / 'evidence').rglob('*')) if p.is_file() and p.name != 'facts.json'}
    facts['__inputs__']['sources.json'] = sha(out / 'sources.json')
    save(out / 'evidence/facts.json', facts)
    for s in specs: s['fact_bindings']['sha256'] = sha(out / 'evidence/facts.json')
    for post in posts:
        s = by[post['id']]; post['image'] = f'rounds/{version}/charts/{post["id"]}.png'; post['sources'] = s['sources']
        sel = [x for x in sources if x['url'] in {r['url'] for r in s['sources']}]
        post['claims'] = [{'type': 'source-bound-analysis', 'text': ' '.join([*post['copy'], post['source_reply'], post['alt']]), 'value': s['data'], 'as_of': s['observation_as_of'],
                           'input_source_ids': [x['id'] for x in sel], 'derivation': deriv[post['id']]['formula'], 'fact_ledger': s['fact_bindings'],
                           'source_evidence': [{'source_id': x['id'], 'cached_path': x['cached_path'], 'sha256': x['sha256'], 'locator': 'Field-specific locators in evidence/facts.json ' + post['id']} for x in sel]}]
        post['status'] = 'draft'; post['release_holds'] = ['Fact check, design review and named approval pending']
    save(out / 'figure-specs.json', sorted(specs, key=lambda s: CARDS.index(s['id']))); save(out / 'posts.json', sorted(posts, key=lambda p: CARDS.index(p['id'])))
    (out / 'README.md').write_text(f'# Strategy weekly package, week ending {week_end}\n\nGenerated by strategy-treasury-factory/scripts/weekly_package.py from the EDGAR ledger. Drafts only; nothing is posted.\n'
                                   + ''.join(f'\nSkipped {k}: {v}.\n' for k, v in skipped.items()))
    save(out / 'skipped.json', skipped)
    return [s['id'] for s in specs]

if __name__ == '__main__':
    p = argparse.ArgumentParser(); p.add_argument('--factory', required=True); p.add_argument('--template', required=True); p.add_argument('--week-end', required=True)
    p.add_argument('--out', required=True); p.add_argument('--version', required=True); a = p.parse_args()
    print(json.dumps({'package': a.out, 'cards': build(a.factory, a.template, a.week_end, a.out, a.version)}))
