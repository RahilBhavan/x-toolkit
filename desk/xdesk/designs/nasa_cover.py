"""Cover (NASA Graphics Standards Manual, 1976): each card is a publication cover with one idea at enormous scale.

design-owner: X desk lane cards, Rahil's Nov 25, 2026 override of Proofline for these cards.
design-owner: rahil-design because voice, provenance and review stay rahil-design's; the look is the lane override.
design-lint: allow approved lane override

The one big thing is the data itself: columns that stand on the card's bottom edge (zero) and run up to, and off,
the top edge. Every height is value * scale from the bottom edge, so what the eye compares is the data; the tallest
column touches the top edge (the scale top), and on a share card the top edge is 100%.
Everything else is small and quiet and hangs from a 12-column grid (64 px margins, 24 px gutter): a black signage bar
bleeding off the top edge carries the lane index and Rahil's name; a tiny title block (headline in Inter Medium,
source in Inter Light) sits top-left. All text is HTML, so every word is measured by the renderer's checks.
Lanes share one grid, one type family, one colour system; a lane is told apart by its index and its field:
01 Bitcoin treasuries on a pale warm gray (red data; red sits on a light neutral, as the manual asks),
02 Tokenization on warm gray (white = the subject, black = the rest; no red on a mid value),
03 AI engineering on red (white = the subject, black = the rest).
Forms (spec key nasa_cover.form): pair, cut, stack, columns, days.
Spec keys read: headline, source, rows[label|short, value, display, highlight, prior], nasa_cover.{form, headline,
tw, scale, labels, prior_label, days, day_labels, cut_label, top_label}.
"""

RED, GRAY, PALE, BLACK, WHITE = '#E03C31', '#8B887F', '#D4D1C8', '#111111', '#FFFFFF'  # design-lint: allow NASA lane override
W, H, M, G = 1200, 1500, 64, 24
COL = (W - 2 * M - 11 * G) / 12                                   # 67.33 px grid column
LANE = {'btc': ('01', 'Bitcoin treasuries', PALE, RED, RED, BLACK),      # index, name, field, hi, lo, text
        'rwa': ('02', 'Tokenization', GRAY, WHITE, BLACK, BLACK),
        'ai': ('03', 'AI engineering', RED, WHITE, BLACK, BLACK)}


def gx(n):
    """Left edge of grid column n (0-based)."""
    return M + n * (COL + G)


def ink(fill):
    """Text colour on a fill: black on white, white on anything darker."""
    return BLACK if fill == WHITE else WHITE


def label(e, x, y, v, k, colour, align='left', w=None, big=False):
    wid = f'width:{w:.0f}px;' if w else ''
    side = f'left:{x:.0f}px;' if align == 'left' else f'right:{W - x:.0f}px;text-align:right;'
    return (f'<div class="lab{" big" if big else ""}" style="{side}{wid}top:{y:.0f}px;color:{colour}">'
            f'<span class="v">{e(v)}</span><span class="k">{e(k)}</span></div>')


def rect(x, y, w, h, fill, extra=''):
    return f'<rect x="{x:.2f}" y="{y:.2f}" width="{w:.2f}" height="{h:.2f}" fill="{fill}" {extra}/>'


def design(s, ctx):
    e, f, lane = ctx['esc'], ctx['fonts'], ctx['lane']
    idx, lname, field, hi, lo, tx = LANE[lane]
    c = s.get('nasa_cover', {})
    form, rows = c.get('form', 'columns'), s['rows']
    svg, labs = [], []
    pad = 28                                                       # label inset inside a column

    if form == 'pair':          # two equal-width columns; the smaller bleeds left, the larger runs edge to edge
        a, b = sorted(rows, key=lambda r: r['value'])
        k = H / b['value']
        xb, wcol = gx(6) - G / 2, W - (gx(6) - G / 2)
        ha = a['value'] * k
        svg += [rect(0, H - ha, xb - G, ha, lo), rect(xb, 0, wcol, H, hi)]
        labs += [label(e, M, H - ha + pad, a['display'], a.get('short', a['label']), ink(lo)),
                 label(e, xb + pad + 8, 120, b['display'], b.get('short', b['label']), ink(hi), big=True)]

    elif form == 'cut':         # one tower = the later value; a white cut marks the earlier value's height
        a, b = rows                                                # earlier, later
        k = H / b['value']
        x0 = gx(6) - G / 2
        ycut = H - a['value'] * k
        svg += [rect(x0, 0, W - x0, H, hi), rect(x0, ycut - 4, W - x0, 8, field)]
        labs += [label(e, x0 + pad + 8, 120, c.get('top_value', b['display']), c.get('top_label', b.get('short', b['label'])), ink(hi), big=True),
                 label(e, x0 + pad + 8, ycut + 32, c.get('cut_value', a['display']), c.get('cut_label', a.get('short', a['label'])), ink(hi))]

    elif form == 'stack':       # one tower = the whole (100%); segments top-down, the subject first
        x0 = gx(6) - G / 2
        y = 0
        rest = 100 - sum(r['value'] for r in rows)
        segs = [(r['value'], r['display'], r.get('short', r['label']), hi if r.get('highlight') else lo, r) for r in rows]
        segs.append((rest, c['rest_display'], c['rest_label'], None, {}))
        for v, disp, name, fill, r in segs:
            h = H * v / 100
            if fill:
                svg.append(rect(x0, y + (3 if y else 0), W - x0, h - (3 if y else 0) - 3, fill))
                colour = ink(fill)
            else:                                                  # everyone else: the field, outlined
                svg.append(rect(x0 + 3, y + 3, W - x0, h - 3 + 10, 'none', f'stroke="{BLACK}" stroke-width="6"'))
                colour = tx
            labs.append(label(e, x0 + pad + 8, y + (52 if y == 0 else 22), disp, name, colour, big=bool(r.get('highlight'))))
            if r.get('prior'):                                     # where the subject's share ended 30 days ago
                yp = y + H * r['prior'] / 100
                svg.append(f'<line x1="{x0:.1f}" y1="{yp:.1f}" x2="{W}" y2="{yp:.1f}" stroke="{BLACK}" stroke-width="5" stroke-dasharray="18 12"/>')
                labs.append(f'<div class="note" style="right:{M}px;top:{yp + 14:.0f}px;color:{BLACK}">{e(c["prior_label"])}</div>')
            y += h

    elif form == 'columns':     # n equal columns, ascending left to right, the tallest bleeds off the top edge
        order = sorted(rows, key=lambda r: r['value'])
        n = len(order)
        top = 100 if c.get('scale') == 'share' else order[-1]['value']
        k = H / top
        wcol = (W - G * (n - 1)) / n
        for i, r in enumerate(order):
            x, h = i * (wcol + G), r['value'] * k
            fill = hi if r.get('highlight') else lo
            svg.append(rect(x, H - h, wcol, h, fill))
            lx = max(x + pad, M)
            labs.append(label(e, lx, max(H - h, 0) + (120 if h >= H - 1 else pad), r['display'],
                            r.get('short', r['label']), ink(fill), big=bool(r.get('highlight')) and c.get('big', True)))

    elif form == 'days':        # one column per day; the subject days in white; the tallest touches the top edge
        days = [int(d) for d in c['days']]
        n = len(days)
        gap, x0 = 8, c.get('x0', 0)                               # x0: the first day hangs from a grid line
        wcol = (W - x0 - gap * (n - 1)) / n
        k = H / max(days)
        his = {d['day'] for d in c['day_labels']}
        for i, d in enumerate(days):
            if d:
                svg.append(rect(x0 + i * (wcol + gap), H - d * k, wcol, d * k, hi if i in his else lo))
        for d in c['day_labels']:
            i = d['day']
            x, ytop = x0 + i * (wcol + gap), H - days[i] * k
            y = d.get('y', ytop)
            if d.get('side') == 'left':
                labs.append(label(e, x - 18, y, d['v'], d['k'], tx, align='right'))
            else:
                labs.append(label(e, x + wcol + 18, y, d['v'], d['k'], tx))

    tw = c.get('tw', gx(6) - G - M)
    left = gx(c.get('col', 0))
    bar = (f'<div class="bar" data-meta style="left:{left:.0f}px"><span class="ix">{e(idx)}</span><span>{e(lname)}</span>'
           f'<span class="me">Rahil Bhavan</span></div>')
    title = (f'<div class="tb" style="left:{left:.0f}px;width:{tw:.0f}px;color:{tx}"><h1>{e(c.get("headline", s["headline"]))}</h1>'
             f'<p class="src" data-meta>{e(s["source"])}</p></div>')
    svg = f'<svg class="art" width="{W}" height="{H}" viewBox="0 0 {W} {H}">{"".join(svg)}</svg>'
    css = f"""@font-face{{font-family:Inter;src:url('file://{f}/Inter-VF.ttf');font-weight:100 900}} /* design-lint: allow NASA lane override */
.card{{background:{field};font-family:Inter;font-feature-settings:'tnum' 1,'ss01' 0}} /* design-lint: allow NASA lane override */
.art{{position:absolute;inset:0}}
.bar{{position:absolute;left:{M}px;top:0;height:112px;padding:0 28px 22px;display:flex;align-items:flex-end;gap:22px;
  background:{BLACK};color:{WHITE};font:500 34px/1 Inter;letter-spacing:-.005em}} /* design-lint: allow NASA lane override */
.bar .me{{font-weight:300;margin-left:26px}}
.tb{{position:absolute;left:{M}px;top:164px}}
h1{{font:500 58px/1.04 Inter;letter-spacing:-.022em;text-wrap:balance}} /* design-lint: allow NASA lane override */
.src{{font:300 34px/1.22 Inter;margin-top:26px;letter-spacing:-.005em}} /* design-lint: allow NASA lane override */
.lab{{position:absolute;display:flex;flex-direction:column;gap:10px}} .lab.big{{gap:20px}}
.lab .v{{font:500 60px/1 Inter;letter-spacing:-.025em;white-space:nowrap}} /* design-lint: allow NASA lane override */
.lab.big .v{{font-size:96px;letter-spacing:-.035em}}
.lab .k{{font:300 34px/1.15 Inter;white-space:nowrap}} /* design-lint: allow NASA lane override */
.note{{position:absolute;font:300 34px/1.15 Inter;white-space:nowrap}} /* design-lint: allow NASA lane override */
"""
    return {'css': css, 'html': svg + bar + title + ''.join(labs), 'lines': 3}
