"""Facade: the 8-K numbers as the columns of a bank front.

design-owner: X desk lane cards, Rahil's Nov 25, 2026 override of Proofline for these cards.

Monumental finance, read literally: each amount is a classical column standing on one shared stylobate (the zero
baseline). Column height, capital and base included, is drawn to scale from the spec value. Fluting is texture only.
Type: Gloock caps for the inscription, Instrument Serif Italic for the small connective words, Hanken Grotesk tracked
caps for meta. Colour: bone on soot, one value only (no orange coin). Borrows Santioni's monumental caps on black and
fine-line drawing, and Zero's scale contrast between huge serif and small italic.
Spec keys read: headline, dek, note, rows[label|short, value, display, highlight], source, form, form_right,
growth (bool: rows are before/after holdings; the added part of the later column is marked).
"""

BONE, SOOT, DIM, LINE = '#ECE4D3', '#141312', '#9C9483', 'rgba(236,228,211,.42)'
BASE_Y, TOP_Y = 1130, 590            # stylobate top and the tallest column's top (px)
COL_W = 300


def _column(x, h, solid, w=COL_W):
    """One column, total height h (capital + shaft + base), standing on BASE_Y."""
    y0 = BASE_Y - h
    cap, base = min(44, h * .16), min(36, h * .12)
    ink = BONE
    fill = BONE if solid else 'none'
    flute = SOOT if solid else LINE
    o = [f'<rect x="{x - 18}" y="{y0:.1f}" width="{w + 36}" height="{cap * .45:.1f}" fill="{fill}" stroke="{ink}" stroke-width="3"/>',
         f'<rect x="{x - 6}" y="{y0 + cap * .45:.1f}" width="{w + 12}" height="{cap * .55:.1f}" fill="{fill}" stroke="{ink}" stroke-width="3"/>',
         f'<rect x="{x}" y="{y0 + cap:.1f}" width="{w}" height="{h - cap - base:.1f}" fill="{fill}" stroke="{ink}" stroke-width="3"/>',
         f'<rect x="{x - 12}" y="{BASE_Y - base:.1f}" width="{w + 24}" height="{base:.1f}" fill="{fill}" stroke="{ink}" stroke-width="3"/>']
    n = 9
    for k in range(1, n):
        fx = x + w * k / n
        o.append(f'<line x1="{fx:.1f}" y1="{y0 + cap + 10:.1f}" x2="{fx:.1f}" y2="{BASE_Y - base - 10:.1f}" '
                 f'stroke="{flute}" stroke-width="{4 if solid else 2}" stroke-linecap="round"/>')
    return ''.join(o)


def design(s, ctx):
    e, f = ctx['esc'], ctx['fonts']
    rows = s['rows']
    top = max(r['value'] for r in rows)
    span = BASE_Y - TOP_Y
    xs = [90, 90 + COL_W + 100]
    growth = s.get('growth')
    svg = [f'<svg class="fac" width="1200" height="1500" viewBox="0 0 1200 1500">',
           f'<rect x="26" y="26" width="1148" height="1448" fill="none" stroke="{LINE}" stroke-width="2"/>']
    # stylobate: three steps, full bleed
    for k, (y, hgt) in enumerate([(BASE_Y, 14), (BASE_Y + 22, 14), (BASE_Y + 44, 14)]):
        svg.append(f'<rect x="{-10 + k * 0}" y="{y}" width="1220" height="{hgt}" fill="{BONE if k == 0 else "none"}" stroke="{BONE}" stroke-width="3"/>')
    labels = []
    for i, r in enumerate(rows):
        h = span * r['value'] / top
        if growth and i == len(rows) - 1:
            base_h = span * rows[0]['value'] / top
            y_a, y_b = BASE_Y - h, BASE_Y - base_h
            # one column, solid above the earlier holding's height (the added part), outline below it
            svg.append(f'<clipPath id="up"><rect x="0" y="0" width="1200" height="{y_b:.1f}"/></clipPath>'
                       f'<clipPath id="dn"><rect x="0" y="{y_b:.1f}" width="1200" height="1500"/></clipPath>'
                       f'<g clip-path="url(#dn)">{_column(xs[i], h, False)}</g><g clip-path="url(#up)">{_column(xs[i], h, True)}</g>')
            svg.append(f'<line x1="{xs[0] - 30}" y1="{y_b:.1f}" x2="{xs[i] + COL_W + 60}" y2="{y_b:.1f}" stroke="{BONE}" stroke-width="3" stroke-dasharray="10 10"/>')
            svg.append(f'<path d="M{xs[i] + COL_W + 40} {y_a:.1f} h22 V{y_b:.1f} h-22" fill="none" stroke="{BONE}" stroke-width="3"/>')
            hero_y = (y_a + y_b) / 2
        else:
            solid = bool(r.get('highlight')) and not growth
            svg.append(_column(xs[i], h, solid))
        labels.append(f'<div class="lab{" hi" if r.get("highlight") else ""}" style="left:{xs[i] - 12}px">'
                      f'<span class="v">{e(r["display"])}</span><span class="k">{e(r.get("short", r["label"]))}</span></div>')
    svg.append('</svg>')
    css = f"""@font-face{{font-family:Gloock;src:url('file://{f}/Gloock-Regular.ttf')}}
@font-face{{font-family:ISerif;src:url('file://{f}/InstrumentSerif-Italic.ttf')}}
@font-face{{font-family:Hanken;src:url('file://{f}/HankenGrotesk-VF.ttf');font-weight:100 900}}
.card{{background:{SOOT};color:{BONE};font-family:Hanken}}
.fac{{position:absolute;inset:0}}
.meta{{position:absolute;left:64px;right:64px;top:58px;display:flex;justify-content:space-between;font:600 34px Hanken;letter-spacing:.14em;text-transform:uppercase;color:{DIM}}}
.dek{{position:absolute;left:64px;top:136px;font:400 50px/1.1 ISerif;color:{BONE}}}
h1{{position:absolute;left:64px;right:64px;top:218px;font:400 112px/0.94 Gloock;text-transform:uppercase;letter-spacing:.005em;text-wrap:balance}}
.note{{position:absolute;font:400 46px/1.08 ISerif;color:{BONE}}}
.lab{{position:absolute;top:{BASE_Y + 84}px;display:flex;flex-direction:column;gap:14px}}
.lab .v{{font:400 64px/1.05 Gloock;color:{DIM}}} .lab.hi .v{{color:{BONE}}}
.lab .k{{font:400 42px/1.1 ISerif;color:{DIM}}}
.hero{{position:absolute;left:{xs[1] + COL_W + 84}px;font:400 60px/1 Gloock;transform:translateY(-50%)}}
.hero i{{display:block;font:400 40px/1.1 ISerif;font-style:normal;color:{DIM};margin-top:8px}}
.src{{position:absolute;left:64px;right:64px;bottom:48px;font:500 34px/1.2 Hanken;color:{DIM};text-wrap:balance}}
"""
    if growth:
        note = (f'<div class="hero" style="top:{hero_y:.0f}px">{e(s.get("hero", ""))}<i>{e(s.get("added_label", "added"))}</i></div>'
                )
    else:
        last_h = span * rows[-1]['value'] / top
        note = f'<p class="note" style="left:{xs[1] - 12}px;width:640px;bottom:{1500 - BASE_Y + last_h + 60:.0f}px">{e(s.get("note", ""))}</p>'
    html = (''.join(svg) +
            f'<div class="meta"><span>Bitcoin treasuries</span><span>Rahil Bhavan</span></div>'
            f'<p class="dek">{e(s["dek"])}</p><h1>{e(s["headline"])}</h1>{note}{"".join(labels)}'
            f'<p class="src">{e(s["source"])}</p>')
    return {'css': css, 'html': html, 'lines': 3}
