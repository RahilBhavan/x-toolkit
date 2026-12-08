"""Du Bois data portraits, 2026: each card is one strange but exact form on warm paper, in flat 1900 colour.

design-owner: X desk lane cards, Rahil's Nov 25, 2026 override of Proofline for these cards.
design-owner: rahil-design because voice, provenance and review stay rahil-design's; the look is the lane override.
design-lint: allow approved lane override

After the Atlanta University plates for the 1900 Paris Exposition (bars that curl when they run out of room, rings,
squares cut into triangles), drawn with exact geometry instead of watercolour: no paper texture, no aged edges.
Paper (luminance .66: 1.47:1 against a white feed, 14:1 against a black one).
Lane = dominant colour pair, and the lead colour swaps between a lane's posts so consecutive cards differ:
  bitcoin crimson + gold (btc-001 crimson leads, btc-004 gold leads), tokenized Treasuries royal blue + green
  (rwa-008 blue leads, rwa-003 green leads), AI black + pink (ai-037 black leads, ai-040 pink leads).
One family, Archivo at its narrowest width, set in capitals (the plates' hand-lettered condensed gothic).
Forms, all true to the numbers:
  spiral  : two bars on one scale; the long one runs out of card and coils, its centreline keeps its true length.
  squares : a whole as a square, the earlier amount as a square nested in its corner; areas exact, the L is the gain.
  sqpie   : shares as triangles from a square's centre; each part's perimeter run (and so its area) is its share.
  fan     : ranked amounts as blades from one pivot, length = amount; an arc marks the highlighted blade's reach.
  rings   : one ring per measure, the dark arc = the share, clockwise from twelve.
  strip   : one long bent strip whose length is the total count, cut into day segments in date order.
Spec keys read: rows, source, dubois.{kind, title, labels{}, ...} (see each form).
"""
import math

PAPER = '#E3D3B8'     # design-lint: allow approved lane override
INK = '#17120E'       # design-lint: allow approved lane override
CRIMSON = '#D41F3A'   # design-lint: allow approved lane override
GOLD = '#F2B320'      # design-lint: allow approved lane override
BLUE = '#2443B0'      # design-lint: allow approved lane override
GREEN = '#2E7D46'     # design-lint: allow approved lane override
BROWN = '#6B4226'     # design-lint: allow approved lane override
PINK = '#F4A3B4'      # design-lint: allow approved lane override
CREAM = '#FBF3E2'     # design-lint: allow approved lane override
M, MEAS = 72, 1056
LANE = {'btc': 'Bitcoin treasuries', 'rwa': 'Tokenized Treasuries', 'ai': 'AI engineering'}


def _css(f):
    return f"""@font-face{{font-family:Archivo;src:url('file://{f}/Archivo-VF.ttf');font-weight:100 900;font-stretch:62% 125%}}  /* design-lint: allow approved lane override */
.card{{background:{PAPER};color:{INK};font-family:Archivo;font-stretch:62%;text-transform:uppercase;
  font-variant-numeric:lining-nums tabular-nums}}
.a{{position:absolute;white-space:nowrap;line-height:1}}
.meta{{position:absolute;top:44px;left:{M}px;width:{MEAS}px;display:flex;justify-content:space-between;
  font:500 34px/1 Archivo;font-stretch:62%;letter-spacing:.14em}}
h1{{position:absolute;left:{M}px;width:{MEAS}px;text-align:center;font-weight:700;letter-spacing:.015em;line-height:.98}}
.src{{position:absolute;left:{M}px;width:{MEAS}px;bottom:46px;font:400 34px/1.15 Archivo;font-stretch:62%;
  letter-spacing:.06em;text-transform:none;text-align:center}}
.l{{font-weight:600;letter-spacing:.03em}}
svg{{position:absolute;left:0;top:0}}"""


# ---- geometry: a path of straight runs and circular arcs, with exact length and point lookup ----
class Path:
    def __init__(self, x, y):
        self.x, self.y, self.segs, self.d = x, y, [], f'M{x:.2f},{y:.2f}'

    def line(self, x, y):
        self.segs.append(('L', (self.x, self.y), (x, y), math.hypot(x - self.x, y - self.y)))
        self.d += f' L{x:.2f},{y:.2f}'
        self.x, self.y = x, y
        return self

    def arc(self, cx, cy, r, a0, sweep):
        """Arc about (cx, cy) from angle a0 (radians, screen coords: y down) through `sweep` (+ = clockwise)."""
        self.segs.append(('A', (cx, cy, r, a0, sweep), None, abs(sweep) * r))
        n = max(1, math.ceil(abs(sweep) / math.pi - 1e-9))
        for k in range(1, n + 1):
            a = a0 + sweep * k / n
            x, y = cx + r * math.cos(a), cy + r * math.sin(a)
            self.d += f' A{r:.2f},{r:.2f} 0 0 {1 if sweep > 0 else 0} {x:.2f},{y:.2f}'
        self.x, self.y = cx + r * math.cos(a0 + sweep), cy + r * math.sin(a0 + sweep)
        return self

    @property
    def length(self):
        return sum(s[3] for s in self.segs)

    def at(self, s):
        """(x, y, kind, segment index) at distance s along the path."""
        for i, (k, a, b, ln) in enumerate(self.segs):
            if s <= ln or i == len(self.segs) - 1:
                t = s / ln if ln else 0
                if k == 'L':
                    return a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, k, i
                cx, cy, r, a0, sw = a
                return cx + r * math.cos(a0 + sw * t), cy + r * math.sin(a0 + sw * t), k, i
            s -= ln


def _svg(body):
    return f'<svg width="1200" height="1500" viewBox="0 0 1200 1500">{body}</svg>'


def _t(x, y, text, size, cls='l', color=INK, anchor='l', style=''):
    """Absolutely placed text. anchor l/c/r: x is the left edge, centre or right edge; y is the top of the line box."""
    if anchor == 'c':
        pos = f'left:{x - 500:.0f}px;width:1000px;text-align:center'
    elif anchor == 'r':
        pos = f'right:{1200 - x:.0f}px'
    else:
        pos = f'left:{x:.0f}px'
    return f'<p class="a {cls}" style="{pos};top:{y:.0f}px;font-size:{size}px;color:{color};{style}">{text}</p>'


HL = {'crimson': CRIMSON, 'blue': BLUE, 'green': GREEN, 'ink': INK}


def _h1(e, text, top, px, hl=None, align='center'):
    """Title in capitals; '|' breaks a line, *word* takes the card's lead colour."""
    def run(x):
        parts = x.split('*')
        return ''.join(f'<span style="color:{HL.get(hl, INK)}">{e(t)}</span>' if i % 2 else e(t) for i, t in enumerate(parts))
    return f'<h1 style="top:{top}px;font-size:{px}px;text-align:{align}">{"<br>".join(run(x) for x in text.split("|"))}</h1>'


# ---- forms ----
def _spiral(s, n, e):
    """Two bars on one scale. The short one is a stub; the long one runs right, then coils inward (clockwise)."""
    big, small = sorted(s['rows'][:2], key=lambda r: -r['value'])
    sw, gap, R0 = n.get('sw', 80), n.get('gap', 20), n.get('r0', 260)
    d = (sw + gap) / 2
    stub = n.get('stub', 760)
    total = stub * big['value'] / small['value']
    yg = n.get('yg', 430)
    yc = yg + sw + 30
    xe = 1128 - R0 - sw / 2
    p = Path(M, yc).line(xe, yc)
    left, cx, cy, r, a0 = total - (xe - M), xe, yc + R0, R0, -math.pi / 2
    while left > 1e-6:
        sweep = min(math.pi, left / r)
        p.arc(cx, cy, r, a0, sweep)
        left -= sweep * r
        ex, ey = p.x, p.y                       # two-centre spiral: next centre sits d closer along the radius
        cx, cy = ex + (cx - ex) * (r - d) / r, ey + (cy - ey) * (r - d) / r
        a0 += math.pi
        r -= d
    assert abs(p.length - total) < .5, (p.length, total)
    body = (f'<rect x="{M}" y="{yg - sw / 2}" width="{stub:.2f}" height="{sw}" fill="{GOLD}"/>'
            f'<path d="{p.d}" fill="none" stroke="{CRIMSON}" stroke-width="{sw}" stroke-linecap="butt"/>')
    L = n['labels']
    out = [_svg(body), _h1(e, n['title'], n.get('title_top', 132), n.get('title_px', 92), n.get('hl'), n.get('align', 'center')),
           _t(M + 24, yg - 22, e(L['small']), 46, color=INK),
           _t(M + 24, yc - 22, e(L['big']), 46, color=CREAM)]
    if n.get('hero'):
        out.append(_t(M, 640, e(n['hero']), 330, 'l', CRIMSON, style='font-weight:800;letter-spacing:-.02em'))
    if n.get('note'):
        out.append(_t(M, 1000, e(n['note']), 44, color=INK, style='white-space:normal;width:330px;line-height:1.08'))
    return out


def _squares(s, n, e):
    """Whole = outer square; earlier amount = square in the bottom-left corner; area exact, the L is the gain."""
    a, b = s['rows'][:2]
    B = n.get('side', 900)
    A = B * math.sqrt(a['value'] / b['value'])
    x0, y1 = (1200 - B) / 2, 1338
    y0 = y1 - B
    body = (f'<rect x="{x0}" y="{y0}" width="{B}" height="{B}" fill="{CRIMSON}"/>'
            f'<rect x="{x0}" y="{y1 - A:.2f}" width="{A:.2f}" height="{A:.2f}" fill="{GOLD}"/>'
            f'<path d="M{x0},{y0 - 34} v-26 M{x0},{y0 - 47} H{x0 + B} M{x0 + B},{y0 - 34} v-26" stroke="{INK}" stroke-width="5" fill="none"/>')
    L = n['labels']
    out = [_svg(body), _h1(e, n['title'], n.get('title_top', 128), n.get('title_px', 96), n.get('hl'), n.get('align', 'center')),
           _t(x0 + B, y0 - 47 - 62, e(L['whole']), 50, anchor='r', style='background:' + PAPER + ';padding-left:18px'),
           _t(x0 + 36, y1 - A + 34, e(L['then']), 50),
           _t(x0 + 30, y1 - A + 112, e(L['then_n']), n.get('then_px', 200), style='font-weight:800;letter-spacing:-.01em'),
           _t(x0 + B - 22, y0 + (B - A) / 2 - 26, e(L['gain']), 52, anchor='r', color=CREAM)]
    return out


def _sqpie(s, n, e):
    """Shares of a whole as wedges from a square's centre to runs of its perimeter, clockwise from the top-left
    corner. Every side is the same distance from the centre, so each wedge's area is exactly its perimeter share."""
    rows = list(s['rows'][:4])
    rest = 100 - sum(r['value'] for r in rows)
    parts = [(r['short'], r['value'], r['display']) for r in rows] + [(n['labels']['rest_name'], rest, n['labels']['rest'])]
    S = 860
    x0, y0 = (1200 - S) / 2, 440
    cx, cy = x0 + S / 2, y0 + S / 2

    def pt(u):  # u in [0, 4): distance along perimeter in side lengths, clockwise from top-left
        u %= 4
        k, f = int(u), u - int(u)
        return [(x0 + f * S, y0), (x0 + S, y0 + f * S), (x0 + S - f * S, y0 + S), (x0, y0 + S - f * S)][k]

    cols = n.get('colors', [BLUE, GREEN, GOLD, PINK, BROWN])
    body, u, out, mids = '', 0.0, [], []
    for (name, v, disp), c in zip(parts, cols):
        du = 4 * v / 100
        pts = [(cx, cy), pt(u)] + [pt(k) for k in range(math.floor(u) + 1, math.ceil(u + du - 1e-9))] + [pt(u + du)]
        body += f'<polygon points="{" ".join(f"{x:.2f},{y:.2f}" for x, y in pts)}" fill="{c}"/>'
        mids.append((u, du))
        u += du
    pu = 4 * rows[0]['prior'] / 100
    px, py = pt(pu)
    body += f'<line x1="{cx}" y1="{cy}" x2="{px:.2f}" y2="{py:.2f}" stroke="{CREAM}" stroke-width="6" stroke-dasharray="18 12"/>'
    body += f'<line x1="{px:.2f}" y1="{py - 46:.2f}" x2="{px:.2f}" y2="{py:.2f}" stroke="{INK}" stroke-width="5"/>'
    out.append(_svg(body))
    out.append(_h1(e, n['title'], n.get('title_top', 128), n.get('title_px', 100), n.get('hl'), n.get('align', 'center')))
    P = n['labels']['place']
    for (name, v, disp), c, (lx, ly, anc) in zip(parts, cols, P):
        ink = CREAM if c in (BLUE, GREEN, BROWN, INK) else INK
        out.append(_t(x0 + lx * S, y0 + ly * S, e(name), 44, color=ink, anchor=anc))
        out.append(_t(x0 + lx * S, y0 + ly * S + 50, e(disp), 64, color=ink, anchor=anc, style='font-weight:800'))
    out.append(_t(px, py - 46 - 50, e(n['labels']['prior']), 40, anchor='c'))
    return out


def _fan(s, n, e):
    """Ranked amounts as blades from one pivot; blade length (from the pivot centre) = amount, zero at the pivot."""
    rows = s['rows'][:4]
    ox, oy, Lmax, bw = 600, 1320, n.get('lmax', 860), 116
    angs = n.get('angles', [-36, -12, 12, 36])
    mx = max(r['value'] for r in rows)
    hi = next(r for r in rows if r.get('highlight'))
    body, out = '', []
    rh = Lmax * hi['value'] / mx
    body += (f'<path d="M{ox - rh:.2f},{oy} A{rh:.2f},{rh:.2f} 0 0 1 {ox + rh:.2f},{oy}" fill="none" '
             f'stroke="{GOLD}" stroke-width="10"/>')
    cols = n.get('colors', [BLUE, BLUE, BLUE, GREEN])
    tips = []
    for r, a, c in zip(rows, angs, cols):
        L = Lmax * r['value'] / mx
        body += (f'<rect x="{-bw / 2}" y="{-L:.2f}" width="{bw}" height="{L:.2f}" fill="{c}" '
                 f'transform="translate({ox},{oy}) rotate({a})"/>')
        t = math.radians(a)
        tips.append((ox + L * math.sin(t), oy - L * math.cos(t), r))
    body += f'<circle cx="{ox}" cy="{oy}" r="58" fill="{INK}"/>'
    out.append(_svg(body))
    out.append(_h1(e, n['title'], n.get('title_top', 128), n.get('title_px', 100), n.get('hl'), n.get('align', 'center')))
    for (x, y, r), a in zip(tips, angs):
        hl = r.get('highlight')
        dx = 52 * math.sin(math.radians(a))
        anc = 'c'
        xx = min(max(x + dx, M + 150), 1128 - 150)
        nm = n.get('names', {}).get(r['short'], r['short'].upper())
        out.append(_t(xx, y - 150, e(nm), 48, anchor=anc, style='text-transform:none', color=GREEN if hl else INK))  # design-lint: allow approved lane override
        out.append(_t(xx, y - 100, e(r['display']), 60, anchor=anc, color=GREEN if hl else INK, style='font-weight:800'))  # design-lint: allow approved lane override
    return out


def _rings(s, n, e):
    """One ring per measure, innermost first; the dark arc is the share, clockwise from twelve o'clock."""
    rows = s['rows'][:3]
    cx, cy, w, gap = 600, n.get('cy', 850), n.get('w', 104), 12
    r_in = n.get('r_in', 150)
    body, out = '', []
    for i, r in enumerate(rows):
        rc = r_in + i * (w + gap) + w / 2
        f = r['value'] / 100
        a0, a1 = -math.pi / 2, -math.pi / 2 + 2 * math.pi * f
        x0, y0 = cx, cy - rc
        x1, y1 = cx + rc * math.cos(a1), cy + rc * math.sin(a1)
        body += f'<circle cx="{cx}" cy="{cy}" r="{rc}" fill="none" stroke="{PINK}" stroke-width="{w}"/>'
        body += (f'<path d="M{x0},{y0} A{rc},{rc} 0 {1 if f > .5 else 0} 1 {x1:.2f},{y1:.2f}" fill="none" '
                 f'stroke="{INK}" stroke-width="{w}"/>')
    body += f'<line x1="{cx}" y1="{cy - r_in + 6}" x2="{cx}" y2="{cy - r_in - 3 * (w + gap) - 30}" stroke="{CRIMSON}" stroke-width="6"/>'
    out.append(_svg(body))
    out.append(_h1(e, n['title'], n.get('title_top', 128), n.get('title_px', 96), n.get('hl'), n.get('align', 'center')))
    for i, r in enumerate(rows):
        rc = r_in + i * (w + gap) + w / 2
        nm = n['labels'][r['label']].split('|')
        top = cy - rc - (len(nm) * 38) / 2 + 4
        out.append(f'<p class="a l" style="right:{1200 - cx + 22}px;top:{top:.0f}px;font-size:36px;line-height:38px;'
                   f'text-align:right">{"<br>".join(e(x) for x in nm)}</p>')
        out.append(_t(cx + 22, cy - rc - 27, e(r['display']), 56, color=CREAM, style='font-weight:800'))
    return out


def _strip(s, n, e):
    """One strip whose length is the whole count, bent into rows; each day is a segment as long as its count."""
    days = n['days']
    total = sum(v for _, v in days)
    sw, rho, rows = n.get('sw', 116), n.get('rho', 78), n.get('rows', 5)
    y0 = n.get('y0', 640)
    xl, xr = M + rho + sw / 2, 1128 - rho - sw / 2
    p = Path(M, y0).line(xr, y0)
    y = y0
    for k in range(1, rows):
        right = k % 2 == 1
        cxx = xr if right else xl
        p.arc(cxx, y + rho, rho, -math.pi / 2 if right else math.pi * 1.5, math.pi if right else -math.pi)
        y += 2 * rho
        p.line(xl if right else xr, y)
    u = p.length / total
    body, out, pos = '', [], 0.0
    hot = set(n['hot'])
    seps = ''
    alt = 0
    for day, v in days:
        if day in hot:
            c = PINK
        else:
            c, alt = (INK if alt % 2 == 0 else BROWN), alt + 1
        body += (f'<path d="{p.d}" fill="none" stroke="{c}" stroke-width="{sw}" pathLength="{total}" '
                 f'stroke-dasharray="{v} {total + 1}" stroke-dashoffset="{-pos}"/>')
        if day in hot:
            # label on the longest straight stretch of this segment
            best, s0 = None, pos * u
            for st in range(int(s0) + 40, int((pos + v) * u) - 40, 8):
                x, yy, k, i = p.at(st)
                if k == 'L':
                    best = best or []
                    best.append((st, x, yy, i))
            if best:
                i0 = max({b[3] for b in best}, key=lambda i: sum(1 for b in best if b[3] == i))
                pick = [b for b in best if b[3] == i0]
                st, x, yy, _ = pick[len(pick) // 2]
                out.append(_t(x, yy - 28, e(n['labels'][day]), 56, anchor='c', style='font-weight:800'))
        pos += v
        if pos < total:
            x, yy, k, i = p.at(pos * u)
            if k == 'L':
                a, b = p.segs[i][1], p.segs[i][2]
                tx, ty = (b[0] - a[0]) / p.segs[i][3], (b[1] - a[1]) / p.segs[i][3]
            else:
                cx_, cy_ = p.segs[i][1][:2]
                tx, ty = -(yy - cy_), (x - cx_)
                m = math.hypot(tx, ty); tx, ty = tx / m, ty / m
            h = sw / 2 + 1
            seps += (f'<line x1="{x - ty * h:.2f}" y1="{yy + tx * h:.2f}" x2="{x + ty * h:.2f}" y2="{yy - tx * h:.2f}" '
                     f'stroke="{PAPER}" stroke-width="7"/>')
    out.insert(0, _svg(body + seps))
    out.append(_h1(e, n['title'], n.get('title_top', 128), n.get('title_px', 96), n.get('hl'), n.get('align', 'center')))
    if n.get('note'):
        out.append(_t(600, n.get('note_y', 1270), e(n['note']), 44, anchor='c'))
    return out


KINDS = {'spiral': _spiral, 'squares': _squares, 'sqpie': _sqpie, 'fan': _fan, 'rings': _rings, 'strip': _strip}


def design(s, ctx):
    e, f = ctx['esc'], ctx['fonts']
    n = s['dubois']
    body = KINDS[n['kind']](s, n, e)
    html = (f'<div class="meta" data-meta><span>{e(LANE.get(ctx["lane"], ctx["lane"]))}</span><span>Rahil Bhavan</span></div>'
            + ''.join(body) + f'<p class="src" style="text-align:{n.get("align", "center")}">{e(s["source"])}</p>')
    return {'css': _css(f), 'html': html, 'lines': n.get('lines', 2)}
