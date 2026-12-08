"""Choose the showcase form for an episode from its data, its point and its series.

The design system is fixed per series; the *form* is chosen per episode. Every decision
is recorded with the reasons and the rejected alternatives so a reviewer can disagree.
"""

# Which forms can draw which evidence kind.
ACCEPTS = {
    'results_grid': ('cases',),
    'record_diff': ('record_change',),
    'swimlane': ('timeline',),
    'line': ('series',),
    'slope': ('series',),
    'bars': ('values',),
    'stat': ('stat', 'values'),
    'excerpt': ('excerpt',),
}

# What the episode is trying to show -> forms that show it best, best first.
POINTS = {
    'verdict': ('results_grid', 'record_diff', 'bars'),
    'sequence': ('swimlane', 'line'),
    'threshold': ('line', 'bars', 'stat'),
    'change': ('slope', 'line', 'record_diff'),
    'compare': ('bars', 'slope', 'results_grid'),
    'quote': ('excerpt',),
    'single': ('stat',),
}

# Feed capacity at the type floor (46 px on a 1080 canvas = 14 px on a phone).
CAPACITY = {
    'results_grid': lambda b: _cap(len(b['rows']) <= 5 and len(b['subjects']) <= 3,
                                   'at most 5 cases x 3 subjects stay legible; split the rest into a thread image'),
    'record_diff': lambda b: _cap(len([r for r in b['rows'] if not (r['action'] == 'keep' and r['source'] == r['current'])]) <= 5,
                                  'at most 5 changed rows; unchanged keep rows are hidden'),
    'swimlane': lambda b: _cap(len(b['lanes']) <= 3 and len(b['events']) <= 7,
                               'at most 3 lanes and 7 events; merge minor events'),
    'line': lambda b: _cap(all(len(l['points']) >= 3 for l in b['lines']) and len(b['lines']) <= 3,
                           'a line needs >=3 points per series and at most 3 series'),
    'slope': lambda b: _cap(all(len(l['points']) == 2 for l in b['lines']) and len(b['lines']) <= 4
                            and len({tuple(p[0] for p in l['points']) for l in b['lines']}) == 1,
                            'a slope chart needs 2 points per series, the same two x values for every series, and at most 4 series'),
    'bars': lambda b: _cap(3 <= len(b['items']) <= 6 and all(i['value'] >= 0 for i in b['items']),
                           'bars need 3..6 non-negative items; two numbers are a sentence, more than six is a table'),
    'stat': lambda b: _cap(b['kind'] == 'stat' or len(b['items']) <= 2,
                           'a stat shows one or two numbers, not a distribution'),
    'excerpt': lambda b: _cap(len(b['text']) <= 260, 'excerpts over 260 characters must be cut to the passage that matters'),
}


def _cap(ok, why):
    return (True, None) if ok else (False, why)


def choose(episode, design):
    """Return a decision dict: chosen form + block, scores, reasons, rejected options."""
    point = episode['point']
    if point not in POINTS:
        raise ValueError('point must be one of: ' + ', '.join(POINTS))
    affinity = design['affinity']
    candidates, rejected = [], []
    for block in episode['evidence']:
        for form, kinds in ACCEPTS.items():
            if block['kind'] not in kinds:
                continue
            ok, why = CAPACITY[form](block)
            if not ok:
                rejected.append({'block': block['id'], 'form': form, 'reason': why})
                continue
            reasons, score = [], 0
            ranked = POINTS[point]
            if form in ranked:
                bonus = 6 - ranked.index(form) * 2
                score += bonus
                reasons.append(f'shows a "{point}" point (+{bonus})')
            if affinity.get(form):
                score += affinity[form]
                reasons.append(f'series affinity (+{affinity[form]})')
            if block.get('primary'):
                score += 2
                reasons.append('block marked primary (+2)')
            candidates.append({'block': block['id'], 'form': form, 'score': score, 'reasons': reasons})
    if not candidates:
        raise ValueError('No form can show this evidence at feed size: ' +
                         '; '.join(f"{r['block']}/{r['form']}: {r['reason']}" for r in rejected))
    order = list(affinity)
    candidates.sort(key=lambda c: (-c['score'], order.index(c['form']) if c['form'] in order else 99))
    chosen = dict(candidates[0])
    override = episode.get('form')
    if override:
        match = [c for c in candidates if c['form'] == override.get('form') and
                 c['block'] == override.get('block', c['block'])]
        if not match:
            raise ValueError(f"Override {override.get('form')} cannot draw this evidence at feed size")
        if not isinstance(override.get('reason'), str) or len(override['reason'].strip()) < 12:
            raise ValueError('A form override needs a written reason')
        chosen = dict(match[0], overridden=True, override_reason=override['reason'].strip(),
                      selector_choice=candidates[0]['form'])
    return {'chosen': chosen, 'alternatives': candidates[1:], 'rejected': rejected, 'point': point}
