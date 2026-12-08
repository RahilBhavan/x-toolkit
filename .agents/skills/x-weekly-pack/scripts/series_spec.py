"""Build the release gate's record for one X series card: series-card.json and card.png in the card's spec_dir.

    .venv/bin/python series_spec.py WEEK_DIR SLOT_ID [--rerender]
    .venv/bin/python series_spec.py --inspect SERIES CARD.json     # the series' own checks, as JSON (used by the gate)

Since Oct 31, 2026 each X series has its own system under rahil-design/series/<slug>/ (STANDARD.md). The release
gate cannot apply Rahil Design 4.0 form rules to these cards, so it reads series-card.json instead:

  schema            "series-card/1"
  series            series slug (sat-math, wei-math, receipts, requested, held-out, one-lever)
  card_id, slot_id  the manifest card and slot
  card_json         the series renderer's card JSON (repo-relative) and card_json_sha256, its bytes when checked
  renderer          {"command", "exit", "square_matches_shipped", "output"}: the series renderer run on card_json into
                    a scratch folder, and whether its square PNG is byte-identical to the shipped square
  checks            {"errors": [...]}: the series' own check function on card_json (the gate re-runs it)
  words, stamp, title, hero, highlight, printed_numbers, card_text   what the card prints (square HTML text)
  title_parts       a headline split across bands (Sat Math split: one head per band), else absent; the cold-read
                    scorer lets a part printed as the highlighted band's head be read with the highlight
  values            "simulated" or "estimated" when the card or alt says so, else "measured"
  alt               the checked alt text (the slot's alt must equal it)
  direction, definition, evidence   optional, as post_consistency.check reads them
  png, png_sha256   series-gate/card.png: a byte copy of the shipped square, the image the cold reader and gate check
  shipped           the manifest's square path

spec_dir/series-gate/ also gets spec.json and card.html, a scoring view built from series-card.json so that
cold_read_score.py --prepare/--write and post_consistency.cold_read_errors run unchanged on it; the series
renderer's own files in spec_dir (some are named spec.json and card.png) are never overwritten.

The slot is taken as it will ship (package_day.with_fallback). Re-running is safe: files are rewritten only when
their bytes change, and a cold-read.json for an image that has since changed is refused by the gate, not deleted.
Only series-card.json and series-gate/ are written unless --rerender is given, which re-runs the renderer into the
shipped folder when the shipped square is stale.
"""
from __future__ import annotations

import hashlib
import json
import re
import shutil
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]  # as _common.ROOT; --inspect runs with -I, so _common is not importable

SERIES_DIR = ROOT / '.agents/skills/rahil-design/series'
SCRATCH = Path.home() / 'scratch/main/series-gate'


def system_dir(slug: str, near: Path) -> Path:
    """The series system a card was made with. A week can pin its systems in series-systems.json ({slug: repo path})
    in the week dir, so a later redesign of the live folder does not invalidate cards already shipped that week."""
    for parent in Path(near).resolve().parents:
        pin = parent / 'series-systems.json'
        if pin.is_file():
            path = json.loads(pin.read_text()).get(slug)
            return ROOT / path if path else SERIES_DIR / slug
        if parent == ROOT:
            break
    return SERIES_DIR / slug
PYTHON = ROOT / '.venv/bin/python'
NAMES = {'Sat Math': 'sat-math', 'Wei Math': 'wei-math', 'Receipts': 'receipts', 'Requested': 'requested',
         'Held Out': 'held-out', 'One Lever': 'one-lever'}
STAMPS = {'CHECKED', 'SINGLE SOURCE', 'MODEL', 'ILLUSTRATION'}
MODEL_WORDS = re.compile(r'\b(simulat\w*|estimat\w*|replay of|simulated replay|spine replay|model(?:led)?)\b', re.I)
SKIP_JSON = {'series-card.json', 'cold-read.json'}
GATE_DIR = 'series-gate'  # card.png, cold-read view (spec.json, card.html) and cold-read.json for the cold reader


def write_if_changed(path: Path, body: bytes) -> bool:
    """Idempotent write: a re-run with the same inputs leaves files (and mtimes) alone."""
    if path.exists() and path.read_bytes() == body:
        return False
    path.write_bytes(body)
    return True


def cold_read_files(record: dict) -> dict:
    """spec.json and card.html as cold_read_score.score reads them, built only from series-card.json. The spec is a
    scoring view, never a Rahil Design card: "series_view" marks it and the 4.0 gate path refuses it."""
    import html
    view = {'series_view': record['series'], 'kind': 'series', 'title': record['title'],
            'rows': [{'label': m, 'text': m, 'named': record['hero'], 'highlight': True} for m in record['highlight']]}
    if len(record.get('title_parts') or []) > 1:
        view['title_parts'] = record['title_parts']
    if record.get('direction'):
        view['direction'] = record['direction']
    page = f"<!doctype html><body><p>{html.escape(record['card_text'])}</p></body>\n"
    return {'spec.json': (json.dumps(view, indent=1, ensure_ascii=False) + '\n').encode(), 'card.html': page.encode()}


def sha(path: Path) -> str:
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def rel(path: Path) -> str:
    path = Path(path).resolve()
    return str(path.relative_to(ROOT)) if path.is_relative_to(ROOT) else str(path)


def stamp_word(stamp) -> str:
    raw = stamp.get('kind', '') if isinstance(stamp, dict) else str(stamp or '')
    return raw.split(' · ')[0].replace('_', ' ').strip().upper()


def html_text(doc: str) -> str:
    """Visible text of a card page: head, styles, scripts and comments removed (card_text keeps scripts)."""
    import html
    doc = re.sub(r'(?is)<!--.*?-->|<head\b.*?</head>|<title.*?</title>|<style.*?</style>|<script.*?</script>', ' ', doc)
    text = re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', ' ', doc))).strip()
    return re.sub(r'(^|\s)([−+])\s(?=[\d$])', r'\1\2', text)  # a sign set apart for type ("− 3.7%") reads as −3.7%


def values_kind(*texts: str) -> str:
    found = MODEL_WORDS.findall(' '.join(texts))
    if not found:
        return 'measured'
    return 'estimated' if any(w.lower().startswith('estimat') for w in found) else 'simulated'


# ----- the series' own checks, run in a fresh interpreter per card (series modules share names like card_html) -----

def _inspect_here(slug: str, card_path: Path) -> dict:
    import importlib
    sys.path.insert(0, str(system_dir(slug, card_path)))
    card = json.loads(card_path.read_text())
    errors: list[str] = []
    parts: list[str] = []

    def run(fn, *a):
        try:
            out = fn(*a)
            return out
        except SystemExit as e:
            errors.append(str(e.code))
        except Exception as e:  # noqa: BLE001 - a crash in a check is a failed check
            errors.append(f'{type(e).__name__}: {e}')
        return None

    if slug == 'sat-math':
        S, R = importlib.import_module('satmath_html'), importlib.import_module('render')
        for fmt in ('portrait', 'square'):
            errors += [f'{fmt}: {e}' for e in (run(R.check_card, S.card_for(card, fmt)) or [])]
        band = card['band']
        title = card.get('title') or ' '.join(f.get('head', '') for f in card.get('rows', [])[:1] + [band])
        if not card.get('title'):  # split: the headline is one head per band, read as one sentence (PROFILE)
            parts = [f.get('head', '').strip() for f in card.get('rows', [])[:1] + [band] if f.get('head', '').strip()]
        hero, marks = band['value'], [band['value'], band.get('label', ''), band.get('head', '')]
        words, doc = len(S.card_words(card)), S.page(card, 'square')
    elif slug == 'wei-math':
        R = importlib.import_module('render')
        errors += run(lambda: R.check_derived(card) + R.check_run(card) + R.check_title(card)) or []
        words = R.words(card)
        if words > R.MAX_WORDS:
            errors.append(f'{words} words on the card (> {R.MAX_WORDS})')
        errors += (run(R.check_contrast) or [[]])[0]
        hero = card['figure']['hero']
        hero = hero['value'] if isinstance(hero, dict) else hero
        title = ' '.join(x for x in (card['headline'], card.get('headline_soft', '')) if x)
        marks, doc = [hero, card.get('meaning', '')], R.card_html(card, 'square')
    elif slug == 'receipts':
        R = importlib.import_module('render')
        errors += run(R.validate, card) or []
        p = card['part']
        words = sum(R.words(x) for x in [card['claim']['lead'], card['claim']['value'], card['claim'].get('gloss', ''),
                                         p['hero'], p['text'], card.get('rest', '')])
        title, hero, marks = card['claim']['lead'], p['hero'], [p['hero'], p['text']]
        doc = R.build(card, R.TOKENS, 'square', R.FONT, R.FONT_I)
    elif slug == 'requested':
        Cm = importlib.import_module('cards')
        run(Cm.validate, card)
        words, title = len(Cm.words(card)), card['question'].replace('\n', ' ')
        marks = [x for s in card['sides'] for x in (s['name'], f"{s['answer']} {card.get('unit', '')}".strip())]
        hero, doc = card['sides'][-1]['answer'], Cm.page(card, 'square')
    elif slug == 'held-out':
        Ck, L = importlib.import_module('checks'), importlib.import_module('layout')
        words = run(Ck.validate, card, card_path.parent) or 0
        if card.get('kicker') and card.get('headline'):
            errors.append('square: the 1080x1080 card takes a kicker or a headline, not both')
        hero_line = next((ln for ln in card['lines'] if ln['op'] in '+='), {})
        title = (card.get('headline') or card.get('kicker') or '').replace('\n', ' ')
        hero, marks = str(hero_line.get('value', '')), [str(hero_line.get('value', '')), hero_line.get('label', '')]
        doc = L.build(card, 'square')
    elif slug == 'one-lever':
        R, H = importlib.import_module('render'), importlib.import_module('card_html')
        errors += run(R.check, card) or []
        words, title, hero = R.words(card), card['kicker'], card['hero']
        marks, doc = [card['hero'], ' '.join(card['zip']['label'])], H.page(card, 1080, 1080)
    else:
        raise SystemExit(f'unknown series {slug}')
    stamp = stamp_word(card.get('stamp'))
    if stamp not in STAMPS:
        errors.append(f'stamp {stamp!r} is not one of {sorted(STAMPS)} (STANDARD.md)')
    return {'errors': [e for e in errors if e], 'words': words, 'title': title.strip(), 'title_parts': parts, 'hero': hero,
            'highlight': [m for m in marks if m and str(m).strip()], 'stamp': stamp, 'card_text': html_text(doc)}


def inspect(slug: str, card_path: Path) -> dict:
    """The series' own checks and printed text for one card JSON, from a fresh interpreter."""
    got = subprocess.run([str(PYTHON), '-I', str(Path(__file__).resolve()), '--inspect', slug, str(card_path)],
                         capture_output=True, text=True, timeout=120, cwd=str(system_dir(slug, card_path)))
    if got.returncode:
        return {'errors': [f'series check crashed: {(got.stderr or got.stdout).strip()[-300:]}'], 'crashed': True}
    return json.loads(got.stdout)


# ----- the renderer -----

def is_v2(system: Path) -> bool:
    """STANDARD v2 (Nov 1, 2026): tokens.json schema 2, and every render.py takes CARD --out DIR --name NAME and writes
    NAME.png, NAME-square.png, the feed previews and NAME.alt.txt in one run. Round-6 systems (a week's pin) did not."""
    try:
        return json.loads((Path(system) / 'tokens.json').read_text()).get('schema') == 2
    except (OSError, ValueError):
        return False


def render_commands(slug: str, card_json: Path, out: Path, stem: str) -> list[list[str]]:
    system = system_dir(slug, card_json)
    r = str(system / 'render.py')
    py, card, o = str(PYTHON), str(card_json), str(out)
    if is_v2(system):
        return [[py, r, card, '--out', o, '--name', stem]]
    return {  # round-6 CLIs, kept for weeks pinned to them in series-systems.json
        'sat-math': [[py, r, card, '--out', o, '--name', stem, '--keep-html']],
        'wei-math': [[py, r, card, '--out', o, '--name', stem], [py, r, card, '--out', o, '--name', f'{stem}-square', '--size', 'square']],
        'receipts': [[py, r, card, '--out', o, '--name', stem]],
        'requested': [[py, r, card, '--out', o, '--name', stem]],
        'held-out': [[py, r, card, '--out', o, '--name', stem, '--themes', '--square']],
        'one-lever': [[py, r, card, '--out', o, '--square']],
    }[slug]


def run_renderer(slug: str, card_json: Path, out: Path, stem: str) -> dict:
    out.mkdir(parents=True, exist_ok=True)
    cmds, outputs, code = render_commands(slug, card_json, out, stem), [], 0
    for cmd in cmds:
        for attempt in range(3):  # Firefox can fail to launch on a loaded host; that is not a card failure
            got = subprocess.run(cmd, capture_output=True, text=True, timeout=600, cwd=str(ROOT))
            if 'Failed to launch the browser' not in got.stdout + got.stderr:
                break
            time.sleep(10 * (attempt + 1))
        outputs.append((got.stdout + got.stderr).strip()[-400:])
        code = code or got.returncode
    return {'command': [' '.join(c) for c in cmds], 'exit': code, 'output': outputs}


def card_jsons(spec_dir: Path) -> list[Path]:
    """Series card JSONs in spec_dir: JSON objects with a stamp (records, checks and cold reads have none)."""
    out = []
    for p in sorted(spec_dir.glob('*.json')):
        if p.name in SKIP_JSON or p.name.endswith('-check.json'):
            continue
        try:
            doc = json.loads(p.read_text())
        except ValueError:
            continue
        if isinstance(doc, dict) and 'stamp' in doc:
            out.append(p)
    return out


def write_record(spec_dir: Path, slot_id: str, card: dict, slug: str, card_json: Path, shipped: Path,
                 renderer: dict) -> dict:
    """series-card.json and series-gate/ for one card, from a renderer run already made."""
    seen = inspect(slug, card_json)
    gate = spec_dir / GATE_DIR
    gate.mkdir(exist_ok=True)
    png = gate / 'card.png'
    write_if_changed(png, shipped.read_bytes())
    alt = card.get('alt', '')
    record = {
        'schema': 'series-card/1', 'series': slug, 'card_id': card['id'], 'slot_id': slot_id,
        'card_json': rel(card_json), 'card_json_sha256': sha(card_json),
        'renderer': renderer, 'checks': {'errors': seen.get('errors', [])},
        **{k: seen.get(k) for k in ('words', 'stamp', 'title', 'hero', 'highlight', 'card_text')},
        **({'title_parts': seen['title_parts']} if len(seen.get('title_parts') or []) > 1 else {}),
        'printed_numbers': printed(seen.get('card_text', '')),
        'values': values_kind(seen.get('card_text', ''), alt, card_json.read_text()),
        'alt': alt, 'evidence': card.get('evidence', []),
        'png': rel(png), 'png_sha256': sha(png), 'shipped': rel(shipped),
    }
    for key in ('direction', 'definition'):
        if key in card:
            record[key] = card[key]
    write_if_changed(spec_dir / 'series-card.json', (json.dumps(record, indent=1, ensure_ascii=False) + '\n').encode())
    for name, body in cold_read_files(record).items():
        write_if_changed(gate / name, body)
    return record


def build(week: Path, slot: dict, card: dict, *, rerender=False, out=sys.stdout) -> dict:
    slug = NAMES.get(slot.get('series', ''))
    if not slug:
        raise SystemExit(f"{slot['slot_id']}: {slot.get('series')!r} is not an X series with its own system")
    spec_dir, shipped = ROOT / card['spec_dir'], week / card['square']
    candidates = card_jsons(spec_dir)
    if not candidates:
        raise SystemExit(f'{spec_dir}: no series card JSON (a JSON object with a stamp)')
    # Several JSONs (a fallback beside the event card): the one whose render is the shipped square is the card.
    for card_json in candidates:
        stem = shipped.stem[:-len('-square')] if shipped.stem.endswith('-square') else shipped.stem
        if slug == 'one-lever' and not is_v2(system_dir(slug, card_json)):  # r6 One Lever had no --name
            c = json.loads(card_json.read_text())
            stem = c.get('name', c['id'])
        scratch = SCRATCH / slot['slot_id'] / card_json.stem
        shutil.rmtree(scratch, ignore_errors=True)
        renderer = run_renderer(slug, card_json, scratch, stem)
        fresh = scratch / f'{stem}-square.png'
        matches = fresh.exists() and shipped.exists() and fresh.read_bytes() == shipped.read_bytes()
        if matches:
            break
    if len(candidates) > 1 and not matches:
        raise SystemExit(f"{spec_dir}: none of {[p.name for p in candidates]} renders to the shipped square; "
                         'name the card JSON by leaving one candidate or re-render')
    if not matches and rerender and renderer['exit'] == 0 and fresh.exists():
        print(f"{slot['slot_id']}: shipped square is stale; re-rendering into {shipped.parent}", file=out)
        renderer = run_renderer(slug, card_json, shipped.parent, stem)
        matches = shipped.exists() and fresh.read_bytes() == shipped.read_bytes()
    renderer['square_matches_shipped'] = matches
    record = write_record(spec_dir, slot['slot_id'], card, slug, card_json, shipped, renderer)
    print(f"{slot['slot_id']} {card['id']}: renderer exit {renderer['exit']}, square matches shipped {matches}, "
          f"series check errors {len(record['checks']['errors'])} -> {rel(spec_dir / 'series-card.json')}", file=out)
    return record


def printed(text: str) -> list[str]:
    sys.path.insert(0, str(ROOT / '.agents/skills/rahil-design/scripts'))
    from post_consistency import numbers
    return [f"{'−' if n['sign'] < 0 else '+' if n['sign'] > 0 else ''}{'$' if n['cur'] else ''}{n['value']:g}"
            f"{'%' if n['pct'] else ''}" for n in numbers(text)]


def main(argv=None) -> int:
    argv = sys.argv[1:] if argv is None else argv
    if argv[:1] == ['--inspect']:
        print(json.dumps(_inspect_here(argv[1], Path(argv[2]).resolve()), ensure_ascii=False))
        return 0
    args = [a for a in argv if not a.startswith('--')]
    if len(args) != 2:
        raise SystemExit(__doc__)
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    from package_day import with_fallback
    week = Path(args[0]).resolve()
    manifest = json.loads((week / 'weekly-manifest.json').read_text())
    slot = next((s for s in manifest['slots'] if s['slot_id'] == args[1] and s['kind'] == 'anchor'), None)
    if slot is None:
        raise SystemExit(f'no anchor slot {args[1]} in {week}')
    slot = with_fallback(slot)
    bad = 0
    for card in slot.get('cards', []):
        rec = build(week, slot, card, rerender='--rerender' in argv)
        bad += bool(rec['checks']['errors'] or rec['renderer']['exit'] or not rec['renderer']['square_matches_shipped'])
    return 1 if bad else 0


if __name__ == '__main__':
    if sys.argv[1:2] != ['--inspect']:
        sys.path.insert(0, str(Path(__file__).resolve().parent))
    sys.exit(main())
