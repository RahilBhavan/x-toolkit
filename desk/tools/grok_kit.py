#!/usr/bin/env python3
"""Build the paste-ready Grok Bot kit (private: it holds the box inbox URL) and copy it to the Mac's Downloads.

  grok_kit.py [--no-mac]
Writes PRIVATE/grok-kit/{1-X-desk-routine.txt, 2-Strategy-routine.txt, 3-Grok-memory.txt}. Every routine starts
with grok/RAHIL-CONTEXT.md (goals, lanes, voice, design). Never commit the output.
"""
import json, os, re, subprocess, sys
from pathlib import Path

DESK = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(DESK))
from xdesk.core import private_dir   # noqa: E402

TOTS_SKILL = Path.home() / '.claude/skills/t3-phone-answers/SKILL.md'


def tots_prompt():
    s = TOTS_SKILL.read_text()
    m = re.search(r'```\n(T3 Tots event routine v2\..*?)\n```', s, re.S)
    if not m: raise SystemExit('T3 Tots routine prompt not found in t3-phone-answers skill')
    return m.group(1)


def build():
    ctx = (DESK / 'grok/RAHIL-CONTEXT.md').read_text().strip()
    inbox = json.loads((private_dir() / 'inbox.json').read_text())['url']
    xdesk = (DESK / 'grok/X-DESK-ROUTINE.md').read_text().split('## Routine instructions (paste from here)', 1)[1].strip()
    out = private_dir() / 'grok-kit'; out.mkdir(exist_ok=True); os.chmod(out, 0o700)
    files = {
        '1-X-desk-routine.txt': ctx + '\n\n---\n\n' + xdesk.replace('INBOX_URL', inbox),
        '2-Strategy-routine.txt': ctx + '\n\n---\n\nThis routine gets T3 events from the Strategy Model Lab project only '
            '(filing updates, model runs). For a finished filing update, lead with the new filing and its numbers '
            '(BTC held, BTC bought, what changed), then one line on whether a Sat Math post is worth making today.\n\n'
            + tots_prompt(),
        '3-Grok-memory.txt': 'Remember this about me for every chat and routine:\n\n' + ctx,
    }
    for name, text in files.items():
        p = out / name; p.write_text(text + '\n'); os.chmod(p, 0o600)
    return out, files


def to_mac(out, files):
    for name in files:
        r = subprocess.run(['ssh', '-o', 'BatchMode=yes', '-o', 'ConnectTimeout=8', 'mac',
                            f'mkdir -p ~/Downloads/grok-kit && umask 077 && cat > ~/Downloads/grok-kit/{name}'],
                           stdin=(out / name).open(), capture_output=True, text=True, timeout=30)
        if r.returncode: raise SystemExit(f'copy to Mac failed: {name}')
    return '~/Downloads/grok-kit/'


if __name__ == '__main__':
    out, files = build()
    print('built', ', '.join(f'{n} ({len(t)} chars)' for n, t in files.items()))
    if '--no-mac' not in sys.argv: print('on the Mac in', to_mac(out, files))
