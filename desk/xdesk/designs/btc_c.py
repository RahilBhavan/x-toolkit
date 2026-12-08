"""Cobalt Column: one stacked column, one saturated field, the number at poster scale.

design-owner: X desk lane cards, Rahil's Nov 25, 2026 override of Proofline for these cards.

A Swiss/poster system on a cobalt field (deliberately not the orange coin). The chart is a single column that bleeds
off the top-left of the card and stands on the zero baseline: its parts are stacked to scale from the spec values,
the subject in paper, the rest in black. Every label sits on the boundary it describes, so a hairline runs from the
column across the text. Type: Sofia Sans Extra Condensed at poster size for numbers, Jost for words.
Borrows Era's huge-air composition with tiny corner meta and the "Poster" principle Rahil picked (one saturated field
per series, evidence first), and Son Daven's number lockups.
Spec keys read: headline, dek, note, hero, rows[label|short, value, display, highlight], source, growth,
added_label (growth only).
"""

FIELD, PAPER, BLACK, SOFT = '#2236C8', '#F3EFE4', '#0E0E12', 'rgba(243,239,228,.72)'
BASE, STRIP_W, COL_X = 1286, 330, 398


def design(s, ctx):
    e, f = ctx['esc'], ctx['fonts']
    rows, growth = s['rows'], s.get('growth')
    if growth:  # bottom: the earlier holding; top: what was added since; the whole column is the later holding
        segs = [dict(v=rows[0]['value'], c=BLACK, num=rows[0]['display'], lab=rows[0]['label']),
                dict(v=rows[1]['value'] - rows[0]['value'], c=PAPER, num=s.get('hero', ''), lab=s.get('added_label', ''), hero=True)]
        total = rows[1]
    else:       # bottom: the smaller, other row; top: the subject
        order = sorted(rows, key=lambda r: bool(r.get('highlight')))
        segs = [dict(v=r['value'], c=PAPER if r.get('highlight') else BLACK, num=r['display'], lab=r.get('short', r['label']))
                for r in order]
        total = None
    tot = sum(g['v'] for g in segs)
    scale = BASE / tot                      # the column runs from y=0 (bleed) to the baseline
    y, parts, labels = BASE, [], []
    bounds = []
    for g in segs:
        h = g['v'] * scale
        parts.append(f'<rect x="-10" y="{y - h:.2f}" width="{STRIP_W + 10}" height="{h:.2f}" fill="{g["c"]}"/>')
        g['y0'], g['y1'] = y - h, y
        y -= h
    b = segs[0]['y0']                       # boundary between the two parts
    svg = (f'<svg class="col" width="1200" height="1500" viewBox="0 0 1200 1500">{"".join(parts)}'
           f'<line x1="{STRIP_W}" y1="{b:.2f}" x2="1136" y2="{b:.2f}" stroke="{PAPER}" stroke-width="3"/>'
           f'<line x1="-10" y1="{BASE}" x2="1210" y2="{BASE}" stroke="{PAPER}" stroke-width="5"/></svg>')
    lo, hi_ = segs
    labels.append(f'<div class="lk below" style="top:{b + 18:.0f}px"><span class="n">{e(lo["num"])}</span><span class="t">{e(lo["lab"])}</span></div>')
    if hi_.get('hero'):
        head = (f'<div class="lk hero" data-overlap="font boxes only; glyphs clear" style="bottom:{1500 - b + 14:.0f}px"><span class="n">{e(hi_["num"])}</span>'
                f'<span class="t">{e(hi_["lab"])}</span></div>')
        flow_top = (b + BASE) / 2 - 40
        tot_lab = (f'<div class="lk tot" style="bottom:{1500 - BASE + 18}px"><span class="n">{e(total["display"])}</span>'
                   f'<span class="t">{e(total["label"])}, the whole column</span></div>')
        body = f'<div class="flow" style="top:{flow_top:.0f}px"><h1>{e(s["headline"])}</h1></div>'
    else:
        head = (f'<div class="lk above" style="bottom:{1500 - b + 16:.0f}px"><span class="n">{e(hi_["num"])}</span>'
                f'<span class="t">{e(hi_["lab"])}</span></div>')
        tot_lab = ''
        body = (f'<div class="flow" style="top:128px"><div class="big">{e(s.get("hero", ""))}</div><h1>{e(s["headline"])}</h1>'
                + (f'<p class="note">{e(s["note"])}</p>' if s.get('note') else '') + '</div>')
    css = f"""@font-face{{font-family:Sofia;src:url('file://{f}/SofiaSansExtraCondensed-VF.ttf');font-weight:100 1000}}
@font-face{{font-family:Jost;src:url('file://{f}/Jost-VF.ttf');font-weight:100 900}}
.card{{background:{FIELD};color:{PAPER};font-family:Jost}}
.col{{position:absolute;inset:0}}
.flow{{position:absolute;left:{COL_X}px;right:64px}}
.big{{font:900 440px/0.8 Sofia;letter-spacing:-.01em;margin-left:-8px;margin-bottom:112px}}
h1{{font:500 58px/1.08 Jost;letter-spacing:-.005em;margin-top:34px;text-wrap:balance}}
.g2 h1{{font-size:64px;margin-top:0}}
.poster{{font:800 138px/0.9 Sofia;text-transform:uppercase;letter-spacing:0;margin-top:0;text-wrap:balance}}
.note{{font:400 38px/1.25 Jost;color:{SOFT};margin-top:26px;text-wrap:balance}}
.lk{{position:absolute;left:{COL_X}px;right:64px;display:flex;align-items:baseline;gap:22px;flex-wrap:wrap;row-gap:26px}}
.lk .n{{font:800 120px/0.9 Sofia;letter-spacing:-.005em}} .lk .t{{font:500 40px/1.1 Jost;color:{SOFT}}}
.lk.below .n{{color:{PAPER}}}
.lk.hero .n{{font:900 164px/0.84 Sofia}} .lk.hero{{flex-direction:column;align-items:flex-start;gap:12px}}
.g .lk.below .n,.lk.tot .n{{font-size:96px}}
.foot{{position:absolute;left:64px;right:64px;bottom:50px;display:flex;flex-direction:column;gap:12px}}
.src{{font:400 34px/1.2 Jost;color:{PAPER};text-wrap:balance}}
.meta{{display:flex;justify-content:space-between;font:600 34px/1.2 Jost;letter-spacing:.14em;text-transform:uppercase;color:{SOFT}}}
"""
    if growth: body = body.replace('<div class="flow"', '<div class="flow g2"')
    html = (f'<div class="{"g" if growth else ""}" style="position:absolute;inset:0">' + svg + body + head + ''.join(labels) + tot_lab +
            f'<div class="foot"><p class="src">{e(s["source"])}</p>'
            f'<div class="meta"><span>Bitcoin treasuries</span><span>Rahil Bhavan</span></div></div></div>')
    return {'css': css, 'html': html, 'lines': 3}
