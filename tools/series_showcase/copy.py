"""Copy rules, alt text and colour contrast. These encode the 'less AI' rules as checks."""
import json
import re
from .evidence import fmt
from .integrity import NUMBER, arithmetic, evidence_numbers, numbers_in

BANNED_PHRASES = ('game-changer', 'game changer', 'unlock', 'delve', "here's the thing", 'in a world',
                  'the future of', 'revolutioniz', 'supercharge', 'seamless', 'deep dive', 'let that sink in')


def lint(ep):
    problems = []
    head, dek, cav = ep['headline'], ep.get('dek', ''), ep.get('caveat', '')
    if len(head) > 72:
        problems.append('headline over 72 characters: say the finding, cut the setup')
    for bad in ('≠', '—', '!'):
        if bad in head + dek:
            problems.append(f'avoid {bad!r} in headline/dek (slogan and AI cadence tell)')
    sentences = [s for s in re.split(r'(?<=[.?])\s+', head.strip()) if s]
    if len(sentences) >= 2 and all(len(s.split()) <= 4 for s in sentences):
        problems.append('headline is two-fragment slogan cadence ("X. Not Y."); write one plain sentence with the finding')
    hook, hero = ep.get('hook', ''), ep.get('hero') or []
    if len(hook) > 64:
        problems.append('hook over 64 characters: ask one short question or set one stake')
    if not isinstance(hero, list) or len(hero) > 2:
        problems.append('hero holds one or two values')
        hero = []
    known = evidence_numbers(ep)
    for h in hero:
        if not isinstance(h, dict) or not 0 < len(str(h.get('value', ''))) <= 8 or not 0 < len(str(h.get('label', ''))) <= 44:
            problems.append('hero items need value (<=8 chars) and label (<=44 chars)')
            continue
        derived = False
        if h.get('from'):
            try:
                operands = numbers_in(h['from'])
                if not operands or not operands <= known:
                    raise ValueError('operands must be numbers stated in the evidence')
                got = arithmetic(h['from'])
                shown = float(re.sub(r'[^\d.\-]', '', h['value'].replace('−', '-')) or 'nan')
                scale = 100 if '%' in h['value'] else 1
                if abs(got * scale - shown) > 0.5 * 10 ** -len((h['value'].split('.') + [''])[1].rstrip('%')):
                    problems.append(f'hero {h["value"]} does not match its derivation {h["from"]} = {got * scale:.3g}')
                derived = True
            except ValueError as exc:
                problems.append(f'hero derivation {h["from"]!r} rejected: {exc}')
        for raw in NUMBER.findall(h['value']):
            n = float(raw.replace(',', ''))
            if n not in known and not derived:
                problems.append(f'hero number {raw} does not appear in the evidence or copy; big numbers must be traceable')
            if n in numbers_in(head):
                problems.append(f'hero number {raw} is repeated in the headline; the headline should give the cause or stakes')
    if not re.search(r'\d', head + ' ' + dek + ' ' + hook + ' ' + ' '.join(str(h.get('value', '')) for h in hero if isinstance(h, dict))):
        problems.append('headline or dek must carry the actual number')
    post = ep.get('post', '')
    if post and head.rstrip('.').lower() in post.lower():
        problems.append('post repeats the card headline; the post sets up, the image answers')
    if len(post) > 280:
        problems.append('post over 280 characters')
    low = (head + ' ' + dek + ' ' + ep.get('post', '')).lower()
    problems += [f'banned phrase: {p!r}' for p in BANNED_PHRASES if p in low]
    if len(dek) > 80:
        problems.append('dek over 80 characters; the post text carries the rest')
    if len(cav) > 44 or cav.count('.') > 1:
        problems.append('caveat must be one short sentence (<=44 characters, one footer line); details go in the reply')
    return problems


def _rgb(h):
    h = h.lstrip('#')
    return [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]


def _lum(h):
    c = [v / 12.92 if v <= .04045 else ((v + .055) / 1.055) ** 2.4 for v in _rgb(h)]
    return .2126 * c[0] + .7152 * c[1] + .0722 * c[2]


def ratio(a, b):
    la, lb = sorted((_lum(a), _lum(b)), reverse=True)
    return (la + .05) / (lb + .05)


TEXT_PAIRS = (('ink', 'paper'), ('muted', 'paper'), ('accent', 'paper'), ('on_accent', 'accent'), ('on_band', 'band'))


GRAPHIC_PAIRS = (('mid', 'paper'), ('accent', 'paper'), ('ink', 'paper'))


def contrast(colors):
    rows = [{'fg': f, 'bg': b, 'ratio': round(ratio(colors[f], colors[b]), 2)} for f, b in TEXT_PAIRS]
    marks = [{'fg': f, 'bg': b, 'ratio': round(ratio(colors[f], colors[b]), 2)} for f, b in GRAPHIC_PAIRS if f in colors]
    return {'passed': all(r['ratio'] >= 4.5 for r in rows) and all(r['ratio'] >= 3 for r in marks),
            'pairs': rows, 'graphics_3_to_1': marks}


def alt_text(ep, block, form):
    lead = (ep['hook'] + ' ' if ep.get('hook') else '') + ep['headline'].rstrip('.') + '. '
    if ep.get('hero'):
        lead += ' '.join(f"{h['value']} {h['label']}." for h in ep['hero']) + ' '
    if form == 'results_grid':
        parts = []
        for s in block['subjects']:
            fails = [r['case'] for r in block['rows'] if r['results'][s]['verdict'] == 'fail']
            ok = len(block['rows']) - len(fails)
            parts.append(f"{s} passed {ok} of {len(block['rows'])}" + (f" (failed: {'; '.join(fails)})" if fails else ''))
        body = 'Results table. ' + '. '.join(parts) + f". Rule: {block['rule']}"
    elif form == 'record_diff':
        kept = [r for r in block['rows'] if r['action'] == 'keep' and r['source'] == r['current']]
        block = {**block, 'rows': [r for r in block['rows'] if r not in kept]}
        body = f"Record changes for {block['record']}. " + '. '.join(
            f"{r['field']}: source {r['source']}, model {r['current']}, {r['action']}" + (f" ({r['reason']})" if r.get('reason') else '')
            for r in block['rows'])
    elif form == 'swimlane':
        def when(e):
            u = block['unit']
            if 'until' in e:
                return f" from {fmt(e['at'])}{u} to {fmt(e['until'])}{u}"
            return '' if f"{fmt(e['at'])}{u}" in e['label'] else f" at {fmt(e['at'])}{u}"
        body = 'Timeline. ' + '. '.join(f"{e['lane']}: {e['label']}{when(e)}"
                                        for e in sorted(block['events'], key=lambda e: e['at']))
    elif form in ('line', 'slope'):
        body = f"{'Line' if form == 'line' else 'Slope'} chart of {block['y_label']} by {block['x_label']}. " + '. '.join(
            f"{l['name']}: from {fmt(l['points'][0][1], block)} to {fmt(l['points'][-1][1], block)}"
            + (f", peak {fmt(max(p[1] for p in l['points']), block)}" if max(p[1] for p in l['points']) > max(l['points'][0][1], l['points'][-1][1]) else '')
            for l in block['lines'])
        if 'threshold' in block:
            body += f". Dashed line: {block['threshold']['label']}"
        body += ''.join(f". Marked: {m['label']}" for m in block.get('marks', []))
    elif form == 'bars':
        body = 'Bar chart. ' + '. '.join(f"{i['label']}: {fmt(i['value'], block)}" for i in block['items'])
        if 'reference' in block:
            body += f". Reference line: {block['reference']['label']}"
    elif form == 'stat':
        items = block['items'] if block['kind'] == 'stat' else [{'value': fmt(i['value'], block), 'label': i['label']} for i in block['items']]
        body = '. '.join(f"{i['value']}: {i['label']}" for i in items)
    else:
        body = f"Quoted source, {block['source']}: “{block['text']}” Highlighted: " + '; '.join(block['highlights'])
        if block.get('note'):
            body += f". {block['note']}"
    tail = f" Source: {ep['source']['label']}." + (' Sample data.' if ep['is_fixture'] else '')
    return lead + body.rstrip('.') + '.' + tail
