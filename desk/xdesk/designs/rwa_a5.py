"""Public Register II: tokenized Treasuries set like a public statistical register on Rahil's sky field.

design-owner: X desk lane cards, Rahil's Nov 25, 2026 override of Proofline for these cards.
design-owner: rahil-design because Rahil overrode Proofline per lane for these cards on Nov 25, 2026 (voice and provenance rules still apply).
design-lint: allow approved lane override

Iteration 4 of rwa_a (refines rwa_a4). Sky field one step deeper (about 1.8:1 against a white feed), navy ink,
near-white entries, condensed tabular numerals. Colour roles, the same on every take:
  paper = an entry, cobalt = the entry the card is about (and nothing else), navy = ink, rules and then-marks.
One lane signature, outside the data: the header rule is an engraved intaglio band (fine phase-shifted hairlines,
the line work of a Treasury note). It decorates; it never encodes.
Two forms in one kit, chosen from the take's data:
  share takes (all values %)  -> ranked bars of the current share from one zero rule; every row carries a navy
                                 then-mark at its 30-days-ago share (a5.priors, by short name); share lost since
                                 then is a hollow outline; the subject's gain is spanned by a cobalt bracket + label.
  amount takes                -> standings: columns from one baseline in rank order, zero-based, issuer names
                                 under the columns (a5.issuers), the headline word in the space the steps leave.
Text sits on flat ground only. No collision exemptions. Spec keys read: rows, source, form, headline,
a5.{headline, hero, lead, gain, then_label, priors, issuers}.
"""

FIELD, INK, PAPER, POINT, RULE = '#A6C6DC', '#0D1F33', '#F7FAFC', '#1B3FD1', '#7FA5C1'  # design-lint: allow approved lane override
SERIF, COND, SANS = 'ISerif', 'Sofia', 'Hanken'  # design-lint: allow approved lane override


def _fonts(f):
    face = "@font-face{{font-family:{};src:url('file://{}/{}'){}}}"  # design-lint: allow approved lane override
    return (face.format(SERIF, f, 'InstrumentSerif-Regular.ttf', '')
            + face.format(COND, f, 'SofiaSansExtraCondensed-VF.ttf', ';font-weight:100 1000')
            + face.format(SANS, f, 'HankenGrotesk-VF.ttf', ';font-weight:100 900'))


BASE = f""".card{{background:{FIELD};color:{INK};font-family:{SANS};font-variant-numeric:lining-nums tabular-nums}}
.art{{position:absolute;left:0;top:0}}
.meta{{position:absolute;left:96px;top:84px;font:700 34px/1 {SANS};letter-spacing:.14em;text-transform:uppercase}}
.foot{{position:absolute;left:96px;right:96px;bottom:70px;display:flex;justify-content:space-between;gap:24px;
  font:500 34px/1.2 {SANS}}}
.foot .by{{font-weight:700;white-space:nowrap}}
.v{{font:800 92px/.9 {COND};letter-spacing:-.005em}}
.n{{font:600 50px/1 {SANS};margin-top:22px}}"""


def _frame(W, H):
    """Header: an engraved intaglio band (9 hairlines, each a slow sine with its own phase) instead of a plain rule."""
    import math
    out = []
    for k in range(9):
        y0, ph = 130 + k * 3.2, k * 0.7
        pts = [(x, y0 + 2.2 * math.sin(2 * math.pi * (x - 96) / 120 + ph)) for x in range(96, W - 95, 6)]
        out.append('<path d="M' + ' L'.join(f'{a},{b:.1f}' for a, b in pts) + f'" fill="none" stroke="{INK}" stroke-width="1.5"/>')
    return ''.join(out) + f'<rect x="96" y="{H - 132}" width="{W - 192}" height="3" fill="{INK}"/>'


def _share(s, ctx, a5):
    e, W, H = ctx['esc'], ctx['W'], ctx['H']
    rows = s.get('rows', [])[:5]
    pri = a5.get('priors', {})
    then = lambda r: pri.get(r.get('short') or r['label'], r.get('prior'))
    x0, span = 96, 740                       # zero rule; the largest value (now or then) spans 740 px
    scale = max([r['value'] for r in rows] + [then(r) for r in rows if then(r) is not None])
    bh, gap = 128, 74
    top = H - 196 - len(rows) * bh - (len(rows) - 1) * gap
    tk, ov = 12, 18                          # then-mark width and overshoot above/below the bar
    svg, html = [], []
    for i, r in enumerate(rows):
        y = top + i * (bh + gap)
        w = span * r['value'] / scale
        hi = r.get('highlight')
        svg.append(f'<rect x="96" y="{y + bh + gap / 2 - 1.5:.1f}" width="{W - 192}" height="3" fill="{RULE}"/>')
        svg.append(f'<rect x="{x0}" y="{y}" width="{w:.1f}" height="{bh}" fill="{POINT if hi else PAPER}"/>')
        end = x0 + w
        t = then(r)
        if t is not None:
            px = x0 + span * t / scale
            if px > end:                     # share lost since then: hollow outline from now to then
                svg.append(f'<rect x="{end:.1f}" y="{y + 2}" width="{px - end - 2:.1f}" height="{bh - 4}" fill="none" '
                           f'stroke="{INK}" stroke-width="5" stroke-dasharray="12 8"/>')
            svg.append(f'<rect x="{px - tk / 2:.1f}" y="{y - ov}" width="{tk}" height="{bh + 2 * ov}" fill="{INK}"/>')
            if hi and t < r['value'] and a5.get('gain'):   # the subject's gain: cobalt bracket spanning then to now
                bx = px                      # spans tick centre to bar end, a leg at each end
                svg.append(f'<rect x="{bx - 3:.1f}" y="{y - ov - 26}" width="{end - bx + 3:.1f}" height="6" fill="{POINT}"/>'
                           f'<rect x="{bx - 3:.1f}" y="{y - ov - 26}" width="6" height="26" fill="{POINT}"/>'
                           f'<rect x="{end - 6:.1f}" y="{y - ov - 26}" width="6" height="26" fill="{POINT}"/>')
                html.append(f'<p class="gain" style="left:{bx:.1f}px;top:{y - ov - 128:.0f}px">{e(a5["gain"])}</p>')
            end = max(end, px + tk / 2)
        lab = r.get('short') or r['label']
        html.append(f'<div class="lb" style="left:{end + 24:.1f}px;top:{y:.0f}px;height:{bh}px">'
                    f'<p class="v">{e(r["display"])}</p><p class="n">{e(lab)}</p></div>')
    svg.append(f'<rect x="{x0 - 8}" y="{top - 34}" width="8" height="{len(rows) * (bh + gap) - gap + 68}" fill="{INK}"/>')
    if a5.get('then_label'):                 # key: one then-mark sample, left of the gain label
        ky = top - ov - 100
        svg.append(f'<rect x="96" y="{ky}" width="{tk}" height="58" fill="{INK}"/>')
        html.append(f'<p class="key" style="left:126px;top:{ky + 6}px">{e(a5["then_label"])}</p>')
    head = f'<h1>{e(a5.get("headline", s["headline"]))}</h1>'
    css = f"""h1{{position:absolute;left:96px;top:188px;font:400 196px/.9 {SERIF};letter-spacing:-.01em;white-space:nowrap}}
.lb{{position:absolute;display:flex;flex-direction:column;justify-content:center;white-space:nowrap}}
.gain{{position:absolute;color:{POINT};white-space:nowrap;font:800 80px/1 {COND}}}
.key{{position:absolute;font:600 44px/1 {SANS};white-space:nowrap}}"""
    return svg, head + ''.join(html), css


def _standings(s, ctx, a5):
    e, W, H = ctx['esc'], ctx['W'], ctx['H']
    rows = s.get('rows', [])[:5]
    n = len(rows)
    base, tallest = 1206, 680                # baseline y; the largest value rises 680 px
    gap = 40
    cw = (W - 192 - (n - 1) * gap) / n
    scale = max(r['value'] for r in rows)
    iss = a5.get('issuers', {})
    svg, html = [], []
    for i, r in enumerate(rows):
        x = 96 + i * (cw + gap)
        h = tallest * r['value'] / scale
        hi = r.get('highlight')
        svg.append(f'<rect x="{x:.1f}" y="{base - h:.1f}" width="{cw:.1f}" height="{h:.1f}" fill="{POINT if hi else PAPER}"/>')
        html.append(f'<p class="v cv{" hi" if hi else ""}" style="left:{x:.1f}px;width:{cw:.1f}px;top:{base - h + 26:.0f}px">'
                    f'{e(r["display"])}</p>'
                    f'<div class="cn" style="{f"right:{W - x - cw:.1f}px;text-align:right" if i == n - 1 else f"left:{x:.1f}px"};top:{base + 28}px"><p class="n">{e(iss.get(r.get("short"), r.get("short") or r["label"]))}</p>'
                    + (f'<p class="tk">{e(r["short"])}</p>' if r.get('short') in iss else '') + '</div>')
    svg.append(f'<rect x="88" y="{base}" width="{W - 176}" height="8" fill="{INK}"/>')
    lead = f'<p class="lead">{e(a5["lead"])}</p>' if a5.get('lead') else ''
    head = f'<div class="hd">{lead}<h1>{e(a5.get("hero") or s["headline"])}</h1></div>'
    css = f""".hd{{position:absolute;right:96px;top:170px;text-align:right}}
.lead{{font:600 60px/1 {SANS}}}
h1{{font:400 280px/.82 {SERIF};letter-spacing:-.02em;margin-top:78px}}
.cv{{position:absolute;text-align:center;font-size:84px;color:{INK}}} .cv.hi{{color:{PAPER}}}
.cn{{position:absolute;white-space:nowrap}} .cn .n{{margin:0}} .tk{{font:500 36px/1 {SANS};margin-top:10px}}"""
    return svg, head + ''.join(html), css


def design(s, ctx):
    e, f, W, H = ctx['esc'], ctx['fonts'], ctx['W'], ctx['H']
    a5 = s.get('a5', {})
    rows = s.get('rows', [])
    share = all(r['display'].endswith('%') for r in rows)
    svg, body, css = (_share if share else _standings)(s, ctx, a5)
    art = f'<svg class="art" width="{W}" height="{H}" viewBox="0 0 {W} {H}">{_frame(W, H)}{"".join(svg)}</svg>'
    html = (f'{art}<p class="meta">{e(s.get("form", "Tokenization"))}</p>{body}'
            f'<div class="foot"><p>{e(s["source"])}</p><p class="by">Rahil Bhavan</p></div>')
    return {'css': _fonts(f) + BASE + css, 'html': html, 'lines': 2}
