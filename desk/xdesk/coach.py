"""The accountability messages: morning card + scout request, behind-only checks, log request, Sunday scorecard."""
import datetime as dt, json
from .core import CFG, OUT, now, write_json
from .contract import missed_yesterday, sprint_day, status_text, streak, tally
from .plan import ammo, made_for
from . import equity, health, model_facts, promote, suggest

LEDGER_KEYS = ['as_of', 'btc_purchased', 'purchase_usd_m', 'avg_purchase_price_usd', 'btc_held', 'avg_cost_usd', 'source_url']


def ledger_latest():
    try:
        h = json.loads(open(CFG['ledger']).read())['holdings'][-1]
        return {k: h.get(k) for k in LEDGER_KEYS}
    except (OSError, ValueError, KeyError, IndexError): return {}


def facts_pack(date):
    models = model_facts.refresh(date)
    pack = {'date': date.isoformat(), 'made': made_for(date), 'contract': tally(date)['contract'],
            'ammo': [{'id': b['id'], 'lane': b['lane'], 'text': b['text'], 'source': b.get('source', '')} for b in ammo(date)]
                    + suggest.ammo_facts(date) + equity.ammo_facts(date) + models['facts'],
            'model_skips': models['skipped'],
            'ledger_latest': ledger_latest()}
    write_json(OUT / 'facts' / f'{date.isoformat()}.json', pack); return pack


def _made_block(m):
    if not m: return 'No made post planned (outside the sprint).'
    if m['kind'] == 'satmath': return '**Made: Sat Math.** After the 8-K lands: `python3 satmath.py --refresh` (or tell the thread), check each number, post within the hour.'
    if m['kind'] == 'product': return (f'**Made: {m["title"]}.** {m["what"]}. Result first, repo in reply 1. '
                                       f'Not shipped? Post "{m["fallback"]["title"]}" instead.')
    body = '\n'.join('> ' + l for l in (m.get('text') or '(write it fresh from today\'s news)').split('\n'))
    used = ' (already posted)' if m.get('used') else ''
    return f'**Made: {m["title"]}**{used}\n{body}' + (f'\nsource (reply 1): {m["source"]}' if m.get('source') else '')


def _head(date):
    n, total = sprint_day(date); y = date - dt.timedelta(days=1); c = tally(date)['contract']
    h = [f'**X desk · {date:%a %b %d}' + (f' · day {n}/{total}' if n else '') + f'** · streak {streak(y)}',
         f'Today: {c["made"]} made + {c["quick"]} quick by {CFG["contract"]["deadline"]}. Yesterday: {status_text(y)}']
    if missed_yesterday(date): h.insert(0, '**Missed yesterday. Never miss twice: today is the one that counts.**')
    return h


def suggestions_block(date):
    """Run the project suggester once a day (cached); any failure becomes one line, never a missing morning."""
    if not CFG.get('suggest', {}).get('enabled'): return ''
    try: return suggest.morning_block(suggest.run(date))
    except Exception as e: return f'Project suggestions failed: {str(e)[:200]}'


def queue_block(date):
    """Checked finds into the bank, then make sure the next days have posts queued. Failures become one line."""
    lines = []
    for what, fn in (('bank', lambda: promote.bank_in(date - dt.timedelta(days=1)) + promote.bank_in(date)),
                     ('batch', lambda: promote.autobatch(date))):
        try:
            r = fn()
            if what == 'bank' and r: lines.append(f'Banked {len(r)} new checked takes: {", ".join(r)}.')
            elif what == 'batch' and r: lines.append(r)
        except Exception as e: lines.append(f'Queue step {what} failed: {str(e)[:200]}')
    return '\n'.join(lines)


def morning(date):
    if not sprint_day(date)[0]: return None
    ideas = suggestions_block(date)          # before the facts pack, so today's project facts reach the scout
    desk = equity.morning_block(date)        # likewise for the equity desk's facts
    queue = queue_block(date)
    pack = facts_pack(date)
    text = '\n'.join(_head(date) + ['', _made_block(pack['made'])] + (['', ideas] if ideas else []) + (['', desk] if desk else [])
                     + (['', queue] if queue else []) + ['', 'Quick candidates come next from the scout.', '', health.line()])
    return {'event': 'xdesk.scout_request', 'title': 'X desk morning', 'text': text, 'date': date.isoformat(),
            'want': CFG['scout']['want'], 'max_age_hours': CFG['scout']['max_age_hours'],
            'ammo': pack['ammo'], 'ledger_latest': pack['ledger_latest']}


def check(date, label):
    """'' when on track for this checkpoint; otherwise one short nudge (18:30 also asks the scout for more)."""
    need = CFG['checks'].get(label)
    if need is None: raise ValueError(f'no checkpoint {label!r}; have {", ".join(CFG["checks"])}')
    if not sprint_day(date)[0]: return None
    t = tally(date); need = t['need'] if need == 'all' else need
    if t['done'] >= need: return None
    left = []
    if t['made'] < t['contract']['made']: left.append('the made post')
    if t['quick'] < t['contract']['quick']: left.append(f'{t["contract"]["quick"] - t["quick"]} quick')
    lines = [f'**X desk {label}: {t["done"]} of {t["need"]} done.** Left: {", ".join(left)}.']
    if label == CFG['contract']['deadline'] and missed_yesterday(date): lines.append('**Second day in a row. Never miss twice: post one quick reply now.**')
    if t['made'] < t['contract']['made']: lines.append(_made_block(made_for(date)))
    ev = {'event': 'xdesk.nudge', 'title': f'X desk {label}', 'text': '\n'.join(lines), 'date': date.isoformat()}
    if label == '18:30' and t['quick'] < t['contract']['quick']:
        ev.update(event='xdesk.scout_request', want=2, max_age_hours=CFG['scout']['max_age_hours'], ammo=facts_pack(date)['ammo'])
    return ev


def log_request(date):
    return {'event': 'xdesk.log_request', 'title': 'X desk log', 'date': date.isoformat(), 'account': CFG['account'],
            'text': f'Read @{CFG["account"]} posts, quotes and replies from {date:%b %d} (America/Detroit) and send them to the X desk inbox.'}


def week(monday):
    days = [monday + dt.timedelta(days=i) for i in range(7)]
    out = [f'# X desk scorecard · week of {monday:%b %d, %Y}', '', '| Day | Made | Quick | Contract |', '| --- | --- | --- | --- |']
    allp = []
    for d in days:
        t = tally(d); allp += t['posts']
        state = 'met' if t['met'] else ('before sprint' if not sprint_day(d)[0] else 'ahead' if d > now().date() else 'missed')
        out.append(f'| {d:%a %d} | {t["made"]} | {t["quick"]} | {state} |')
    met = sum(tally(d)['met'] for d in days)
    kinds = {}; targets = {}
    for p in allp:
        kinds[p['tier']] = kinds.get(p['tier'], 0) + 1
        if p.get('target'): targets[p['target']] = targets.get(p['target'], 0) + 1
    out += ['', f'Contract met {met}/7. Streak: {streak(days[-1])}. Logged: {len(allp)} ({", ".join(f"{k} {v}" for k, v in sorted(kinds.items())) or "none"}).',
            'Most-engaged targets: ' + (', '.join(f'@{h} {n}' for h, n in sorted(targets.items(), key=lambda x: -x[1])[:5]) or 'none'),
            '', 'Send the X analytics export (content tab, last 7 days) and run `desk.py analyze <csv>` for reach by account and format.',
            'Decide: one thing to double, one to drop.']
    return '\n'.join(out)


def sunday(date):
    monday = date - dt.timedelta(days=date.weekday())
    if not any(sprint_day(monday + dt.timedelta(days=i))[0] for i in range(7)): return None
    return {'event': 'xdesk.nudge', 'title': 'X desk scorecard', 'text': week(monday), 'date': date.isoformat()}


SLOT_LEAD_MIN = 30   # the slot timer fires at :15 and :45; each run hands over slots starting in the next 30 min


def slot(at):
    """xdesk.post_ready for the batch slot(s) about to start: the exact text Rahil copies into X. None when nothing is due.
    Slots already logged (by bank id) are skipped, so a post Rahil scheduled in X himself isn't handed over twice."""
    from .core import POSTS, rows
    d = at.date().isoformat(); mins = at.hour * 60 + at.minute
    used = {r['bank_id'] for r in rows(POSTS) if r.get('bank_id')}
    due = []
    for p in sorted((OUT / 'batches').glob('*/batch.json')):
        for s in json.loads(p.read_text()).get('slots', []):
            if s.get('date') != d or s.get('held') or (s.get('id') and s['id'] in used): continue
            h, m = map(int, s['time'].split(':'))
            if 0 <= h * 60 + m - mins < SLOT_LEAD_MIN: due.append((p.parent, s))
    if not due: return None
    links = [compose_link(s) for _, s in due]
    while True:
        ev = _post_ready(d, due, links)
        if _links_survive(ev, links): return ev
        links[max(i for i, l in enumerate(links) if l)] = None   # drop the last link; that slot falls back to copy text


def _post_ready(d, due, links):
    parts = []
    from .human import label, score
    hum = score([s.get('text', '') if not s.get('live') else '' for _, s in due])
    for (folder, s), link, h in zip(due, links, hum):
        head = f'**Post at {s["time"]}** · {s.get("lane") or "any"}' + (f' · {s["id"]}' if s.get('id') else '')
        if s.get('live'): head += f'\nLIVE: {s.get("live_reason", "write it on the day")}. Tell T3 "refresh the {s["time"]} slot" first.'
        # With a link, the post rides inside it (X's composer shows it for review). The card line stays right after the
        # link so both fit or neither does; the source line goes last because the phone cap may cut it.
        card = [f'Card: attach {s["card"]} (batch folder on the Mac)'] if s.get('card') else []
        body = [f'Approve: {link}'] + card if link else [s.get('text', '')]   # copy text stays alone in its block
        extra = ([] if link else card) + ([f'Reply 1 (source): {s["source"]}'] if s.get('source') and 'http' in s['source'] else [])
        if h is not None: extra.append(label(h))
        parts.append('\n'.join([head, ''] + body + ([''] + extra if extra else [])))
    n = sum(1 for l in links if l)
    tail = 'Then send me the link.' if n == len(due) else 'Post it yourself, then send me the link.'
    return {'event': 'xdesk.post_ready', 'title': f'X desk post {due[0][1]["time"]}', 'date': d,
            'approve': 'all' if n == len(due) else ('some' if n else 'none'),
            'text': '\n\n---\n\n'.join(parts) + '\n\n' + tail}


def _tail_reserve():
    """Room for notify.phone_text's cut footer: the real saved-page path (OUT/pages/<YYYYmmdd-HHMMSS>-xdesk-post_ready.html)
    plus its wording, the ellipsis and 10 characters of slack."""
    page_path = OUT / 'pages' / '20261202-081500-xdesk-post_ready.html'
    return len('\n\n(cut; full text on box: )') + len(str(page_path)) + 1 + 10


def _links_survive(ev, links):
    """True when every link, and the card line after it, ends before the point where the phone message would be cut."""
    from .notify import TOTS_MAX, u16
    from .page import meaning
    what, todo = meaning(ev); msg = f'{what}. {todo}\n\n{ev["text"]}'
    if u16(msg) <= TOTS_MAX: return True
    pos = 0
    for l in links:                       # slots appear in order, so search each one after the previous slot's block
        if not l: continue
        end = msg.index('Approve: ' + l, pos) + len('Approve: ' + l)
        if msg.startswith('\nCard: ', end): end = msg.find('\n', end + 1) % (len(msg) + 1)
        if u16(msg[:end]) > TOTS_MAX - _tail_reserve(): return False
        pos = end
    return True


def compose_link(s):
    """X's own compose page with the slot's exact text filled in, or None when the text isn't final (LIVE slot or a
    [REFRESH] marker, the same test batching uses). Opening it posts nothing; Rahil still presses Post himself.
    Everything but letters and digits is percent-encoded, so no chat app or page linkifier can end the link early."""
    from urllib.parse import quote_plus
    text = s.get('text') or ''
    if not text.strip() or s.get('live') or '[REFRESH' in text: return None
    enc = quote_plus(text, safe='')
    for c in '._-~': enc = enc.replace(c, f'%{ord(c):02X}')
    return 'https://x.com/intent/post?text=' + enc
