# design-owner: rahil-design because these series use QSL 5.0.0 variations (Relay, Correspondence, Route) declared in design/series.json
"""SVG forms: line, slope, bars, swimlane. Direct labels, few gridlines, honest scales.

Label positions are estimated here; the renderer measures real glyph boxes in the browser and
fails the card if any two labels overlap or leave the figure.
"""
import math
from html import escape as esc

ESSENTIAL, SUPPORT = 46, 38


def est(text, size, weight=500):
    return len(text) * size * (0.57 if weight < 650 else 0.62)


def t(x, y, text, size=ESSENTIAL, weight=500, anchor='start', color='ink', mono=False, role=None):
    family = 'var(--mono)' if mono else 'var(--body)'  # design-lint: allow QSL font roles
    weight = 400 if mono else weight
    r = f' data-role="{role}"' if role else (' data-role="support"' if size < ESSENTIAL else '')
    return (f'<text x="{x:.1f}" y="{y:.1f}" text-anchor="{anchor}"{r} '
            f'style="font:{weight} {size}px {family};fill:var(--{color});stroke:var(--paper);stroke-width:10px;'
            f'stroke-linejoin:round;paint-order:stroke">{esc(text)}</text>')


def nice_ticks(lo, hi, n=4):
    span = hi - lo or abs(hi) or 1
    raw = span / n
    mag = 10 ** math.floor(math.log10(raw))
    step = min((m * mag for m in (1, 2, 2.5, 5, 10) if m * mag >= raw), default=10 * mag)
    start = math.floor(lo / step) * step
    ticks, v = [], start
    while v <= hi + step * 0.001:
        if v >= lo - step * 0.001:
            ticks.append(round(v, 10))
        v += step
    return ticks, step


def spread(ys, gap, lo, hi):
    """Push label y-positions apart (keeping order) so none are closer than gap."""
    order = sorted(range(len(ys)), key=lambda i: ys[i])
    out = list(ys)
    for k in range(1, len(order)):
        a, b = order[k - 1], order[k]
        if out[b] - out[a] < gap:
            out[b] = out[a] + gap
    overflow = out[order[-1]] - hi if order else 0
    if overflow > 0:
        for i in order:
            out[i] -= overflow
    return [max(lo, y) for y in out]


def line(b, W, H, fmt):
    lines = b['lines']
    ys = [p[1] for l in lines for p in l['points']] + ([b['threshold']['y']] if 'threshold' in b else [])
    xs = [p[0] for l in lines for p in l['points']]
    lo, hi = (0 if b['zero_baseline'] else min(ys)), max(ys)
    if not b['zero_baseline']:
        pad = (hi - lo) * 0.12 or 1
        lo, hi = lo - pad, hi + pad
    ticks, step = nice_ticks(lo, hi * (1.04 if b['zero_baseline'] else 1))
    lo, hi = ticks[0], max(ticks[-1], hi)
    tick_w = max(est(fmt(v, b), SUPPORT) for v in ticks)
    names_w = max(est(l['name'], ESSENTIAL, 650) for l in lines)
    L, R, T, B = tick_w + 26, W - names_w - 34, 74, H - 120
    X = lambda x: L + (x - min(xs)) / ((max(xs) - min(xs)) or 1) * (R - L)
    Y = lambda y: B - (y - lo) / ((hi - lo) or 1) * (B - T)
    out = [t(0, 40, b['y_label'], SUPPORT, 500, color='muted')]
    for v in ticks:
        out.append(f'<line x1="{L}" x2="{R}" y1="{Y(v):.1f}" y2="{Y(v):.1f}" style="stroke:var(--rule);stroke-width:2"/>')
        out.append(t(L - 16, Y(v) + 13, fmt(v, b), SUPPORT, anchor='end', color='muted'))
    xt, _ = nice_ticks(min(xs), max(xs), 4)
    for v in [x for x in xt if min(xs) <= x <= max(xs)]:
        out.append(t(X(v), B + 62, fmt(v, {'unit_prefix': b.get('x_prefix', ''), 'unit_suffix': b.get('x_suffix', '')}),
                     SUPPORT, anchor='middle', color='muted'))
    out.append(t(R, B + 108, b['x_label'], SUPPORT, anchor='end', color='muted'))
    has_emph = any('emphasis' in l for l in lines)
    emph_of = lambda i, l: l.get('emphasis', False) if has_emph else i == 0
    mark_boxes = []
    for m in b.get('marks', []):
        l = next(l for l in lines if l['name'] == m['line'])
        y = dict(map(tuple, l['points'])).get(m['x'])
        if y is None:
            raise ValueError(f"mark x={m['x']} is not a point on {m['line']}")
        px, py = X(m['x']), Y(y)
        w = est(m['label'], ESSENTIAL, 700)
        ly = py - 30 if py - 30 - 46 > T else py + 70
        lx = px + 18 if px + 18 + w <= R else px - 18 - w
        mark_boxes.append((px, py, ly, m['label'], (lx, ly - 40, lx + w, ly + 8)))
    if 'threshold' in b:
        ty = Y(b['threshold']['y'])
        out.append(f'<line x1="{L}" x2="{R}" y1="{ty:.1f}" y2="{ty:.1f}" style="stroke:var(--ink);stroke-width:4;stroke-dasharray:14 10"/>')
        label = b['threshold']['label']
        w = est(label, ESSENTIAL, 650)
        spots = [(x, y, a) for y in (ty - 16, ty + 54)
                 for x, a in ((L + 8, 'start'), ((L + R) / 2, 'middle'), (R - 8, 'end'))]
        def box(x, y, a):
            x0 = x if a == 'start' else x - w / 2 if a == 'middle' else x - w
            return (x0, y - 40, x0 + w, y + 8)
        def clash(bx):
            hits = sum(not (bx[2] < mb[0] or mb[2] < bx[0] or bx[3] < mb[1] or mb[3] < bx[1]) for *_, mb in mark_boxes)
            line_hits = 0
            for l in lines:
                pts = l['points']
                for (xa, ya), (xb, yb) in zip(pts, pts[1:]):
                    for k in range(21):
                        px_, py_ = X(xa + (xb - xa) * k / 20), Y(ya + (yb - ya) * k / 20)
                        if bx[0] - 6 <= px_ <= bx[2] + 6 and bx[1] - 6 <= py_ <= bx[3] + 6:
                            line_hits += 1
            return hits * 1000 + line_hits + (0 if T <= bx[1] and bx[3] <= B else 500)
        x, y, a = min(spots, key=lambda sp: clash(box(*sp)))
        out.append(t(x, y, label, ESSENTIAL, 650, a))
    end_y = []
    for i, l in enumerate(lines):
        emph = emph_of(i, l)
        color = 'accent' if emph else ('ink' if i % 2 == 0 else 'muted')
        pts = ' '.join(f'{X(x):.1f},{Y(y):.1f}' for x, y in l['points'])
        out.append(f'<polyline points="{pts}" style="fill:none;stroke:var(--{color});stroke-width:{8 if emph else 5};stroke-linejoin:round"/>')
        end_y.append(Y(l['points'][-1][1]))
    placed = spread(end_y, 54, T, B - 16)
    for i, l in enumerate(lines):
        color = 'accent' if emph_of(i, l) else 'ink'
        out.append(t(R + 18, placed[i] + 16, l['name'], ESSENTIAL, 700, color=color))
    for px, py, ly, label, bx in mark_boxes:
        out.append(f'<circle cx="{px:.1f}" cy="{py:.1f}" r="13" style="fill:var(--paper);stroke:var(--ink);stroke-width:6"/>')
        out.append(t(bx[0], ly, label, ESSENTIAL, 700))
    return out


def slope(b, W, H, fmt):
    lines = b['lines']
    names = b.get('x_names') or [fmt(lines[0]['points'][0][0], {}), fmt(lines[0]['points'][1][0], {})]
    ys = [p[1] for l in lines for p in l['points']]
    lo, hi = (0 if b['zero_baseline'] else min(ys)), max(ys)
    lw = max(est(fmt(p[0][1], b), ESSENTIAL, 650) for p in [l['points'] for l in lines])
    rw = max(est(f"{fmt(l['points'][1][1], b)}  {l['name']}", ESSENTIAL, 650) for l in lines)
    L, R, T, B = lw + 28, W - rw - 24, 130, H - 40
    Y = lambda y: B - (y - lo) / ((hi - lo) or 1) * (B - T)
    out = [t(L, 56, names[0], SUPPORT, 500, 'middle', 'muted', mono=True),
           t(R, 56, names[1], SUPPORT, 500, 'middle', 'muted', mono=True),
           f'<line x1="{L}" x2="{L}" y1="{T - 30}" y2="{B}" style="stroke:var(--rule);stroke-width:3"/>',
           f'<line x1="{R}" x2="{R}" y1="{T - 30}" y2="{B}" style="stroke:var(--rule);stroke-width:3"/>']
    left = spread([Y(l['points'][0][1]) for l in lines], 56, T, B)
    right = spread([Y(l['points'][1][1]) for l in lines], 56, T, B)
    has_emph = any('emphasis' in l for l in lines)
    for i, l in enumerate(lines):
        emph = l.get('emphasis', False) if has_emph else i == 0
        c = 'accent' if emph else 'ink'
        (x0, y0), (x1, y1) = l['points']
        out.append(f'<line x1="{L}" x2="{R}" y1="{Y(y0):.1f}" y2="{Y(y1):.1f}" style="stroke:var(--{c});stroke-width:{8 if emph else 5}"/>')
        for x, y in ((L, Y(y0)), (R, Y(y1))):
            out.append(f'<circle cx="{x}" cy="{y:.1f}" r="11" style="fill:var(--{c})"/>')
        out.append(t(L - 22, left[i] + 16, fmt(y0, b), ESSENTIAL, 650, 'end', c))
        out.append(t(R + 22, right[i] + 16, f"{fmt(y1, b)}  {l['name']}", ESSENTIAL, 650, 'start', c))
    return out


def bars(b, W, H, fmt):
    items = list(b['items'])
    if not b.get('ordered'):
        items.sort(key=lambda i: -i['value'])
    vals = [i['value'] for i in items] + ([b['reference']['value']] if 'reference' in b else [])
    lo = 0 if b['zero_baseline'] else min(vals) - (max(vals) - min(vals)) * 0.15
    hi = max(vals)
    val_w = max(est(fmt(i['value'], b), ESSENTIAL, 700) for i in items) * 1.12
    row = min((H - 90) / len(items), 150)
    top = max(70, (H - row * len(items)) / 2) if ('reference' in b or b.get('unit_label')) else (H - row * len(items)) / 2
    if b.get('unit_label'):
        out_unit = t(0, top - 30, b['unit_label'], SUPPORT, 500, color='muted')
    L, R = 0, W - val_w - 40
    X = lambda v: L + (v - lo) / ((hi - lo) or 1) * (R - L)
    out = [out_unit] if b.get('unit_label') else []
    inline = row < 118
    if inline:
        lab_w = min(max(est(i['label'], ESSENTIAL, 600) for i in items), W * 0.46)
        L = lab_w + 24
        X = lambda v: L + (v - lo) / ((hi - lo) or 1) * (R - L)
    for k, it in enumerate(items):
        y = top + k * row
        c = 'accent' if it.get('emphasis') else 'ink'
        if inline:
            out.append(t(0, y + row / 2 + 16, it['label'], ESSENTIAL, 600, color=c))
            by = y + row / 2 - 21
        else:
            out.append(t(L, y + 50, it['label'], ESSENTIAL, 600, color=c))
            by = y + 70
        if b['zero_baseline']:
            out.append(f'<rect x="{L}" y="{by:.1f}" width="{max(X(it["value"]) - L, 12):.1f}" height="42" style="fill:var(--{c if it.get("emphasis") else "muted"})"/>')
        else:
            out.append(f'<line x1="{L}" x2="{R}" y1="{by + 21:.1f}" y2="{by + 21:.1f}" style="stroke:var(--rule);stroke-width:3"/>')
            out.append(f'<circle cx="{X(it["value"]):.1f}" cy="{by + 21:.1f}" r="17" style="fill:var(--{c})"/>')
        out.append(t(X(it['value']) + 18, by + 37, fmt(it['value'], b), ESSENTIAL, 700, color=c))
    if 'reference' in b:
        rx = X(b['reference']['value'])
        out.append(f'<line x1="{rx:.1f}" x2="{rx:.1f}" y1="{top - 8}" y2="{H}" style="stroke:var(--ink);stroke-width:4;stroke-dasharray:12 9"/>')
        anchor = 'end' if rx > W * 0.6 else 'start'
        out.append(t(rx + (-12 if anchor == 'end' else 12), 44, b['reference']['label'], SUPPORT, 600, anchor))
    return out


def swimlane(b, W, H, fmt):
    lanes, events = b['lanes'], b['events']
    times = sorted({e['at'] for e in events} | {e['until'] for e in events if 'until' in e})
    t0, t1 = times[0], times[-1]
    name_w = max(est(l, ESSENTIAL, 750) for l in lanes)
    L, R = name_w + 40, W - 30
    X = lambda v: L + (v - t0) / ((t1 - t0) or 1) * (R - L)
    axis = H - 70
    lane_h = (axis - 20) / len(lanes)
    out = []
    for i, lane in enumerate(lanes):
        y0 = 10 + i * lane_h
        mid = y0 + max(lane_h * 0.45, 70)
        out.append(t(0, mid + 16, lane, ESSENTIAL, 750))
        out.append(f'<line x1="{L}" x2="{R}" y1="{mid}" y2="{mid}" style="stroke:var(--rule);stroke-width:4"/>')
        rows_end = [-1e9, -1e9]
        for e in sorted((e for e in events if e['lane'] == lane), key=lambda e: e['at']):
            c = 'accent' if e.get('emphasis') else 'ink'
            x = X(e['at'])
            if 'until' in e:
                out.append(f'<rect x="{x:.1f}" y="{mid - 18}" width="{X(e["until"]) - x:.1f}" height="36" style="fill:var(--{c})"/>')
            else:
                out.append(f'<rect x="{x - 15:.1f}" y="{mid - 15}" width="30" height="30" transform="rotate(45 {x:.1f} {mid})" style="fill:var(--{c})"/>')
            w = est(e['label'], ESSENTIAL, 600)
            lx = min(max(x - 10, L - 10), W - w)
            r = 0 if lx > rows_end[0] + 24 else 1
            rows_end[r] = lx + w
            out.append(t(lx, mid + 76 if r == 0 else mid - 34, e['label'], ESSENTIAL, 600, color=c))
    out.append(f'<line x1="{L}" x2="{R}" y1="{axis}" y2="{axis}" style="stroke:var(--ink);stroke-width:4"/>')
    last = -1e9
    for v in times:
        x = X(v)
        out.append(f'<line x1="{x:.1f}" x2="{x:.1f}" y1="{axis}" y2="{axis + 14}" style="stroke:var(--ink);stroke-width:4"/>')
        label = f"{fmt(v, {})}{b['unit']}"
        w = est(label, SUPPORT)
        if x - w / 2 > last + 16:
            anchor = 'start' if x - w / 2 < 0 else 'end' if x + w / 2 > W else 'middle'
            out.append(t(x, axis + 56, label, SUPPORT, 500, anchor, 'muted', mono=True))
            last = x + w / 2
    return out


def wrap(parts, W, H):
    return (f'<svg class="chart" data-chart viewBox="0 0 {W} {H}" width="{W}" height="{H}" '
            f'xmlns="http://www.w3.org/2000/svg" aria-hidden="true">{"".join(parts)}</svg>')
