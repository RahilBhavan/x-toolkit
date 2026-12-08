# design-owner: rahil-design because these refine Rahil's series charts on the Poster theme he chose (2026-11-12)
"""Hill-climb round 1 chart forms (variants a/b). The incumbent forms_svg stays unchanged.

Changes from the round-0 critique: labels never cross data strokes (checked in the browser),
one value per place, a lighter label role and heavier value role, charts fill their row,
scenario lines are muted, zero values get a visible marker.
"""
import re

from .forms_svg import ESSENTIAL, SUPPORT, est, nice_ticks, spread, t

VALUE = 52


def _hits(box, segs, pad=6):
    x0, y0, x1, y1 = box[0] - pad, box[1] - pad, box[2] + pad, box[3] + pad
    n = 0
    for (xa, ya), (xb, yb) in segs:
        for k in range(25):
            px, py = xa + (xb - xa) * k / 24, ya + (yb - ya) * k / 24
            if x0 <= px <= x1 and y0 <= py <= y1:
                n += 1
    return n


def _overlap(a, b):
    return not (a[2] < b[0] or b[2] < a[0] or a[3] < b[1] or b[3] < a[1])


def line(b, W, H, fmt, variant='a'):
    lines = b['lines']
    ys = [p[1] for l in lines for p in l['points']] + ([b['threshold']['y']] if 'threshold' in b else [])
    xs = [p[0] for l in lines for p in l['points']]
    lo, hi = (0 if b['zero_baseline'] else min(ys)), max(ys)
    if not b['zero_baseline']:
        pad = (hi - lo) * 0.1 or 1
        lo, hi = lo - pad, hi + pad
    ticks, step = nice_ticks(lo, hi)
    if variant == 'r' and not b['zero_baseline']:
        lo = min(ys) - step * 0.35
        ticks = [v for v in ticks if v >= min(ys) - 1e-9]
    else:
        if not b['zero_baseline'] and ticks[0] >= min(ys) - step * 0.25:
            ticks.insert(0, ticks[0] - step)
        lo = ticks[0]
    hi = max(ticks[-1], hi)
    tick_w = max(est(fmt(v, b), SUPPORT) for v in ticks)
    thr = b.get('threshold')
    if thr:
        m = re.match(r'^(.*?)\s*([−$\d][\d.,%$]*\S*)$', thr['label'])
        thr_top, thr_val = (m.group(1), m.group(2)) if m and m.group(1) else ('', thr['label'])
        tick_w = max(tick_w, est(thr_val, ESSENTIAL, 800), est(thr_top, SUPPORT, 600))
    names_w = max([est(l['name'], ESSENTIAL, 700) for l in lines if l.get('label_at') is None] or [0])
    L, R, T, B = tick_w + 26, W - names_w - 30, 70, H - 104
    X = lambda x: L + (x - min(xs)) / ((max(xs) - min(xs)) or 1) * (R - L)
    Y = lambda y: B - (y - lo) / ((hi - lo) or 1) * (B - T)
    out = [t(0, 36, b['y_label'], SUPPORT, 600, color='muted')]
    tick_boxes = [(0, 0, est(b['y_label'], SUPPORT, 600), 46)]
    for v in ticks:
        out.append(f'<line x1="{L}" x2="{R}" y1="{Y(v):.1f}" y2="{Y(v):.1f}" style="stroke:var(--rule);stroke-width:2"/>')
        if not thr or abs(Y(v) - Y(thr['y'])) > 96:
            out.append(t(L - 14, Y(v) + 13, fmt(v, b), SUPPORT, anchor='end', color='muted'))
            tick_boxes.append((L - 14 - est(fmt(v, b), SUPPORT), Y(v) - 22, L - 8, Y(v) + 18))
    xt, _ = nice_ticks(min(xs), max(xs), 4)
    for v in [x for x in xt if min(xs) <= x <= max(xs)]:
        out.append(t(X(v), B + 52, fmt(v, {}), SUPPORT, anchor='middle', color='muted'))
    out.append(t(R, B + 92, b['x_label'], SUPPORT, 600, anchor='end', color='muted'))
    segs = []
    for l in lines:
        pts = [(X(x), Y(y)) for x, y in l['points']]
        segs += list(zip(pts, pts[1:]))
    taken = list(tick_boxes)
    for a in b.get('annotations', []):
        ax = X(a['x'])
        out.append(f'<line class="guide" x1="{ax:.1f}" x2="{ax:.1f}" y1="{T}" y2="{B}" style="stroke:var(--ink);stroke-width:2;stroke-dasharray:6 8"/>')
        segs.append(((ax, T), (ax, B)))
        w = est(a['label'], ESSENTIAL, 600)
        box = (ax + 12, T - 4, ax + 12 + w, T + 44)
        out.append(t(ax + 12, T + 34, a['label'], ESSENTIAL, 600))
        taken.append(box)
    def place(label, size, weight, cands):
        w = est(label, size, weight) * 1.1
        best = None
        for x, y, anchor in cands:
            x0 = x if anchor == 'start' else x - w / 2 if anchor == 'middle' else x - w
            box = (x0, y - size * 0.82, x0 + w, y + size * 0.2)
            inside = T - 10 <= box[1] and box[3] <= B + 10 and 0 <= box[0] and box[2] <= W - 4
            score = _hits(box, segs, 12) + 1000 * sum(_overlap(box, o) for o in taken) + (0 if inside else 500)
            if best is None or score < best[0]:
                best = (score, x, y, anchor, box)
        taken.append(best[4])
        return best[1:4]
    if 'threshold' in b:
        ty = Y(b['threshold']['y'])
        out.append(f'<line x1="{L}" x2="{R}" y1="{ty:.1f}" y2="{ty:.1f}" style="stroke:var(--ink);stroke-width:3;stroke-dasharray:14 10"/>')
        # Prefer the right end of the line (stacked); fall back to the axis gutter beside the tick.
        w = max(est(thr_val, ESSENTIAL, 800), est(thr_top, SUPPORT, 600))
        spot = None
        for y_top, sign in (((ty + 14, 1), (ty - 92, -1)) if variant == 'r' else ()):
            box = (R - 6 - w, y_top, R - 6, y_top + 92)
            if box[1] >= T - 10 and box[3] <= B + 10 and _hits(box, segs, 8) == 0 and not any(_overlap(box, o) for o in taken):
                spot = box
                break
        if spot:
            taken.append(spot)
            if thr_top:
                out.append(t(R - 6, spot[1] + 34, thr_top, SUPPORT, 600, 'end', 'muted'))
            out.append(t(R - 6, spot[1] + 80, thr_val, ESSENTIAL, 600, 'end'))
        else:
            out.append(t(L - 14, ty + 16, thr_val, ESSENTIAL, 600, 'end'))
            if thr_top:
                out.append(t(L - 14, ty - 34, thr_top, SUPPORT, 600, 'end', 'muted'))
    has_emph = any('emphasis' in l for l in lines)
    end_y = []
    for i, l in enumerate(lines):
        emph = l.get('emphasis', False) if has_emph else i == 0
        scenario = l.get('role') == 'scenario'
        color = 'accent' if emph else 'muted' if scenario else 'ink'
        dash = ';stroke-dasharray:4 10;stroke-linecap:round' if scenario else ''
        pts = ' '.join(f'{X(x):.1f},{Y(y):.1f}' for x, y in l['points'])
        out.append(f'<polyline class="data" points="{pts}" style="fill:none;stroke:var(--{color});'
                   f'stroke-width:{8 if emph else 4 if scenario else 5};stroke-linejoin:round{dash}"/>')
        end_y.append(Y(l['points'][-1][1]))
    end_lines = [i for i, l in enumerate(lines) if l.get('label_at') is None]
    placed = spread([end_y[i] for i in end_lines], 54, T, B - 10)
    for j, i in enumerate(end_lines):
        l = lines[i]
        emph = l.get('emphasis', False) if has_emph else i == 0
        color = 'accent' if emph else 'muted' if l.get('role') == 'scenario' else 'ink'
        out.append(t(R + 16, placed[j] + 16, l['name'], ESSENTIAL, 700 if emph else 500, color=color))
        taken.append((R + 10, placed[j] - 30, W, placed[j] + 20))
    for i, l in enumerate(lines):
        if l.get('label_at') is None:
            continue
        emph = l.get('emphasis', False) if has_emph else i == 0
        color = 'accent' if emph else 'ink'
        pts = dict(map(tuple, l['points']))
        xs_sorted = sorted(pts)
        k0 = xs_sorted.index(l['label_at'])
        cands = []
        for k in sorted(range(len(xs_sorted)), key=lambda k: abs(k - k0)):
            px, py = X(xs_sorted[k]), Y(pts[xs_sorted[k]])
            cands += [(px, py - 30, 'middle'), (px, py + 62, 'middle'), (px + 20, py - 26, 'start'), (px - 20, py - 26, 'end')]
        x, y2, a = place(l['name'], ESSENTIAL, 700 if emph else 500, cands)
        out.append(t(x, y2, l['name'], ESSENTIAL, 700 if emph else 500, a, color))
    for m in b.get('marks', []):
        l = next(l for l in lines if l['name'] == m['line'])
        y = dict(map(tuple, l['points'])).get(m['x'])
        if y is None:
            raise ValueError(f"mark x={m['x']} is not a point on {m['line']}")
        px, py = X(m['x']), Y(y)
        out.append(f'<circle cx="{px:.1f}" cy="{py:.1f}" r="14" style="fill:var(--paper);stroke:var(--ink);stroke-width:6"/>')
        if m.get('label_on_card', True):
            cands = [(px + 22, py - 26, 'start'), (px - 22, py - 26, 'end'), (px + 22, py + 62, 'start'),
                     (px - 22, py + 62, 'end'), (px, py - 34, 'middle'), (px, py + 70, 'middle'),
                     (px + 22, py - 90, 'start'), (px - 22, py - 90, 'end'), (px + 60, py - 26, 'start')]
            x, y2, a = place(m['label'], VALUE, 800, cands)
            out.append(t(x, y2, m['label'], VALUE, 800, a))
    return out


def slope(b, W, H, fmt, variant='a'):
    lines = b['lines']
    names = b.get('x_names') or [fmt(lines[0]['points'][0][0], {}), fmt(lines[0]['points'][1][0], {})]
    ys = [p[1] for l in lines for p in l['points']]
    # r: slopes encode position and change, not length, so no forced zero
    lo, hi = (min(ys) if variant == 'r' or not b['zero_baseline'] else 0), max(ys)
    lw = max(est(fmt(l['points'][0][1], b), VALUE, 800) for l in lines)
    rw = max(est(f"{fmt(l['points'][1][1], b)}  {l['name']}", ESSENTIAL, 700) for l in lines)
    L, R, T, B = lw + 30, W - rw - 30, 150, H - 70
    Y = lambda y: B - (y - lo) / ((hi - lo) or 1) * (B - T)
    top_y = Y(max(ys)) - 26
    out = [t(0, 40, b['y_label'], SUPPORT, 600, color='muted'),
           t(L, 92, names[0], SUPPORT, 600, 'middle', 'muted'), t(R, 92, names[1], SUPPORT, 600, 'middle', 'muted'),
           f'<line x1="{L}" x2="{L}" y1="{top_y:.1f}" y2="{Y(min(ys)) + 24:.1f}" style="stroke:var(--rule);stroke-width:3"/>',
           f'<line x1="{R}" x2="{R}" y1="{top_y:.1f}" y2="{Y(min(ys)) + 24:.1f}" style="stroke:var(--rule);stroke-width:3"/>']
    left = spread([Y(l['points'][0][1]) for l in lines], 60, T, B)
    right = spread([Y(l['points'][1][1]) for l in lines], 60, T, B)
    has_emph = any('emphasis' in l for l in lines)
    for i, l in enumerate(lines):
        emph = l.get('emphasis', False) if has_emph else i == 0
        c = 'accent' if emph else 'muted'
        (x0, y0), (x1, y1) = l['points']
        out.append(f'<line class="data" x1="{L}" x2="{R}" y1="{Y(y0):.1f}" y2="{Y(y1):.1f}" '
                   f'style="stroke:var(--{c});stroke-width:{9 if emph else 4}"/>')
        for x, y in ((L, Y(y0)), (R, Y(y1))):
            out.append(f'<circle cx="{x}" cy="{y:.1f}" r="{13 if emph else 9}" style="fill:var(--{c})"/>')
        out.append(t(L - 24, left[i] + 18, fmt(y0, b), VALUE if emph else ESSENTIAL, 800 if emph else 600, 'end', c))
        out.append(t(R + 24, right[i] + 18, f"{fmt(y1, b)}  {l['name']}", ESSENTIAL, 800 if emph else 600, 'start', c))
    return out


def bars(b, W, H, fmt, variant='a'):
    items = list(b['items'])
    if not b.get('ordered'):
        items.sort(key=lambda i: -i['value'])
    lo, hi = 0, b.get('of') or max(i['value'] for i in items) or 1
    show = (lambda v: f"{fmt(v, {})}/{b['of']}") if b.get('of') else (lambda v: fmt(v, b))
    split = [(i['label'].split(' (')[0], '(' + i['label'].split(' (', 1)[1]) if ' (' in i['label'] else (i['label'], '')
             for i in items]
    lab_w = max(est(m, ESSENTIAL, 600) for m, _ in split)
    lab_w = max(lab_w, max((est(s, SUPPORT) for _, s in split if s), default=0))
    val_w = max(est(show(i['value']), VALUE, 800) for i in items) * 1.2
    top = (64 if b.get('unit_label') else 0) + (56 if 'reference' in b else 0)
    row = min((H - top) / len(items), 170)
    stacked = lab_w > W * 0.3
    L, R = (0 if stacked else lab_w + 32), W - val_w - 30
    X = lambda v: L + (v - lo) / ((hi - lo) or 1) * (R - L)
    out = [t(0, 34, b['unit_label'], SUPPORT, 600, color='muted')] if b.get('unit_label') else []
    if stacked:
        row = min((H - top) / len(items), 200)
        top += max(0, (H - top - row * len(items)) / 2)
    bh = min(row * 0.52, 76) if not stacked else max(min(row - 116, 56), 34)
    for k, (it, (main, sub)) in enumerate(zip(items, split)):
        cy = top + k * row + (row / 2 if not stacked else 58 + bh / 2)
        emph = it.get('emphasis')
        c = 'accent' if emph else 'ink'
        if stacked:
            out.append(t(0, cy - bh / 2 - 22, it['label'], ESSENTIAL, 500 if not emph else 700, color=c))
        else:
            out.append(t(0, cy + (0 if sub else 16), main, ESSENTIAL, 500 if not emph else 700, color=c))
            if sub:
                out.append(t(0, cy + 42, sub, SUPPORT, 500, color='muted'))
        if it['value'] == 0:
            out.append(f'<rect class="data" x="{L}" y="{cy - bh / 2:.1f}" width="8" height="{bh:.1f}" style="fill:var(--{c})"/>')
            vx = L + 26
        else:
            if b.get('of'):
                out.append(f'<rect x="{L}" y="{cy - bh / 2:.1f}" width="{R - L:.1f}" height="{bh:.1f}" '
                           f'style="fill:none;stroke:var(--mid);stroke-width:3"/>')
            out.append(f'<rect class="data" x="{L}" y="{cy - bh / 2:.1f}" width="{X(it["value"]) - L:.1f}" height="{bh:.1f}" '
                       f'style="fill:var(--{c if emph else "mid"})"/>')
            vx = (R if b.get('of') else X(it['value'])) + 18
        vs = ESSENTIAL if stacked else VALUE
        out.append(t(vx, cy + vs * 0.36, show(it['value']), vs, 800 if emph else 600, color=c))
    if 'reference' in b:
        rx = X(b['reference']['value'])
        out.append(f'<line class="guide" x1="{rx:.1f}" x2="{rx:.1f}" y1="{top - 10:.1f}" y2="{H:.1f}" '
                   f'style="stroke:var(--ink);stroke-width:3;stroke-dasharray:12 9"/>')
        anchor = 'end' if rx > W * 0.6 else 'start'
        out.append(t(rx + (-12 if anchor == 'end' else 12), top - 18, b['reference']['label'], SUPPORT, 600, anchor))
    return out


def swimlane(b, W, H, fmt, variant='a'):
    lanes, events = b['lanes'], b['events']
    times = sorted({e['at'] for e in events} | {e['until'] for e in events if 'until' in e})
    t0, t1 = times[0], times[-1]
    name_w = max(est(l, ESSENTIAL, 800) for l in lanes)
    L, R = name_w + 44, W - 30
    X = lambda v: L + (v - t0) / ((t1 - t0) or 1) * (R - L)
    if variant == 'r':
        lane_h = min((H - 74) / len(lanes), 230)
        off = max(0, (H - 74 - lane_h * len(lanes)) / 2)
        axis = off + 10 + lane_h * len(lanes) + 10
    else:
        off, axis = 0, H - 64
        lane_h = (axis - 10) / len(lanes)
    bar_h = 48 if variant == 'r' else 40
    out = []
    mids = {}
    for i, lane in enumerate(lanes):
        mid = off + 10 + i * lane_h + lane_h * (0.58 if variant == 'r' else 0.44)
        mids[lane] = mid
        out.append(t(0, mid + 16, lane, ESSENTIAL, 800))
        if variant == 'r':
            lane_ev = [e for e in events if e['lane'] == lane]
            x_end = max(X(e.get('until', e['at'])) for e in lane_ev)
            x_start = min(X(e['at']) for e in lane_ev)
            out.append(f'<line x1="{x_start:.1f}" x2="{x_end:.1f}" y1="{mid:.1f}" y2="{mid:.1f}" style="stroke:var(--ink);stroke-width:4"/>')
        above_end, below_end = -1e9, -1e9
        for e in sorted((e for e in events if e['lane'] == lane), key=lambda e: e['at']):
            c = 'accent' if e.get('emphasis') else 'ink'
            x = X(e['at'])
            if 'until' in e:
                out.append(f'<rect class="data" x="{x:.1f}" y="{mid - bar_h / 2:.1f}" width="{X(e["until"]) - x:.1f}" height="{bar_h}" style="fill:var(--{c})"/>')
            else:
                out.append(f'<rect x="{x - 15:.1f}" y="{mid - 15:.1f}" width="30" height="30" transform="rotate(45 {x:.1f} {mid:.1f})" style="fill:var(--{c})"/>')
            w = est(e['label'], ESSENTIAL, 600)
            lx = min(max(x - 14, L - 14), W - w)
            if 'until' in e:  # a duration is labelled where it ends
                lx = max(X(e['until']) - w, L - 14)
            if lx > above_end + 28:
                out.append(t(lx, mid - 40, e['label'], ESSENTIAL, 600 if e.get('emphasis') else 500, color=c))
                above_end = lx + w
            else:
                out.append(t(lx, mid + 76, e['label'], ESSENTIAL, 600 if e.get('emphasis') else 500, color=c))
                below_end = lx + w
    if variant != 'r':
        for e in events:
            if 'until' not in e:
                gy = mids[e['lane']] + 18
                out.insert(0, f'<line class="guide" x1="{X(e["at"]):.1f}" x2="{X(e["at"]):.1f}" y1="{gy:.1f}" y2="{axis}" '
                              f'style="stroke:var(--rule);stroke-width:2"/>')
    out.append(f'<line x1="{L}" x2="{R}" y1="{axis}" y2="{axis}" style="stroke:var(--ink);stroke-width:3"/>')
    last = -1e9
    for v in times:
        x = X(v)
        out.append(f'<line x1="{x:.1f}" x2="{x:.1f}" y1="{axis}" y2="{axis + 12}" style="stroke:var(--ink);stroke-width:3"/>')
        label = f"{fmt(v, {})}{b['unit']}"
        w = est(label, SUPPORT)
        if x - w / 2 > last + 44:
            anchor = 'start' if x - w / 2 < 0 else 'end' if x + w / 2 > W else 'middle'
            out.append(t(x, axis + 52, label, SUPPORT, 600, anchor, 'muted'))
            last = x + w / 2
    return out
