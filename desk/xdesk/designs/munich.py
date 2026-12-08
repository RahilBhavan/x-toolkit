"""Munich: each lane card is an Otl Aicher Munich-72 poster for a dark 2026 X feed.

design-owner: X desk lane cards, Rahil's Nov 25, 2026 override of Proofline for these cards.
design-owner: rahil-design because Rahil overrode Proofline per lane for these cards on Nov 25, 2026 (voice and provenance rules still apply).
design-lint: allow approved lane override

System:
  palette = eight flat Aicher-like colours, no red and no black: off-white, silver, sky, blue, navy, grass green,
            orange, violet. No field is off-white or navy-dark enough to vanish: every field keeps at least 1.4:1
            against both a black and a white feed.
  rule    = a lane owns a home hue (btc orange, rwa sky, ai green) that is in every one of its cards; the post number
            picks the pair: PAIRS[lane][n % 4] = (field, figure, second). Consecutive posts never repeat a pair,
            and no two lanes share one. Ink (text) is navy or off-white, whichever contrasts more with its ground.
  poster  = full-bleed field, one geometric data shape at huge scale, one huge number, small meta.
            squares: two squares whose areas are the amounts (tower against a pebble).
            step:    then and now as two zero-based blocks; the added part is the step.
            disc:    one disc = 100%; wedges at their true angle.
            towers:  ranked zero-based towers; the subject in the second colour.
            whole:   the card's width is 100%; the field is split at the true share.
            days:    one tower per day, zero-based; the days that matter in the figure colour.
Type: Archivo only (wdth axis: 62% for numbers, 100% for words). Spec key: munich.{kind, big, lead, post, ...}.
"""
import math

OFF, SILVER, SKY, BLUE, NAVY = '#F5F2EA', '#BFC4C8', '#5AAEE6', '#1F55A6', '#16275C'  # design-lint: allow approved lane override
GREEN, ORANGE, VIOLET = '#2E9E52', '#F08C1E', '#6E4FA6'  # design-lint: allow approved lane override
PAIRS = {  # lane: [(field, figure, second)] indexed by post number % 4
    'btc': [(ORANGE, NAVY, OFF), (SILVER, ORANGE, NAVY), (BLUE, ORANGE, OFF), (NAVY, ORANGE, SKY)],
    'rwa': [(SKY, BLUE, OFF), (GREEN, SKY, NAVY), (NAVY, SKY, OFF), (BLUE, SKY, OFF)],
    'ai': [(VIOLET, GREEN, OFF), (GREEN, NAVY, OFF), (SKY, GREEN, NAVY), (SILVER, GREEN, VIOLET)],
}
LANE = {'btc': 'Bitcoin treasuries', 'rwa': 'Tokenized Treasuries', 'ai': 'AI engineering'}
M, MEAS, BASE = 72, 1056, 1300


def _lum(h):
    c = [int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    c = [x / 12.92 if x <= .04045 else ((x + .055) / 1.055) ** 2.4 for x in c]
    return .2126 * c[0] + .7152 * c[1] + .0722 * c[2]


def contrast(a, b):
    x, y = sorted((_lum(a), _lum(b)), reverse=True)
    return (x + .05) / (y + .05)


def ink(ground):
    return NAVY if contrast(ground, NAVY) >= contrast(ground, OFF) else OFF


def _css(f, field):
    return f"""@font-face{{font-family:Archivo;src:url('file://{f}/Archivo-VF.ttf');font-weight:100 900;font-stretch:62% 125%}}
.card{{background:{field};color:{ink(field)};font-family:Archivo;font-variant-numeric:lining-nums tabular-nums}}
.a{{position:absolute;white-space:nowrap}}
.meta{{font:500 34px/1 Archivo}}
.big{{font-weight:800;font-stretch:62%;letter-spacing:-.02em;line-height:1}}
.cap{{font:600 56px/1.04 Archivo;letter-spacing:-.01em;white-space:normal}}
.lab{{font:600 40px/1.05 Archivo}}
.src{{position:absolute;left:{M}px;bottom:52px;font:400 34px/1.2 Archivo;font-stretch:88%;white-space:normal;text-wrap:balance}}"""


def _box(x, y, w, h, c, inner=''):
    return f'<div style="position:absolute;left:{x:.1f}px;top:{y:.1f}px;width:{w:.1f}px;height:{h:.1f}px;background:{c}">{inner}</div>'


def _t(x, y, text, cls, style='', right=False):
    pos = f'right:{1200 - x}px' if right else f'left:{x}px'
    return f'<p class="a {cls}" style="{pos};top:{y:.0f}px;{style}">{text}</p>'


def _big(x, gtop, n, e, color, tag='h1'):
    """Huge number placed by its glyph top (Archivo 800 at wdth 62%: cap top .134em, baseline .834em below the box
    top; the measured text box runs from -.044em to 1.044em). Returns (html, glyph_bottom, box_bottom)."""
    P = n['big_px']
    T = gtop - .134 * P
    html = f'<{tag} class="a big" style="left:{x}px;top:{T:.0f}px;font-size:{P}px;color:{color}">{e(n["big"])}</{tag}>'
    return html, T + .834 * P, T + 1.044 * P


def _squares(s, n, e, P):
    """Areas are the amounts: big square = the larger amount, small square side = big side * sqrt(ratio).
    The huge number sits inside the big square, in ink, like a numeral on a Munich venue sign."""
    field, fig, sec = P
    a, b = s['rows'][:2]
    S, base = n.get('side', 680), n.get('base', BASE)
    s2 = S * math.sqrt(b['value'] / a['value'])
    top = base - S
    big, _, _ = _big(M + 28, top + 44, n, e, ink(fig))
    x2 = M + S + 40
    out = [_t(M, top - 100 - 2 * 1.04 * 76, e(n['lead']), 'cap', f'font-size:76px;width:{MEAS}px;color:{ink(field)}'),
           _box(M, top, S, S, fig), big,
           _t(M + 32, base - 76, e(a['display']), 'lab', f'color:{ink(fig)}'),
           _box(x2, base - s2, s2, s2, sec),
           _t(x2, base - s2 - 24 - 2 * 1.05 * 40, e(n['post']) + '<br>' + e(b['display']), 'lab', f'color:{ink(field)}')]
    return out


def _step(s, n, e, P):
    """Then and now as two zero-based blocks on one scale; the part 'now' adds over 'then' is the step."""
    field, fig, sec = P
    a, b = s['rows'][:2]
    Hm, w, gap = n.get('height', 740), 500, 56
    ha = Hm * a['value'] / b['value']
    x2 = M + w + gap
    big, _, bb = _big(M - 6, 162, n, e, fig)
    out = [big, _t(M, bb + 6, e(n['post']), 'cap', f'color:{ink(field)}'),
           _box(M, BASE - ha, w, ha, fig), _box(x2, BASE - ha, w, ha, fig), _box(x2, BASE - Hm, w, Hm - ha, sec)]
    for x, r in ((M, a), (x2, b)):
        out.append(_t(x + 32, BASE - 130, e(r['short']) + '<br>' + e(r['display']), 'lab', f'color:{ink(fig)}'))
    return out


def _wedge(cx, cy, r, a0, a1, fill, stroke=''):
    p = lambda a: (cx + r * math.sin(math.radians(a)), cy - r * math.cos(math.radians(a)))
    (x0, y0), (x1, y1) = p(a0), p(a1)
    big = 1 if a1 - a0 > 180 else 0
    st = f' stroke="{stroke}" stroke-width="8" stroke-linejoin="round"' if stroke else ''
    return f'<path d="M{cx},{cy} L{x0:.1f},{y0:.1f} A{r},{r} 0 {big} 1 {x1:.1f},{y1:.1f} Z" fill="{fill}"{st}/>'


def _disc(s, n, e, P):
    """One disc = 100% of the market; the subject's wedge from 12 o'clock at its true angle, the runner-up outlined."""
    field, fig, sec = P
    a, b = s['rows'][:2]
    r = n.get('r', 360)
    cx, cy = 1200 - M - r, BASE - r
    a1 = 360 * a['value'] / 100
    b1 = a1 + 360 * b['value'] / 100
    svg = (f'<svg width="1200" height="1500" style="position:absolute;left:0;top:0">'
           f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{sec}"/>{_wedge(cx, cy, r, 0, a1, fig)}'
           f'{_wedge(cx, cy, r - 4, a1, b1, "none", NAVY if fig != NAVY else BLUE)}</svg>')
    big, _, bb = _big(M - 6, n.get('gtop', 248), n, e, fig)
    out = [svg, _t(M, 130, e(n['lead']), 'cap', f'width:{MEAS}px;color:{ink(field)}'), big,
           _t(cx + 60, cy - r + 110, e(a['short']), 'lab', f'color:{ink(fig)}'),
           _t(cx + 120, cy + 70, e(b['short']) + '<br>' + e(b['display']), 'lab', f'color:{ink(sec)}')]
    return out


def _towers(s, n, e, P):
    """Ranked funds as zero-based towers on one scale; the subject (and the huge number) in the second colour."""
    field, fig, sec = P
    rows = s['rows'][:4]
    Hm, gap = n.get('height', 640), 32
    w = (MEAS - gap * (len(rows) - 1)) / len(rows)
    top = max(r['value'] for r in rows)
    big, _, _ = _big(M - 6, n.get('gtop', 250), n, e, sec)
    out = [_t(M, 130, e(n['lead']), 'cap', f'color:{ink(field)}'), big]
    for i, r in enumerate(rows):
        h = Hm * r['value'] / top
        x = M + i * (w + gap)
        c = sec if r.get('highlight') else fig
        out.append(_box(x, BASE - h, w, h, c))
        out.append(_t(x + 24, BASE - 66, e(r['short']), 'lab', f'color:{ink(c)}'))
        if not r.get('highlight'):
            out.append(_t(x + 24, BASE - h + 24, e(r['display']), 'lab', f'color:{ink(c)}'))
    return out


def _whole(s, n, e, P):
    """The card's full width is 100%: the field is split at the true share."""
    field, fig, sec = P
    r = next(x for x in s['rows'] if x.get('highlight'))
    cut = 1200 * r['value'] / 100
    big, _, bb = _big(M - 6, n.get('gtop', 340), n, e, ink(field))
    out = [_box(cut, 0, 1200 - cut, 1500, fig),
           f'<p class="a lab" style="left:{cut + 40:.0f}px;top:{n.get("rest_y", 760)}px;writing-mode:vertical-rl;'
           f'color:{ink(fig)}">{e(n["rest"])}</p>',
           big, _t(M, bb + 6, e(n['post']), 'cap', f'width:{cut - M - 60:.0f}px;color:{ink(field)}')]
    return out


def _days(s, n, e, P):
    """One zero-based tower per calendar day; the days that matter in the figure colour, the rest in the second."""
    field, fig, sec = P
    days, hot = n['days'], set(n['hot'])
    gap = 8
    w = (MEAS - gap * (len(days) - 1)) / len(days)
    Hm = n.get('height', 580)
    top = max(days)
    big, gb, _ = _big(M - 6, 190, n, e, fig)
    px = n.get('post_x', 500)
    out = [big, f'<p class="a cap" style="left:{px}px;bottom:{1500 - gb:.0f}px;width:{1200 - M - px}px;color:{ink(field)}">'
           f'{e(n["post"])}</p>', _box(M, BASE, MEAS, 6, sec)]
    for i, v in enumerate(days):
        x = M + i * (w + gap)
        if v:
            h = Hm * v / top
            out.append(_box(x, BASE - h, w, h, fig if i in hot else sec))
            if i in hot:
                out.append(_t(x + w / 2, BASE - h - 52, str(v), 'lab', f'transform:translateX(-50%);color:{ink(field)}'))
    out.append(_t(M, BASE + 24, e(n['start']), 'lab', f'font-weight:500;color:{ink(field)}'))
    out.append(_t(1200 - M, BASE + 24, e(n['end']), 'lab', f'font-weight:500;color:{ink(field)}', right=True))
    return out


KINDS = {'squares': _squares, 'step': _step, 'disc': _disc, 'towers': _towers, 'whole': _whole, 'days': _days}


def pair(lane, bank_id):
    return PAIRS[lane][int(bank_id.split('-')[1]) % 4]


def design(s, ctx):
    e, f, lane = ctx['esc'], ctx['fonts'], ctx['lane']
    n = s['munich']
    P = pair(lane, s['bank'])
    field = P[0]
    body = KINDS[n['kind']](s, n, e, P)
    tx = ink(field)
    name_x = 1200 - M if n['kind'] != 'whole' else int(1200 * next(r['value'] for r in s['rows'] if r.get('highlight')) / 100) - 48
    head = (f'<div data-meta><p class="a meta" style="left:{M}px;top:56px;color:{tx}">{e(LANE[lane])}</p>'
            f'<p class="a meta" style="right:{1200 - name_x}px;top:56px;color:{tx}">Rahil Bhavan</p></div>')
    src_w = MEAS if n['kind'] != 'whole' else name_x - M
    html = head + ''.join(body) + f'<p class="src" style="width:{src_w}px;color:{tx}">{e(s["source"])}</p>'
    return {'css': _css(f, field), 'html': html, 'lines': 0}
