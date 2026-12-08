"""What Grok Bot sends back: scout candidates (checked before Rahil sees them) and the nightly timeline log."""
import datetime as dt, difflib, json, re, subprocess
from .core import CFG, OUT, bank, now, parse_status, status_time, take, write_json
from . import model_facts
from .contract import add_post, tally
from .plan import made_for
from .batch import _likeness, slot_for

NUM = re.compile(r'\d[\d,]*(?:\.\d+)?')
YEARS = {'2024', '2025', '2026', '2027'}


def numbers(text): return {n.replace(',', '').rstrip('.') for n in NUM.findall(text or '')}


def fact_text(fact_id):
    if fact_id == 'ledger:latest':
        p = OUT / 'facts' / f'{now().date().isoformat()}.json'
        return json.dumps(json.loads(p.read_text()).get('ledger_latest', {})) if p.exists() else ''
    if (fact_id or '').startswith('eq-'):
        from .equity import fact_text as equity_fact
        return equity_fact(fact_id, now().date())
    if (fact_id or '').startswith('prj-'):
        from .suggest import find
        s = find(fact_id)
        return s['draft'] if s and s['kind'] == 'ammo' else ''
    t = take(fact_id)
    return t['text'] if t and t.get('status') == 'ready' else ''


def preflight(text):
    r = subprocess.run(['/usr/bin/python3', CFG['preflight'], '--json', '--text', text], capture_output=True, text=True)
    from .voice import violations                          # AI-voice patterns refuse a new draft too
    voice = [f'reads machine-written ({v})' for v in violations(text)]
    try: return [f['message'] for f in json.loads(r.stdout)['findings'] if f['level'] == 'FAIL'] + voice
    except (ValueError, KeyError): return [f'preflight did not run: {r.stderr.strip()[:200]}'] + voice


def check_candidate(c, at):
    """Reasons to refuse a scout candidate; [] means it may be shown to Rahil."""
    why = []
    if c.get('kind') not in ('quote', 'reply', 'post'): why.append('kind must be quote, reply or post')
    p = parse_status(c.get('post_url', ''))
    if not p and (c.get('kind') != 'post' or c.get('post_url')): return why + ['post_url is not an X status link']
    if p:   # a standalone post may name the conversation that prompted it; the same freshness rules apply
        if p[0].lower() == CFG['account'].lower(): why.append('candidate is one of his own posts')
        # Grok inserts a word joiner after @ to display a handle without mentioning it.
        target = (c.get('target') or '').strip().removeprefix('@').removeprefix('\u2060')
        if c.get('target') and target.lower() != p[0].lower(): why.append('target does not match the post link')
        age = at - status_time(p[1])
        if age > dt.timedelta(hours=CFG['scout']['max_age_hours']): why.append(f'post is {age.total_seconds() / 3600:.0f} h old')
    draft = (c.get('draft') or '').strip()
    if not draft: return why + ['empty draft']
    fact_id = c.get('fact_id') or ''
    if fact_id.startswith('model-'):
        fact = model_facts.receipt(fact_id, at.date())
        if not fact or draft != fact['text'] or c.get('kind') != 'post':
            return why + ['model scout drafts must use the dated fact verbatim as a standalone post']
        return why + preflight(draft)
    ft = fact_text(fact_id)
    if not ft: why.append(f'fact_id {c.get("fact_id")!r} is not a checked take')
    allowed = numbers(ft) | numbers(' '.join(map(str, c.get('quoted_numbers', [])))) | YEARS
    extra = sorted(n for n in numbers(draft) - allowed if len(n.replace('.', '')) > 1)
    if extra: why.append('numbers not in the cited fact: ' + ', '.join(extra))
    why += preflight(draft)
    return why


def ingest_scout(obj, at=None):
    at = at or now(); ok, refused = [], []
    for c in obj.get('candidates', [])[:CFG['scout']['max_candidates']]:
        r = check_candidate(c, at)
        if not r and (c.get('fact_id') or '').startswith('model-'):
            c = {**c, 'model_fact': model_facts.receipt(c['fact_id'], at.date())}
        (refused if r else ok).append({**c, 'refused': r} if r else c)
    from .human import score
    for c, h in zip(ok, score([c['draft'] for c in ok])): c['human'] = h
    rec = {'received': at.isoformat(timespec='seconds'), 'accepted': ok, 'refused': refused}
    write_json(OUT / 'scout' / f'{at.date().isoformat()}.json', rec)
    return rec


def scout_card(rec):
    lines = [f'**Quick candidates** ({len(rec["accepted"])} checked, {len(rec["refused"])} refused). Edit in your own words, then post.']
    for i, c in enumerate(rec['accepted'], 1):
        p = parse_status(c.get('post_url', ''))
        if p:
            age = (now() - status_time(p[1])).total_seconds() / 60
            head = f'{i}. **{c["kind"]}** @{p[0]} ({age:.0f} min old) {c["post_url"]}'
        else: head = f'{i}. **post** (standalone, no image)'
        from .human import label
        lines += ['', head, f'   why: {c.get("why", "")}', f'   draft: {c["draft"]}', f'   source: `{c["fact_id"]}` goes in your follow-up reply']
        if c['fact_id'].startswith('model-') and c.get('model_fact'):
            lines.append(f'   {c["model_fact"]["source"]}')
        if c.get('human') is not None: lines.append(f'   {label(c["human"])}')
        if c.get('quoted_numbers'): lines.append(f'   check their numbers yourself: {", ".join(map(str, c["quoted_numbers"]))}')
    if rec['refused']: lines += ['', 'Refused: ' + '; '.join(f'@{(parse_status(c.get("post_url", "")) or ["-"])[0]}: {c["refused"][0]}' for c in rec['refused'])]
    return '\n'.join(lines)


def _norm(t): return re.sub(r'\s+', ' ', (t or '').lower()).strip()[:240]



def match_take(text, with_score=False):
    best, score = None, 0.0
    for b in bank():
        if b.get('status') != 'ready': continue
        s = _likeness(text, b['text'])
        if s > score: best, score = b, s
    hit = best if score >= 0.6 else None
    return (hit, score if hit else 0.0) if with_score else hit


def closest(text, date):
    """(batch slot or None, bank take or None, slot_wins): the closest copy of a post's text. An exact copy of a take
    beats a teaser that is merely similar; on a tie the batch slot wins (it knows made vs quick)."""
    if not text: return None, None, False
    bs, s_score = slot_for(text, date, with_score=True)
    bt, b_score = match_take(text, with_score=True)
    return bs, bt, bool(bs) and s_score >= b_score


MCOLS = ['seen_at', 'url', 'status_id', 'views', 'likes', 'replies', 'reposts', 'quotes']


def ingest_metrics(obj, at=None):
    """Grok's nightly read of the counts under Rahil's recent posts -> log/metrics.csv (one row per post per read)."""
    from .core import LOG, append
    at = at or now(); n = 0
    for m in obj.get('metrics') or []:
        p = parse_status(m.get('url', '')) if isinstance(m, dict) else None
        if not p or p[0].lower() != CFG['account'].lower(): continue
        row = {'seen_at': at.isoformat(timespec='seconds'), 'url': p[2], 'status_id': p[1]}
        for k in MCOLS[3:]:
            try: row[k] = int(str(m.get(k, '')).replace(',', '')) if str(m.get(k, '')).strip() else ''
            except ValueError: row[k] = ''
        append(LOG / 'metrics.csv', MCOLS, row); n += 1
    return n


def ingest_log(obj):
    """Log Grok's read of today's @Bhavanzim timeline. Duplicates are ignored; bad links are refused."""
    res = {'logged': [], 'duplicate': [], 'refused': []}
    items = sorted(obj.get('items', []), key=lambda i: (parse_status(i.get('url', '')) or ('', '0'))[1])
    made_due = set()   # days whose scheduled made slot is one of the posts in this read: fallback matches stay quick
    for it in items:
        q = parse_status(it.get('url', ''))
        if q and it.get('type', 'post') == 'post' and it.get('text'):
            d0 = status_time(q[1]).date(); bs0, _, wins = closest(it['text'], d0)
            if wins and bs0.get('made'): made_due.add(d0)   # only where the final pass will also pick that made slot
    for it in items:
        p = parse_status(it.get('url', ''))
        if not p: res['refused'].append({'url': it.get('url'), 'why': 'not an X status link'}); continue
        date = status_time(p[1]).date(); typ = it.get('type', 'post')
        parent = it.get('parent_url', ''); target = it.get('target', '') or (parse_status(parent)[0] if parse_status(parent) else '')
        bank_id, lane = '', it.get('lane', '') if it.get('lane') in CFG['lanes'] else ''
        if typ == 'reply': tier = 'reply'
        elif typ == 'quote': tier = 'quote'
        else:
            m = made_for(date); planned = m and m.get('text') and difflib.SequenceMatcher(None, _norm(it.get('text')), _norm(m['text'])).ratio() >= 0.6
            bs, bt, slot_wins = closest(it.get('text', ''), date)   # a dated batch slot (a card post's text is its teaser) or a take
            first_made = tally(date)['made'] == 0
            if slot_wins:
                hit = take(bs['id'])
                tier = 'made' if bs.get('made') else 'take'   # the slot says which post was the made one
            else:
                hit = bt
                if planned or hit: tier = 'made' if first_made and date not in made_due else 'take'
                else: tier = 'opinion'
            if hit: bank_id, lane = hit['id'], hit['lane']
        try:
            r = add_post(it['url'], tier, date, lane=lane, kind=typ, target=target, parent_url=parent if parse_status(parent) else '',
                         bank_id=bank_id, via='grok')
            res[r].append(it['url'] if r == 'duplicate' else {'url': it['url'], 'tier': tier})
        except ValueError as e: res['refused'].append({'url': it.get('url'), 'why': str(e)})
    return res
