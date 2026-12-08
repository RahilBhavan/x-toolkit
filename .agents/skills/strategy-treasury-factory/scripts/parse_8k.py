# design-owner: client:Strategy because this extracts its treasury filings for draft posts.
"""Parse Strategy's weekly 8-K (Item 8.01) into typed rows: BTC holdings, USD Reserve/Cash, STRC rate and repurchases.

Every value comes from the filing's own text; a block the parser cannot read is reported, never guessed. ATM rows reuse
the treasury skill's checked parser (source_inputs.parsed_atm_rows). Validated against the 48 hand-checked weeks of 2026.
Usage: parse_8k.py FILE.txt URL   -> JSON on stdout
"""
import html, json, re, sys
from datetime import datetime
from pathlib import Path

DATE = r'(January|February|March|April|May|June|July|August|September|October|November|December) (\d{1,2}), (\d{4})'
NUM = r'(-|\d[\d,]*(?:\.\d+)?)'

def plain(raw):
    return ' '.join(html.unescape(re.sub('<[^>]+>', ' ', raw)).split())

def iso(m, i=0):
    g = m.groups()[i:i + 3]
    return datetime.strptime(f'{g[0]} {g[1]} {g[2]}', '%B %d %Y').date().isoformat()

def num(s):
    s = s.replace(',', '').replace('$', '').strip()
    return None if s in ('-', '') else float(s)

def holdings(text, url):
    """BTC Update: one row per 'During Period' block (quarter-end weeks have two)."""
    quiet = re.search(r'during the period (?:between|from) ' + DATE + r' (?:and|to) ' + DATE + r', Strategy did not [^.]*?(?:did not purchase|did not purchase or sell) any bitcoin\. As of ' + DATE + r', Strategy holds approximately ([\d,]+) bitcoin that were acquired at an aggregate purchase price of \$([\d.,]+) billion and an average purchase price of approximately \$([\d.,]+) per bitcoin', text)
    if quiet:  # no-activity weeks are written as prose, not a table
        return [{'period_start': iso(quiet, 0), 'period_end': iso(quiet, 3), 'as_of': iso(quiet, 6), 'btc_purchased': 0, 'purchase_usd_m': None, 'avg_purchase_price_usd': None,
                 'btc_sold': 0, 'sale_usd_m': None, 'avg_sale_price_usd': None, 'btc_held': int(num(quiet.group(10))), 'cost_usd_b': num(quiet.group(11)), 'avg_cost_usd': num(quiet.group(12)), 'source_url': url}], []
    start = text.find('BTC Update')
    if start < 0:
        return [], []  # not a weekly holdings update (10-Q, rate-only 8-K, ...); parse() records weekly=False
    end = min([i for i in (text.find(k, start + 10) for k in ('Repurchase Program', 'USD Reserve', 'ATM Program', 'Item 7.01', 'Dividend Rate')) if i > 0] or [len(text)])
    sec = text[start:end]; rows, problems = [], []
    blocks = re.split(r'During Period ', sec)[1:]
    for b in blocks:
        m = re.match(DATE + r' to ' + DATE + r'\*?', b)
        if not m:
            problems.append('unreadable period: ' + b[:60]); continue
        ps, pe = iso(m, 0), iso(m, 3)
        kind = re.search(r'BTC (Purchased|Acquired|Sold)', b)
        asof = re.search(r'As of ' + DATE, b)
        # Value runs follow each 'Average ... Price (2)' header. Weeks print either both tables' headers then six values,
        # or each table with its own three values; reading every run in order covers both: activity first, holdings last.
        runs = re.findall(r'Average (?:Purchase|Sale) Price \(2\) ((?:(?:\(\d\) )?(?:\$ ?)?(?:-|\d[\d,]*(?:\.\d+)?) ?)+)', b)
        vals = [t for run in runs for t in re.findall(r'(?<!\()(-|\d[\d,]*(?:\.\d+)?)(?!\))', run)]
        vals = vals[:6]  # the table's six values come first; a footnote amount can follow in the same run
        if not (kind and asof and len(vals) == 6):
            problems.append(f'unreadable BTC block {ps}–{pe} ({len(vals)} values)'); continue
        act = vals[:3]; hv = vals[3:]
        qty, usd, avg = (num(v) for v in act)
        # The activity table's first price header names its unit. Most weeks print '(in millions)'; large weeks
        # (e.g. Mar 2-8, 2026) print '(in billions)'. Rows store millions.
        unit = re.search(r'Aggregate (?:Purchase|Sale) Price \(in (billions|millions)\)', b, re.I)
        if usd is not None and unit and unit.group(1).lower() == 'billions': usd = round(usd * 1000, 6)
        sold = kind.group(1) == 'Sold'
        rows.append({'period_start': ps, 'period_end': pe, 'as_of': iso(asof, 0),
                     'btc_purchased': 0 if sold else int(qty or 0), 'purchase_usd_m': None if sold else usd, 'avg_purchase_price_usd': None if sold else avg,
                     'btc_sold': int(qty or 0) if sold else 0, 'sale_usd_m': usd if sold else None, 'avg_sale_price_usd': avg if sold else None,
                     'btc_held': int(num(hv[0])), 'cost_usd_b': num(hv[1]), 'avg_cost_usd': num(hv[2]), 'source_url': url})
    return rows, problems

def cash(text, url):
    """USD Reserve / USD Cash balances and reserve uses, as stated."""
    out = []
    # Wordings seen in 2026: '... were $X billion and $Y million', a bulleted '... were as follows: • USD Reserve: $X billion
    # • USD Cash: $Y billion' (Aug 23) and 'Billion' capitalised (Jun 7, Jun 14). Units are normalised to lower case.
    m = re.search(r'As of ' + DATE + r', the balances? of the USD Reserve and USD Cash were \$([\d.,]+) (billion|million) and \$([\d.,]+) (billion|million)', text, re.I) or \
        re.search(r'As of ' + DATE + r', the balances? of the USD Reserve and USD Cash were as follows: \W*USD Reserve: \$([\d.,]+) (billion|million) \W*USD Cash: \$([\d.,]+) (billion|million)', text, re.I)
    if m:
        out.append({'as_of': iso(m), 'usd_reserve': num(m.group(4)), 'usd_reserve_unit': m.group(5).lower(), 'usd_cash': num(m.group(6)), 'usd_cash_unit': m.group(7).lower(), 'source_url': url})
    else:
        m = re.search(r'As of ' + DATE + r', the balance of the USD Reserve (?:is|was) \$([\d.,]+) (billion|million)', text, re.I)
        if m:
            out.append({'as_of': iso(m), 'usd_reserve': num(m.group(4)), 'usd_reserve_unit': m.group(5).lower(), 'usd_cash': None, 'usd_cash_unit': None, 'source_url': url})
    used = [{'period_start': iso(u, 0), 'period_end': iso(u, 3), 'reserve_used_m': num(u.group(7)), 'source_url': url}
            for u in re.finditer(r'During the period from ' + DATE + r' to ' + DATE + r', Strategy used \$([\d.,]+) million of the USD Reserve', text)]
    return out, used

def strc_rate(text, url):
    # 'increased the regular dividend rate ... from 11.00% to 11.25%' or 'announced that it will maintain ... at 11.50%'
    # Wording changed in mid-2026: 'semi-monthly periods with record dates on or after DATE, to 12.00%' and 'on STRC Stock ...'.
    m = re.search(r'On ' + DATE + r', (?:Strategy|the Company)[^.]*? (increased|decreased|reduced|maintained|will maintain|will increase|will decrease)[^.]*?(?:Stretch Preferred Stock(?: \([\u201c"]STRC[\u201d"]\))?|STRC Stock) effective for (?:monthly |semi-monthly |daily )?periods (?:commencing|with record dates) on or after ' + DATE + r',?(?: from ([\d.]+)%)? (?:to|at) ([\d.]+)%', text)
    if not m:
        # Conditional form (Oct 2026): 'if the Contingent Dividend Condition ... is satisfied, the regular dividend rate ...
        # for dividends with record dates from DATE through DATE will be 12.00%'. Kept, with the condition flagged.
        c = re.search(r'On ' + DATE + r', [^.]*?announced that, if the ([^,]*?Condition)[^,]*? is satisfied, the regular dividend rate per annum on [^.]*?Stretch Preferred Stock[^.]*? for dividends with record dates from ' + DATE + r' through ' + DATE + r' will be ([\d.]+)%', text)
        if not c:
            return None
        return {'announced': iso(c, 0), 'action': 'conditional', 'condition': c.group(4), 'effective_from': iso(c, 4), 'effective_through': iso(c, 7),
                'prior_rate_pct': None, 'rate_pct': float(c.group(11)), 'conditional': True, 'source_url': url}
    return {'announced': iso(m, 0), 'action': m.group(4).replace('will ', ''), 'conditional': False, 'effective_from': iso(m, 4), 'prior_rate_pct': float(m.group(8)) if m.group(8) else None,
            'rate_pct': float(m.group(9)), 'source_url': url}

def repurchases(text, url):
    sec = text[text.find('Repurchase Program Updates'):] if 'Repurchase Program Updates' in text else ''
    rows = []
    for blk in re.split(r'During Period ', sec)[1:]:
        m = re.match(DATE + r' to ' + DATE, blk)
        if not m:
            continue
        for r in re.finditer(r'(STRF|STRC|STRK|STRD|STRE|MSTR) Stock \(\d\) ' + NUM + r' \$ ?' + NUM, blk[:1500]):
            if num(r.group(2)):
                rows.append({'period_start': iso(m, 0), 'period_end': iso(m, 3), 'security': r.group(1), 'shares': int(num(r.group(2))), 'usd_m': num(r.group(3)), 'source_url': url})
    return rows

def parse(raw, url):
    text = plain(raw)
    h, problems = holdings(text, url)
    c, used = cash(text, url)
    sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'strategy-treasury-social/scripts/infographics'))
    from source_inputs import parsed_atm_rows
    atm = [dict(zip(['period_start', 'period_end', 'security', 'shares_sold', 'notional_m', 'net_proceeds_m', 'available_m', 'source_url'], [*t[:3], *(float(v) for v in t[3:7]), t[7]]))
           for t in parsed_atm_rows(raw, url, ['1900-01-01', '2999-12-31'])]
    return {'weekly': bool(h), 'holdings': h, 'cash': c, 'reserve_used': used, 'strc_rate': strc_rate(text, url), 'repurchases': repurchases(text, url), 'atm': atm, 'problems': problems}

if __name__ == '__main__':
    print(json.dumps(parse(Path(sys.argv[1]).read_text(), sys.argv[2]), indent=1))
