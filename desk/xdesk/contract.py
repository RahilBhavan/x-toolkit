"""The daily contract: 1 made + 4 quick by the deadline. Logging, tallies and the streak."""
import datetime as dt
from .core import CFG, POSTS, REPLIES, PCOLS, RCOLS, append, day, mark_used, now, parse_status, rows

MADE = {'made', 'flagship', 'thread', 'number'}          # one thing made a day
QUICK = {'quote', 'reply', 'opinion', 'take'}             # quote posts, replies, one-line opinions
TIERS = sorted(MADE | QUICK)


def contract_for(date):
    return CFG['light_contract'] if date.isoformat() in CFG.get('light_days', []) else CFG['contract']


def add_post(url, tier, date, lane='', kind='', target='', parent_url='', bank_id='', via='manual', note=''):
    """Log one @Bhavanzim link. Returns 'logged', 'duplicate' or raises ValueError with the reason."""
    p = parse_status(url)
    if not p: raise ValueError(f'not an X status link: {url!r}')
    handle, sid, canon = p
    if handle.lower() != CFG['account'].lower(): raise ValueError(f'link is from @{handle}, not @{CFG["account"]}')
    if tier not in TIERS: raise ValueError(f'tier must be one of {", ".join(TIERS)}')
    if lane and lane not in CFG['lanes']: raise ValueError(f'lane must be one of {", ".join(CFG["lanes"])}')
    if parent_url and not parse_status(parent_url): raise ValueError(f'parent is not an X status link: {parent_url!r}')
    if any(r['status_id'] == sid for r in rows(POSTS)): return 'duplicate'
    append(POSTS, PCOLS, {'logged_at': now().isoformat(timespec='seconds'), 'date': date.isoformat(), 'lane': lane,
                          'tier': tier, 'kind': kind or ('reply' if tier == 'reply' else 'quote' if tier == 'quote' else 'post'),
                          'url': canon, 'status_id': sid, 'target': target.lstrip('@').lower(),
                          'parent_url': parse_status(parent_url)[2] if parent_url else '', 'bank_id': bank_id,
                          'via': via, 'note': note})
    if bank_id: mark_used(bank_id, sid)
    return 'logged'


def add_replies(n, date):
    if n <= 0: raise ValueError('reply count must be positive')
    append(REPLIES, RCOLS, {'logged_at': now().isoformat(timespec='seconds'), 'date': date.isoformat(), 'count': n})


def tally(date):
    d = date.isoformat(); ps = [r for r in rows(POSTS) if r['date'] == d]
    made = sum(1 for r in ps if r['tier'] in MADE)
    quick = sum(1 for r in ps if r['tier'] in QUICK) + sum(int(r['count']) for r in rows(REPLIES) if r['date'] == d)
    c = contract_for(date)
    done = min(made, c['made']) + min(quick, c['quick']); need = c['made'] + c['quick']
    return {'posts': ps, 'made': made, 'quick': quick, 'contract': c, 'done': done, 'need': need,
            'met': made >= c['made'] and quick >= c['quick']}


def sprint_bounds(): return day(CFG['sprint']['start']), day(CFG['sprint']['end'])


def sprint_day(date):
    s, e = sprint_bounds()
    return ((date - s).days + 1 if s <= date <= e else None), (e - s).days + 1


def streak(through):
    """Days in a row meeting the contract, ending at `through` (an unfinished today doesn't break it)."""
    start = sprint_bounds()[0]; n, d = 0, through
    if not tally(d)['met']: d -= dt.timedelta(days=1)
    while d >= start and tally(d)['met']: n += 1; d -= dt.timedelta(days=1)
    return n


def missed_yesterday(date):
    y = date - dt.timedelta(days=1)
    return y >= sprint_bounds()[0] and not tally(y)['met']


def status_text(date):
    t = tally(date); c = t['contract']
    return (f'{date:%a %b %d}: made {t["made"]}/{c["made"]} · quick {t["quick"]}/{c["quick"]} · '
            f'{"MET" if t["met"] else "not yet"}')
