"""Fetch fresh public inputs and surface one sourced story per model."""
import datetime as dt
import hashlib
import importlib.util
import json
import os
import re
import subprocess
import sys
import tempfile
from decimal import Decimal
from pathlib import Path
from urllib.request import Request, urlopen

from . import model_facts
from .core import CFG, OUT
from .inbox import preflight

BTC_URL = 'https://api.coinbase.com/v2/prices/BTC-USD/spot'
CATALOG = model_facts.PROJECTS / 'model-build-catalog'
STRATEGY = Path.home() / '.t3/worktrees/strategy-model-lab/feat-sml-055-lever-panel'
ANCHOR = '2026-11-25'
STRC_FUNDING = re.compile(
    r'\$([\d,.]+) million in net proceeds from MSTR Stock sales were used to fund repurchases of STRC Stock',
    re.IGNORECASE,
)



def load_script(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def archive(raw):
    digest = hashlib.sha256(raw).hexdigest()
    model_facts.atomic_write(OUT / 'models' / 'live' / digest, raw)
    return digest


def short_date(day):
    return f'{day:%b} {day.day}'


def checked_change(history, days):
    latest = model_facts.number(history['latest'])
    earlier = model_facts.number(history[f'{days}d_ago'])
    delta = 100 * (latest - earlier)
    reported = model_facts.number(history[f'{days}d_change_pp'])
    if not 0 <= earlier <= 1 or not 0 <= latest <= 1 or abs(delta - reported) > Decimal('0.000001'):
        raise ValueError(f'DefiLlama {days}-day change failed reconciliation')
    return earlier, latest, delta


def base_draft(history, day):
    _, _, weekly = checked_change(history, 7)
    _, _, monthly = checked_change(history, 30)
    weekly = round(weekly, 1)
    monthly = round(monthly, 1)
    date = short_date(day)
    if weekly:
        verb = 'rose' if weekly > 0 else 'fell'
        move = f'{verb} {abs(weekly):.1f} percentage points'
    else:
        move = 'was roughly flat'
    if monthly:
        direction = 'higher' if monthly > 0 else 'lower'
        month = f'It was {abs(monthly):.1f} points {direction} than 30 days earlier.'
    else:
        month = 'It was roughly flat over 30 days.'
    return (f'USDC’s share of stablecoin supply on Base {move} in the seven days through {date}. '
            f'{month} DefiLlama’s {date} reading may be partial.')


def strategy_draft(filing, parsed):
    buybacks = [row for row in parsed['repurchases'] if row['security'] == 'STRC']
    if len(buybacks) != 1:
        raise ValueError('need one reported STRC buyback period')
    buyback = buybacks[0]
    window = (buyback['period_start'], buyback['period_end'])
    proceeds = [model_facts.number(row['net_proceeds_m']) for row in parsed['atm']
                if row['security'] == 'MSTR' and (row['period_start'], row['period_end']) == window]
    amount = model_facts.number(buyback['usd_m'])
    funded = parsed.get('strc_funding_m')
    if len(proceeds) != 1 or not 0 < amount <= proceeds[0] or funded is None or model_facts.number(funded) != amount:
        raise ValueError('filing does not tie the STRC buyback to same-period common-stock proceeds')
    share = amount / proceeds[0]
    date = short_date(dt.date.fromisoformat(filing['filed']))
    draft = (f'About {share:.0%} of Strategy’s ${proceeds[0]:,.1f}M in net common-stock proceeds went to '
             f'STRC buybacks (${amount:,.1f}M), according to its {date} filing.')
    dividends = [model_facts.number(row['reserve_used_m']) for row in parsed['reserve_used']
                 if (row['period_start'], row['period_end']) == window]
    if len(dividends) == 1 and dividends[0] > 0:
        draft += f' The USD Reserve separately funded ${dividends[0]:,.1f}M in preferred dividends.'
    return draft


def draft_result(write, *args):
    try:
        text = write(*args)
    except (ValueError, KeyError, TypeError, ArithmeticError) as exc:
        return {'draft_held': str(exc)}
    if len(text) > 260:
        return {'draft_held': 'draft exceeds 260 characters'}
    issues = preflight(text)
    return {'draft_held': ' · '.join(issues)} if issues else {'draft': text}


def collect_base(work, at):
    (work / 'results').mkdir()
    command = [sys.executable, str(model_facts.BASE.parents[1] / 'measure.py')]
    result = subprocess.run(command, cwd=work, capture_output=True, timeout=120)
    if result.returncode:
        result = subprocess.run(command, cwd=work, capture_output=True, timeout=120)
    if result.returncode:
        detail = result.stderr.decode(errors='replace').strip().splitlines()
        raise ValueError(f'Base collector failed after retry. {detail[-1] if detail else "No error details."}')
    raw = (work / 'results/snapshot.json').read_bytes()
    data = json.loads(raw)
    as_of, _, observation, source = model_facts.base_fact(data)
    block_time = dt.datetime.fromisoformat(data['block_time_utc'].replace('Z', '+00:00'))
    if not -dt.timedelta(minutes=5) <= at - block_time <= dt.timedelta(hours=1):
        raise ValueError('Base RPC did not return a fresh block')
    history = data['usdc_share_history_defillama']
    latest_day = dt.date.fromisoformat(history['latest_date'])
    if not 0 <= (at.astimezone(dt.timezone.utc).date() - latest_day).days <= 2:
        raise ValueError('DefiLlama history is stale')
    then, latest, change = checked_change(history, 7)
    return {'model': 'Base Stablecoin Mix', 'as_of': as_of.isoformat(),
            'story': f'USDC’s share of Base stablecoin supply moved from {then:.2%} to {latest:.2%} '
                     f'in the seven days to {latest_day} ({change:+.2f} percentage points, DefiLlama). '
                     'The latest daily point may be partial.',
            'model_result': observation, 'source': source, 'receipt': archive(raw),
            **draft_result(base_draft, history, latest_day)}


def run_reserve(work, overrides):
    path = work / 'overrides.json'
    path.write_text(json.dumps(overrides))
    run = subprocess.run([sys.executable, '-m', 'tools.lever_run', '--preset', 'base', '--overrides', str(path)],
                         cwd=STRATEGY, env={**os.environ, 'SML_DATA_CUTOFF': ANCHOR},
                         check=True, capture_output=True, timeout=45)
    result = json.loads(run.stdout)
    if result['market_as_of'] != ANCHOR:
        raise ValueError('unexpected Strategy anchor')
    return result


def strategy_filing(at):
    scripts = Path(CFG['factory_scripts'])
    edgar = load_script('desk_edgar', scripts / 'edgar.py')
    parse = load_script('desk_parse_8k', scripts / 'parse_8k.py')
    edgar.contact(CFG['factory'])
    since = (at.date() - dt.timedelta(days=7)).isoformat()
    for filing in reversed(edgar.filings(since, ('8-K', '8-K/A'))):
        if filing['filed'] > at.date().isoformat():
            continue
        raw = edgar.get(filing['url'])
        html = raw.decode()
        parsed = parse.parse(html, filing['url'])
        attribution = STRC_FUNDING.search(parse.plain(html))
        if attribution:
            parsed['strc_funding_m'] = attribution[1].replace(',', '')
        if parsed['cash'] and not parsed['problems']:
            return filing, parsed, archive(raw)
    raise ValueError('no recent Strategy filing with usable reserve evidence')


def collect_strategy(work, at):
    request = Request(BTC_URL, headers={'User-Agent': 'X Desk market data/1.0'})
    with urlopen(request, timeout=20) as response:
        raw = response.read()
    retrieved = dt.datetime.now(dt.timezone.utc).isoformat(timespec='seconds')
    price = json.loads(raw)['data']
    spot = model_facts.number(price['amount'])
    if (price['base'], price['currency']) != ('BTC', 'USD') or spot <= 0:
        raise ValueError('unexpected BTC/USD quote')
    mapping_raw = (CATALOG / 'examples/macro-to-strategy.json').read_bytes()
    funding = json.loads(mapping_raw)['funding_pressure']
    multiplier = model_facts.number(funding.pop('btc_price_multiplier'))
    if not 0 < multiplier < 1:
        raise ValueError('invalid funding-pressure BTC multiplier')
    baseline = run_reserve(work, {'btc_usd': str(spot)})
    stress = run_reserve(work, {**funding, 'btc_usd': str(spot * multiplier)})
    steady_run, stress_run = (run['runs']['base'] for run in (baseline, stress))
    balance = baseline['balance_sheet_as_of']
    if balance != stress['balance_sheet_as_of']:
        raise ValueError('Strategy cases use different balance sheets')
    base_months, stress_months = (model_facts.number(run['models']['SML-014']['economic_reserve_months'])
                                  for run in (steady_run, stress_run))
    filing, parsed, filing_digest = strategy_filing(at)
    reserve = max(parsed['cash'], key=lambda row: row['as_of'])
    if reserve['usd_reserve_unit'] not in ('million', 'billion'):
        raise ValueError('unrecognized reported reserve unit')
    buyback = next((row for row in parsed['repurchases'] if row['security'] == 'STRC'), None)
    story = (f'Strategy reported a ${reserve["usd_reserve"]:,.2f} {reserve["usd_reserve_unit"]} USD Reserve '
             f'as of {reserve["as_of"]} in its {filing["filed"]} 8-K.')
    if buyback:
        story += f' It also disclosed ${buyback["usd_m"]:,.1f}M in STRC buybacks.'
    receipt = {'price_url': BTC_URL, 'price_sha256': archive(raw), 'price_retrieved_utc': retrieved,
               'mapping_sha256': archive(mapping_raw), 'steady': baseline, 'funding_pressure': stress,
               'filing': filing, 'filing_sha256': filing_digest, 'filing_rows': parsed}
    inputs = stress_run['inputs']
    return {'model': 'Macro Lab → Strategy', 'as_of': retrieved, 'story': story,
            'model_result': f'Using a fresh Coinbase BTC quote of ${spot:,.2f} and the {balance} balance sheet, '
                            f'SML-014 sets the cost-minimizing reserve at {base_months:.2f} months of scheduled payments '
                            f'in the steady case and {stress_months:.2f} in the funding-pressure case. Stress assumes '
                            f'BTC at ${model_facts.number(inputs["btc_usd"]):,.2f}, '
                            f'{model_facts.number(inputs["btc_vol"]):.0%} BTC volatility, '
                            f'{model_facts.number(inputs["mnav"]):.2f}x mNAV, and a '
                            f'{model_facts.number(inputs["rate_shift_bp"]):+g} bp rate shift. '
                            'The new filing is story context. The scenario retains the historical balance sheet, '
                            'rates, and claims inputs.',
            'source': f'{filing["url"]} | {BTC_URL}',
            'receipt': archive(json.dumps(receipt, indent=2).encode()),
            **draft_result(strategy_draft, filing, parsed)}


def preview(at):
    root = OUT / 'models' / 'live'
    root.mkdir(parents=True, exist_ok=True)
    stories, skipped = [], {}
    for name, collect in (('Base Stablecoin Mix', collect_base), ('Macro Lab → Strategy', collect_strategy)):
        try:
            with tempfile.TemporaryDirectory(dir=root) as directory:
                stories.append(collect(Path(directory), at))
        except (OSError, subprocess.SubprocessError, ValueError, TypeError, KeyError, ArithmeticError) as exc:
            skipped[name] = str(exc)
    return stories, skipped


def delivery_events(stories, skipped):
    for name, slug in (('Base Stablecoin Mix', 'base'), ('Macro Lab → Strategy', 'strategy')):
        item = next((story for story in stories if story['model'] == name), {})
        draft = item.get('draft')
        if draft:
            source = item['source'].split(' | ')[-1 if slug == 'base' else 0]
            text = f'{draft}\n\n{source}'
        else:
            reason = item.get('draft_held') or skipped.get(name) or 'no draft produced'
            text = f'Draft held. {reason}'
        yield {'event': f'xdesk.model_draft.{slug}', 'title': name, 'text': text}


def menu(stories, skipped):
    lines = ['Current model stories for editorial review']
    for item in stories:
        lines.extend(['', item['model'], item['story'], item['model_result'],
                      item['source'], f'Live receipt SHA-256 {item["receipt"]}'])
        if 'draft' in item:
            lines.extend(['Draft post', item['draft']])
        if 'draft_held' in item:
            lines.append(f'Draft held · {item["draft_held"]}')
    lines.extend(f'{name} skipped. {reason}' for name, reason in skipped.items())
    return '\n'.join(lines)
