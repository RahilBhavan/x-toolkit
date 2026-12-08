# design-owner: client:Strategy because this checks its treasury-account infographic drafts.
"""Set-level spacing rules learned in the Nov 10 2026 blind hill climb, measured from actual glyph ink.

Hard rules fail check.py and therefore freeze. They encode the spacing faults every blind reviewer flagged:
footer crowding the edge, notes merging with the chart or footer, side-by-side text running together and a
headline size that drifts across a set. Word count is advisory (the skill's 25-35 word budget is editorial).
"""
RULES = {'bottom_clear': 48, 'footer_gap': 36, 'notes_gap': 36, 'gutter': 48, 'words_advisory': 35}

def rows(texts):
    out = []
    for t in sorted(texts, key=lambda t: t['box'][1]):
        if out and t['box'][1] < out[-1]['bottom'] - 4:
            out[-1]['bottom'] = max(out[-1]['bottom'], t['box'][3]); out[-1]['items'].append(t)
        else:
            out.append({'top': t['box'][1], 'bottom': t['box'][3], 'items': [t]})
    return out

def card(texts, note_lines):
    """texts: check.py text records; note_lines: the qualification strings printed above the footer."""
    footer = max(texts, key=lambda t: t['box'][1])
    body = [t for t in texts if t is not footer]
    head_px = max(t['font_size'] for t in texts if t['box'][1] < 320)
    notes = [t for t in body if t['text'] in note_lines]
    misses = []
    clear = 1080 - max(t['box'][3] for t in texts)
    if clear < RULES['bottom_clear']: misses.append(f'footer {clear:.0f}px from the bottom edge (<{RULES["bottom_clear"]})')
    above = [t for t in body if t['box'][3] <= footer['box'][1] + 1]
    gap = footer['box'][1] - max(t['box'][3] for t in above)
    if gap < RULES['footer_gap']: misses.append(f'last note {gap:.0f}px above the footer (<{RULES["footer_gap"]})')
    if notes:
        first = min(t['box'][1] for t in notes)
        chart = [t for t in body if t not in notes and t['box'][3] <= first + 1 and t['box'][1] > 300]
        if chart:
            g = first - max(t['box'][3] for t in chart)
            if g < RULES['notes_gap']: misses.append(f'notes {g:.0f}px under the chart labels (<{RULES["notes_gap"]})')
    for r in rows(body):
        items = sorted(r['items'], key=lambda t: t['box'][0])
        for a, b in zip(items, items[1:]):
            if len(a['text']) > 2 and len(b['text']) > 2 and b['box'][0] - a['box'][2] < RULES['gutter']:
                misses.append(f'"{a["text"]}" and "{b["text"]}" only {b["box"][0] - a["box"][2]:.0f}px apart (<{RULES["gutter"]})')
    words = sum(1 for t in texts for w in t['text'].split() if len(w) > 1)
    return {'headline_px': head_px, 'bottom_clear': round(clear), 'footer_gap': round(gap), 'words': words,
            'advisory': [f'{words} words (budget {RULES["words_advisory"]})'] if words > RULES['words_advisory'] else []}, misses

def set_misses(layouts):
    sizes = {k: v['headline_px'] for k, v in layouts.items()}
    return [] if len(set(sizes.values())) <= 1 else [f'headline sizes differ across the set: {sizes}']
