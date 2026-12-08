"""Is the desk actually reaching Rahil? Each problem becomes one line of an xdesk.alert, sent once per problem per day.

Nov 24-28, 2026: every message for four days was saved to out/outbox because the Grok link was never set up, and
nothing said so. These checks make a broken link loud on day one.
"""
import datetime as dt, json, os, subprocess
from .core import CFG, OUT, now, private_dir, write_json
from .contract import sprint_day, tally
from . import notify


def _read(p):
    try: return json.loads(p.read_text())
    except (OSError, ValueError): return {}


def heard_path(): return private_dir() / 'heard.json'


def heard(kind, date=''):
    """Record that Grok's routine sent something back (called by desk.py inbox)."""
    h = _read(heard_path()); h[kind] = now().isoformat(timespec='seconds')
    if kind == 'log' and date: h['log_dates'] = sorted(set(h.get('log_dates', [])) | {date})[-30:]
    write_json(heard_path(), h)


def _ts(s):
    try: return dt.datetime.fromisoformat(s)
    except (TypeError, ValueError): return None


def failed_timers():
    if os.environ.get('XDESK_NO_SYSTEMD'): return []
    try:
        r = subprocess.run(['systemctl', '--user', 'list-units', '--failed', '--plain', '--no-legend', 'x-desk-*'],
                           capture_output=True, text=True, timeout=10)
        return [l.split()[0] for l in r.stdout.splitlines() if l.strip()]
    except (OSError, subprocess.TimeoutExpired): return []


def batch_covers(date):
    d = date.isoformat()
    for p in (OUT / 'batches').glob('*/batch.json'):
        if any(s.get('date') == d for s in _read(p).get('slots', [])): return True
    return False


def problems(at=None):
    """[(key, line)] for what is broken right now. Empty when everything reaches Rahil."""
    at = at or now(); d = at.date(); y = d - dt.timedelta(days=1); out = []
    conf, st, h = notify.listen_conf(), notify.state(), _read(heard_path())
    if not conf:
        out.append(('no-grok', 'Grok link not set up, so nothing reaches your phone. Create the X desk routine, then on box: desk.py notify-setup'))
    if st.get('fails', 0) >= 1:
        out.append(('send-fail', f'Last {st["fails"]} send(s) to Grok failed ({st.get("last_error", "?")}). Check the X desk routine in Grok Bot.'))
    linked = _ts(st.get('first_ok'))
    if conf and linked and linked.date() < y and sprint_day(y)[0]:      # Grok was connected all of yesterday
        last_scout = _ts(h.get('scout'))
        if not last_scout or last_scout.date() < y:
            out.append(('grok-no-scout', f'Grok sent no scout candidates for {y:%a %b %d}. Its routine may not be running.'))
        if at.hour >= 6 and y.isoformat() not in h.get('log_dates', []):
            out.append(('grok-no-log', f'Grok did not log your posts for {y:%a %b %d}. Tell T3 the links, or check the routine.'))
    if sprint_day(y)[0] and tally(y)['done'] == 0:
        out.append(('nothing-posted', f'0 posts logged for {y:%a %b %d}.'))
    bad = failed_timers()
    if bad: out.append(('timer-failed', f'Box job failed: {", ".join(bad)}. Tell T3 "fix the X desk timers".'))
    tomorrow = d + dt.timedelta(days=1)
    if sprint_day(tomorrow)[0] and CFG.get('batch') and not batch_covers(tomorrow):
        out.append(('no-batch', f'No posts queued for {tomorrow:%a %b %d}. Tell T3: desk.py batch {tomorrow.isoformat()}'))
    return out


def line(at=None):
    """One status line for the morning message."""
    ps = problems(at)
    if ps: return '**Desk problems:**\n' + '\n'.join(f'- {t}' for _, t in ps)
    h = _read(heard_path()); last = _ts(h.get('scout')) or _ts(h.get('log'))
    return 'Desk health: OK' + (f' · Grok last answered {last:%a %H:%M}' if last else '')


def alert(at=None):
    """An xdesk.alert holding only the problems not yet alerted today, or None. Marks them alerted."""
    at = at or now(); d = at.date().isoformat()
    seen_p = private_dir() / 'alerted.json'; seen = _read(seen_p)
    new = [(k, t) for k, t in problems(at) if k not in seen.get(d, [])]
    if not new: return None
    seen = {k: v for k, v in seen.items() if k >= (at.date() - dt.timedelta(days=7)).isoformat()}
    seen[d] = sorted(set(seen.get(d, [])) | {k for k, _ in new}); write_json(seen_p, seen)
    return {'event': 'xdesk.alert', 'title': 'X desk problem', 'date': d,
            'text': 'X desk problem:\n' + '\n'.join(f'- {t}' for _, t in new)}
