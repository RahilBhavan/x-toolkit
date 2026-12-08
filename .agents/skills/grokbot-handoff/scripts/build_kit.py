"""Build the Grok Bot kit from live hub state. Copies no credentials.

    python3 .agents/skills/grokbot-handoff/scripts/build_kit.py [--out exports/grokbot-handoff/general]
"""
import argparse, json, os, shutil, sys, tempfile, zipfile
from datetime import date, datetime, timezone
from pathlib import Path

SKILL = Path(__file__).resolve().parents[1]
REPO = SKILL.parents[2]
sys.path.insert(0, str(REPO))
from hub.content_handoff import current_plan, verify_package  # noqa: E402
from hub.content_connector import ContentBackend
from hub.content_connector_reliability import window_for
from hub.content_readiness_backend import read_current
sys.path.insert(0, str(REPO / '.agents/skills/rahil-design/scripts'))
from review_record import review_required, state as design_review  # noqa: E402

CONNECTOR = REPO / 'data/content-connector'
PUBKEY = Path.home() / '.ssh/id_ed25519_mac.pub'
MEDIA = ('.png', '.jpg', '.jpeg', '.webp', '.gif', '.avif', '.svg', '.mp4', '.mov', '.webm')
SERIES_RULES = REPO / '.agents/skills/rahil-design/series'
SERIES_FILES = ('PROFILE.md', 'tokens.json')
DAYS = {'MO': 'Mon', 'TU': 'Tue', 'WE': 'Wed', 'TH': 'Thu', 'FR': 'Fri', 'SA': 'Sat', 'SU': 'Sun'}


def package_state(packages, index, episode, require_design_review=False):
    revision = index.get(episode['episode_id'])
    if not revision:
        return None, 'written by T3 on the day'
    payload = verify_package(packages / revision)
    images = [a for a in payload.get('assets', []) if a['path'].lower().endswith(MEDIA)]
    pending = [a['path'] for a in images if design_review(a['sha256'], packages / revision / a['path']) != 'passed']
    review = f"design review {len(images) - len(pending)}/{len(images)} passed"
    gaps = payload['evidence_gaps'] + ([f'design review pending: {", ".join(pending)}']
                                       if require_design_review and pending else [])
    payload = {**payload, 'evidence_gaps': gaps}
    return payload, ('BLOCKED: ' + '; '.join(gaps)) if gaps else f'ready for Bot review (not publication proof); {review}'


def selected_episodes(plan, first, through):
    if first and through and first > through:
        raise ValueError('Handoff start must not follow its end.')
    return [e for e in plan['episodes'] if
            (not first or date.fromisoformat(e['start'][:10]) >= first) and
            (not through or date.fromisoformat(e['start'][:10]) <= through)]


def review_only_prompt(fields, first, through):
    return (f"REVIEW ONLY. No publication, routine activation or schedule changes.\n"
            f"Window: {first or fields['first_day']} through {through or fields['last_day']} in {fields['timezone']}.\n"
            f"Connect T3 content through OAuth at {fields['endpoint']}; never ask for a bearer secret.\n"
            "Refresh the tools and call get_connection_status. Read get_content_readiness for the assigned window; "
            "a stale authority error must be reconciled by the box operator, never bypassed.\n"
            f"Fetch the live plan (expected {fields['plan_revision']}). Then fetch {fields['proof_episode']} "
            f"(expected package {fields['proof_package']}) and its actual images.\n"
            "Read every evidence gap. Source, design and connection holds are not cleared by delivery.\n"
            "Return a genuine changes_requested review with facts/freshness/voice/media/text_media_match/platform "
            "booleans, concrete notes and a real external run reference (or null with run_reference_status not_exposed).\n"
            "Design candidates outside the connector are DESIGN REVIEW PENDING, not replacement package media.\n"
            "A read-only connection proof cannot activate publication. Do not invent results or clear holds.\n\n"
            + fields.get('review_media', ''))


def review_media_text():
    """The media-review rubric Post Coach reads: the per-series systems, not the old Design 3.3.2."""
    return (SKILL / 'templates/REVIEW-MEDIA.txt').read_text().rstrip('\n')


def copy_series_rules(kit):
    """Ship the shared standard and each series' profile and tokens, so a reviewer can cite the rule."""
    dest = kit / 'design-rules' / 'series'
    dest.mkdir(parents=True)
    shutil.copyfile(SERIES_RULES / 'STANDARD.md', dest / 'STANDARD.md')
    for series in sorted(p for p in SERIES_RULES.iterdir() if (p / 'PROFILE.md').exists()):
        (dest / series.name).mkdir()
        for name in SERIES_FILES:
            shutil.copyfile(series / name, dest / series.name / name)


def refuse_r4_pack(out, allowed=False):
    """The design-r4 pack (exports/content-weekly/*/design-r4) is built on top of exports/grokbot-handoff.
    Its kit carries PACK.json, CANDIDATES.md or review-candidates/. Never replace it silently."""
    found = [n for n in ('PACK.json', 'CANDIDATES.md', 'review-candidates') if (out / 'kit' / n).exists()]
    archive = out / 'grokbot-handoff-kit.zip'
    if archive.exists() and zipfile.is_zipfile(archive):
        with zipfile.ZipFile(archive) as z:
            names = z.namelist()
        found += [n for n in ('PACK.json', 'CANDIDATES.md') if n in names]
        found += ['review-candidates/'] if any(n.startswith('review-candidates/') for n in names) else []
    if found and not allowed:
        raise SystemExit(f'Refusing to overwrite the design-r4 review pack in {out} ({", ".join(sorted(set(found)))}). '
                         'Use the default --out (exports/grokbot-handoff/general) or pass --replace-r4-pack.')


def promote_bundle(kit, archive, out):
    """Keep the last complete kit if promotion fails; staging is on the same disk."""
    target = out / 'kit'
    previous = kit.parent / 'previous-kit'
    if target.exists():
        os.replace(target, previous)
    try:
        os.replace(kit, target)
        os.replace(archive, out / 'grokbot-handoff-kit.zip')
    except BaseException:
        if target.exists():
            shutil.rmtree(target)
        if previous.exists():
            os.replace(previous, target)
        raise


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--out', default=str(REPO / 'exports/grokbot-handoff/general'),
                    help='Output folder. exports/grokbot-handoff itself belongs to the design-r4 review pack.')
    ap.add_argument('--replace-r4-pack', action='store_true',
                    help='Allow overwriting a kit/ZIP that holds the design-r4 review pack (normally refused)')
    ap.add_argument('--through', type=date.fromisoformat, help='Last authorized local posting date for this handoff')
    ap.add_argument('--from', dest='first', type=date.fromisoformat, help='First local date included')
    ap.add_argument('--review-only', action='store_true', help='Permit a blocked package for connection/review proof; omit the posting routine')
    ap.add_argument('--require-design-review', action='store_true',  # default from DESIGN_REVIEW_FROM
                    help='Block packages whose images lack a passed rahil-design review record; '
                         'on by default from review_record.DESIGN_REVIEW_FROM (Nov 3, 2026)')
    args = ap.parse_args()
    out = Path(args.out)
    refuse_r4_pack(out, args.replace_r4_pack)
    config_bytes = (CONNECTOR / 'config.json').read_bytes()
    config = json.loads(config_bytes)
    endpoint = config['public_url'] + '/mcp'  # Grok Bot's OAuth URL
    packages, index = Path(config['packages']), json.loads(Path(config['index']).read_text())
    now = datetime.now(timezone.utc)
    plan = current_plan(config['db'], config['series_id'], at=now)

    backend = ContentBackend(config['db'], config['series_id'], config['packages'], config['index'])
    first = args.first or date.fromisoformat(plan['start_date'])
    last = args.through or date.fromisoformat(plan['end_date'])
    if first > last:
        ap.error('Handoff start must not follow its end.')
    readiness = read_current(backend, window_for(backend, first.isoformat(), (last-first).days+1),
                             at=now, authority_path=config.get('content_authority'))
    window = readiness['window']
    if readiness['plan_revision'] != plan['revision']:
        raise SystemExit('Plan changed before export; no kit was written.')
    readiness_rows = {r['episode_id']: r for r in readiness['rows']}
    if not args.review_only:
        raise SystemExit('Routine kits are disabled until the supported publisher proves final live '
                         'revalidation and attempt identity. Use --review-only; this never authorizes publication.')

    rows, proof = [], None
    try:
        episodes = selected_episodes(plan, args.first, args.through)
    except ValueError as error:
        ap.error(str(error))
    for e in episodes:
        payload, state = package_state(packages, index, e, review_required(args.require_design_review))
        live = readiness_rows.get(e['episode_id'])
        if live is None or live.get('package_revision') != index.get(e['episode_id']):
            raise SystemExit('Live readiness coverage/selection changed; no kit was written.')
        state = 'REVIEW ONLY: ' + '; '.join(live['blockers'])
        if payload and payload['plan_revision'] != plan['revision']:
            payload = None
        if (proof is None and payload and (args.review_only or not payload['evidence_gaps'])
                and e['status'] == 'planned' and datetime.fromisoformat(e['start']) >= now):
            proof = (e, payload)
        rows.append(f"| {e['start'][:16].replace('T', ' ')} | {e['series']} | {e['topic']} | `{e['episode_id']}` | {e['status']}; {state} |")
    if proof is None:
        raise SystemExit('No upcoming selected package matching the live plan in this window; '
                         'prepare one before building a content review kit. Configuration instructions can be delivered separately.')
    episode, payload = proof

    out.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix='.kit-build-', dir=out) as work:
        kit = Path(work) / 'kit'
        kit.mkdir()
        slots = '; '.join(f"{'/'.join(DAYS[d] for d in s['days'])} {s['time']}" for s in plan['slots'])
        fields = {
            'endpoint': endpoint, 'built_at': now.strftime('%Y-%m-%d %H:%M UTC'), 'plan_revision': plan['revision'],
            'episodes': len(plan['episodes']), 'first_day': plan['start_date'], 'last_day': plan['end_date'],
            'max_weekly': plan['workflow']['maximum_weekly_posts'], 'timezone': plan['timezone'], 'slots': slots,
            'proof_episode': episode['episode_id'], 'proof_package': payload['package_revision'],
            'proof_label': f"{episode['start'][:16].replace('T', ' ')}, {episode['series']}: {episode['topic']}",
            'review_media': review_media_text()}
        scope = (f'BOUND FOR THIS HANDOFF: Publish only remaining eligible slots from {args.first or plan["start_date"]} through {args.through.isoformat()} '
                 f'in {plan["timezone"]}. The live connector may list later episodes; do not activate those. '
                 'Do not catch up missed slots or create an indefinite routine.\n\n') if args.through else ''
        prompt = review_only_prompt(fields, args.first, args.through) if args.review_only else scope + (SKILL / 'templates/GROK-PROMPT.txt').read_text().format(**fields)
        if args.review_only:
            scope = 'REVIEW ONLY. No publication or routine activation.\n\n'
        (kit / 'GROK-PROMPT.txt').write_text(prompt)
        (kit / 'REVIEW-MEDIA.md').write_text(fields['review_media'] + '\n')
        (kit / 'READINESS.json').write_text(json.dumps(readiness, indent=2))
        copy_series_rules(kit)
        (kit / 'GROK-CODING.txt').write_text((SKILL / 'templates/GROK-CODING.txt').read_text())
        (kit / 'GROK-OPERATING.txt').write_text((SKILL / 'templates/GROK-OPERATING.txt').read_text())
        references = kit / 'reference'
        references.mkdir()
        for name in ('grok-bot-guide.md', 'grok-bot-prompts.md'):
            shutil.copyfile(REPO / 'docs' / name, references / name)
        (kit / 'SCHEDULE.md').write_text(
            f"# Schedule, plan revision {plan['revision']}\n\nSnapshot {fields['built_at']}. Fetch the live plan before every slot.\n\n" + scope +
            '| Local time | Series | Post | episode_id | Package now |\n| --- | --- | --- | --- | --- |\n' + '\n'.join(rows) + '\n')
        (kit / 'review-template.json').write_text(json.dumps({
            'package_revision': payload['package_revision'], 'plan_revision': plan['revision'], 'reviewer': 'Grok Bot',
            'external_run_ref': 'REPLACE_WITH_ACTUAL_BOT_REFERENCE_OR_NULL', 'decision': 'changes_requested',
            'checks': {k: False for k in ('facts', 'freshness', 'voice', 'media', 'text_media_match', 'platform')},
            'notes': 'REPLACE_WITH_ACTUAL_REVIEW'}, indent=2))
        shutil.copytree(SKILL / 'mac', kit / 'mac')
        if PUBKEY.exists():
            (kit / 'mac' / 'box_ssh.pub').write_text(PUBKEY.read_text())
        inbox = REPO / 'data/grokbot-handoff/box-inbox.json'
        (kit / 'KIT.json').write_text(json.dumps({'builder': 'grokbot-handoff/build_kit', **{k: fields[k] for k in (
            'built_at', 'plan_revision', 'proof_episode', 'proof_package', 'endpoint')},
            'packages_selected': len(index), 'handoff_through': args.through.isoformat() if args.through else None, 'return_to': 'box',
            'handoff_from': args.first.isoformat() if args.first else None, 'review_only': args.review_only,
            'box_inbox_url': json.loads(inbox.read_text())['box_inbox_url'] if inbox.exists() else None}, indent=2))
        (kit / 'START-HERE.md').write_text(
            '# Grok Bot kit\n\nOn the Mac, open Claude Code in this folder and say: **set up Grok Bot from the T3 kit**.\n'
            'It installs `mac/SKILL.md` as the grokbot-mac-setup skill and walks through SSH access, the connector check, '
            'the Grok Bot prompt and the result file. Without Claude Code, follow `mac/SKILL.md` by hand.\n\n'
            + ('REVIEW ONLY: do not configure publishing or activate a routine.\n\n' if args.review_only else '') +
            'This kit holds no credentials. Grok Bot uses OAuth; any old static-token file is only for the Mac probe/relay.\n')
        secrets = [p for p in kit.rglob('*') if p.is_file() and (CONNECTOR / 'token').read_text().strip() in p.read_text(errors='ignore')]
        if secrets:
            raise SystemExit(f'Refusing to build: token found in {secrets}')
        archive = Path(work) / 'grokbot-handoff-kit.zip'
        with zipfile.ZipFile(archive, 'w', zipfile.ZIP_DEFLATED) as z:
            for p in sorted(kit.rglob('*')):
                if p.is_file():
                    z.write(p, p.relative_to(kit))
        # Review-only bytes are pinned to one observed generation. Recheck every
        # live authority input immediately before exposing either output.
        final = read_current(backend, window, authority_path=config.get('content_authority'))
        if (final['generation'] != readiness['generation']
                or final['plan_revision'] != plan['revision']
                or json.loads(Path(config['index']).read_text()) != index
                or (CONNECTOR / 'config.json').read_bytes() != config_bytes):
            raise SystemExit('Live inputs changed during export; previous kit/ZIP preserved.')
        promote_bundle(kit, archive, out)
    print(json.dumps({'kit': str(out / 'kit'), 'zip': str(out / 'grokbot-handoff-kit.zip'), 'plan_revision': plan['revision'],
                      'proof': fields['proof_label'], 'proof_package': payload['package_revision'],
                      'packages_selected': len(index)}, indent=2))


if __name__ == '__main__':
    main()
