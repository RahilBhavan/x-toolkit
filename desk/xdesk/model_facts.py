"""Read the two model exports and retain the exact evidence behind each fact."""
import datetime as dt
import hashlib
import json
import os
import re
from decimal import Decimal
from pathlib import Path
from tempfile import NamedTemporaryFile

from .core import OUT

PROJECTS = Path.home() / 'projects'
BASE = PROJECTS / 'base-stablecoin-mix/results/snapshot.json'
MACRO = PROJECTS / 'model-build-catalog/out/macro-to-strategy-2026-11-25.json'


def number(value):
    result = Decimal(str(value))
    if not result.is_finite():
        raise ValueError('non-finite model value')
    return result


def base_fact(data):
    as_of = dt.datetime.fromisoformat(data['block_time_utc'].replace('Z', '+00:00')).date()
    block = data['block']
    if data['chain'] != 'Base' or type(block) is not int or block <= 0:
        raise ValueError('invalid Base snapshot')
    usdc = next(token for token in data['tokens'] if token['symbol'] == 'USDC')
    if usdc['address'].lower() != '0x833589fcd6edb6e08f4c7c32d4f71b54bda02913' or usdc['decimals'] != 6:
        raise ValueError('unexpected Base USDC contract')
    supply = number(usdc['raw_totalSupply']) / 1_000_000
    usde = next(token for token in data['tokens'] if token['symbol'] == 'USDe')
    rest = number(data['excluded']['defillama_usd_total'])
    usde_supply = number(usde['supply'])
    total = supply + usde_supply + rest
    share = number(data['usdc_share']['of_defillama_base_total_using_onchain_usdc'])
    if supply <= 0 or min(usde_supply, rest) < 0 or abs(supply / total - share) > Decimal('0.000001'):
        raise ValueError('USDC share does not reconcile')
    text = (f'USDC made up {share:.1%} of Base stablecoins on {as_of}. '
            f'That’s {supply / 10**9:.2f}B USDC at block {block:,}. The share is calculated using onchain supply for USDC and USDe '
            'and DefiLlama data for the rest.')
    source = f'https://basescan.org/block/{block} | https://defillama.com/stablecoins/Base'
    return as_of, 'observation', text, source


def macro_fact(data):
    as_of = dt.date.fromisoformat(data['market_as_of'])
    balance_date = dt.date.fromisoformat(data['balance_sheet_as_of'])
    if balance_date > as_of:
        raise ValueError('balance sheet postdates market inputs')
    for key in ('macro_context', 'scenario_mapping'):
        if not re.fullmatch('[0-9a-f]{64}', data['input_sha256'][key]):
            raise ValueError('missing input hash')
    cases = data['cases']
    steady = cases['steady']['models']['SML-014']
    stress = cases['funding_pressure']['models']['SML-014']
    inputs = cases['funding_pressure']['inputs']
    base_months = number(steady['economic_reserve_months'])
    stress_months = number(stress['economic_reserve_months'])
    if min(base_months, stress_months) < 0:
        raise ValueError('negative reserve months')
    text = (f'Strategy’s {as_of} scenario puts economic reserve coverage at '
            f'{base_months:.2f} months in the steady case and {stress_months:.2f} under funding pressure. '
            f'Stress assumes BTC at ${number(inputs["btc_usd"]):,.2f}, {number(inputs["btc_vol"]):.0%} BTC vol, '
            f'{number(inputs["mnav"]):.2f}x mNAV and a {number(inputs["rate_shift_bp"]):+g} bp rate shift.')
    source = data['source_notes']['accepted_inputs']['usd_reserve']['url']
    if not re.fullmatch(r'https://www\.sec\.gov/Archives/edgar/data/[\w./-]+', source):
        raise ValueError('missing SEC source')
    return as_of, 'scenario', text, f'Macro Lab → Strategy, SML-014 | SEC filing input {source}'


def atomic_write(path, content):
    path.parent.mkdir(parents=True, exist_ok=True)
    with NamedTemporaryFile(dir=path.parent, delete=False) as file:
        temp = Path(file.name)
        try:
            file.write(content)
            file.close()
            temp.replace(path)
        finally:
            temp.unlink(missing_ok=True)


def refresh(date):
    facts, skipped = [], {}
    root = OUT / 'models'
    feeds = (
        ('base', 'rwa', BASE, base_fact),
        ('macro', 'btc', MACRO, macro_fact),
    )
    for name, lane, default, convert in feeds:
        try:
            path = Path(os.environ.get(f'XDESK_MODEL_{name.upper()}') or default)
            raw = path.read_bytes()
            as_of, kind, draft, source = convert(json.loads(raw))
            if as_of > date:
                skipped[name] = 'snapshot postdates the desk date'
                continue
            if len(draft) > 260:
                skipped[name] = 'candidate exceeds the desk’s 260-character limit'
                continue
            digest = hashlib.sha256(raw).hexdigest()
            fact = {'lane': lane, 'kind': kind, 'as_of': as_of.isoformat(), 'text': draft,
                    'source': source, 'snapshot_sha256': digest}
            identity = hashlib.sha256(json.dumps(fact, sort_keys=True).encode()).hexdigest()
            fact['id'] = f'model-{name}-{identity[:16]}'
            atomic_write(root / 'snapshots' / f'{digest}.json', raw)
            atomic_write(root / 'facts' / f'{fact["id"]}.json', json.dumps(fact, indent=2).encode())
            facts.append(fact)
        except FileNotFoundError:
            skipped[name] = 'snapshot missing'
        except OSError:
            skipped[name] = 'snapshot or receipt could not be accessed'
        except (ValueError, KeyError, TypeError, AttributeError, StopIteration, ArithmeticError):
            skipped[name] = 'snapshot failed validation'
    return {'date': date.isoformat(), 'facts': facts, 'skipped': skipped}


def receipt(fact_id, date):
    if not re.fullmatch(r'model-(base|macro)-[0-9a-f]{16}', fact_id):
        return None
    path = OUT / 'models' / 'facts' / f'{fact_id}.json'
    try:
        fact = json.loads(path.read_bytes())
        if fact['id'] == fact_id and dt.date.fromisoformat(fact['as_of']) <= date:
            return fact
    except (OSError, ValueError, TypeError, KeyError):
        return None
    return None


def ammo_facts(date):
    return refresh(date)['facts']


def menu(record):
    lines = ['Model draft candidates from dated snapshots. Review before using.']
    for fact in record['facts']:
        lines.extend(['', f'{fact["id"]} ({fact["kind"]})', fact['text'], fact['source'],
                      f'Snapshot SHA-256 {fact["snapshot_sha256"]}'])
    lines.extend(f'{name} skipped. {reason}.' for name, reason in record['skipped'].items())
    return '\n'.join(lines)
