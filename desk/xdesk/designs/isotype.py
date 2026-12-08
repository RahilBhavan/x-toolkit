"""Isotype: every card counts its number in symbols built from squares, discs and pills, after Neurath and Arntz.

design-owner: X desk lane cards, Rahil's Nov 25, 2026 override of Proofline for these cards.
design-owner: rahil-design because Rahil overrode Proofline per lane for these cards on Nov 25, 2026 (voice and provenance rules still apply).
design-lint: allow approved lane override

System:
  unit    = one symbol is one fixed quantity, declared once on the card ("each block = $25M"). A symbol is cut only
            where the take's number ends mid-symbol (Isotype's own rule); symbols never vary in size within a card.
  shape   = the arrangement is the picture: a tower against a stub, a coin stack with a new crown, a share square,
            three rising levels, three spikes over a flat floor. Where no unit divides the take cleanly (rwa-003)
            the card uses areas instead (nested squares after Albers, each area true to the fund).
  colour  = a full-bleed flat field and flat symbol colours from one 8-colour palette, one colour per category.
            Each lane owns two fields (bitcoin: saffron / vermilion; tokenized Treasuries: ultramarine / sky;
            AI: pink / green); the post number picks the field and rotates the symbol colours, so neighbouring
            cards in a grid never repeat a combination. Every field is 2.0:1 or more against white and against black.
  type    = Jost (the Futura that Isotype was set in), two weights; numerals at poster scale, labels small.
Spec keys read: rows, source, bank, isotype.{kind, top, big, sub, unit, labels, names, inner, then}.
"""
import math, re

CREAM, INK = '#F7EEDB', '#17140F'  # design-lint: allow approved lane override
VERM, SAFF, ULTRA, SKY, GREEN, PINK = '#E5432A', '#F2A900', '#2B44C8', '#79BEEA', '#1C9A5B', '#F59BBE'  # design-lint: allow approved lane override
LANE = {'btc': ('Bitcoin treasuries', (SAFF, VERM)), 'rwa': ('Tokenized Treasuries', (ULTRA, SKY)),
        'ai': ('AI engineering', (PINK, GREEN))}
# Partner colours per field, tested side by side (Albers): category i takes partners[(i + k) % len], k = post rotation.
# The first partner is the field's loudest pair and always marks the card's subject; the rest rotate per post.
PARTNERS = {VERM: [CREAM, INK, SAFF, ULTRA], SAFF: [INK, VERM, CREAM, ULTRA], ULTRA: [SAFF, CREAM, VERM, SKY, PINK],
            SKY: [VERM, ULTRA, CREAM, SAFF, INK], GREEN: [INK, CREAM, PINK, SAFF], PINK: [INK, ULTRA, CREAM, VERM, GREEN]}
DARK = {ULTRA, INK, GREEN, VERM}
M = 72


def _on(c):
    return CREAM if c in (ULTRA, INK) else INK


def _box(x, y, w, h, c, r=0, extra=''):
    rad = f';border-radius:{r}px' if r else ''
    return (f'<div style="position:absolute;left:{x:.1f}px;top:{y:.1f}px;width:{w:.1f}px;height:{h:.1f}px;'
            f'background:{c}{rad}{extra}"></div>')


def _t(x, base, text, px, wt=500, c=None, right=False, extra=''):
    """Text placed by its baseline. Jost: ascent 1.07, descent .375, caps .7 em; with line-height 1 the line top sits
    .8475 em above the baseline, and the measured box runs from base - 1.07 px to base + .375 px."""
    pos = f'right:{1200 - x:.0f}px;text-align:right' if right else f'left:{x:.0f}px'
    col = f';color:{c}' if c else ''
    return (f'<p class="a" style="{pos};top:{base - .8475 * px:.1f}px;font-size:{px}px;font-weight:{wt}{col};{extra}">{text}</p>')


def _big(x, base, text, px, c=None, tag='h1', right=False):
    return _t(x, base, text, px, 700, c, right, 'letter-spacing:-.04em').replace('<p ', f'<{tag} ', 1).replace('</p>', f'</{tag}>')


def _sym(x, y, sz, c, shape, frac=1.0, horiz=True):
    """One symbol; frac < 1 cuts it (left part kept when horiz, bottom part kept otherwise)."""
    r = sz / 2 if shape == 'disc' else 0
    if frac >= 1:
        return _box(x, y, sz, sz, c, r)
    if horiz:
        return (f'<div style="position:absolute;left:{x:.1f}px;top:{y:.1f}px;width:{sz * frac:.2f}px;height:{sz}px;'
                f'overflow:hidden">{_box(0, 0, sz, sz, c, r)}</div>')
    h = sz * frac
    return (f'<div style="position:absolute;left:{x:.1f}px;top:{y + sz - h:.1f}px;width:{sz}px;height:{h:.2f}px;'
            f'overflow:hidden">{_box(0, h - sz, sz, sz, c, r)}</div>')


def _pile(x, base, n, cols, sz, gap, c, shape):
    """n symbols stacked bottom-up in rows of `cols`, the last row filled from the left; returns (html, top_y)."""
    out, p = [], sz + gap
    full = int(n)
    for i in range(math.ceil(n)):
        row, col = divmod(i, cols)
        out.append(_sym(x + col * p, base - (row + 1) * p + gap, sz, c, shape, min(1, n - i)))
    return ''.join(out), base - math.ceil(n / cols) * p + gap


TOP = 160   # baseline of the small top line (its box: 117-175); nothing else may start above 176


# ---------- btc-001: two piles of $25M blocks ----------
def _towers(s, n, e, col, txt):
    a, b = s['rows'][:2]
    unit = n['unit_value']
    sz, gap, cols, base = 66, 10, 5, 1318
    w = cols * (sz + gap) - gap
    ha, _ = _pile(M, base, a['value'] / unit, cols, sz, gap, col[0], 'block')
    xb = M + w + 64
    hb, yb = _pile(xb, base, b['value'] / unit, cols, sz, gap, col[1], 'disc')
    lab = n['labels']
    hi = col[0] if col[0] not in (CREAM,) and col[0] != txt else None
    return [ha, hb, _t(M, TOP, e(n['top']), 40),
            _big(xb - 12, 561, e(n['big']), 360),
            _t(xb, 745, e(lab[0]), 44), _t(xb, 873, e(a['display']), 104, 700, hi),
            _t(xb, yb - 34, f'{e(lab[1])}', 44), _t(xb + 170, yb - 34, e(b['display']), 60, 700),
            _box(xb + w + 40, base - 130, 40, 40, col[0]), _box(xb + w + 92, base - 130, 40, 40, col[1], 20),
            _t(xb + w + 40, base - 20, e(n['unit']), 40)]


def _coin(x, y, w, th, keep, lo, c_lo, c_hi):
    """One coin seen edge-on (a pill). lo = share of it (from the bottom) in the 'held before' colour;
    keep < 1 cuts the coin at the true total, keeping its bottom part."""
    h = th * keep
    inner = (_box(0, th - th * lo, w, th * lo, c_lo) if lo > 0 else '') + (_box(0, 0, w, th - th * lo, c_hi) if lo < 1 else '')
    pill = (f'<div style="position:absolute;left:0;top:{h - th:.2f}px;width:{w}px;height:{th}px;border-radius:{th / 2}px;'
            f'overflow:hidden">{inner}</div>')
    return (f'<div style="position:absolute;left:{x}px;top:{y + th - h:.2f}px;width:{w}px;height:{h:.2f}px;overflow:hidden">'
            f'{pill}</div>')


# ---------- btc-004: a coin stack; the coins added since the first date in the second colour ----------
def _stack(s, n, e, col, txt):
    a, b = s['rows'][:2]
    unit = n['unit_value']
    th, gap, w, base, x = 92, 12, 540, 1318, M
    p = th + gap
    tot, seam = b['value'] / unit, a['value'] / unit
    out = []
    for i in range(math.ceil(tot)):
        out.append(_coin(x, base - (i + 1) * p + gap, w, th, min(1, tot - i), max(0.0, min(1.0, seam - i)), col[1], col[0]))
    # value -> y: whole coins advance p, the cut coin advances its share of th
    ylev = lambda v: base - (int(v) * p + (v - int(v)) * th)
    ytop, yseam = ylev(tot), ylev(seam)
    xr, lab = x + w + 40, n['labels']
    return out + [_big(M - 8, 344, e(n['big']), 228),
                  _box(x + w + 8, ytop - 3, 24, 6, txt), _box(x + w + 8, yseam - 3, 24, 6, txt),
                  _t(xr, ytop + 44, e(lab[1]), 40), _t(xr, ytop + 144, e(b['display']), 72, 700),
                  _t(xr, yseam + 44, e(lab[0]), 40), _t(xr, yseam + 144, e(a['display']), 72, 700),
                  _t(xr, 960, e(n['sub']), 44, extra='width:470px;white-space:normal;line-height:1.15'),
                  _box(xr, base - 116, 120, 40, col[0], 20), _box(xr + 132, base - 116, 120, 40, col[1], 20),
                  _t(xr, base - 20, e(n['unit']), 40)]


# ---------- rwa-008: 100 share blocks, filled row by row ----------
def _shares(s, n, e, col, txt):
    rows = s['rows'][:4]
    names = n['names']
    sz, gap, x0, y0 = 74, 8, M, 392
    p = sz + gap
    parts = [(r['value'], col[i], names[i], r['display']) for i, r in enumerate(rows)]
    parts.append((100 - sum(r['value'] for r in rows), INK, n['rest'], n['rest_display']))
    out, start = [], 0.0
    for v, c, _, _ in parts:
        end = start + v
        for i in range(int(start), math.ceil(end - 1e-9)):
            row, cc = divmod(i, 10)
            a0, a1 = max(start, i) - i, min(end, i + 1) - i
            out.append(f'<div style="position:absolute;left:{x0 + cc * p + a0 * sz:.2f}px;top:{y0 + row * p}px;'
                       f'width:{(a1 - a0) * sz:.2f}px;height:{sz}px;background:{c}"></div>')
        start = end
    xr = x0 + 10 * p - gap + 32
    rowpos = n.get('label_rows', [None, 2, 4, 6, 8])
    for k, (v, c, nm, disp) in enumerate(parts):
        if not k: continue
        y = y0 + rowpos[k] * p
        out += [_box(xr, y + 4, 30, 30, c), _t(xr + 44, y + 30, e(nm), 36), _t(xr, y + 84, e(disp), 36, 700)]
    a = rows[0]
    out += [_t(M, TOP, e(n['top']), 40),
            _big(M - 4, 300, f'{e(names[0])} {e(a["display"])}', 116, col[0]),
            _box(xr, y0 + 10 * p - gap - 34, 30, 30, col[0]), _t(xr + 44, y0 + 10 * p - gap - 4, e(n['unit']), 36)]
    return out


# ---------- rwa-003: four nested squares (no clean unit: areas true to each fund) ----------
def _albers(s, n, e, col, txt):
    rows = s['rows'][:4]
    big = max(r['value'] for r in rows)
    S, base, cx = 1020, 1330, 600
    sides = [S * math.sqrt(r['value'] / big) for r in rows]
    others = iter(col[1:])
    col = [col[0] if r.get('highlight') else next(others) for r in rows]
    out = [_box(cx - sd / 2, base - sd, sd, sd, col[i]) for i, sd in enumerate(sides)]
    for i, (r, sd) in enumerate(zip(rows[:-1], sides[:-1])):
        band = sd - sides[i + 1]
        px = 36 if band > 60 else 34
        out.append(_t(cx - sd / 2 + 24, base - sd + band / 2 + .35 * px, f'{e(r.get("short"))}  {e(r["display"])}', px, 600, _on(col[i])))
    sd, r, c = sides[-1], rows[-1], col[3]
    x, top = cx - sd / 2 + 48, base - sd
    inner = n['inner']
    return out + [_t(M, TOP, e(n['top']), 40),
                  _big(x - 10, top + 290, e(inner[0]), 250, _on(c)),
                  _t(x, top + 500, e(inner[1]), 110, 500, _on(c)),
                  _t(x, top + 660, e(r['display']), 110, 700, _on(c)),
                  _t(cx + sd / 2 - 40, base - 40, e(n['unit']), 36, 500, _on(c), right=True)]


# ---------- ai-037: three towers of 100 cells, Opus's cells filled from the bottom ----------
def _levels(s, n, e, col, txt):
    rows = s['rows'][:3]
    sz, gap, cols, base = 40, 6, 5, 1274
    p = sz + gap
    w = cols * p - gap
    step = (1056 - 3 * w) / 2
    out = [_t(M, TOP, e(n['top']), 40), _box(1128 - 236, TOP - 30, 30, 30, col[0]), _t(1128 - 192, TOP, e(n['unit']), 40)]
    for k, r in enumerate(rows):
        x = M + k * (w + step)
        for i in range(100):
            row, cc = divmod(i, cols)
            out.append(_box(x + cc * p, base - (row + 1) * p + gap, sz, sz, col[0] if i < r['value'] else col[1]))
        out.append(_t(x, base + 50, e(n['labels'][k]), 38))
        out.append(_big(x - 6, 304, e(r['display']), 110 if r.get('highlight') else 96))
    return out


# ---------- ai-040: one disc per merged PR, stacked by day ----------
def _spikes(s, n, e, col, txt):
    days = n['days']                                   # one count per calendar day, in order
    sz, vgap, base = 40, 8, 1290
    pitch = (1056 - sz) / (len(days) - 1)
    hot = set(n['hot'])
    out = []
    for d, cnt in enumerate(days):
        x = M + d * pitch
        out.append(_box(x, base + 16, sz, 8, txt))      # day tick: zero days show only this
        for i in range(cnt):
            out.append(_box(x, base - (i + 1) * (sz + vgap) + vgap, sz, sz, col[0] if d in hot else col[1], sz / 2))
    lab = n['labels']
    top0 = base - days[0] * (sz + vgap) + vgap
    right = sorted(hot - {0})
    xh = M + right[-1] * pitch + sz
    toph = base - max(days[d] for d in right) * (sz + vgap) + vgap
    return out + [_t(M, TOP, e(n['top']), 40),
                  _box(1128 - 176, TOP - 32, 34, 34, col[1], 17), _t(1128 - 128, TOP, e(n['unit']), 40),
                  _t(M, top0 - 22, e(lab[0]), 40, 700), _t(xh, toph - 22, e(lab[1]), 40, 700, right=True),
                  _big(250, 625, e(n['big']), 420, col[0]),
                  _t(262, 843, e(n['sub']), 56)]


KINDS = {'towers': _towers, 'stack': _stack, 'shares': _shares, 'albers': _albers, 'levels': _levels, 'spikes': _spikes}


def palette(lane, bank):
    num = int(re.sub(r'\D', '', bank) or 0)
    field = LANE[lane][1][num % 2]
    lead, rest = PARTNERS[field][0], PARTNERS[field][1:]
    k = (num // 2) % len(rest)
    return field, [lead] + rest[k:] + rest[:k]


def design(s, ctx):
    e, f = ctx['esc'], ctx['fonts']
    n = s['isotype']
    lane = ctx['lane']
    field, col = palette(lane, s.get('bank', ''))
    if n.get('order'):                                 # a card may fix which partners it uses, in which order
        col = [col[i] for i in n['order']]
    txt = _on(field) if field in (ULTRA,) else INK
    css = f"""@font-face{{font-family:Jost;src:url('file://{f}/Jost-VF.ttf');font-weight:100 900}} /* design-lint: allow approved lane override */
.card{{background:{field};color:{txt};font-family:Jost;font-variant-numeric:lining-nums tabular-nums}} /* design-lint: allow approved lane override */
.a{{position:absolute;white-space:nowrap;line-height:1}}
.big{{font-weight:700;line-height:.9;letter-spacing:-.04em}}
.meta{{position:absolute;left:{M}px;right:{M}px;top:44px;display:flex;justify-content:space-between;font:500 34px/1 Jost}} /* design-lint: allow approved lane override */
.src{{position:absolute;left:{M}px;width:1056px;bottom:56px;font:400 34px/1.15 Jost;white-space:normal}} /* design-lint: allow approved lane override */"""
    name = LANE[lane][0]
    body = KINDS[n['kind']](s, n, e, col, txt)
    html = (f'<div class="meta" data-meta><span>{e(name)}</span><span>Rahil Bhavan</span></div>'
            + ''.join(body) + f'<p class="src">{e(s["source"])}</p>')
    return {'css': css, 'html': html, 'lines': 0}
