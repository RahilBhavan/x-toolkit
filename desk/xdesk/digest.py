"""Sunday digest to the phone: a Sonnet run in the T3 project "X desk alerts" whose reply (<=560 chars) t3listen
forwards to Grok. The run itself reads T3 and git; this module only starts it. State: PRIVATE/digest.json."""
import json, re, subprocess
from .core import CFG, private_dir, write_json
from .notify import TOTS, tots_ready

PROMPT = """Weekly digest for Rahil's phone (Sunday). Use the t3-digest skill for the last 7 days across his T3 projects and git repos, read-only.
Rahil's goal: a Summer 2027 internship at an AI or crypto/RWA company; the X desk (~/projects/x-series/desk) is his posting system.
Also run: /usr/bin/python3 ~/projects/x-series/desk/desk.py week
Your whole reply is the phone message, at most 550 characters, plain text, no headings:
line 1 "Weekly digest: <one-line verdict on the week>";
then 3 short lines: what moved forward, what is stuck or waiting on Rahil, the X desk week (contract met N/7);
last line "Do first: <the one thing>". Change nothing, post nothing, message no one."""


def run():
    if not tots_ready(): return 'T3 Tots listener not running; digest not started'
    st_p = private_dir() / 'digest.json'
    try: st = json.loads(st_p.read_text())
    except (OSError, ValueError): st = {}
    f = private_dir() / 'digest-prompt.txt'; f.write_text(PROMPT)
    t3ctl = ['node', str(TOTS / 't3ctl')]
    argv = (t3ctl + ['send', '--thread', st['thread'], '--prompt-file', str(f), '--queue']) if st.get('thread') else \
           (t3ctl + ['new', '--project', CFG.get('tots_project', 'X desk alerts'), '--title', 'Weekly digest',
                     '--model', CFG.get('digest_model', 'claude-sonnet-5-5'), '--prompt-file', str(f)])
    r = subprocess.run(argv, cwd=TOTS, capture_output=True, text=True, timeout=60)
    if r.returncode: return 'digest failed: ' + (r.stdout + r.stderr).strip()[-160:]
    if not st.get('thread'):
        m = re.search(r'(thread:[\w:%.-]{8,})', r.stdout)
        if m: write_json(st_p, {'thread': m.group(1)})
    return 'digest started'
