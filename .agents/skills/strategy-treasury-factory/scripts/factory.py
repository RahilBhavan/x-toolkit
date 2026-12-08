# design-owner: client:Strategy because this runs its weekly treasury draft pipeline.
"""Weekly @Strategy content factory: EDGAR -> ledger -> signals -> image package -> render/check -> ideas/drafts -> fact
check -> queue for named approvers. Scripted stages run here; agent stages write a brief and stop until their output exists.

Usage:
  factory.py run --week-end YYYY-MM-DD [--factory DIR] [--template PACKAGE] [--offline]
  factory.py status --week-end YYYY-MM-DD [--factory DIR]
  factory.py daily [--date YYYY-MM-DD] [--offline]   # the scheduled entry point, see daily()
  factory.py approve --week-end D --id ID --code CODE --by NAME [--reject] [--note "their words"]  # named approver's explicit word
  factory.py preflight --slot DAILY_SLOT_DIR    # exit 0 only if this slot may be published now; takes the publish lock
  factory.py posted --slot DIR --url URL --live-text-file FILE   # right after the main post; then: posted --slot DIR --reply-url URL
  factory.py unlock --slot DIR --by NAME --note TEXT           # approver only, after confirming a failed post is not live
  factory.py configure --sec-contact "<Organisation> <email>"  # stored in FACTORY/config.json
  factory.py latest                                            # newest weekly 8-K in the ledger
  factory.py filing --id SEC-... [--find PHRASE]               # filing text as quotes are checked; copy quotes from here
Re-running resumes: finished stages are skipped, an agent stage is re-checked for its output. RUN = FACTORY/runs/<week-end>.
Nothing is posted, sent or scheduled. The queue ends at a named approver's decision (APPROVAL.json).
"""
import argparse, json, os, subprocess, sys
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent; SKILLS = HERE.parents[1]
SOCIAL = SKILLS / 'strategy-treasury-social/scripts'; INFO = SOCIAL / 'infographics'
# Two layouts: the operations hub (skills under ROOT/.agents/skills, a shared heavy-job gate) and the portable package
# (skills/ beside data/). STRATEGY_FACTORY_HOME and STRATEGY_TEMPLATE override either.
ROOT = HERE.parents[3]; HUB = (ROOT / 'scripts/workload_budget.py').exists()
GATE = ['/usr/bin/python3', str(ROOT / 'scripts/workload_budget.py'), 'run', '--project', 'strategy-treasury', '--'] if HUB else []
PKG = SKILLS.parent
DEFAULT_FACTORY = Path(os.environ.get('STRATEGY_FACTORY_HOME') or (ROOT / 'exports/strategy-treasury-factory' if HUB else PKG / 'data/factory'))
DEFAULT_TEMPLATE = Path(os.environ.get('STRATEGY_TEMPLATE') or (ROOT / 'exports/strategy-infographics-refresh-2026-11-09' if HUB else PKG / 'data/template'))
STAGES = ['intake', 'ledger', 'signals', 'package', 'render', 'ideas', 'factcheck', 'queue']

def sh(cmd, heavy=False):
    r = subprocess.run((GATE if heavy else []) + [str(c) for c in cmd], capture_output=True, text=True)
    return r.returncode, (r.stdout[-4000:] + r.stderr[-4000:])

def version(week_end): return 'w' + week_end.replace('-', '')

def decision(v): return v if isinstance(v, str) else (v or {}).get('decision', 'pending')

STRICT = os.environ.get('STRATEGY_STRICT', '0' if HUB else '1') == '1'   # the package publishes, so it runs strict
TEST = os.environ.get('STRATEGY_TEST_MODE') == '1'

def test_mode(factory):
    """Offline runs and fixed clocks: only for a test fixture (a .test-fixture file in the factory folder) with test mode on."""
    return TEST and (Path(factory) / '.test-fixture').exists()

def no_offline_unless_test(offline, factory):
    if offline and STRICT and not test_mode(factory): raise SystemExit('--offline is not allowed on a live install; a live run must refresh from SEC')
HANDLE = os.environ.get('STRATEGY_X_HANDLE', 'Strategy')

def roster(factory):
    """Approver names from APPROVERS.txt. Strict mode requires the file and refuses placeholders."""
    f = Path(factory) / 'APPROVERS.txt'
    names = [l.strip() for l in f.read_text().splitlines() if l.strip() and not l.strip().startswith('#')] if f.exists() else None
    import re as _re
    if names is not None and any('REPLACE' in n.upper() or not _re.fullmatch(r"[^\W\d_][\w.'-]*( [^\W\d_][\w.'-]*)+", n) or '_' in n for n in names):
        raise SystemExit('APPROVERS.txt still has placeholder or malformed lines (one full name per line, e.g. Jane Smith)')
    if STRICT and not names: raise SystemExit('APPROVERS.txt is missing or lists nobody; add the approvers before recording decisions')
    return names

def approve(factory, week_end, pid, by, reject=False, note='', code=''):
    """Record one named person's decision on one slot's exact content (its code from QUEUE.md). The agent runs this only
    when that person said so explicitly, quoting their message in --note."""
    if not by.strip(): raise SystemExit('A named approver is required')
    names = roster(factory)
    if names is not None and by.strip() not in names: raise SystemExit(f'{by.strip()!r} is not in APPROVERS.txt')
    run = Path(factory) / 'runs' / week_end; p = run / 'APPROVAL.json'; ok = json.loads(p.read_text())
    if pid not in ok: raise SystemExit(f'{pid} is not in the {week_end} queue')
    slot = next(s for s in json.loads((run / 'queue.json').read_text())['slots'] if s['id'] == pid)
    if not reject and code != slot.get('code'): raise SystemExit(f'Approval code does not match {pid} as queued (QUEUE.md shows the current code); ask the approver to approve the current version')
    ok[pid] = {'decision': 'reject' if reject else 'approve', 'by': by.strip(), 'code': slot.get('code'), 'week_end': week_end,
               'at': datetime.now(timezone.utc).isoformat(timespec='seconds'), 'note': note}
    p.write_text(json.dumps(ok, indent=1) + '\n'); return ok[pid]

def preflight(slot_dir, factory, day=None, offline=False, now=None):
    """Every condition for publishing one daily slot, checked now; fails closed. Returns (ok, checks)."""
    import hashlib
    from zoneinfo import ZoneInfo
    if (offline or now or day) and not test_mode(factory): raise SystemExit('--offline, --now and --date are not allowed on a live install')
    sys.path.insert(0, str(HERE)); sys.path.insert(0, str(SOCIAL))
    from approval_queue import verdicts, slot_code, checked_post
    from check_posts import weighted_len
    sha = lambda b: hashlib.sha256(b).hexdigest()
    d = Path(slot_dir).resolve(); src = json.loads((d / 'SOURCE.json').read_text()); run = Path(src['run'])
    q = json.loads((run / 'queue.json').read_text()); slot = next(s for s in q['slots'] if s['id'] == src['id'] and s['slot'] == src['slot'])
    ny = ZoneInfo('America/New_York'); t = datetime.fromisoformat(now).astimezone(ny) if now else datetime.now(ny)
    when = datetime.strptime(slot['slot'].replace(' ET', ''), '%Y-%m-%d %H:%M').replace(tzinfo=ny); checks = {}
    checks['within_slot_window'] = (day == slot['slot_date']) if day else timedelta(minutes=-15) <= t - when <= timedelta(minutes=30)
    ok = json.loads((run / 'APPROVAL.json').read_text()).get(src['id'])
    files = {'copy': (d / 'POST.txt').read_text().strip(), 'source_reply': (d / 'SOURCE-REPLY.txt').read_text().strip() if (d / 'SOURCE-REPLY.txt').exists() else None,
             'alt': (d / 'ALT.txt').read_text().strip() if (d / 'ALT.txt').exists() else None, 'image': (d / 'image.png').read_bytes() if (d / 'image.png').exists() else None}
    code = slot_code(files, slot['slot'], q['week_end'], q.get('sources_snapshot'))
    checks['approved_by_named_person'] = decision(ok) == 'approve' and isinstance(ok, dict) and bool(ok.get('by')) and (roster(factory) is None or ok['by'] in roster(factory))
    checks['approval_is_for_this_exact_content'] = isinstance(ok, dict) and ok.get('code') == code == slot.get('code') and ok.get('week_end', q['week_end']) == q['week_end']
    post = checked_post(run, src['id'])  # the fact-checked source: package/posts.json or drafts/posts.json, and the rendered image
    checks['files_match_fact_checked_source'] = (files['copy'] == '\n\n'.join(post['copy']).strip() and files['source_reply'] == ((post.get('source_reply') or '').strip() or None)
        and (files['alt'] == ((post.get('alt') or '').strip() or None) if slot.get('image') else True)
        and (files['image'] is not None and sha(files['image']) == sha(Path(slot['image']).read_bytes()) if slot.get('image') else files['image'] is None))
    checks['fact_check_pass_for_this_content'] = verdicts(run).get(src['id']) == 'pass'
    checks['fits_280'] = weighted_len(files['copy']) <= 280 and (files['source_reply'] is None or weighted_len(files['source_reply']) <= 280)
    if slot.get('image'): checks['alt_text_present'] = bool(files['alt']) and len(files['alt']) > 20
    hist = json.loads((Path(factory) / 'history.json').read_text()) if (Path(factory) / 'history.json').exists() else []
    checks['not_already_posted'] = not (d / 'POSTED.json').exists() and not any(h.get('decision') == 'posted' and h['id'] == src['id'] and h.get('week_end') == q['week_end'] for h in hist)
    checks['no_publish_in_progress'] = not (d / 'PUBLISHING.lock').exists()
    if not offline:  # fail closed: a failed fetch or ledger rebuild blocks publishing
        reg = json.loads((Path(factory) / 'sources.json').read_text())
        rc1, _ = sh([sys.executable, HERE / 'edgar.py', 'fetch', '--root', factory, '--since', (date.fromisoformat(max(s['filed'] for s in reg)) - timedelta(days=7)).isoformat()])
        rc2, _ = sh([sys.executable, HERE / 'ledger.py', 'build', '--root', factory])
        checks['sec_fetch_and_ledger_ok'] = rc1 == 0 and rc2 == 0
    now_ids = {s['id'] for s in json.loads((Path(factory) / 'sources.json').read_text())}
    newer = sorted(now_ids - set(q.get('sources_snapshot', now_ids)))
    checks['no_filing_since_queue'] = not newer  # any form (8-K, 8-K/A, 10-Q, 10-K, exhibits) filed after the queue was built
    good = all(checks.values())
    if good:  # one publisher per slot: the lock stays until `posted` records the result
        try: os.close(os.open(d / 'PUBLISHING.lock', os.O_CREAT | os.O_EXCL | os.O_WRONLY))
        except FileExistsError: good = False; checks['no_publish_in_progress'] = False
    return good, checks | ({'filings_since_queue': newer} if newer else {}) | {'code': code}

def unlock(slot_dir, factory, by, note=''):
    """An approver clears a publish lock left by a failed attempt, after confirming on X that the post is not live."""
    d = Path(slot_dir).resolve(); names = roster(factory)
    if names is not None and by.strip() not in names: raise SystemExit(f'{by.strip()!r} is not in APPROVERS.txt')
    if (d / 'POSTED.json').exists(): raise SystemExit('This slot is recorded as posted; nothing to unlock')
    if (d / 'UNLOCK.json').exists(): raise SystemExit('This slot was already unlocked once; a second attempt needs the approvers to check @Strategy and decide outside the factory')
    if not (d / 'PUBLISHING.lock').exists(): raise SystemExit('No publish lock on this slot')
    (d / 'UNLOCK.json').write_text(json.dumps({'by': by.strip(), 'note': note, 'at': datetime.now(timezone.utc).isoformat(timespec='seconds')}, indent=1) + '\n')
    (d / 'PUBLISHING.lock').unlink(); return {'unlocked': str(d), 'by': by.strip()}

def configure(factory, sec_contact):
    if '@' not in sec_contact or '_' in sec_contact or 'example.com' in sec_contact: raise SystemExit('Give "<Organisation> <real contact email>" (the setup blanks are not a contact)')
    p = Path(factory) / 'config.json'; cfg = json.loads(p.read_text()) if p.exists() else {}
    cfg['sec_user_agent'] = sec_contact.strip(); p.write_text(json.dumps(cfg, indent=1) + '\n'); return cfg

def filing(factory, sid, find=None, width=300):
    """A filing's text exactly as quotes are checked (tags removed, whitespace collapsed); with find, each match in context."""
    sys.path.insert(0, str(SOCIAL)); from check_posts import plain
    reg = {x['id']: x for x in json.loads((Path(factory) / 'sources.json').read_text())}
    if sid not in reg: raise SystemExit(f'{sid} is not in sources.json; ids look like ' + ', '.join(list(reg)[-3:]))
    t = plain((Path(factory) / reg[sid]['cached_path']).read_text(errors='ignore'))
    if not find: return t
    import re as _re
    hits = [m.start() for m in _re.finditer(_re.escape(find), t, _re.I)]
    return '\n---\n'.join(t[max(0, i - width):i + len(find) + width] for i in hits) or f'no match for {find!r}'

def latest(factory):
    led = json.loads((Path(factory) / 'ledger.json').read_text()); h = max(led['holdings'], key=lambda r: r['period_end'])
    f = next((x for x in led['filings'] if x['url'] == h['source_url']), {})
    return {'latest_8k_week': h['period_end'], 'filed': f.get('filed'), 'btc_held': h['btc_held']}

def posted(slot_dir, factory, url=None, live_text=None, reply_url=None):
    """Record the main post right after publishing it (with the text as it appears live), then the source reply."""
    import re as _re
    d = Path(slot_dir).resolve(); src = json.loads((d / 'SOURCE.json').read_text()); run = Path(src['run']); q = json.loads((run / 'queue.json').read_text())
    pat = _re.compile(rf'^https://(x|twitter)\.com/{_re.escape(HANDLE)}/status/\d+$', _re.I)
    norm_url = lambda u: _re.sub(r'^https://(mobile\.|www\.)', 'https://', (u or '').split('?')[0].split('#')[0].rstrip('/'))  # share links carry ?s=20 etc.
    url, reply_url = (norm_url(url) if url else url), (norm_url(reply_url) if reply_url else reply_url)
    if reply_url:
        if not pat.match(reply_url): raise SystemExit(f'Record the @{HANDLE} status URL of the reply')
        rec = json.loads((d / 'POSTED.json').read_text())
        if rec.get('reply_url'): raise SystemExit(f"Reply already recorded ({rec['reply_url']}): a second reply would be a duplicate; tell the approvers")
        rec['reply_url'] = reply_url; (d / 'POSTED.json').write_text(json.dumps(rec, indent=1) + '\n'); return rec
    if not url or not pat.match(url): raise SystemExit(f'Record the @{HANDLE} status URL of the published post')
    if live_text is None: raise SystemExit('Pass --live-text-file: the post text exactly as it appears on X')
    if (d / 'POSTED.json').exists(): raise SystemExit('This slot is already recorded as posted: if a second post went out, tell the approvers now')
    norm = lambda t: ' '.join(t.split())
    slot = next(s for s in q['slots'] if s['id'] == src['id'] and s['slot'] == src['slot'])
    rec = {'id': src['id'], 'slot': src['slot'], 'url': url, 'posted_at': datetime.now(timezone.utc).isoformat(timespec='seconds'),
           'live_text_matches': norm(live_text) == norm((d / 'POST.txt').read_text())}
    (d / 'POSTED.json').write_text(json.dumps(rec, indent=1) + '\n'); (d / 'PUBLISHING.lock').unlink(missing_ok=True)
    hp = Path(factory) / 'history.json'; hist = json.loads(hp.read_text()) if hp.exists() else []
    hist.append(dict(rec, decision='posted', week_end=q['week_end'], **{k: slot.get(k) for k in ('angle', 'copy_hash', 'finding_hash', 'theme', 'pillar', 'format', 'slot_date')}))
    hp.write_text(json.dumps(hist, indent=1) + '\n')
    if not rec['live_text_matches']: raise SystemExit('LIVE TEXT DIFFERS FROM POST.txt: tell the approvers now; the post is recorded as published')
    return rec

def brief_scout(run, factory):
    return f"""# Brief: treasury-story-scout, week ending {run.name}

Drafter: the drafting agent (it reads the signals and filings). Drafts only; never post or send.
Inputs: {run}/signals.json, {factory}/ledger.json, {factory}/history.json, {factory}/archive/, {run}/package/posts.json.
Required: {run}/drafts/posts.json (check_posts.py with --archive {factory}/sources.json must pass: every quote verbatim).
Optional: {run}/ideas.json and {run}/drafts/notes.md.
Then re-run: factory.py run --week-end {run.name}
"""

def brief_factcheck(run):
    return f"""# Brief: independent fact check, week ending {run.name}

Checker: an independent fact-checking agent, never the agent that drafted the posts.
Check every post in {run}/package/posts.json (image cards: copy, source_reply, alt, and the printed numbers in
{run}/package/rounds/{version(run.name)}/charts/*.png) and {run}/drafts/posts.json against the archived filings in the
package's evidence/raw-sources and the factory archive.
First record what is sent: approval_queue.py request --run {run} --factory FACTORY --name <checker>.
Write {run}/factcheck/<checker>.json as {{"<id>": {{"verdict": "pass"|"fix"|"drop", "items": [...], "fixed_copy": [...]}}}}.
A "fix" is applied by the producer (copy profile or draft), re-checked once (repair limit 1), and only "pass" reaches the queue.
Then re-run: factory.py run --week-end {run.name}
"""

def run(week_end, factory, template, offline=False):
    no_offline_unless_test(offline, factory); factory = Path(factory); run = factory / 'runs' / week_end; run.mkdir(parents=True, exist_ok=True)
    st_path = run / 'STATUS.json'
    st = json.loads(st_path.read_text()) if st_path.exists() else {'week_end': week_end, 'stages': {}, 'rule': 'Drafts only; nothing posted, sent or scheduled.'}
    def done(name, ok, note=''):
        st['stages'][name] = {'state': 'done' if ok else 'failed', 'note': note[-1500:]}; st_path.write_text(json.dumps(st, indent=1) + '\n'); return ok
    def wait(name, note):
        st['stages'][name] = {'state': 'waiting for agent', 'note': note}; st_path.write_text(json.dumps(st, indent=1) + '\n')
    ver = version(week_end); pkg = run / 'package'
    for stage in STAGES:
        if st['stages'].get(stage, {}).get('state') == 'done': continue
        if stage == 'intake':
            if offline: done(stage, True, 'offline: archive used as-is'); continue
            reg = json.loads((factory / 'sources.json').read_text()) if (factory / 'sources.json').exists() else []
            since = (date.fromisoformat(max(s['filed'] for s in reg)) - timedelta(days=7)).isoformat() if reg else f'{week_end[:4]}-01-01'
            rc, out = sh([sys.executable, HERE / 'edgar.py', 'fetch', '--root', factory, '--since', since])
            if not done(stage, rc == 0, out): break
        elif stage == 'ledger':
            rc, out = sh([sys.executable, HERE / 'ledger.py', 'build', '--root', factory])
            led = json.loads((factory / 'ledger.json').read_text())
            have = any(r['period_end'] == week_end for r in led['holdings'])
            if not done(stage, rc == 0 and have, out + ('' if have else f'\nno weekly 8-K period ends {week_end} yet')): break
        elif stage == 'signals':
            rc, out = sh([sys.executable, HERE / 'signals.py', '--root', factory, '--week-end', week_end, '--out', run / 'signals.json'])
            if not done(stage, rc == 0, out): break
        elif stage == 'package':
            if pkg.exists(): done(stage, True, 'package exists (immutable); delete the run folder to rebuild'); continue
            rc, out = sh([sys.executable, HERE / 'weekly_package.py', '--factory', factory, '--template', template, '--week-end', week_end, '--out', pkg, '--version', ver])
            if not done(stage, rc == 0, out): break
        elif stage == 'render':
            notes = []
            rd = pkg / 'rounds' / ver
            if rd.exists() and not (rd / 'manifest.json').exists():  # a failed build leaves a partial round; keep it for diagnosis
                (run / 'failed-rounds').mkdir(exist_ok=True); rd.rename(run / 'failed-rounds' / f'{ver}-{len(list((run / "failed-rounds").iterdir()))}')
            if not rd.exists():
                rc, out = sh([sys.executable, INFO / 'build.py', pkg, '--version', ver], heavy=True); notes.append(out)
                if rc: done(stage, False, '\n'.join(notes)); break
            rc1, out = sh([sys.executable, INFO / 'check.py', pkg, '--version', ver])  # light: seven cards; notes.append(out[-800:])
            rc2, out = sh([sys.executable, INFO / 'variants.py', pkg, '--version', ver]); notes.append(out[-800:])
            rep = json.loads((pkg / 'rounds' / ver / 'checks/geometry-and-type.json').read_text())
            var = json.loads((pkg / 'rounds' / ver / 'variants/variants.json').read_text()) if (pkg / 'rounds' / ver / 'variants/variants.json').exists() else {}
            bad = lambda x: x['export_mismatch'] or not x['font_pass'] or x['overflow'] or x['collisions'] or x['mark_contacts'] or x['layout_misses'] or x['min_text_contrast'] < 4.5
            design = {x['id']: 'fail' if bad(x) else 'pass' for x in rep}
            (run / 'design.json').write_text(json.dumps(design, indent=1) + '\n')
            # Scripted checks are necessary, not design approval: blind feed review and the approvers' sign-off stay separate.
            if not done(stage, rc1 == 0 and rc2 == 0, json.dumps({'design': design, 'variants_ok': rc2 == 0}) + '\n' + '\n'.join(notes)): break
        elif stage == 'ideas':
            if (run / 'drafts/posts.json').exists():
                ex = PKG / 'examples/drafts-example.json'; drafts = json.loads((run / 'drafts/posts.json').read_text())
                if STRICT and ex.exists() and json.loads(ex.read_text()) == drafts: done(stage, False, 'drafts/posts.json is the bundled example, not this week\'s drafts'); break
                if STRICT and not 5 <= len(drafts) <= 12: done(stage, False, f'{len(drafts)} drafts; write 7 to 9'); break
                rc, out = sh([sys.executable, SOCIAL / 'check_posts.py', run / 'drafts/posts.json', '--archive', factory / 'sources.json'])
                if not done(stage, rc == 0, out): break
            else:
                (run / 'BRIEF-scout.md').write_text(brief_scout(run, factory)); wait(stage, 'BRIEF-scout.md written; run the story scout'); break
        elif stage == 'factcheck':
            fc = [f for f in (run / 'factcheck').glob('*.json') if not f.name.endswith('.request.json')] if (run / 'factcheck').exists() else []
            if fc: done(stage, True, ', '.join(f.name for f in fc))
            else:
                (run / 'BRIEF-factcheck.md').write_text(brief_factcheck(run)); wait(stage, 'BRIEF-factcheck.md written; run the independent fact check'); break
        elif stage == 'queue':
            rc, out = sh([sys.executable, HERE / 'approval_queue.py', 'build', '--run', run, '--factory', factory])
            done(stage, rc == 0, out)
    return st

def daily(day, factory, offline=False):
    """Daily entry point. Fetch filings, rebuild the ledger, then either report that a new week needs its run (exit 3) or
    write today's slots to FACTORY/daily/<day>/ with approval state and a freshness flag. Never posts or sends."""
    import shutil
    no_offline_unless_test(offline, factory); factory = Path(factory); notes = []
    if not offline:
        reg = json.loads((factory / 'sources.json').read_text())
        rc, out = sh([sys.executable, HERE / 'edgar.py', 'fetch', '--root', factory, '--since', (date.fromisoformat(max(s['filed'] for s in reg)) - timedelta(days=7)).isoformat()])
        notes.append('intake: ' + out.strip()[-300:])
    rc, out = sh([sys.executable, HERE / 'ledger.py', 'build', '--root', factory]); led = json.loads((factory / 'ledger.json').read_text())
    if rc: notes.append('ledger problems: ' + out[-500:])
    runs = sorted(p.name for p in (factory / 'runs').iterdir() if (p / 'queue.json').exists()) if (factory / 'runs').exists() else []
    newest = max(r['period_end'] for r in led['holdings'] if r['period_end'] < day)
    out_dir = factory / 'daily' / day; out_dir.mkdir(parents=True, exist_ok=True)
    status = {'date': day, 'notes': notes, 'latest_8k_week': newest, 'queued_weeks': runs, 'slots': []}
    if not runs or newest > runs[-1]:
        status['action'] = f'new week {newest}: run factory.py run --week-end {newest}, then the scout, fact check and queue (runbook)'
    run = factory / 'runs' / runs[-1] if runs else None
    if run:
        q = json.loads((run / 'queue.json').read_text()); ok = json.loads((run / 'APPROVAL.json').read_text())
        # Freshness: any 8-K filed after the queued week's own filing may change a number; the slot says so.
        known = set(q.get('sources_snapshot', [])); later = [f for f in led['filings'] if known and f['id'] not in known] if known else [f for f in led['filings'] if f['form'].startswith('8-K') and f['filed'] > (date.fromisoformat(q['week_end']) + timedelta(days=1)).isoformat() and f['filed'] <= day]
        for s in [s for s in q['slots'] if s['slot_date'] == day]:
            d = out_dir / f"{s['slot'][11:16].replace(':', '')}-{s['id']}"; d.mkdir(exist_ok=True)
            (d / 'POST.txt').write_text('\n\n'.join(s['copy']) + '\n')
            if s.get('source_reply'): (d / 'SOURCE-REPLY.txt').write_text(s['source_reply'] + '\n')
            if s.get('alt'): (d / 'ALT.txt').write_text(s['alt'] + '\n')
            (d / 'SOURCE.json').write_text(json.dumps({'run': str(run.resolve()), 'id': s['id'], 'image': s.get('image'), 'slot': s['slot']}, indent=1) + '\n')
            if s.get('image'): shutil.copyfile(s['image'], d / 'image.png')
            dec = decision(ok.get(s['id'])); who = ok.get(s['id'], {}).get('by') if isinstance(ok.get(s['id']), dict) else None
            state = {'approve': f'APPROVED by {who or "the approver"}', 'reject': f'REJECTED by {who or "the approver"}'}.get(dec, 'AWAITING approval')
            fresh = 'check: filings since the queue ' + ', '.join(f"{f['form']} {f['filed']}" for f in later) if later else 'current: no filing since the queue'
            (d / 'STATUS.txt').write_text(f"{state}\n{fresh}\nDraft only. Nothing here has been posted.\n")
            status['slots'].append({'slot': s['slot'], 'id': s['id'], 'form': s.get('form'), 'theme': s.get('theme'), 'approval': state, 'freshness': fresh, 'dir': str(d)})
    if not status['slots']: status['notes'].append('no queued slots for this date')
    (out_dir / 'DAILY.json').write_text(json.dumps(status, indent=1) + '\n')
    md = [f'# Strategy daily, {day}', ''] + ([f"**Action:** {status['action']}", ''] if status.get('action') else [])
    md += [f"- {x['slot']} · {x['id']} · {x['form']}{' · ' + x['theme'] if x.get('theme') else ''}: {x['approval']}; {x['freshness']}" for x in status['slots']] or ['- no slots today']
    (out_dir / 'README.md').write_text('\n'.join(md + [''] + [f'_{n}_' for n in notes]) + '\n')
    return status

if __name__ == '__main__':
    p = argparse.ArgumentParser(); p.add_argument('cmd', choices=['run', 'status', 'daily', 'approve', 'preflight', 'posted', 'unlock', 'configure', 'latest', 'filing']); p.add_argument('--week-end'); p.add_argument('--date')
    p.add_argument('--id'); p.add_argument('--by', default=''); p.add_argument('--reject', action='store_true'); p.add_argument('--note', default=''); p.add_argument('--slot'); p.add_argument('--url')
    p.add_argument('--code', default=''); p.add_argument('--live-text'); p.add_argument('--live-text-file'); p.add_argument('--reply-url'); p.add_argument('--now'); p.add_argument('--sec-contact'); p.add_argument('--find')
    p.add_argument('--factory', default=DEFAULT_FACTORY); p.add_argument('--template', default=DEFAULT_TEMPLATE); p.add_argument('--offline', action='store_true'); a = p.parse_args()
    if a.cmd == 'approve': print(json.dumps(approve(a.factory, a.week_end, a.id, a.by, a.reject, a.note, a.code))); sys.exit(0)
    if a.cmd == 'preflight':
        ok, checks = preflight(a.slot, a.factory, a.date, a.offline, a.now); print(json.dumps({'ok': ok, 'checks': checks}, indent=1)); sys.exit(0 if ok else 1)
    if a.cmd == 'posted': print(json.dumps(posted(a.slot, a.factory, a.url, Path(a.live_text_file).read_text() if a.live_text_file else a.live_text, a.reply_url))); sys.exit(0)
    if a.cmd == 'unlock': print(json.dumps(unlock(a.slot, a.factory, a.by, a.note))); sys.exit(0)
    if a.cmd == 'configure': print(json.dumps(configure(a.factory, a.sec_contact or ''))); sys.exit(0)
    if a.cmd == 'latest': print(json.dumps(latest(a.factory))); sys.exit(0)
    if a.cmd == 'filing': print(filing(a.factory, a.id, a.find)); sys.exit(0)
    if a.cmd == 'daily':
        from zoneinfo import ZoneInfo
        st = daily(a.date or datetime.now(ZoneInfo('America/New_York')).date().isoformat(), a.factory, a.offline); print(json.dumps({k: st[k] for k in ('date', 'latest_8k_week', 'slots')} | ({'action': st['action']} if st.get('action') else {}), indent=1))
        sys.exit(3 if st.get('action') else 0)
    if a.cmd == 'run': st = run(a.week_end, a.factory, a.template, a.offline)
    else: st = json.loads((Path(a.factory) / 'runs' / a.week_end / 'STATUS.json').read_text())
    for k in STAGES: print(f"{k:10} {st['stages'].get(k, {}).get('state', '-')}")
