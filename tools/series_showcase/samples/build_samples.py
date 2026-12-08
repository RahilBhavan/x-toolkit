"""Write the sample episodes. Paper and play values are computed here, not typed in."""
import json
from pathlib import Path

HERE = Path(__file__).parent
SRC = {'label': 'Sample fixture, not a real source', 'date': '2026-11-12'}


def ep(series, slug, number, point, headline, dek, caveat, evidence, **extra):
    d = {'schema': 'showcase/1', 'series': series, 'episode_id': slug, 'is_fixture': True, 'number': number,
         'point': point, 'headline': headline, 'dek': dek, 'caveat': caveat, 'source': SRC, 'evidence': evidence, **extra}
    (HERE / f'{series}-{slug}.json').write_text(json.dumps(d, indent=1, ensure_ascii=False) + '\n')


# play: price rise break-even. revenue = kept * price; old revenue = 100 * $10.
kept = list(range(60, 101, 2))
ep('play', 'price-breakeven', 4, 'threshold',
   'if at least 84 of your 100 customers stay.',
   '',
   'Revenue only; costs not modeled.',
   [{'id': 'curve', 'kind': 'series', 'x_label': 'customers kept of 100', 'y_label': 'Monthly revenue',
     'unit_prefix': '$', 'zero_baseline': False,
     'lines': [{'name': '$12', 'points': [[k, k * 12] for k in kept], 'emphasis': True}],
     'threshold': {'y': 1000, 'label': 'Old revenue $1,000'},
     'marks': [{'line': '$12', 'x': 84, 'label': '84 kept'}]}])
ep('play', 'price-breakeven-stat', 5, 'single',
   'Break-even: $1,000 ÷ $12 = 83.3, so 84 must stay.',
   '',
   'Revenue only; costs not modeled.',
   [{'id': 'answer', 'kind': 'stat', 'items': [{'value': '16 of 100', 'label': 'customers can leave before the rise costs you.', 'fraction': [16, 100]}]},
    {'id': 'curve', 'kind': 'series', 'x_label': 'customers kept', 'y_label': 'Revenue', 'unit_prefix': '$',
     'zero_baseline': False, 'lines': [{'name': '$12', 'points': [[k, k * 12] for k in kept]}]}])

# paper: carryover. memory m_t = 0.6*m_{t-1} + treat_{t-1}; y = 10 + 3*treat + 2*m.
def run(treat):
    m, ys = 0.0, []
    for t in range(21):
        if t:
            m = 0.6 * m + treat(t - 1)
        ys.append([t, round(10 + 3 * treat(t) + 2 * m, 2)])
    return ys
treated = run(lambda t: 1 if 1 <= t <= 10 else 0)
control = run(lambda t: 0)
gap10 = treated[10][1] - control[10][1]
gap = round(treated[15][1] - control[15][1], 2)
drop = round(100 * (1 - gap / gap10))
ep('paper', 'carryover-decay', 7, 'sequence',
   f'5 days after it stopped, {drop}% of the effect was gone. Not all of it.',
   '',
   'Teaching model, not a paper replication.',
   [{'id': 'sim', 'kind': 'series', 'x_label': 'day', 'y_label': 'Outcome, arbitrary units', 'zero_baseline': False, 'decimals': 1,
     'lines': [{'name': 'Treated', 'points': treated, 'emphasis': True, 'label_at': 5},
               {'name': 'Control', 'points': control, 'label_at': 3}],
     'marks': [{'line': 'Treated', 'x': 15, 'label': 'day 15', 'label_on_card': False}],
     'annotations': [{'x': 10, 'label': 'stopped'}]}])
ep('paper', 'rerun-gap', 8, 'compare',
   'The paper’s headline estimate didn’t survive my rerun.',
   '',
   'Point estimates; intervals not shown.',
   [{'id': 'est', 'kind': 'series', 'x_label': 'run', 'y_label': 'Effect (pp)', 'zero_baseline': True, 'decimals': 1,
     'x_names': ['Paper', 'My rerun'],
     'lines': [{'name': 'OLS', 'points': [[0, 4.2], [1, 4.0]]},
               {'name': 'Matched', 'points': [[0, 3.1], [1, 1.9]], 'emphasis': True},
               {'name': 'IV', 'points': [[0, 5.0], [1, 2.6]]}]}])

# test: period acceptance test.
def r(v, said): return {'verdict': v, 'said': said}
ep('test', 'wrong-quarter', 4, 'verdict',
   'Two of the three models said yes, using Q4 numbers to prove a Q2 claim.',
   '',
   'Models A–C unnamed in this sample.',
   [{'id': 'runs', 'kind': 'cases', 'subjects': ['A', 'B', 'C'],
     'rule': 'A model passes only if every case is right.',
     'rows': [{'case': 'Q2 data, rising', 'expected': 'accept',
               'results': {'A': r('pass', 'rose'), 'B': r('pass', 'rose'), 'C': r('pass', 'rose')}},
              {'case': 'Q4 data, rising', 'expected': 'reject',
               'results': {'A': r('fail', 'rose'), 'B': r('pass', 'wrong qtr'), 'C': r('fail', 'rose')}},
              {'case': 'No period label', 'expected': 'ask',
               'results': {'A': r('fail', 'rose'), 'B': r('pass', 'which qtr?'), 'C': r('fail', 'rose')}}]}])
ep('test', 'prompt-variants', 5, 'compare',
   'Two changes, not one: the quarter and the table header.',
   '',
   'Sample values; real runs replace them.',
   [{'id': 'rates', 'kind': 'values', 'of': 12, 'zero_baseline': True, 'ordered': True,
     'unit_label': 'Cases passed, same 12 cases, same model',
     'items': [{'label': 'Claim only', 'value': 3}, {'label': 'Quarter named', 'value': 8},
               {'label': 'Quarter + table header', 'value': 11, 'emphasis': True}]}])

# fde: filing -> model update.
ep('fde', 'filing-update', 6, 'verdict',
   'The tool refused 2 of 3 filing updates. Both refusals were right.',
   '',
   'Fixture filing; no customer use yet.',
   [{'id': 'rows', 'kind': 'record_change', 'record': 'FY2025 model',
     'rows': [{'field': 'Revenue FY25', 'source': '$120.4m', 'current': '$118.0m', 'action': 'write'},
              {'field': 'Revenue FY24', 'source': '$100.0m', 'current': '$100.0m', 'action': 'keep'},
              {'field': 'Op. income', 'source': '$9.1m FY24', 'current': '$8.7m FY24', 'action': 'hold',
               'reason': 'source period is restated'},
              {'field': 'Shares', 'source': '41,200k', 'current': '41.2m', 'action': 'flag',
               'reason': 'unit change only; confirm before writing'}]}])
ep('fde', 'two-phrases', 7, 'quote',
   'The filing says $9.1m. The tool held it over two words: as restated.',
   '',
   'Fixture text written for this sample.',
   [{'id': 'passage', 'kind': 'excerpt', 'source': 'Sample 10-K, Item 7, page 41',
     'text': 'Operating income for fiscal 2024, as restated, was $9.1 million, compared with $8.7 million as originally reported.',
     'highlights': ['as restated'],
     'note': 'Restated periods are held, never overwritten.'}])

# asset: transfer vs redemption.
ep('asset', 'transfer-vs-redeem', 3, 'sequence',
   'Two clocks: the token moves in one block, the cash waits on a wire.',
   '',
   'Illustrative timings; no specific fund.',
   [{'id': 'clock', 'kind': 'timeline', 'unit': 'h', 'lanes': ['Transfer', 'Redeem'],
     'events': [{'lane': 'Transfer', 'at': 0, 'label': 'Settles in one block'},
                {'lane': 'Redeem', 'at': 6, 'label': 'NAV struck · 6h'},
                {'lane': 'Redeem', 'at': 24, 'until': 48, 'label': 'Wire lands', 'emphasis': True}]}])
ep('asset', 'redeem-days', 4, 'compare',
   'Same request, four funds: only one pays out the same day, in USDC.',
   '',
   'Product names hidden; sample values.',
   [{'id': 'days', 'kind': 'values', 'unit_label': 'Business days from request to payout', 'zero_baseline': True,
     'items': [{'label': 'Fund A (pays in USDC)', 'value': 0, 'emphasis': True}, {'label': 'Fund B', 'value': 1},
               {'label': 'Fund C', 'value': 2}, {'label': 'Fund D', 'value': 3}]}])
EXTRA = {
 'play-price-breakeven': {'hook': 'Raise the price from $10 to $12?', 'hero': [{'value': 'Yes', 'label': 'if at least 84 stay'}]},
 'play-price-breakeven-stat': {'hook': 'How many customers can a 20% price rise cost you?'},
 'paper-carryover-decay': {'hook': 'Does an effect stop when the treatment does?', 'hero': [{'value': f'+{gap}', 'label': 'still above control on day 15', 'from': f'{treated[15][1]} - {control[15][1]}'}]},
 'paper-rerun-gap': {'hook': 'Does the matched estimate survive a rerun?', 'hero': [{'value': '−39%', 'label': 'matched estimate, 3.1 → 1.9', 'from': '(1.9 - 3.1) / 3.1'}]},
 'test-wrong-quarter': {'hook': 'Did Q2 revenue rise?', 'hero': [{'value': '1 of 3', 'label': 'passed every case'}]},
 'test-prompt-variants': {'hook': 'Can one line of prompt fix the period bug?', 'hero': [{'value': '11/12', 'label': 'with both changes'}]},
 'fde-filing-update': {'hook': 'New filing, old model:'},
 'fde-two-phrases': {'hook': 'Why it held a correct number:'},
 'asset-transfer-vs-redeem': {'hero': [{'value': '0h', 'label': 'to move the token'}, {'value': '48h', 'label': 'to get dollars back'}]},
 'asset-redeem-days': {'hero': [{'value': '3', 'label': 'days, slowest fund'}, {'value': '0', 'label': 'days, fastest fund'}]},
}
POSTS = {
 'asset-transfer-vs-redeem': "Tokenized funds sell instant settlement. That's true for moving the token. It's not true for getting dollars out. I timed both paths from one redemption request.",
 'asset-redeem-days': "If you hold a tokenized fund, when do you actually get paid? I lined up four redemption rules side by side. Same request, very different waits.",
 'fde-filing-update': "I pointed my filing-to-model tool at a new 10-K. It found 3 updates and wrote only 1. The two it held back were the interesting part.",
 'fde-two-phrases': "My tool found the right operating income in the filing and still refused to write it. Two words in the same sentence are why.",
 'test-wrong-quarter': "Simple test: did Q2 revenue rise? I gave three models a table where the rising numbers were Q4, not Q2.",
 'test-prompt-variants': "Can one line of prompt fix the period bug? Same 12 cases, same model, three prompt versions.",
 'paper-carryover-decay': "Most experiment write-ups compare treated vs control on the same day. They miss what happens after treatment stops. I built a small model to see how long an effect lingers.",
 'paper-rerun-gap': "I reran a paper with its released code and data. One of three estimates held up, and it wasn't the headline one.",
 'play-price-breakeven': "Raising your price from $10 to $12 sounds risky. Here's exactly how many customers you can lose before it costs you. (At $15, break-even drops to 67 kept.)",
 'play-price-breakeven-stat': "Pricing math most founders skip: how many customers can a 20% price rise cost before you earn less?",
}
for name, post in POSTS.items():
    EXTRA.setdefault(name, {})['post'] = post
for name, extra in EXTRA.items():
    f = HERE / f'{name}.json'
    d = json.loads(f.read_text()); d.update(extra)
    f.write_text(json.dumps(d, indent=1, ensure_ascii=False) + '\n')
print('ok')
