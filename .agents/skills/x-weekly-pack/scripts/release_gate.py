"""The release gate for one card slot: the card's form rules, card/post/source agreement and a cold read.

Generalized from the Oct 26 week's release_r5.py. A card names the chart folder it was rendered from (`spec_dir`).
Two kinds of card, never mixed:
- Rahil Design 4.0 cards: spec.json, card.html, card.png, cold-read.json; Rahil Design's form rules (rule_errors).
- X series cards (Rahil override, Oct 31, 2026; rahil-design/series/STANDARD.md): series-card.json, written by
  series_spec.py, plus series-gate/ (card.png, the cold reader's scoring view and cold-read.json). The series'
  own checks replace the 4.0 form rules; every other check (post agreement, cold read, shipped bytes, alt) stays.
Any error refuses selection; warnings are recorded for Rahil and never block."""
from __future__ import annotations

import json
import sys
from pathlib import Path

from _common import ROOT

sys.path.insert(0, str(ROOT / '.agents/skills/rahil-design/scripts'))
from card_rules import rule_errors, rule_warnings  # noqa: E402
from post_consistency import card_text, check, cold_read_errors, numbers, same  # noqa: E402
from card_rules import ALT_CHARS  # noqa: E402
import series_spec  # noqa: E402


def card_errors(spec_dir: Path, posts: list[str], shipped: Path, alt: str, *, fetch=True, warnings=None):
    """Errors that block release of `shipped` with post thread `posts` (post 1 first, then replies)."""
    spec_path = spec_dir / 'spec.json'
    if not spec_path.exists():
        return [f'gate: no spec.json in {spec_dir}; render the card with Rahil Design']
    spec = json.loads(spec_path.read_text())
    if spec.get('series_view'):
        return [f'gate: {spec_path} is a series card\'s cold-read view, not a Rahil Design card']
    post = {'copy': posts[0], 'replies': posts[1:]}
    errors = rule_errors(spec) + check(spec, card_text(spec_dir / 'card.html'), post, fetch=fetch, warnings=warnings)
    errors += cold_read_errors(spec_dir)
    if warnings is not None:
        warnings.extend(rule_warnings(spec))
    if not shipped.exists() or shipped.read_bytes() != (spec_dir / 'card.png').read_bytes():
        errors.append('gate: the shipped image is not the checked card.png')
    if alt != spec.get('alt'):
        errors.append("gate: the slot's alt text is not the checked alt")
    return errors


def series_card_errors(spec_dir: Path, series: str, posts: list[str], shipped: Path, alt: str, *, fetch=True,
                       warnings=None):
    """Errors that block release of an X series card. Nothing recorded is trusted that can be re-derived: the series
    checks and the printed text are recomputed from the card JSON, whose bytes must be the ones recorded."""
    rec = json.loads((spec_dir / 'series-card.json').read_text())
    need = ('series', 'card_json', 'card_json_sha256', 'renderer', 'checks', 'alt', 'png', 'png_sha256')
    if missing := [k for k in need if k not in rec]:
        return [f'gate: series-card.json lacks {", ".join(missing)}; rebuild it with series_spec.py']
    slug = series_spec.NAMES.get(series)
    if rec['series'] != slug:
        return [f"gate: series-card.json is for {rec['series']}, the slot is {series!r}"]
    card_json = ROOT / rec['card_json']
    if not card_json.exists() or series_spec.sha(card_json) != rec['card_json_sha256']:
        return [f"gate: {rec['card_json']} changed since it was checked; re-render and rerun series_spec.py"]
    errors = []
    r = rec['renderer']
    if r.get('exit') != 0:
        errors.append(f"series renderer: exit {r.get('exit')} recorded for {rec['card_json']}")
    if r.get('square_matches_shipped') is not True:
        errors.append('series renderer: the shipped square is not what the renderer makes from the card JSON')
    seen = series_spec.inspect(slug, card_json)
    errors += [f'series check: {e}' for e in seen['errors']]
    if seen.get('crashed'):
        return errors
    text = seen['card_text']
    # STANDARD.md: MODEL for arithmetic or simulated results, never CHECKED.
    declared = {rec.get('values'), series_spec.values_kind(text, rec['alt'], card_json.read_text())}
    if seen['stamp'] == 'CHECKED' and declared & {'simulated', 'estimated'}:
        errors.append('stamp: a simulated or estimated result is stamped CHECKED; STANDARD.md says MODEL')
    view = {'title': seen['title'], 'alt': rec['alt'], 'evidence': rec.get('evidence', [])}
    view.update({k: rec[k] for k in ('direction', 'definition') if k in rec})
    errors += check(view, text, {'copy': posts[0], 'replies': posts[1:]}, fetch=fetch, warnings=warnings)
    alt_numbers = numbers(rec['alt'])
    for n in numbers(str(seen['hero'])):
        if not any(same(n, a) for a in alt_numbers):
            errors.append(f"alt: the hero {seen['hero']} is not in the alt text")
    if len(rec['alt']) > ALT_CHARS:
        errors.append(f"alt text has {len(rec['alt'])} characters; X allows {ALT_CHARS} per image")
    gate = spec_dir / series_spec.GATE_DIR
    record_for_view = {**rec, **{k: seen[k] for k in ('title', 'hero', 'highlight', 'card_text')},
                       'title_parts': seen.get('title_parts') or []}
    for name, body in series_spec.cold_read_files(record_for_view).items():
        if not (gate / name).exists() or (gate / name).read_bytes() != body:
            errors.append(f'gate: series-gate/{name} is not the cold-read view of this card; rerun series_spec.py')
    errors += cold_read_errors(gate)
    png = gate / 'card.png'
    if (not shipped.exists() or not png.exists() or shipped.read_bytes() != png.read_bytes()
            or series_spec.sha(png) != rec['png_sha256']):
        errors.append('gate: the shipped image is not the checked card.png')
    if alt != rec['alt']:
        errors.append("gate: the slot's alt text is not the checked alt")
    return errors


def slot_errors(week: Path, slot: dict, *, fetch=True, warnings=None):
    """Errors for every card on an anchor slot. A card without `spec_dir` cannot be checked, so it is refused."""
    posts = [slot['post']['text'], *slot['post'].get('replies', [])]
    errors = []
    for card in slot.get('cards', []):
        if not card.get('spec_dir') or not card.get('square'):
            errors.append(f"gate: card {card.get('id')} needs spec_dir and square")
            continue
        if card.get('landscape'):
            errors.append(f"gate: card {card.get('id')} has a landscape image the gate does not check; ship square only")
        spec_dir = ROOT / card['spec_dir']
        if (spec_dir / 'series-card.json').exists():
            errors += series_card_errors(spec_dir, slot.get('series', ''), posts, week / card['square'],
                                         card.get('alt', ''), fetch=fetch, warnings=warnings)
        else:
            errors += card_errors(spec_dir, posts, week / card['square'], card.get('alt', ''),
                                  fetch=fetch, warnings=warnings)
    return errors
