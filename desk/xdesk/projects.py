"""Project census: every git project on the box, what changed in it lately, scrubbed of private details.

Only deterministic reads (git, README, one `gh repo list`). The digest it writes is the only project text a model sees.
"""
import fnmatch, json, os, re, subprocess
from pathlib import Path
from .core import CFG, OUT, now, write_json

PC = CFG.get('projects', {})
HOME = str(Path.home())

# ---- scrubbing: applied to every string that leaves the census
SCRUB = [
    (re.compile(r'(?:' + re.escape(HOME) + r'|~)(?:/[\w.@+-]+)+/?'), '<path>'),
    (re.compile(r'/(?:home|Users|tmp|var|opt|etc|srv|mnt)(?:/[\w.@+-]+)+/?'), '<path>'),
    (re.compile(r'[\w.+-]+@[\w-]+(?:\.[\w-]+)+'), '<email>'),
    (re.compile(r'\b(?:\d{1,3}\.){3}\d{1,3}(?::\d+)?\b'), '<host>'),
    (re.compile(r'\b[\w-]+\.(?:ts\.net|local|internal|lan)\b', re.I), '<host>'),
    (re.compile(r'\b(?:gh[pousr]_|github_pat_|sk-|xai-|AKIA|AIza|glpat-)[\w-]{8,}'), '<secret>'),
    (re.compile(r'\b[A-Fa-f0-9]{40,}\b'), '<hash>'),
    (re.compile(r'\b(?=[\w-]*\d)(?=[\w-]*[A-Z])(?=[\w-]*[a-z])[\w-]{32,}'), '<secret>'),
]


def private_terms():
    return [t for t in PC.get('private_terms', []) if t]


def scrub(text):
    text = text or ''
    for pat, rep in SCRUB: text = pat.sub(rep, text)
    for t in private_terms(): text = re.sub(re.escape(t), '<private>', text, flags=re.I)
    return text


def leaks(text, allow=()):
    """Private details still present in a draft (anything the scrubber would change, plus excluded project names).
    `allow` lists public URLs that may appear (the project's own repo link)."""
    hits = []
    for u in allow: text = (text or '').replace(u, '')
    for pat, rep in SCRUB:
        m = pat.search(text or '')
        if m: hits.append(f'{rep[1:-1]}: {m.group(0)[:30]}')
    for t in private_terms():
        if re.search(re.escape(t), text or '', re.I): hits.append(f'private term: {t}')
    for name in PC.get('exclude', {}):      # exact names only: a pattern stem such as "case" is an ordinary word
        if '*' not in name and '-' in name and re.search(r'\b' + re.escape(name) + r'\b', text or '', re.I):
            hits.append(f'excluded project: {name}')
    return hits


# ---- discovery
def _git(path, *a):
    r = subprocess.run(['git', '-C', str(path), *a], capture_output=True, text=True, timeout=30)
    return r.stdout.strip() if r.returncode == 0 else ''


def excluded(name):
    """Reason a project never feeds suggestions, or ''."""
    for pat, why in PC.get('exclude', {}).items():
        if fnmatch.fnmatch(name, pat): return why
    return ''


def skipped(name):
    return any(fnmatch.fnmatch(name, p) for p in PC.get('skip', []))


def roots():
    env = os.environ.get('XDESK_PROJECT_ROOTS')
    return [Path(os.path.expanduser(r)) for r in (env.split(os.pathsep) if env else PC.get('roots', ['~/projects', '~/.t3/projects']))]


def discover():
    """Real projects only: one entry per repository (worktrees, copies and non-git folders are left out)."""
    seen, out = {}, []
    for root in roots():
        if not root.is_dir(): continue
        for p in sorted(root.iterdir()):
            if not p.is_dir() or not (p / '.git').exists() or (p / '.git').is_file() or skipped(p.name): continue
            origin = _git(p, 'remote', 'get-url', 'origin')
            m = re.search(r'github\.com[:/]([\w.-]+/[\w.-]+?)(?:\.git)?$', origin)
            repo = m.group(1) if m else ''
            key = repo.lower() or str(p.resolve())
            entry = {'name': p.name, 'path': str(p), 'repo': repo, 'excluded': excluded(p.name)}
            if key in seen:      # same repository checked out twice: keep the one with the newest commit
                old = seen[key]
                if (_git(p, 'log', '-1', '--format=%ct') or '0') > (_git(old['path'], 'log', '-1', '--format=%ct') or '0'):
                    out[out.index(old)] = entry; seen[key] = entry
                continue
            seen[key] = entry; out.append(entry)
    return out


def visibility():
    """{owner/repo (lowercase): PUBLIC|PRIVATE|INTERNAL}, cached for the day; {} if gh is unavailable."""
    cache = OUT / 'projects' / f'repos-{now().date().isoformat()}.json'
    if cache.exists(): return json.loads(cache.read_text())
    if os.environ.get('XDESK_NO_GH'): return {}
    vis = {}
    for owner in PC.get('owners', []):
        try:
            r = subprocess.run(['gh', 'repo', 'list', owner, '--limit', '500', '--json', 'nameWithOwner,visibility'],
                               capture_output=True, text=True, timeout=60)
            vis.update({x['nameWithOwner'].lower(): x['visibility'] for x in json.loads(r.stdout or '[]')})
        except (OSError, ValueError, subprocess.TimeoutExpired): pass
    if vis: write_json(cache, vis)
    return vis


def _readme(path):
    for n in ('README.md', 'readme.md', 'README'):
        f = Path(path) / n
        if f.exists():
            t = f.read_text(errors='replace')
            t = re.sub(r'<!--.*?-->|!\[[^\]]*\]\([^)]*\)|<img[^>]*>', '', t, flags=re.S)
            title = next((l.lstrip('# ').strip() for l in t.splitlines() if l.startswith('# ')), '')
            paras = [p.strip() for p in re.split(r'\n\s*\n', t) if p.strip() and not p.lstrip().startswith(('#', '[!', '|', '```', '<'))]
            m = re.search(r'^#{2,3} *(?:results?|findings?|what (?:it|we|i) found|key numbers|headline|summary)\b.*?\n(.*?)(?=^#{1,3} |\Z)',
                          t, re.I | re.M | re.S)
            return title, (paras[0] if paras else '')[:PC.get('readme_chars', 600)], (m.group(1).strip() if m else '')[:PC.get('readme_chars', 600)]
    return '', '', ''


def activity(entry, days):
    """Commits in the last `days` days on any branch, newest first, merges left out."""
    log = _git(entry['path'], 'log', '--all', '--no-merges', f'--since={days} days ago', '--format=%h\x1f%cs\x1f%s')
    commits, subjects = [], set()
    for line in log.splitlines():
        sha, date, subj = (line.split('\x1f') + ['', ''])[:3]
        if subj in subjects: continue
        subjects.add(subj); commits.append({'sha': sha, 'date': date, 'subject': scrub(subj)})
    return commits


def census(days=None):
    """Every project with its exclusion state and recent activity (scrubbed). Excluded projects carry no text."""
    days = days or PC.get('days', 7); vis = visibility(); out = []
    for e in discover():
        rec = {'name': e['name'], 'repo': e['repo'], 'visibility': vis.get(e['repo'].lower(), 'LOCAL' if not e['repo'] else 'UNKNOWN'),
               'excluded': e['excluded']}
        if not e['excluded']:
            commits = activity(e, days); title, blurb, results = _readme(e['path'])
            rec.update(commits=commits, title=scrub(title), blurb=scrub(blurb), results=scrub(results))
        out.append(rec)
    return out


def digest(date, days=None, limit=None):
    """The model's only view of the projects, written to out/projects/<date>.json: the busiest active projects, plus a
    few quiet ones in daily rotation so older work comes back round. Excluded projects never appear."""
    limit = limit or PC.get('max_projects', 25); maxc = PC.get('max_commits', 15)
    rows = [r for r in census(days) if not r['excluded']]
    active = sorted((r for r in rows if r.get('commits')), key=lambda r: (-len(r['commits']), r['name']))[:limit]
    quiet = sorted((r for r in rows if not r.get('commits') and (r.get('blurb') or r.get('results'))), key=lambda r: r['name'])
    k = min(PC.get('max_evergreen', 5), len(quiet)); start = (date.toordinal() * k) % len(quiet) if quiet else 0
    evergreen = [{**r, 'evergreen': True} for r in (quiet + quiet)[start:start + k]]
    picked = [{**r, 'commits': r['commits'][:maxc]} for r in active] + evergreen
    for r in picked:   # a project's evidence text: what the gate searches when checking a suggestion's quotes
        r['text'] = '\n'.join([r.get('title', ''), r.get('blurb', ''), r.get('results', '')] + [c['subject'] for c in r.get('commits', [])])
    d = {'date': date.isoformat(), 'days': days or PC.get('days', 7), 'projects': picked}
    write_json(OUT / 'projects' / f'{date.isoformat()}.json', d)
    return d


def table(rows):
    lines = ['| Project | Repo | Visibility | Commits | Note |', '| --- | --- | --- | --- | --- |']
    for r in sorted(rows, key=lambda r: (bool(r['excluded']), -len(r.get('commits') or []), r['name'])):
        lines.append(f"| {r['name']} | {r['repo'] or '-'} | {r['visibility']} | {len(r.get('commits') or [])} | "
                     f"{'excluded: ' + r['excluded'] if r['excluded'] else ''} |")
    return '\n'.join(lines)
