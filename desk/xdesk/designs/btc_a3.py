"""Facade (r3): the 8-K numbers as soot columns on a stone front.

design-owner: X desk lane cards, Rahil's Nov 25, 2026 override of Proofline for these cards.

Monumental finance, read literally. Each amount is a column standing on one stepped base (the zero line). The WHOLE
column silhouette, capital and base moulding included, is drawn to scale from the base, so what the eye compares is
the data; the capital and moulding are identical fixed-size details inside that height. Field is a mid-value stone
so the card keeps an edge in both dark and light feeds; the base runs into a soot band that carries the meta and
source. Comparison takes: one huge column against one small one. Growth takes: two columns side by side, the part of
the later column above the earlier one's height (a dashed line) set in bone and labelled "added".
Type: Gloock caps for headline and values, Hanken Grotesk for labels, meta and source (× and + in Source Serif 4 900,
because Gloock's are hairline maths glyphs). Labels sit on the columns themselves.
Spec keys read: headline, rows[label|short, value, display], source, growth.
"""

STONE, SOOT, BONE, FLUTE = '#B0A896', '#171614', '#EFE8D8', 'rgba(176,168,150,.30)'
BASE_Y = 1252                 # top of the stylobate: zero
CAP, FOOT = 40, 30            # capital and base moulding: identical on every column, inside the scaled height
COL_W = 470


def _column(x, h, fill, line):
    """Column whose whole silhouette (capital top to base bottom) is h px tall, standing on BASE_Y."""
    y0 = BASE_Y - h
    o = [f'<rect x="{x - 20}" y="{y0:.2f}" width="{COL_W + 40}" height="{CAP * .45:.2f}" fill="{fill}"/>',
         f'<rect x="{x - 8}" y="{y0 + CAP * .45:.2f}" width="{COL_W + 16}" height="{CAP * .55:.2f}" fill="{fill}" stroke="{line}" stroke-width="3"/>',
         f'<rect x="{x}" y="{y0 + CAP:.2f}" width="{COL_W}" height="{h - CAP - FOOT:.2f}" fill="{fill}"/>',
         f'<rect x="{x - 14}" y="{BASE_Y - FOOT}" width="{COL_W + 28}" height="{FOOT}" fill="{fill}" stroke="{line}" stroke-width="3"/>']
    return ''.join(o)


def _flutes(x, y_top, y_bot, colour):
    if y_bot - y_top < 120: return ''
    return ''.join(f'<line x1="{x + COL_W * k / 8:.1f}" y1="{y_top:.1f}" x2="{x + COL_W * k / 8:.1f}" y2="{y_bot:.1f}" '
                   f'stroke="{colour}" stroke-width="4" stroke-linecap="round"/>' for k in range(1, 8))


def _caps(e, text):
    return e(text).replace('×', '<span class="x">×</span>').replace('+', '<span class="x">+</span>')


def design(s, ctx):
    e, f = ctx['esc'], ctx['fonts']
    rows, growth = s['rows'], s.get('growth')
    svg, labels = [], []
    if growth:
        span = 900                                    # later holding's whole column height
        top = rows[-1]['value']
        xs = (64, 1136 - COL_W)
        hs = [span * r['value'] / top for r in rows]
        y_held = BASE_Y - hs[0]
        for i, (x, h) in enumerate(zip(xs, hs)):
            svg.append(_column(x, h, SOOT, SOOT))
            svg.append(_flutes(x, max(BASE_Y - h + CAP + 150, y_held + 150), BASE_Y - FOOT - 16, FLUTE))
        # the added part of the later column: everything above the earlier column's height, in bone
        x2 = xs[1]
        svg.append(f'<clipPath id="crown"><rect x="0" y="0" width="1200" height="{y_held:.2f}"/></clipPath>'
                   f'<g clip-path="url(#crown)">{_column(x2, hs[1], BONE, SOOT)}</g>'
                   f'<line x1="{xs[0] - 20}" y1="{y_held:.2f}" x2="{x2 + COL_W + 20}" y2="{y_held:.2f}" stroke="{SOOT}" stroke-width="4" stroke-dasharray="14 12"/>')
        crown_mid = (BASE_Y - hs[1] + CAP + y_held) / 2
        labels.append(f'<div class="crown" style="left:{x2 + 28}px;top:{crown_mid:.0f}px">{e(s.get("crown_label", "added"))}</div>')
        for i, (x, h, r) in enumerate(zip(xs, hs, rows)):
            t = max(BASE_Y - h + CAP, y_held) + 26
            labels.append(f'<div class="lab" style="left:{x + 28}px;top:{t:.0f}px"><span class="v">{e(r["display"])}</span>'
                          f'<span class="k">{e(r.get("short", r["label"]))}</span></div>')
        head = f'<h1 class="wide">{_caps(e, s["headline"])}</h1>'
    else:
        span = BASE_Y - 56                            # the tallest column runs almost to the top edge
        top = max(r['value'] for r in rows)
        order = sorted(rows, key=lambda r: -r['value'])
        xs = (64, 1136 - COL_W)
        for x, r in zip(xs, order):
            h = span * r['value'] / top
            svg.append(_column(x, h, SOOT, SOOT))
            svg.append(_flutes(x, BASE_Y - h + CAP + 200, BASE_Y - FOOT - 16, FLUTE))
            labels.append(f'<div class="lab big" style="left:{x + 28}px;top:{BASE_Y - h + CAP + 26:.0f}px"><span class="v">{e(r["display"])}</span>'
                          f'<span class="k">{e(r.get("short", r["label"]))}</span></div>')
        head = f'<h1 class="side" style="left:{xs[1] - 20}px">{_caps(e, s["headline"])}</h1>'
    steps = ''.join(f'<rect x="-10" y="{BASE_Y + k * 16}" width="1220" height="10" fill="{SOOT}"/>' for k in range(2))
    svg = (f'<svg class="fac" width="1200" height="1500" viewBox="0 0 1200 1500">{"".join(svg)}{steps}'
           f'<rect x="-10" y="{BASE_Y + 32}" width="1220" height="300" fill="{SOOT}"/></svg>')
    css = f"""@font-face{{font-family:Gloock;src:url('file://{f}/Gloock-Regular.ttf')}}
@font-face{{font-family:SSerif;src:url('file://{f}/SourceSerif4-VF.ttf');font-weight:200 900}}
@font-face{{font-family:Hanken;src:url('file://{f}/HankenGrotesk-VF.ttf');font-weight:100 900}}
.card{{background:{STONE};color:{SOOT};font-family:Hanken}}
.fac{{position:absolute;inset:0}}
h1{{position:absolute;font:400 104px/0.93 Gloock;text-transform:uppercase;letter-spacing:.005em}}
h1.side{{top:60px;right:64px;font-size:92px}}
h1.wide{{left:64px;right:64px;top:52px;font-size:112px;text-wrap:balance}}
h1 .x,.lab .x{{font:900 1em/0 SSerif;vertical-align:.04em;margin:0 .01em}}
.lab{{position:absolute;display:flex;flex-direction:column;gap:10px;color:{BONE}}}
.lab .v{{font:400 76px/1.05 Gloock}} .lab .k{{font:500 46px/1.1 Hanken}} .big .v{{font-size:100px}}
.crown{{position:absolute;transform:translateY(-50%);font:500 60px/1.1 Hanken;color:{SOOT};letter-spacing:.02em}}
.band{{position:absolute;left:64px;right:64px;bottom:44px;display:flex;flex-direction:column;gap:14px;color:{BONE}}}
.meta{{display:flex;justify-content:space-between;font:600 34px/1.2 Hanken;letter-spacing:.14em;text-transform:uppercase}}
.meta em{{font-style:normal;margin-left:24px;padding-left:24px;border-left:2px solid rgba(239,232,216,.45);color:rgba(239,232,216,.75)}}
.src{{font:500 34px/1.2 Hanken;color:rgba(239,232,216,.75);text-wrap:balance}}
"""
    html = (svg + head + ''.join(labels) +
            f'<div class="band"><div class="meta"><span><b>Bitcoin treasuries</b><em>{e(s.get("a_form", "Form 8-K"))}</em></span>'
            f'<span>Rahil Bhavan</span></div><p class="src" data-meta>{e(s["source"])}</p></div>')
    return {'css': css, 'html': html, 'lines': 3 if growth else 6}
