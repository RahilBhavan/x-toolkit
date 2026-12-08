"""Whole Sky: the card's full height is the whole market.

design-owner: X desk lane cards, Rahil's Nov 25, 2026 override of Proofline for these cards.
design-owner: rahil-design because Rahil overrode Proofline per lane for these cards on Nov 25, 2026 (voice and provenance rules still apply).
design-lint: allow approved lane override

Idea: monumental tall condensed caps on an open sky field with a lot of air, tiny corner meta and one italic voice.
For shares, a white strip runs the card's full height from edge to edge: 1500 px is 100% of the market, so every
segment is drawn exactly to scale and the card itself is the denominator. For amounts, white slabs run from a zero
rule with the names cut into them. Sofia Sans Extra Condensed for the monument, Newsreader italic for the voice.
Spec keys read: headline, hero, form, form_right, dek, rows (short for long labels), note, source.
"""

SKY_TOP, SKY_LOW, NAVY, WHITE = '#1E4EA6', '#B3D1EE', '#0E2452', '#FFFFFF'


def _css(f):
    return f"""@font-face{{font-family:Sofia;src:url('file://{f}/SofiaSansExtraCondensed-VF.ttf');font-weight:1 1000}}
@font-face{{font-family:News;src:url('file://{f}/Newsreader-Italic-opsz-wght.ttf');font-style:italic;font-weight:200 800}}
.card{{background:linear-gradient(180deg,{SKY_TOP} 0%,#4B82D2 52%,{SKY_LOW} 100%);color:{WHITE};font-family:Sofia}}
.card:before{{content:'';position:absolute;inset:0;background:radial-gradient(1px 1px at 50% 50%,rgba(255,255,255,.22) 50%,transparent 51%) 0 0/6px 6px}}
.meta{{font:600 34px/1 Sofia;letter-spacing:.16em;text-transform:uppercase}}
.it{{font-family:News;font-style:italic;font-weight:400}}
.foot{{font:500 34px/1.25 Sofia;letter-spacing:.02em}}
.foot b{{font-weight:700;letter-spacing:.14em;text-transform:uppercase}}"""


def _strip(s, e, W, H):
    """Share layout: full-height strip, 1500 px = 100%."""
    rows = [dict(r) for r in s['rows']]
    rest = round(100 - sum(r['value'] for r in rows), 2)
    if s.get('note') and f'{rest:.2f}' in s['note']:
        rows.append({'label': 'Everyone else', 'value': rest, 'display': f'{rest:.2f}%', 'rest': True})
    x0, sw = 840, W - 840
    y, segs = 0.0, []
    for r in rows:
        h = H * r['value'] / 100
        cls = 'hi' if r.get('highlight') else ('rest' if r.get('rest') else '')
        lab = r.get('short') if len(r['label']) > 16 and r.get('short') else r['label']
        top_pad = 40 if y < 1 else 16
        segs.append(f'<div class="seg {cls}" style="top:{y:.2f}px;height:{h:.2f}px;padding-top:{top_pad}px">'
                    f'<p class="sl">{e(lab)}</p><p class="sv">{e(r["display"])}</p></div>')
        if r.get('prior') is not None:
            segs.append(f'<i class="pr" style="top:{y + H * r["prior"] / 100 - 2:.2f}px"></i>')
        y += h
    prior = next((r['prior_display'] for r in rows if r.get('prior_display')), '')
    css = f""".strip{{position:absolute;left:{x0}px;top:0;width:{sw}px;height:{H}px}}
.seg{{position:absolute;left:0;right:0;padding-left:32px;border-top:3px solid {NAVY};background:rgba(255,255,255,.2)}}
.seg:first-child{{border-top:0}}
.seg.hi{{background:{WHITE};color:{NAVY}}}
.seg.rest{{background:repeating-linear-gradient(0deg,rgba(255,255,255,.35) 0 2px,transparent 2px 10px)}}
.sl{{font:700 36px/1 Sofia;letter-spacing:.1em;text-transform:uppercase}}
.sv{{font:800 84px/.95 Sofia;margin-top:20px;letter-spacing:-.01em}}
.seg.hi .sv{{font-size:100px;margin-top:24px}}
.pr{{position:absolute;left:0;width:{sw}px;height:0;border-top:5px dashed {NAVY}}}
.left{{position:absolute;left:64px;top:44px;bottom:44px;width:740px;display:flex;flex-direction:column}}
.hero{{font:800 300px/.8 Sofia;letter-spacing:-.02em;margin-top:84px}}
h1{{font:700 108px/.9 Sofia;text-transform:uppercase;letter-spacing:.005em;margin-top:80px}}
.chg{{font-size:54px;line-height:1.1;margin-top:34px}}
.key{{margin-top:auto;font:500 34px/1.25 Sofia;display:flex;gap:16px;align-items:center}}
.key i{{width:56px;border-top:5px dashed {WHITE};flex:none}}
.dek{{font-size:38px;line-height:1.2;margin-top:18px}}
.foot{{margin-top:26px}}"""
    html = (f'<div class="strip">{"".join(segs)}</div>'
            f'<div class="left"><p class="meta">{e(s.get("form", "Tokenization"))}</p>'
            f'<p class="hero">{e(s["hero"])}</p><h1>{e(s["headline"])}</h1>'
            + (f'<p class="chg it">{e(s["form_right"])}</p>' if s.get('form_right') else '')
            + (f'<p class="key"><i></i>{e(prior)}, dashed</p>' if prior else '')
            + f'<p class="dek it">The white strip is the whole market, top to bottom. {e(s["dek"])}.</p>'
            f'<p class="foot"><b>Rahil Bhavan</b> &nbsp; {e(s["source"])}</p></div>')
    return css, html, 4


def _slabs(s, e, W, H):
    """Amount layout: white slabs from a zero rule, names cut into them."""
    rows = s['rows']
    mx = max(r['value'] for r in rows)
    full = W - 128
    bars = []
    for r in rows:
        w = full * r['value'] / mx
        cls = 'hi' if r.get('highlight') else ''
        bars.append(f'<div class="slab {cls}"><i style="width:{w:.1f}px"></i><p class="bl">{e(r["label"])}</p>'
                    f'<p class="bv" style="left:{w - 24:.1f}px">{e(r["display"])}</p></div>')
    css = f""".wrap{{position:absolute;left:64px;right:64px;top:44px;bottom:44px;display:flex;flex-direction:column}}
.top{{display:flex;justify-content:space-between}}
h1{{font:700 176px/.86 Sofia;text-transform:uppercase;letter-spacing:-.005em;margin-top:96px}}
.dek{{font-size:42px;line-height:1.2;margin-top:34px}}
.slabs{{margin-top:auto;position:relative;border-left:4px solid {WHITE};margin-left:-4px}}
.slab{{position:relative;height:124px;margin-top:22px}} .slab:first-child{{margin-top:0}}
.slab i{{position:absolute;left:0;top:0;bottom:0;background:rgba(255,255,255,.26)}}
.slab.hi i{{background:{WHITE}}}
.bl{{position:absolute;left:28px;top:50%;transform:translateY(-50%);font:700 54px/1 Sofia;letter-spacing:.03em}}
.bv{{position:absolute;top:50%;transform:translate(-100%,-50%);font:800 76px/1 Sofia}}
.slab.hi .bl,.slab.hi .bv{{color:{NAVY}}}
.note{{font-size:46px;line-height:1.1;margin-top:34px}}
.foot{{margin-top:30px}}"""
    html = (f'<div class="wrap"><div class="top"><p class="meta">{e(s.get("form", "Tokenization"))}</p><p class="meta">Rahil Bhavan</p></div>'
            f'<h1>{e(s["headline"])}</h1><p class="dek it">{e(s["dek"])}</p>'
            f'<div class="slabs">{"".join(bars)}</div>'
            + (f'<p class="note it">{e(s["note"])}</p>' if s.get('note') else '')
            + f'<p class="foot">{e(s["source"])}</p></div>')
    return css, html, 3


def design(s, ctx):
    e, f, W, H = ctx['esc'], ctx['fonts'], ctx['W'], ctx['H']
    share = all(r['display'].endswith('%') for r in s['rows'])
    css, html, lines = (_strip if share else _slabs)(s, e, W, H)
    return {'css': _css(f) + css, 'html': html, 'lines': lines}
