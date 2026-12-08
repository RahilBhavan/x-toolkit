"""Keep the phone quiet: T3 projects created after setup would send every finished thread to Grok.

Daily: list T3 projects, and for any not seen before (except the phone projects) tell t3listen's main bot to skip
their finished/cancelled events. Questions and failures still reach the phone. State: PRIVATE/tots-filter.json.
Never reads listen.json; only runs `t3listen unsubscribe`.
"""
import json, subprocess
from .core import CFG, private_dir, write_json
from .notify import TOTS

PHONE_PROJECTS = set(CFG.get('tots_phone_projects', ['X desk alerts']))


def _projects():
    r = subprocess.run(['node', str(TOTS / 't3ctl'), 'projects'], cwd=TOTS, capture_output=True, text=True, timeout=60)
    if r.returncode: raise RuntimeError((r.stdout + r.stderr).strip()[-200:])
    out = {}
    for line in r.stdout.splitlines():
        parts = line.split(None, 1)
        if len(parts) == 2:
            pid, rest = parts; out[pid] = rest.rsplit('  ', 1)[0].strip()
    return out


def run(dry=False):
    st_p = private_dir() / 'tots-filter.json'
    try: seen = set(json.loads(st_p.read_text())['seen'])
    except (OSError, ValueError, KeyError): seen = None
    projects = _projects()
    if seen is None:                     # first run: setup (Nov 28) already skipped every project that existed then
        write_json(st_p, {'seen': sorted(projects)}); return f'started tracking {len(projects)} projects'
    new = [pid for pid, title in projects.items() if pid not in seen and title not in PHONE_PROJECTS]
    if not new: return 'no new projects'
    if not dry:
        args = [a for pid in new for a in ('--project', pid)]
        r = subprocess.run(['node', str(TOTS / 't3listen'), 'unsubscribe', 'main', *args, '--events', 'finished,cancelled'],
                           cwd=TOTS, capture_output=True, text=True, timeout=60)
        if r.returncode: raise RuntimeError((r.stdout + r.stderr).strip()[-200:])
        write_json(st_p, {'seen': sorted(seen | set(projects))})
    return f'{"would skip" if dry else "skipped"} finishes from {len(new)} new project(s): ' + ', '.join(projects[p] for p in new)
