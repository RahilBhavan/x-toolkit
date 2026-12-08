"""Delivery to Grok chat through the X desk routine webhook (private notify.json). Never prints the secret.

Nothing is ever only saved: when Grok can't be reached the message also goes to the Mac as a notification
(the full text lands in ~/Downloads/x-desk/), and delivery.json records it so the health check can say so.
"""
import json, os, re, shlex, subprocess, sys, tempfile, time, urllib.request
from pathlib import Path
from .core import CFG, OUT, now, private_dir, write_json
from . import page

KEEP_DAYS = 14


def conf_path(): return Path(os.environ.get('XDESK_LISTEN') or private_dir() / 'notify.json')


def listen_conf():
    p = conf_path()
    return json.loads(p.read_text()) if p.exists() else None


def setup(stdin=sys.stdin):
    """Line 1: the routine's webhook URL. Line 2: its 'Authorization: ...' header. Saved mode 600."""
    lines = [l.strip() for l in stdin.read().splitlines() if l.strip()]
    if len(lines) < 2 or not lines[0].startswith('https://') or not lines[1].lower().startswith('authorization:'):
        raise ValueError('paste the webhook URL (https://...) on line 1 and the Authorization: line on line 2')
    p = conf_path(); tmp = p.with_suffix('.part')
    tmp.write_text(json.dumps({'url': lines[0], 'headers': {'Authorization': lines[1].split(':', 1)[1].strip()}}) + '\n')
    os.chmod(tmp, 0o600); tmp.replace(p); return f'saved {p.name} (url set, 1 header). Test it: desk.py coach check 13:00 --send'


def _outbox(event):
    box = OUT / 'outbox'
    for old in box.glob('*.json') if box.exists() else []:
        if time.time() - old.stat().st_mtime > KEEP_DAYS * 86400: old.unlink()
    p = box / f'{now():%Y%m%d-%H%M%S}-{event["event"]}.json'; write_json(p, event); return p


def state_path(): return private_dir() / 'delivery.json'


def state():
    try: return json.loads(state_path().read_text())
    except (OSError, ValueError): return {}


def _record(ok, error=''):
    st = state(); t = now().isoformat(timespec='seconds')
    if ok: st.update(last_ok=t, fails=0); st.setdefault('first_ok', t)
    else: st.update(last_fail=t, fails=st.get('fails', 0) + 1, last_error=error)
    write_json(state_path(), st)


# Clicking the banner opens the page. terminal-notifier does that; plain osascript banners open Script Editor instead,
# so without it the page is opened straight away (it always opens something).
MAC_SCRIPT = ('mkdir -p ~/Downloads/x-desk && f=~/Downloads/x-desk/{name} && cat > "$f" && '
              'TN=/opt/homebrew/bin/terminal-notifier; [ -x "$TN" ] || TN=$(command -v terminal-notifier); '
              'if [ -n "$TN" ]; then "$TN" -title {title} -subtitle {sub} -message {body} -open "file://$f" -sound Glass >/dev/null; '
              "else osascript -e 'on run argv' -e 'display notification (item 2 of argv) with title (item 1 of argv) sound name \"Glass\"' "
              '-e \'end run\' {title} {body}; open "$f"; fi')


def _box_desktop(page_path, what, todo):
    """Last resort when the Mac can't be reached: a box desktop notification whose click opens the page."""
    script = ('a=$(notify-send -a "X desk" -A default=Open -w "$1" "$2"); '
              '[ -n "$a" ] && xdg-open "file://$3" >/dev/null 2>&1')
    try:
        subprocess.Popen(['setsid', 'sh', '-c', script, 'x', what, todo, str(page_path)],
                         stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=True)
        return 'box desktop notified'
    except OSError as e: return f'box desktop failed ({type(e).__name__})'


def _save_page(event, name):
    box = OUT / 'pages'; box.mkdir(parents=True, exist_ok=True)
    for old in box.glob('*.html'):
        if time.time() - old.stat().st_mtime > KEEP_DAYS * 86400: old.unlink()
    p = box / name; p.write_text(page.render(event)); return p


def fallback(event):
    """Second channel: a Mac notification over SSH (config fallback.mac_ssh). Clicking it opens a page that says what the
    message means and what to do, with the full text (also saved in ~/Downloads/x-desk/ and desk/out/pages/).
    If the Mac can't be reached, a box desktop notification opens the same page. XDESK_FALLBACK_CMD replaces both
    (called with the title, text on stdin); 'off' disables it."""
    text = event.get('text') or json.dumps(event, indent=1); title = event.get('title', 'X desk')
    cmd = os.environ.get('XDESK_FALLBACK_CMD')
    host = CFG.get('fallback', {}).get('mac_ssh', '')
    if cmd == 'off' or (not cmd and not host): return 'no fallback'
    what, todo = page.meaning(event)
    name = f'{now():%Y%m%d-%H%M%S}-{event.get("event", "x").replace(".", "-")}.html'
    if cmd:
        try:
            r = subprocess.run([cmd, title], input=text, text=True, capture_output=True, timeout=30)
            return 'Mac notified' if r.returncode == 0 else f'Mac fallback failed (exit {r.returncode})'
        except (OSError, subprocess.TimeoutExpired) as e: return f'Mac fallback failed ({type(e).__name__})'
    local = _save_page(event, name)
    argv = ['ssh', '-o', 'BatchMode=yes', '-o', 'ConnectTimeout=8', host,
            MAC_SCRIPT.format(name=name, title=shlex.quote(what), sub=shlex.quote(title), body=shlex.quote(todo[:200]))]
    try:
        r = subprocess.run(argv, input=local.read_text(), text=True, capture_output=True, timeout=30)
        if r.returncode == 0: return 'Mac notified'
        why = f'Mac fallback failed (exit {r.returncode})'
    except (OSError, subprocess.TimeoutExpired) as e: why = f'Mac fallback failed ({type(e).__name__})'
    return f'{why}; {_box_desktop(local, what, todo)}'


# ---- T3 Tots (Rahil's choice, Nov 28): the alert becomes a short T3 run whose reply IS the message. t3listen sends
# that run end (lastReply, 600 chars) to Grok Bot, which messages his phone. Needs ~/t3-tots/listen.json (phone answers).
TOTS = Path(os.environ.get('XDESK_TOTS') or Path.home() / 't3-tots')
TOTS_THREAD_TITLE = 'X desk alerts'
TOTS_MAX = 560   # in UTF-16 code units, which is how T3 Tots counts its 600; 40 spare for Grok's copy


def u16(s):
    """Length as T3 Tots counts it (JavaScript string length: an emoji is 2)."""
    return len(s.encode('utf-16-le')) // 2


def u16_prefix(s, n):
    """Longest prefix of s that is at most n UTF-16 code units."""
    used = 0
    for i, ch in enumerate(s):
        used += 2 if ord(ch) > 0xFFFF else 1
        if used > n: return s[:i]
    return s


def tots_ready():
    """Phone answers are set up on this computer (listen.json exists; never read) and the listener is running."""
    if os.environ.get('XDESK_PRIVATE') and not os.environ.get('XDESK_TOTS'): return False   # a test or scratch run
    if not (TOTS / 'listen.json').exists(): return False
    try:
        r = subprocess.run(['node', str(TOTS / 't3listen'), 'status'], cwd=TOTS, capture_output=True, text=True, timeout=20)
        return 'running: yes' in r.stdout
    except (OSError, subprocess.TimeoutExpired): return False


def phone_text(event, page_path=None):
    what, todo = page.meaning(event)
    body = (event.get('phone_summary') or event.get('text') or '').strip()
    if body.startswith(page.headline(event)): body = body[len(page.headline(event)):].strip()
    msg = f'{what}. {todo}\n\n{body}'
    if u16(msg) > TOTS_MAX:
        tail = f'\n\n(cut; full text on box: {page_path})' if page_path else '\n\n(cut)'
        cut = u16_prefix(msg, TOTS_MAX - u16(tail) - 1)               # -1 for the ellipsis
        line = cut[cut.rfind('\n') + 1:]
        if re.search(r'https?://\S*$', line) and not msg[len(cut):len(cut) + 1].isspace():
            cut = cut[:cut.rfind('\n') + 1]                             # never send half a link: drop that line
        msg = cut.rstrip() + '…' + tail
    return msg


def tots_send(event, page_path):
    st_p = private_dir() / 'tots.json'
    try: st = json.loads(st_p.read_text())
    except (OSError, ValueError): st = {}
    msg = phone_text(event, page_path)
    prompt = ('X desk alert for Rahil\'s phone. Do not use any tools. Your whole reply must be the message below, '
              'copied exactly, with no extra words, quotes or separator lines.\n\nMESSAGE:\n' + msg)
    try:
        with tempfile.NamedTemporaryFile(mode='w', dir=private_dir(), prefix='tots-prompt-') as f:
            f.write(prompt)
            f.flush()
            if st.get('thread'):
                argv = ['node', str(TOTS / 't3ctl'), 'send', '--thread', st['thread'], '--prompt-file', f.name, '--queue']
            else:
                argv = ['node', str(TOTS / 't3ctl'), 'new', '--project', CFG.get('tots_project', 'main'), '--title', TOTS_THREAD_TITLE,
                        '--model', CFG.get('tots_model', 'claude-haiku-5-5'), '--prompt-file', f.name]
            r = subprocess.run(argv, cwd=TOTS, capture_output=True, text=True, timeout=60)
    except (OSError, subprocess.TimeoutExpired) as e: return False, type(e).__name__
    if r.returncode != 0: return False, (r.stdout + r.stderr).strip().splitlines()[-1:][0][:120] if (r.stdout + r.stderr).strip() else f'exit {r.returncode}'
    if not st.get('thread'):
        m = re.search(r'(thread:[\w:%.-]{8,})', r.stdout)
        st['thread'] = m.group(1) if m else TOTS_THREAD_TITLE
        write_json(st_p, st)
    return True, 'sent via T3 Tots'


def send(event, dry_run=False):
    """POST one event to Grok. If that can't happen, save it to out/outbox/ AND notify the Mac (never only saved)."""
    event = {'machine': 'box', 'source': 'x-desk', 'at': now().isoformat(timespec='seconds'), **event}
    if dry_run:
        p = _outbox(event); return f'not sent (dry run); saved {p.relative_to(OUT.parent)}'
    if event.get('event') in ('xdesk.nudge', 'xdesk.alert', 'xdesk.post_ready') and event.get('text'):
        event = {**event, 'text': page.headline(event) + '\n\n' + event['text']}   # the phone message says what it is first
    if event['event'].startswith('xdesk.model_draft.'):
        ok, why = tots_send(event, None) if tots_ready() else (False, 'T3 Tots unavailable')
        if ok:
            _record(True)
            return f'sent {event["event"]} via T3 Tots'
        _record(False, why)
        p = _outbox(event)
        return f'not sent ({why}); saved {p.relative_to(OUT.parent)}'
    # Requests Grok must act on (scout, trend scan, nightly log) go as JSON to the X desk routine; it messages Rahil
    # itself. Everything meant for Rahil goes through T3 Tots. Without the routine, everything goes through T3 Tots.
    if event.get('event') in GROK_JOBS and listen_conf(): return _post_routine(event)
    if tots_ready():                                   # preferred: T3 Tots -> Grok Bot on the phone
        ok, why = tots_send(event, _save_page(event, f'{now():%Y%m%d-%H%M%S}-{event["event"].replace(".", "-")}.html'))
        if ok: _record(True); return f'sent {event["event"]} via T3 Tots to Grok'
        _record(False, f'T3 Tots: {why}')
    if not listen_conf():
        p = _outbox(event)
        return f'not sent (no notify.json yet); saved {p.relative_to(OUT.parent)}; {fallback(event)}'
    return _post_routine(event)


GROK_JOBS = ('xdesk.scout_request', 'xdesk.trend_request', 'xdesk.log_request')


def _post_routine(event):
    conf = listen_conf()
    req = urllib.request.Request(conf['url'], data=json.dumps(event).encode(), method='POST',
                                 headers={'content-type': 'application/json', 'user-agent': 'x-desk', **conf.get('headers', {})})
    try:
        with urllib.request.urlopen(req, timeout=20) as r: status = r.status
    except Exception as e:  # report the failure without echoing the URL or headers
        err = f'{type(e).__name__} {getattr(e, "code", "")}'.strip(); _record(False, err)
        if tots_ready():                               # the routine is down: Rahil still gets the text on his phone
            ok, _ = tots_send(event, _save_page(event, f'{now():%Y%m%d-%H%M%S}-{event["event"].replace(".", "-")}.html'))
            if ok: return f'routine failed ({err}); text sent via T3 Tots'
        p = _outbox(event)
        return f'send failed ({err}); saved {p.relative_to(OUT.parent)}; {fallback(event)}'
    _record(True); return f'sent {event["event"]} (HTTP {status})'
