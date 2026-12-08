"""Equity desk feed: the Strategy Model Lab desk's numbers as checked facts for the morning, the scout and the angle writer.

The desk (strategy-model-lab `tools/equity_desk`, served on 127.0.0.1) computes every number from sourced inputs and
reviewed models. This module only reads its JSON, validates and rounds the numbers, and writes facts that carry their
conditions, as-of date and source. It makes no model call. Each fact is dropped once its own data is older than
`equity.max_age_days` . A desk that is down or returns bad data
produces one fixed morning line and no facts; the detail stays in `out/equity/<date>.json` on the box.
"""
import datetime as dt, json, math, os, urllib.request
from pathlib import Path
from .core import CFG, OUT, write_json

ENDPOINTS = ('what-if', 'premium', 'stress', 'attribution', 'walkthrough', 'models')
LANE = 'btc'
VERSION = 3                 # cache format; an older cache is refetched, never reused
# Conditions the registry headline leaves out, in the model doc's own words (docs/models/SML-0NN.md).
CAVEATS = {
    'SML-018': 'These are descriptive associations over 69 weeks (March 30, 2025 to November 22, 2026), not a causal estimate.',
    'SML-019': ("In the model doc, 161.16 times is the fee level needed once the subsidy reaches zero, against the trailing one-year fee estimate. "
                "It is a same-ratio target, not Budish's attack-cost bound."),
    'SML-024': 'Every interval contains zero: read it as a null association, not as evidence that BTC ignores fiscal news.',
}


def conf(): return CFG.get('equity', {})
def folder(): return OUT / 'equity'


def fetch(name):
    """One endpoint's JSON. XDESK_EQUITY_FIXTURES (tests) reads <name>.json from a folder instead of the desk."""
    fixtures = os.environ.get('XDESK_EQUITY_FIXTURES')
    if fixtures: return json.loads((Path(fixtures) / f'{name}.json').read_text())
    url = (os.environ.get('XDESK_EQUITY_URL') or conf().get('url', 'http://127.0.0.1:8796')).rstrip('/')
    with urllib.request.urlopen(f'{url}/api/{name}', timeout=conf().get('timeout_s', 60)) as r:
        return json.loads(r.read())


def num(x):
    """A finite number from the desk, or ValueError (never `$nan` or a stray string in a post fact)."""
    v = float(x)
    if not math.isfinite(v): raise ValueError('non-finite number from the desk')
    return v


def day_of(s): return dt.date.fromisoformat(str(s)[:10])
def money(x, nd=2): return f'${num(x):,.{nd}f}'
def pct(x): return f'{num(x) * 100:+.1f}%'
def times(x): return f'{num(x):.2f}×'
def pts(x): return f'{num(x) * 100:+.1f}'
def date_text(s): d = day_of(s); return f'{d:%b} {d.day}, {d.year}'


def _sentence(t):
    t = (t or '').strip(); return t + ('' if not t or t.endswith(('.', '!', '?')) else '.')


def _fact(key, text, source, as_of, assumes='', decides='', kind='market'):
    tail = (f' Assumes: {_sentence(assumes)}' if assumes else '') + (f' What decides it: {_sentence(decides)}' if decides else '')
    return {'key': key, 'lane': LANE, 'kind': kind, 'text': _sentence(text) + tail, 'as_of': day_of(as_of).isoformat(),
            'source': f'Strategy Model Lab equity desk: {source}; data as of {day_of(as_of).isoformat()}'}


def _receipts(w):
    q = (w.get('sources') or {}).get('reference_quotes') or {}
    got = [f"{k.split('_')[0].upper()} close from {v['url']} (retrieved {v['retrieved'][:10]})"
           for k, v in sorted(q.items()) if isinstance(v, dict) and v.get('url', '').startswith('https://') and v.get('retrieved')]
    return ', '.join(got) or 'desk market inputs'


def _model(models, mid): return next((m for m in models if m['id'] == mid), None)
def _reviewed(m): return m if m and m.get('stage') == 'merged' and m.get('review') else None


def _figures(m, close):
    """(text, as_of) of a card's key figures; ('', None) unless every value is a clean finite string and the figures
    carry a date on or before the desk close."""
    f = m.get('figures') or {}; vals = (f.get('values') or [])[:3]
    if not vals or not all(isinstance(x.get('label'), str) and isinstance(x.get('value'), str) for x in vals): return '', None
    if any(t in x['value'].lower() for x in vals for t in ('nan', 'inf', '∞')): return '', None
    try: when = day_of(f['as_of'])
    except (KeyError, TypeError, ValueError): return '', None
    if when > day_of(close): return '', None
    return '; '.join(f"{x['label']}: {x['value']}" for x in vals), when.isoformat()
def _block(card, i):
    b = (card or {}).get('blocks') or []
    if i >= len(b): return ''
    return b[i] if isinstance(b[i], str) else (b[i].get('text') or '')


def build(raw):
    """Facts from the desk's endpoint payloads. Pure: the tests feed it fixtures. Raises on a bad payload."""
    w, prem, st, att, walk, cat = (raw[k] for k in ENDPOINTS)
    as_of = w['as_of']; close = date_text(as_of); models = cat.get('models', [])
    out = [_fact('mnav', f"At the {close} close MSTR was {money(w['mstr_price'])}, Net BPS was {money(w['net_bps_usd'])} and mNAV was "
                 f"{times(w['mnav'])}, by Strategy's July 2026 net definition (share price divided by Net BPS in USD).",
                 f"what-if panel; {_receipts(w)}; balance sheet {w.get('balance_sheet_as_of', 'n/a')}", as_of)]
    out.append(_fact('justified', f"SML-016's model value for Strategy's mNAV is {times(prem['justified'])} at the {date_text(prem['as_of'])} "
                     f"inputs, against the observed {times(prem['observed'])}. It is a model valuation, not a price target.",
                     'premium panel, docs/models/SML-016.md', prem['as_of'], decides=_block(_reviewed(_model(models, 'SML-016')), 3), kind='model'))
    v = prem.get('verdict') or {}
    if v.get('tested'):
        out.append(_fact('forecast', f"SML-010 tested {int(num(v['tested']))} model-and-horizon cells for forecasting Strategy's mNAV premium "
                         f"out of sample. {v['text']}", 'premium panel, docs/models/SML-010.md', v.get('as_of', prem['as_of']), kind='model'))
    weeks = [r for r in att.get('rows', []) if r.get('quality') == 'instrument-level']
    for key, r in zip(('week', 'week_before'), reversed(weeks[-2:])):
        total = num(r['total'])
        out.append(_fact(key, f"MSTR {'rose' if total >= 0 else 'fell'} {abs(math.exp(total) - 1) * 100:.1f}% from the "
                         f"{date_text(r['start'])} close to the {date_text(r['end'])} close. Contributions to MSTR's log return, in "
                         f"points: BTC price change {pts(r['btc_price'])}, mNAV premium change {pts(r['mnav'])}, balance-sheet changes "
                         f"{pts(r['balance_sheet'])}, convertible switches {pts(r['switches'])}.", 'attribution panel', r['end']))
    wi, base = walk.get('what_if') or {}, walk.get('baseline') or {}
    if wi and base:
        shock, b_btc = num(walk['what_if_inputs']['btc']), num((w.get('inputs') or {})['btc'])
        if len({walk['as_of'], base['as_of'], wi.get('as_of'), w['as_of']}) != 1: raise ValueError('walkthrough and what-if dates differ')
        out.append(_fact('btc_drop', f"If BTC fell {abs(shock / b_btc - 1) * 100:.0f}% to {money(shock, 0)} from its {date_text(base['as_of'])} close, "
                         f"Strategy's Net BPS would fall from {money(base['net_bps_usd'])} to {money(wi['net_bps_usd'])} "
                         f"({pct(num(wi['net_bps_usd']) / num(base['net_bps_usd']) - 1)}), because debt and preferred claims do not shrink with BTC. "
                         f"At an unchanged {times(wi['mnav'])} mNAV, the implied MSTR mark is {money(wi['mstr_price'])}.",
                         'BTC -30% walkthrough', walk['as_of'], 'mNAV is held at its close value and there is no new financing.'))
    tr = st.get('tranches') or []
    if tr:
        rows = ', '.join(f"{t['ticker']} {money(t['impairment_btc_usd'], 0)}" for t in sorted(tr, key=lambda t: num(t['impairment_btc_usd'])))
        out.append(_fact('impairment', f"SML-011 liquidation waterfall: the BTC price below which each Strategy preferred stock would not be "
                         f"paid in full: {rows}.", 'stress panel, SML-011', st['balance_sheet_as_of'],
                         f"the {date_text(st['balance_sheet_as_of'])} balance sheet, its cash, and BTC sold at market with a "
                         f"{num(st.get('haircut', 0)) * 100:.0f}% haircut; a sale haircut raises every price.", kind='model'))
    if st.get('issuance_breakeven') is not None:
        out.append(_fact('issuance', f"Selling common stock raises Net BPS only when mNAV is above {times(st['issuance_breakeven'])} "
                         f"(SML-006 break-even with a 1% issuance fee); at the {date_text(st['as_of'])} close mNAV was {times(st['mnav'])}.",
                         'stress panel, SML-006', st['as_of'], 'proceeds buy BTC or add to USD reserves at the close.', kind='model'))
    for m in models:          # reviewed model findings only: a review file exists and the model is merged
        if not _reviewed(m) or m.get('group') == 'The desk' or not m.get('headline'): continue
        figs, figs_as_of = _figures(m, as_of)
        dates = [day_of(d) for d in (m.get('headline_as_of') or m['as_of'], figs_as_of) if d]
        label = ' A model result, not a forecast.' if m.get('group') in ('Premium', 'Credit and preferreds') else ''
        out.append(_fact(m['id'].lower(), f"{m['id']} ({m['title']}) asked: {m['question']} Finding, as its review states it: "
                         f"{_sentence(m['headline'])}" + (f' Key figures: {figs}.' if figs else '') + label
                         + (f" {CAVEATS[m['id']]}" if m['id'] in CAVEATS else ''),
                         f"model card, {m.get('doc') or 'control/models.json'}, review {m['review']}",
                         min(dates).isoformat(), decides=_block(m, 3), kind='finding'))
    return as_of, out


def _fresh(f, date):
    return (date - day_of(f['as_of'])).days <= conf().get('max_age_days', 7)


def _read(path):
    try: return json.loads(path.read_text())
    except (OSError, ValueError): return None


def refresh(date, force=False):
    """Fetch the desk once per day (cached in out/equity/<date>.json). Never raises: errors land in the record."""
    path = folder() / f'{date.isoformat()}.json'
    rec = None if force else _read(path)
    if _valid(rec, date): return rec
    rec = {'version': VERSION, 'date': date.isoformat(), 'as_of': None, 'age_days': None, 'stale': True, 'facts': [], 'dropped': [], 'error': ''}
    try:
        as_of, facts = build({k: fetch(k) for k in ENDPOINTS})
        stamp = date.strftime('%Y%m%d'); facts = [{**f, 'id': f"eq-{stamp}-{f['key']}"} for f in facts]
        rec.update(as_of=as_of, age_days=(date - day_of(as_of)).days,
                   facts=[f for f in facts if _fresh(f, date)], dropped=[f['id'] for f in facts if not _fresh(f, date)])
        rec['stale'] = not any(f['kind'] == 'market' for f in rec['facts'])
    except Exception as e:                      # desk down, bad payload: the detail stays on the box
        rec['error'] = f'{type(e).__name__}: {str(e)[:200]}'
    write_json(path, rec); return rec


FACT_KEYS = ('id', 'key', 'lane', 'kind', 'text', 'source', 'as_of')


def _good_fact(f):
    if not isinstance(f, dict) or not all(isinstance(f.get(k), str) and f[k] for k in FACT_KEYS): return False
    try: day_of(f['as_of'])
    except ValueError: return False
    return f['id'].startswith('eq-')


def _valid(rec, date):
    return (isinstance(rec, dict) and rec.get('version') == VERSION and rec.get('date') == date.isoformat()
            and isinstance(rec.get('facts'), list) and isinstance(rec.get('error'), str)
            and all(_good_fact(f) for f in rec['facts']))


def cached(date):
    rec = _read(folder() / f'{date.isoformat()}.json')
    return rec if _valid(rec, date) else None


def facts_for(date):
    """Today's usable desk facts (full records); [] when the feed is off, the desk failed or nothing is fresh."""
    if not conf().get('enabled'): return []
    rec = cached(date)
    if not rec or rec.get('error') or rec.get('stale'): return []
    return [f for f in rec.get('facts', []) if isinstance(f, dict) and f.get('id', '').startswith('eq-') and _fresh(f, date)]


def ammo_facts(date):
    """Today's desk facts in the scout's fact format. Never raises."""
    try: return [{'id': f['id'], 'lane': f['lane'], 'text': f['text'], 'source': f['source']} for f in facts_for(date)]
    except Exception: return []


def fact_text(fact_id, date):
    """The text of one of today's desk facts, for the scout's number gate; '' if unknown or stale."""
    return next((f['text'] for f in ammo_facts(date) if f['id'] == fact_id), '')


def morning_line(rec):
    if rec.get('error'): return 'Equity desk: no facts today (desk unreachable or returned bad data; details on the box).'
    if rec.get('stale'): return (f"Equity desk data is from {date_text(rec['as_of'])}, {rec['age_days']} days old: refresh the lab inputs "
                                 'before using its numbers. No desk market facts sent today.')
    by = {f['key']: f for f in rec['facts']}
    head = f"Equity desk ({date_text(rec['as_of'])} close): {len(rec['facts'])} facts sent to the scout."
    return head + (f" Latest week: {by['week']['text']}" if 'week' in by else '')


def morning_block(date):
    if not conf().get('enabled'): return ''
    try: return morning_line(refresh(date))
    except Exception: return 'Equity desk step failed; details on the box.'


FORMATS = [('Weekly move (after the Monday 8-K)', ('week', 'week_before')),
           ('Premium check', ('mnav', 'justified', 'issuance')),
           ('Stress test (when BTC moves hard)', ('btc_drop', 'impairment')),
           ('What the forecasts SML-010 tested could not beat', ('forecast',))]


def menu(rec):
    out = [f"# Equity desk facts · {rec['date']}", '']
    if rec.get('error'): return '\n'.join(out + [morning_line(rec), '', f"Detail: {rec['error']}"]) + '\n'
    if rec.get('stale'): return '\n'.join(out + [morning_line(rec)]) + '\n'
    out += [f"Data as of the {date_text(rec['as_of'])} close. Every number comes from the desk; edit the wording, keep the numbers, "
            'dates and the Assumes line.', f"Open the desk to look before posting: {conf().get('link', 'http://127.0.0.1:8796/')}"]
    if rec.get('dropped'): out.append(f"Dropped as too old: {', '.join(rec['dropped'])}.")
    by = {f['key']: f for f in rec['facts']}
    for title, keys in FORMATS + [('Model findings (reviewed)', tuple(k for k in by if k.startswith('sml-')))]:
        got = [by[k] for k in keys if k in by]
        if not got: continue
        out += ['', f'## {title}']
        for f in got: out += ['', f"**{f['id']}**", '', '> ' + f['text'], '', f"Source: {f['source']}"]
    return '\n'.join(out) + '\n'
