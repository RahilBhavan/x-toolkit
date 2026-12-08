#!/usr/bin/env python3
"""Pick the system and form for a card, and draft its system key from the data.

usage: cardpick.py <bank-id>... [--system NAME] [--write] [--force]
  1. Claim: the spec's "claim", or one inferred from the shape of its data (printed with the reason; write it into
     the spec once you agree, because the claim is an editorial choice).
  2. System: the rotation (card_page.system_for: place among the made posts), unless --system or the spec pins one.
  3. Form: the system's first form for that claim whose fits(spec, kind) accepts the data (FORMS order = preference).
     If no form of that system fits, the next system is tried and --write pins it in the spec ("system").
  4. Draft: the module's draft(spec, kind), a data-only key: words only, every size computed by the form.
--write adds the draft under the system key when the key is missing (--force replaces it). Then render with
desk.py card <id> and judge it in the feed (tools/feedmock.py); the words are a starting point for Rahil's edit.
"""
import argparse, importlib, json, re, sys
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))
from xdesk import card_page  # noqa: E402

DATE = re.compile(r'\b(19|20)\d\d\b|\b(Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]* \d{1,2}\b')


def infer(s):
    """(claim, reason) from the data's shape."""
    rows = s.get('rows', [])
    if s.get('series'): return 'days', 'the spec has a daily series'
    pct = rows and all('%' in r.get('display', '') for r in rows)
    if pct and len(rows) >= 2 and all('prior' in r for r in rows):
        return 'lead_change', 'every row is a share with a prior value'
    if len(rows) == 2:
        if all(DATE.search(r.get('label', '') + ' ' + r.get('short', '')) for r in rows):
            return 'growth', 'two rows, each a date: one quantity then and now'
        return 'multiple', 'two different amounts'
    if pct and sum(r['value'] for r in rows) > 100:
        return 'shares', 'percentages that add to more than 100: one subject\'s share of several measures'
    if 3 <= len(rows) <= 6 and any(r.get('highlight') for r in rows):
        return 'rank', f'{len(rows)} amounts with one highlighted'
    return None, 'no rule matched: set "claim" in the spec'


def declarations(raw, draft, claim):
    """Derived entries the draft needs: its Isotype unit (a round scale unit) and, for a rank card, the ranks
    1..n. Only numbers the take does not already support; anything else stays a problem for the writer."""
    from xdesk.card import _nice, _supported, allowed_numbers, quantities
    from xdesk.core import take
    ok, _ = allowed_numbers(raw, take(raw['bank']))
    out = []
    if 'unit_value' in draft and draft.get('unit'):
        m = re.search(r'[$]?\d[\d,]*(?:\.\d+)?\s?(?:%|[BMKT]\b)?', draft['unit'])
        q = quantities(m.group(0))[0] if m else None
        if q and not _supported(q, ok) and _nice(float(q[0])):
            out.append({'show': m.group(0).strip(), 'unit': True})   # a card label only: the post cannot use it
    if claim == 'rank':
        out += [{'show': str(k), 'rank': True} for k in range(1, len(raw.get('rows', [])) + 1) if not _supported((str(k), ''), ok)]
    return out


def pick(bank_id, system=None):
    p = HERE / 'cards' / f'{bank_id}.json'
    s = json.loads(p.read_text())
    s.setdefault('bank', bank_id)
    claim, why = (s['claim'], 'declared in the spec') if s.get('claim') else infer(s)
    if claim not in card_page.CLAIMS: return {'id': bank_id, 'error': why}
    first = system or card_page.system_for(bank_id, s)
    variant = s.get('rotation_variants', {}).get(first, s.get('rotation_variant'))
    if variant and card_page.ROTATION_VARIANTS.get(variant) == first:
        return {'id': bank_id, 'system': first, 'variant': variant}
    order = [first] + ([] if system else [x for x in card_page.SYSTEMS if x != first])
    tried = []
    for name in order:   # the rotation's system first; if none of its forms fits the data, the next system
        m = importlib.import_module(f'xdesk.designs.{name}')
        for kind, f in m.FORMS.items():
            if f['claim'] != claim: continue
            reason = m.fits(s, kind)
            if reason is None:
                return {'id': bank_id, 'claim': claim, 'why': why, 'system': name, 'kind': kind, 'moved_from': first if name != first else None,
                        'draft': m.draft(s, kind), 'spec': s, 'path': p}
            tried.append(f'{name}.{kind}: {reason}')
    return {'id': bank_id, 'claim': claim, 'system': first,
            'error': f'no form for claim "{claim}" fits this data (' + '; '.join(tried or ['no form for the claim']) + ')'}


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('ids', nargs='+'); ap.add_argument('--system', choices=card_page.SYSTEMS)
    ap.add_argument('--write', action='store_true'); ap.add_argument('--force', action='store_true')
    a = ap.parse_args()
    bad = 0
    for i in a.ids:
        r = pick(i, a.system)
        if r.get('error'):
            print(f'{i}: {r["error"]}'); bad += 1; continue
        if r.get('variant'):
            print(f'{i}: system {r["system"]}; approved rotation variant {r["variant"]}')
            continue
        have = r['system'] in r['spec']
        print(f'{i}: claim {r["claim"]} ({r["why"]}); system {r["system"]}; form {r["kind"]}'
              + (f' (rotation picked {r["moved_from"]}, none of its forms fits; pinning {r["system"]})' if r['moved_from'] else '')
              + (' (key exists)' if have else ''))
        print('  ' + json.dumps(r['draft'], ensure_ascii=False))
        if a.write and (not have or a.force):
            raw = json.loads(r['path'].read_text())   # re-read: other writers may have changed other keys
            raw[r['system']] = r['draft']
            if not raw.get('claim'): raw['claim'] = r['claim']
            if r['moved_from']: raw['system'] = r['system']   # keep the rotation from picking the system that cannot draw it
            for d in declarations(raw, r['draft'], r['claim']):
                raw.setdefault('derived', []).append(d); print(f'  declared {d}')
            r['path'].write_text(json.dumps(raw, indent=1, ensure_ascii=False) + '\n')
            print(f'  wrote {r["system"]} to {r["path"].name}')
    sys.exit(1 if bad else 0)


if __name__ == '__main__':
    main()
