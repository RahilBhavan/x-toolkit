"""Green-Bar Printout, iteration 5: the evidence is the image, printed on buff tractor-feed paper.

design-owner: X desk lane cards, Rahil's Nov 25, 2026 override of Proofline for these cards.
design-owner: rahil-design because voice, provenance and review stay rahil-design's; the look is the lane override.
design-lint: allow approved lane override

Iteration 5 of ai_b (iteration 4 plus: labels placed on the spread, both red dates, taller chart, darker strips). The sheet is buff continuous-form stock with green-bar bands, dark enough to hold an edge in a
white feed (paper luminance about 0.64, 1.5:1 against white) and sprocket strips in a darker grey-green.
One monospace, Martian Mono. Hero: the spec headline starts with lockup.big, printed huge; the rest follows, with the
final punctuation kerned onto the last word (a mono period otherwise sits a full cell away).
Every data mark is one unit at line-printer pitch (cells taller than wide, gaps that survive a 310 px feed):
- scale 'share': one 10 x 10 character grid per measure, exactly 100 cells, filled bottom-up row by row to the share;
  red only for the highlighted row; a measure label ("Opus share of") names what the cells count.
- scale 'whole' with b4.days: a calendar strip, one column per day in date order, one tick per item stacked from the
  baseline; the highlighted rows' days are red towers, every other day is an ink stub or an empty axis slot.
Spec keys read: headline, lockup{big, hl}, rows (label, value, display, highlight), scale, source,
b4{measure} (share), b4{days, axis[{day, label}], rest} (whole).
"""

PAPER, BAND, INK, HOT = '#D9D2B7', '#C6CFAF', '#1D231E', '#BF2F1B'  # design-lint: allow approved lane override
MUTE, EMPTY, STRIP, HOLE = '#3F473E', '#BFB79A', '#7F8C78', '#1D231E'  # design-lint: allow approved lane override
BH = 52        # green-bar band = one print line (share cards use 60: taller cells, grid fills the sheet)
X0, XW = 84, 1052


def _tail(text, e):
    """Escape text and bind a trailing period/colon to its word (mono punctuation sits mid-cell)."""
    if text and text[-1] in '.:':
        return f'{e(text[:-1])}<span class="pt">{e(text[-1])}</span>'
    return e(text)


def _share(s, e, bh):
    rows, gap = s['rows'], 64
    gw = (XW - gap * (len(rows) - 1)) / len(rows)
    px, py = gw / 10, bh                      # 10 cpi x 6 lpi cell aspect, roughly
    cw, ch = px - 10, py - 14
    cols = []
    for r in rows:
        hi, v = r.get('highlight'), r['value']
        fill = HOT if hi else INK
        cells = []
        for k in range(100):                   # k = 0 is bottom-left; fill bottom-up, row by row
            row, col = divmod(k, 10)
            y = (9 - row) * py + 6
            cells.append(f'<rect x="{col * px + 5:.1f}" y="{y}" width="{cw:.1f}" height="{ch}" '
                         f'fill="{fill if k < v else EMPTY}"/>')
        svg = f'<svg width="{gw:.1f}" height="{py * 10}" style="display:block">{"".join(cells)}</svg>'
        cols.append(f'<div class="gcol" style="width:{gw:.1f}px"><p class="glab">{e(r["label"])}</p>{svg}'
                    f'<p class="gval{" hl" if hi else ""}">{e(r["display"])}</p></div>')
    m = s.get('b4', {}).get('measure', '')
    return (f'<div class="chart share">{f"<p class=meas>{e(m)}</p>" if m else ""}'
            f'<div class="grids">{"".join(cols)}</div></div>')


def _days(s, e):
    b = s['b4']
    days = [int(d) for d in b['days']]
    assert sum(days) == sum(r['value'] for r in s['rows']), 'b4.days must sum to the rows total'
    hl = {r['value'] for r in s['rows'] if r.get('highlight')}
    n, top = len(days), max(days)
    pc, pt = XW / n, 50                        # column pitch, tick pitch
    tw, th = pc - 12, pt - 15
    H = top * pt
    marks, labs = [], []
    for i, d in enumerate(days):
        x, hi = i * pc, d in hl and d >= min(hl)
        for k in range(d):
            marks.append(f'<rect x="{x + 6:.1f}" y="{H - (k + 1) * pt + 15}" width="{tw:.1f}" height="{th}" '
                         f'fill="{HOT if hi else INK}"/>')
        marks.append(f'<rect x="{x + 6:.1f}" y="{H + 10}" width="{tw:.1f}" height="6" fill="{MUTE}"/>')
        if hi:
            ty = H - d * pt - 8
            side = 'r' if i + 1 < n and days[i + 1] > d else 'l'
            pos = (f'right:{XW - x - 6:.0f}px' if side == 'r' and i else f'left:{x + 4:.0f}px')
            if side == 'r':
                pos, ty = f'right:{XW - x + 30:.0f}px', H - d * pt + 15
            labs.append(f'<span class="tc{" up" if side == "l" else ""}" style="{pos};top:{ty:.0f}px">'
                        f'{e(str(d))}</span>')
    svg = f'<svg width="{XW}" height="{H + 16}" style="display:block;overflow:visible">{"".join(marks)}</svg>'
    # the spread label sits over the widest run of low days between the towers (Nov 1 to Nov 8 here), clear of red
    hi_i = [i for i, d in enumerate(days) if d in hl]
    lo, hi_ = hi_i[0] + 1, hi_i[1] - 1
    mid = [i for i in range(lo, hi_ + 1)]
    start = mid[len(mid) * 2 // 5]
    peak = max(days[i] for i in mid if i >= start)
    rest = (f'<span class="rest" style="left:{start * pc + 6:.0f}px;top:{H - peak * pt - 120:.0f}px">{e(b["rest"])}</span>'
            if b.get('rest') else '')
    axl = ''.join(f'<span class="ax{" hl" if days[a["day"]] in hl else ""}" style="left:{a["day"] * pc + 6:.0f}px">'
                  f'{e(a["label"])}</span>' for a in b.get('axis', []))
    return (f'<div class="chart days" style="height:{H + 16}px">{svg}{"".join(labs)}{rest}</div><div class="axis">{axl}</div>')


def design(s, ctx):
    e, f = ctx['esc'], ctx['fonts']
    lk = s.get('lockup', {})
    big = lk.get('big', '')
    rest = s['headline'][len(big):].strip() if big and s['headline'].startswith(big) else s['headline']
    whole = s.get('scale') == 'whole'
    bh = BH if whole else 60
    chart = _days(s, e) if whole and s.get('b4', {}).get('days') else _share(s, e, bh)
    holes = f'radial-gradient(circle at 26px {bh // 2}px,{HOLE} 0 10px,transparent 11px)'
    mm = f'file://{f}/MartianMono-VF.ttf'
    css = f"""
@font-face{{font-family:MM;src:url('{mm}');font-weight:100 800;font-stretch:75% 112.5%}} /* design-lint: allow approved lane override */
.card{{background:repeating-linear-gradient(180deg,{BAND} 0 {bh}px,{PAPER} {bh}px {bh*2}px);color:{INK};font-family:MM; /* design-lint: allow approved lane override */
  padding:0 64px 0 {X0}px;display:flex;flex-direction:column}}
.feed{{position:absolute;top:0;bottom:0;width:54px;background:{STRIP};background-image:{holes};background-size:54px {bh}px}}
.feed.l{{left:0}} .feed.r{{right:0;background-position:2px 0}}
.hdr{{position:relative;display:flex;justify-content:space-between;align-items:center;height:{bh}px;margin-top:{bh}px;
  font-weight:700;font-size:34px;line-height:1;font-stretch:75%;letter-spacing:.06em;text-transform:uppercase}}
.hdr .nm{{color:{MUTE}}}
.lock{{display:flex;align-items:flex-end;gap:30px;margin-top:{bh // 2}px}}
.big{{font-weight:800;font-size:{'250' if whole else '300'}px;line-height:.78;font-stretch:112.5%;letter-spacing:-16px;margin-left:-10px;white-space:nowrap;
  color:{HOT if lk.get('hl') else INK}}}
h1{{font-weight:800;font-size:54px;line-height:1.08;font-stretch:75%;letter-spacing:-1.5px;word-spacing:-.32em;text-wrap:balance;max-width:{'600' if whole else '560'}px;padding-bottom:4px}}
.pt{{margin-left:-.17em}}
.body{{margin:auto 0}}
.meas{{font-weight:700;font-size:36px;line-height:1;font-stretch:75%;letter-spacing:.06em;text-transform:uppercase;word-spacing:-.3em;color:{MUTE};
  margin-bottom:10px}}
.grids{{display:flex;justify-content:space-between;align-items:flex-end}}
.glab{{font-weight:700;font-size:40px;line-height:1.05;font-stretch:75%;word-spacing:-.3em;margin-bottom:14px}}
.gval{{font-weight:800;font-size:76px;line-height:1;font-stretch:87.5%;letter-spacing:-3px;margin-top:16px}}
.chart.days{{position:relative;width:{XW}px}}
.tc{{position:absolute;font-weight:800;font-size:76px;line-height:1;font-stretch:87.5%;letter-spacing:-3px;color:{HOT};white-space:nowrap}}
.tc.up{{transform:translateY(-100%)}}
.rest{{position:absolute;font-weight:700;font-size:40px;line-height:1.1;font-stretch:75%;word-spacing:-.3em;white-space:nowrap}}
.axis{{position:relative;height:36px;margin-top:14px;font-weight:700;font-size:36px;line-height:1;font-stretch:75%;word-spacing:-.3em}}
.ax{{position:absolute;top:0;white-space:nowrap}}
.hl{{color:{HOT}}}
.foot{{margin:{'44px' if whole else 'auto'} 0 40px;font-weight:400;font-size:34px;line-height:1.25;font-stretch:75%;word-spacing:-.25em;color:{MUTE};padding-top:14px}}
"""
    html = (f'<i class="feed l"></i><i class="feed r"></i>'
            f'<div class="hdr"><span>AI engineering</span><span class="nm">Rahil Bhavan</span></div>'
            f'<div class="lock" data-overlap="numeral box"><span class="big">{e(big)}</span><h1>{_tail(rest, e)}</h1></div>'
            f'<div class="body"{" style=" + chr(39) + "margin:auto 0 0" + chr(39) if whole else " style=" + chr(39) + f"position:absolute;left:{X0}px;top:{10 * bh - 102}px;width:{XW}px" + chr(39)}>{chart}</div><p class="foot" data-meta="source">{e(s["source"])}</p>')
    return {'css': css, 'html': html, 'lines': 3}
