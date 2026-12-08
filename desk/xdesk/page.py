"""design-owner: rahil-design because it is Rahil's private desk page; colours and fonts come from its tokens.json.

Every notification opens a page: what it is, what to do now, then the full message.

meaning(event) gives the banner its plain-language subtitle and line; render(event) builds a self-contained HTML page
(no network, links clickable, a Copy button on each post block). Used by notify.fallback for the Mac and box.
"""
import html, json, re
from pathlib import Path
from .core import CFG, now

def _tokens():
    try:
        t = json.loads((Path(CFG['hub']) / '.agents/skills/rahil-design/assets/tokens.json').read_text())
        c = {k: v['$value'] for k, v in t['color'].items()}
        f = {k: ', '.join(repr(x) if ' ' in x else x for x in v['$value']) for k, v in t['font'].items()}
        return c, f
    except (OSError, ValueError, KeyError):
        return ({'canvas': '#111214', 'surface': '#202124', 'ink': '#F5F5EF', 'secondary': '#B7B8B1', 'accent': '#FFE500',
                 'border': '#424348'}, {'body': 'sans-serif', 'display': 'sans-serif', 'code': 'monospace'})

GROK_OFF = 'Grok isn\'t connected yet, so this reached you instead.'


def headline(event):
    """One line Grok puts at the top of the phone message: what this is and what to do."""
    what, todo = meaning(event); return f'**{what}.** {todo}'


def meaning(event):
    """(what this is, what to do now) in plain words, from the event type and title."""
    ev, title = event.get('event', ''), event.get('title', '')
    first = next((l.strip('*> ').strip() for l in (event.get('text') or '').splitlines() if l.strip()), '')
    first = re.sub(r'\*\*', '', first)
    if ev.startswith('xdesk.model_draft.'):
        return (title or 'Model draft', 'Morning draft for review.')
    if ev == 'xdesk.post_ready':
        if event.get('approve') == 'all': return ('Time to post', 'Tap Approve, check it in X, press Post.')
        if event.get('approve') == 'some': return ('Time to post', 'Tap Approve where there is one; copy the others into X.')
        return ('Time to post', 'The exact post is below. Copy it, post it on X, then send the link to T3 ("posted <link>").')
    if ev == 'xdesk.alert':
        return ('Something in the desk is broken', 'Each line below is one problem and how to fix it.')
    if ev == 'xdesk.scout_request' and 'morning' in title:
        return ('Today\'s plan', 'Your made post for today and what is queued. Read it once, then post the first one.')
    if ev == 'xdesk.scout_request':
        return (f'Checkpoint: behind today\'s contract', f'{first} Post one quick take from below.')
    if ev == 'xdesk.trend_request':
        return ('Trend scan request (meant for Grok)', f'{GROK_OFF} Optional: copy it into Grok. Otherwise ignore it.')
    if ev == 'xdesk.log_request':
        return ('Log request (meant for Grok)', f'{GROK_OFF} Send today\'s post links to T3 yourself, or ignore it.')
    if 'scorecard' in title:
        return ('Weekly scorecard', 'How the week went. Pick one thing to double and one to drop.')
    if 'angles' in title:
        return ('Fresh quote angles, fact-checked', 'Quote the linked post within the hour, in your own words.')
    if 'candidates' in title:
        return ('Quick-post candidates', 'Pick one, write it your way, post it.')
    if re.search(r'\d{2}:\d{2}$', title):
        return (f'Checkpoint {title[-5:]}: behind today\'s contract', f'{first} What is left is below.')
    return (title or 'X desk', first or 'Open for the full message.')


def _inline(s):
    s = html.escape(s)
    s = re.sub(r'\*\*(.+?)\*\*', r'<b>\1</b>', s)
    s = re.sub(r'`([^`]+)`', r'<code>\1</code>', s)
    s = re.sub(r'(https?://[^\s<)]+)', r'<a href="\1">\1</a>', s)
    s = re.sub(r'(?<![\w/"])(/(?:home|Users)/[^\s<]+)', r'<a href="file://\1">\1</a>', s)
    return s


def _body(text):
    out, para = [], []
    def flush():
        if para:
            raw = '\n'.join(para)
            out.append(f'<div class="blk"><button onclick="cp(this)">Copy</button><p>{"<br>".join(_inline(l) for l in para)}</p>'
                       f'<textarea hidden>{html.escape(raw)}</textarea></div>')
            para.clear()
    for line in (text or '').splitlines():
        if not line.strip(): flush(); continue
        if line.strip() == '---': flush(); out.append('<hr>'); continue
        m = re.match(r'^(#{1,3}) (.*)', line)
        if m: flush(); out.append(f'<h3>{_inline(m.group(2))}</h3>'); continue
        if line.startswith('|'):
            flush(); cells = [c.strip() for c in line.strip('|').split('|')]
            if all(re.fullmatch(r'-+', c) for c in cells): continue
            out.append('<div class="row">' + ''.join(f'<span>{_inline(c)}</span>' for c in cells) + '</div>'); continue
        para.append(line)
    flush(); return '\n'.join(out)


def _css():
    c, f = _tokens()
    return (f"body{{font:16px/1.5 {f['body']};max-width:720px;margin:0 auto;padding:24px 18px 60px;color:{c['ink']};background:{c['canvas']}}}"
            f".what{{background:{c['surface']};border-left:4px solid {c['accent']};border-radius:8px;padding:14px 16px;margin:10px 0 22px}}"
            f".what b{{font:600 20px/1.3 {f['display']};display:block;margin-bottom:4px}}"
            f".blk{{border:1px solid {c['border']};border-radius:8px;padding:10px 14px;margin:10px 0;position:relative}}"
            f".blk p{{margin:0;padding-right:64px}}h3{{font-family:{f['display']}}}"
            f"button{{position:absolute;right:10px;top:10px;font:13px {f['body']};padding:4px 10px;border-radius:6px;"
            f"border:1px solid {c['secondary']};background:transparent;color:{c['ink']};cursor:pointer}}"
            f".row{{display:flex;gap:12px;font-variant-numeric:tabular-nums}}.row span{{flex:1}}"
            f".meta{{color:{c['secondary']};font-size:13px}}code{{font:14px {f['code']}}}a{{color:{c['accent']};word-break:break-all}}"
            f"hr{{border:0;border-top:1px solid {c['border']}}}")


JS = """function cp(b){var t=b.parentNode.querySelector('textarea').value;function ok(){b.textContent='Copied'}
if(navigator.clipboard){navigator.clipboard.writeText(t).then(ok,fb)}else fb();function fb(){var a=document.createElement('textarea');a.value=t;document.body.appendChild(a);a.select();document.execCommand('copy');a.remove();ok()}}"""


def render(event):
    what, todo = meaning(event)
    at = event.get('at') or now().isoformat(timespec='seconds')
    return (f'<!doctype html><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
            f'<title>{html.escape(what)} · X desk</title><style>{_css()}</style>'
            f'<div class="meta">X desk · {html.escape(event.get("title", ""))} · {html.escape(at[:16].replace("T", " "))}</div>'
            f'<div class="what"><b>{html.escape(what)}</b>{_inline(todo)}</div>'
            f'{_body(event.get("text") or "")}'
            f'<p class="meta">Event {html.escape(event.get("event", ""))}. Full copy also saved on box in desk/out/outbox/.</p>'
            f'<script>{JS}</script>')
