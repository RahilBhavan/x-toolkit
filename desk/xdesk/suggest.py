"""Project suggestions: Claude Sonnet reads the scrubbed project digest and proposes plain text posts, card post ideas
and facts for Grok's replies and quotes. A deterministic gate checks every suggestion before Rahil or Grok sees it.

Nothing here posts. A failed model call never blocks the morning message.
"""
import datetime as dt, json, os, re, shlex, subprocess, tempfile
from .core import CFG, OUT, bank, now, write_json
from . import projects
from .batch import _likeness

SC = CFG.get('suggest', {})
KINDS = ('text', 'card', 'ammo')
CAPS = {'text': SC.get('max_text', 6), 'card': SC.get('max_cards', 2), 'ammo': SC.get('max_ammo', 6)}
NUM = re.compile(r'\d[\d,]*(?:\.\d+)?')
YEARS = {'2024', '2025', '2026', '2027'}
GH = re.compile(r'github\.com/([\w.-]+/[\w.-]+)', re.I)

SYSTEM = 'You draft X posts for one person from notes about his own software projects. You reply with one JSON object only.'

PROMPT = """Below is a digest of Rahil's software projects: README lines and what changed in each over the last {days} days.
Projects marked "evergreen" are older work worth bringing back. Visibility PUBLIC means the repo can be linked.

Suggest posts for his X account (@{account}). His lanes: {lanes}. A suggestion may also have lane "" when it is about
building software in general and fits none of them.

Make up to {text} "text" suggestions: a standalone post with no image, at most 280 characters.
Make up to {card} "card" suggestions: a post whose point is a number or comparison worth drawing. Give the card's
claim (at most 20 words) and its data rows.
Make up to {ammo} "ammo" suggestions: one plain fact of at most 240 characters that Rahil could add when replying to
or quoting someone else's post on the same topic. Grok Bot will find the posts to reply to.

Rules, all of them checked by code afterwards:
- Use only what the digest says. Every suggestion lists "evidence": one or more exact quotes copied from that one
  project's digest text. Every number in the draft must appear in that evidence. No other numbers (years are fine).
- Facts, not verdicts. No price calls, "buy", "sell", "bullish", "undervalued", hype words, hashtags, emojis, em dashes,
  or links in the draft. Lead with the result or the surprise. Plain words, first person is fine.
- Don't name people, companies he works for, machines, file paths or accounts. Write about what was built or found.
- "reply1" is the follow-up reply carrying the source: for a PUBLIC project, its GitHub link; otherwise one line saying
  what it is from ("from my agent setup"). Never link a project that is not PUBLIC.
- Prefer finished results over work in progress. Skip routine commits (formatting, CI, merges, typo fixes).
- Don't repeat these existing takes: {avoid}
- "variants": 2 more wordings of each text or ammo draft (same evidence, same numbers), written the way a person types
  on their phone. Avoid "it's not X, it's Y", "Fix:"/"Result:" label lines and tidy parallel sentences.

Reply with exactly this JSON shape:
{{"suggestions": [{{"kind": "text|card|ammo", "lane": "btc|rwa|ai|", "project": "<project name>",
  "draft": "...", "variants": ["...", "..."], "reply1": "...", "evidence": ["exact quote", "..."], "why": "one line: why a reader stops",
  "card": {{"claim": "...", "rows": [["label", "value"]]}} }}]}}
("card" only for kind card.)

DIGEST
{digest}
"""


CHECK_SYSTEM = 'You are a strict fact checker. You did not write these drafts. You reply with one JSON object only.'

CHECK = """Each item below is a draft X post and the project text it must rest on. For each one, decide:
- "pass": every statement in the draft (and its card, if any) is supported by the project text, including any
  conclusion, comparison or "so" sentence; numbers keep their meaning (a count is not a share, "of 210" stays "of 210").
- "drop": anything is unsupported, overstated, reversed, or a number is used with a different meaning.
Be strict: when unsure, drop. Give a one-line reason for every verdict.

Reply with exactly: {{"verdicts": [{{"id": "...", "verdict": "pass|drop", "reason": "..."}}]}}

ITEMS
{items}
"""


def numbers(text): return {n.replace(',', '').rstrip('.') for n in NUM.findall(text or '')}
def _norm(t): return re.sub(r'\s+', ' ', (t or '').replace('’', "'")).strip().lower()


def folder(date): return OUT / 'suggest' / date.isoformat()


def _digest_text(d):
    blocks = []
    for p in d['projects']:
        head = f"### {p['name']} ({p['visibility']}{', evergreen' if p.get('evergreen') else ''})"
        if p['visibility'] == 'PUBLIC' and p.get('repo'): head += f" https://github.com/{p['repo']}"
        blocks.append(head + '\n' + p['text'])
    return '\n\n'.join(blocks)


def prompt(d):
    avoid = '; '.join(b['text'].split('\n')[0][:90] for b in bank() if b.get('status') == 'ready')[:3000]
    return PROMPT.format(days=d['days'], account=CFG['account'], lanes=', '.join(f'{k} = {v}' for k, v in CFG['lanes'].items()),
                         text=CAPS['text'], card=CAPS['card'], ammo=CAPS['ammo'], avoid=avoid or 'none', digest=_digest_text(d))


def call_model(text, system=SYSTEM, env_cmd='XDESK_SUGGEST_CMD', *, model=None, effort=None):
    """Claude via the CLI, no tools, in an empty folder. XDESK_SUGGEST_CMD / XDESK_CHECK_CMD replace the command (tests)."""
    cmd = os.environ.get(env_cmd)
    argv = shlex.split(cmd) if cmd else [SC.get('claude', 'claude'), '-p', '--model', model or SC.get('model', 'sonnet'), '--tools', '',
                                         '--output-format', 'json', '--no-session-persistence', '--system-prompt', system]
    if effort and not cmd:
        argv.extend(['--effort', effort])
    with tempfile.TemporaryDirectory() as cwd:
        r = subprocess.run(argv, input=text, capture_output=True, text=True, timeout=SC.get('timeout_s', 420), cwd=cwd)
    if r.returncode: raise RuntimeError(f'model exited {r.returncode}: {(r.stderr or r.stdout).strip()[:300]}')
    out = r.stdout
    try:
        env = json.loads(out)
        if isinstance(env, dict) and 'result' in env: out = env['result']
        elif isinstance(env, dict) and 'suggestions' in env: return env
    except ValueError: pass
    m = re.search(r'\{.*\}', out, re.S)
    if not m: raise RuntimeError('model reply had no JSON object')
    return json.loads(m.group(0))


def _preflight(text):
    from .inbox import preflight
    return preflight(text)


def _recent(date, days=14):
    out = []
    for i in range(1, days + 1):
        f = folder(date - dt.timedelta(days=i)) / 'suggestions.json'
        if f.exists(): out += [s['draft'] for s in json.loads(f.read_text()).get('accepted', [])]
    return out


def check(s, d, seen):
    """Reasons to refuse one suggestion; [] means it passes."""
    why = []
    if s.get('kind') not in KINDS: return [f'kind must be one of {", ".join(KINDS)}']
    if s.get('lane', '') not in ('', *CFG['lanes']): why.append(f'unknown lane {s.get("lane")!r}')
    proj = next((p for p in d['projects'] if p['name'] == s.get('project')), None)
    if not proj: return why + [f'project {s.get("project")!r} is not in the digest']
    draft = (s.get('draft') or '').strip()
    if not draft: return why + ['empty draft']
    limit = 240 if s['kind'] == 'ammo' else 280
    if len(draft) > limit: why.append(f'draft is {len(draft)} characters (limit {limit})')
    ev = [e for e in s.get('evidence') or [] if isinstance(e, str) and e.strip()]
    if not ev: why.append('no evidence quoted')
    missing = [e for e in ev if _norm(e) not in _norm(proj['text'])]
    if missing: why.append('evidence not in the project digest: ' + missing[0][:60])
    card = s.get('card') or {}
    shown = draft + ' ' + (card.get('claim', '') + ' ' + ' '.join(str(c) for row in card.get('rows', []) for c in row) if s['kind'] == 'card' else '')
    extra = sorted(n for n in numbers(shown) - numbers(' '.join(ev)) - YEARS if len(n.replace('.', '')) > 1)
    if extra: why.append('numbers not in the evidence: ' + ', '.join(extra))
    if s['kind'] == 'card':
        if not card.get('claim'): why.append('card has no claim')
        elif len(card['claim'].split()) > 20: why.append(f'card claim is {len(card["claim"].split())} words (limit 20)')
        if not card.get('rows'): why.append('card has no data rows')
    reply1 = s.get('reply1') or ''
    for repo in GH.findall(draft + ' ' + reply1):
        if proj['visibility'] != 'PUBLIC' or repo.rstrip('.').lower() != (proj.get('repo') or '').lower():
            why.append(f'links {repo}, which is not this project\'s public repo')
    if 'http' in draft: why.append('link in the draft (links go in reply 1)')
    own = [f"https://github.com/{proj['repo']}", f"github.com/{proj['repo']}"] if proj['visibility'] == 'PUBLIC' and proj.get('repo') else []
    leak = projects.leaks(draft + '\n' + reply1 + '\n' + card.get('claim', ''), allow=own)
    leak = [h for h in leak if not h.startswith('excluded project') or True]
    if leak: why.append('private detail: ' + leak[0])
    for t in seen:
        if _likeness(draft, t) >= 0.6: why.append('repeats an existing take or recent suggestion'); break
    if not why: why += _preflight(draft)
    return why


def verify(items, d):
    """Independent fact check of drafts that passed the gate: {id: (verdict, reason)}. Missing verdicts count as drop."""
    texts = {p['name']: p['text'] for p in d['projects']}
    blocks = [json.dumps({'id': s['id'], 'draft': s['draft'], 'card': s.get('card'), 'project_text': texts[s['project']]}, ensure_ascii=False)
              for s in items]
    got = call_model(CHECK.format(items='\n'.join(blocks)), system=CHECK_SYSTEM, env_cmd='XDESK_CHECK_CMD').get('verdicts', [])
    return {v.get('id'): (v.get('verdict'), v.get('reason', '')) for v in got if isinstance(v, dict)}


def run(date, refresh=False):
    """Census → digest → model → gate. Cached per day; returns the record written to out/suggest/<date>/."""
    f = folder(date) / 'suggestions.json'
    if f.exists() and not refresh:
        rec = json.loads(f.read_text())
        if rec['accepted'] or not rec.get('error'): return rec     # a failed run (rate limit, timeout) is tried again
    d = projects.digest(date)
    rec = {'date': date.isoformat(), 'made': now().isoformat(timespec='seconds'), 'model': SC.get('model', 'sonnet'),
           'projects': [p['name'] for p in d['projects']], 'accepted': [], 'refused': [], 'error': ''}
    if d['projects']:
        try: raw = call_model(prompt(d)).get('suggestions', [])
        except (RuntimeError, ValueError, OSError, subprocess.TimeoutExpired) as e: raw, rec['error'] = [], str(e)[:300]
        seen = [b['text'] for b in bank()] + _recent(date); counts = dict.fromkeys(KINDS, 0)
        from . import human         # up to 3 wordings each: keep those that pass, pick the most human one
        chosen, refused = human.choose_all(raw if isinstance(raw, list) else [], lambda s: check(s, d, seen))
        rec['refused'] += refused
        for s in chosen:
            r = [f'over the {s["kind"]} limit'] if counts.get(s['kind'], 0) >= CAPS.get(s['kind'], 0) else []
            if not r and any(_likeness(s['draft'], t) >= 0.6 for t in seen): r = ['repeats another suggestion']
            if r: rec['refused'].append({**s, 'refused': r}); continue
            counts[s['kind']] += 1; seen.append(s['draft'])
            rec['accepted'].append({**s, 'id': f'prj-{date:%Y%m%d}-{len(rec["accepted"]) + 1}'})
        if rec['accepted']:      # fail closed: a draft is shown only with a "pass" from the separate checker
            try: verdicts = verify(rec['accepted'], d)
            except (RuntimeError, ValueError, OSError, subprocess.TimeoutExpired) as e:
                verdicts = {}; rec['error'] = f'fact check did not run: {str(e)[:200]}'
            keep = []
            for s in rec['accepted']:
                v, why = verdicts.get(s['id'], (None, 'no verdict from the fact checker'))
                if v == 'pass': keep.append({**s, 'checked': why})
                else: rec['refused'].append({**s, 'refused': [f'fact check: {why}']})
            rec['accepted'] = [{**s, 'id': f'prj-{date:%Y%m%d}-{i}'} for i, s in enumerate(keep, 1)]
            need = [x for x in rec['accepted'] if x.get('human') is None]
            for x, h in zip(need, human.score([x['draft'] for x in need])): x['human'] = h
    write_json(f, rec); (folder(date) / 'MENU.md').write_text(menu(rec))
    return rec


def accepted(date, kind=None):
    f = folder(date) / 'suggestions.json'
    if not f.exists(): return []
    return [s for s in json.loads(f.read_text())['accepted'] if kind is None or s['kind'] == kind]


def find(sid):
    """An accepted suggestion by id (prj-YYYYMMDD-N), else None."""
    m = re.fullmatch(r'prj-(\d{8})-\d+', sid or '')
    if not m: return None
    return next((s for s in accepted(dt.datetime.strptime(m.group(1), '%Y%m%d').date()) if s['id'] == sid), None)


def ammo_facts(date):
    """Accepted ammo in the scout's fact format, so Grok can use project facts in replies and quotes."""
    return [{'id': s['id'], 'lane': s.get('lane', ''), 'text': s['draft'], 'source': f"project {s['project']}: {s.get('reply1', '')}".strip()}
            for s in accepted(date, 'ammo')]


def menu(rec):
    by = {k: [s for s in rec['accepted'] if s['kind'] == k] for k in KINDS}
    out = [f"# Post suggestions from your projects · {rec['date']}", '',
           f"{len(rec['accepted'])} passed the checks, {len(rec['refused'])} refused. Projects read: {', '.join(rec['projects']) or 'none'}.",
           'Every number was found in the project text. Edit each one in your own words before posting.']
    if rec['error']: out += ['', f"**Model run failed:** {rec['error']}"]
    titles = {'text': 'Text posts (no image)', 'card': 'Card posts (ask the thread to make the card)', 'ammo': 'Facts for replies and quotes (sent to Grok\'s scout)'}
    for k in KINDS:
        if not by[k]: continue
        out += ['', f'## {titles[k]}']
        for s in by[k]:
            out += ['', f"**{s['id']}** · {s.get('lane') or 'general'} · {s['project']}", '', '> ' + s['draft'].replace('\n', '\n> ')]
            if s.get('card'):
                out.append(f"\nCard: {s['card'].get('claim', '')}")
                out += [f'- {r[0]}: {r[1]}' for r in s['card'].get('rows', []) if isinstance(r, list) and len(r) >= 2]
            if s.get('reply1'): out.append(f"\nReply 1: {s['reply1']}")
            if s.get('why'): out.append(f"Why: {s['why']}")
    if rec['refused']:
        out += ['', '## Refused', ''] + [f"- {s.get('kind', '?')} · {s.get('project', '?')}: {s['refused'][0]}" for s in rec['refused']]
    return '\n'.join(out) + '\n'


def morning_block(rec):
    """A few lines for the morning message; '' when there is nothing to show."""
    texts = [s for s in rec['accepted'] if s['kind'] in ('text', 'card')][:SC.get('show_in_morning', 3)]
    if not texts:
        return f"Project suggestions: none today ({rec['error'] or 'nothing passed the checks'})." if rec.get('error') or rec['refused'] else ''
    lines = ['**From your projects** (edit before posting):']
    for s in texts:
        from .human import label
        lines.append(f"- `{s['id']}` {'card · ' if s['kind'] == 'card' else ''}" + s['draft'].replace('\n', ' ')
                     + (f" ({label(s.get('human'))})" if s.get('human') is not None else ''))
    n_ammo = sum(s['kind'] == 'ammo' for s in rec['accepted'])
    lines.append(f"Full menu: out/suggest/{rec['date']}/MENU.md" + (f" · {n_ammo} project facts went to the scout" if n_ammo else ''))
    return '\n'.join(lines)
