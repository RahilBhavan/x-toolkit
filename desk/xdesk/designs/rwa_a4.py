"""Public Register: tokenized Treasuries set like a public statistical register on Rahil's sky field.

design-owner: X desk lane cards, Rahil's Nov 25, 2026 override of Proofline for these cards.
design-owner: rahil-design because Rahil overrode Proofline per lane for these cards on Nov 25, 2026 (voice and provenance rules still apply).
design-lint: allow approved lane override

Iteration 3 of rwa_a. The lane goes back to Rahil's tokenization sky (card_page.RWA_FIELD) and drops the
banknote kit (bottle green, gold, guilloche) for the look of a public data release: navy ink, white entries,
ruled register lines, condensed tabular numerals. Three ink roles, the same on every take:
  paper = an entry, navy = the entry the card is about, cobalt = the point (the change, or the rank word).
Two forms in one kit, chosen from the take's data:
  share takes (all values %)  -> ranked horizontal bars from one zero rule on ruled register lines; a prior value
                                 splits the subject bar into navy (then) and cobalt (gained since).
  amount takes                -> standings: columns from one baseline in rank order, zero-based, the headline word
                                 set in the space the descending steps leave above the subject.
Text sits on flat ground only (never on texture). The share headline's two lines are set tight (data-overlap on the
h1 only; the lines' boxes overlap each other, not the glyphs or any other text, measured each render). Spec keys read: rows, source, form, headline,
a4.{headline, hero, lead, gain}.
"""

FIELD, INK, PAPER, POINT, RULE = '#B8D4E6', '#0D1F33', '#F7FAFC', '#1B3FD1', '#8DB3CD'  # design-lint: allow approved lane override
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
    # Register head and foot rules: the whole sheet is one public form, ruled top and bottom.
    return (f'<rect x="96" y="138" width="{W - 192}" height="8" fill="{INK}"/>'
            f'<rect x="96" y="{H - 132}" width="{W - 192}" height="3" fill="{INK}"/>')


def _share(s, ctx, a4):
    e, W, H = ctx['esc'], ctx['W'], ctx['H']
    rows = s.get('rows', [])[:5]
    x0, span = 96, 740                       # zero rule; the largest value spans 740 px, labels follow the bar
    scale = max(r['value'] for r in rows)
    bh, gap = 112, 68
    top = H - 176 - len(rows) * bh - (len(rows) - 1) * gap
    svg, html = [], []
    for i, r in enumerate(rows):
        y = top + i * (bh + gap)
        w = span * r['value'] / scale
        hi = r.get('highlight')
        svg.append(f'<rect x="96" y="{y + bh + gap / 2 - 1.5:.1f}" width="{W - 192}" height="3" fill="{RULE}"/>')
        svg.append(f'<rect x="{x0}" y="{y}" width="{w:.1f}" height="{bh}" fill="{INK if hi else PAPER}"/>')
        if r.get('prior') is not None:
            px = x0 + span * r['prior'] / scale
            svg.append(f'<rect x="{px:.1f}" y="{y}" width="{x0 + w - px:.1f}" height="{bh}" fill="{POINT}"/>')
            if a4.get('gain'):   # annotation hung from the break: leader down to where the gain starts
                svg.append(f'<rect x="{px:.1f}" y="{y - 44}" width="5" height="44" fill="{POINT}"/>')
                html.append(f'<div class="gain" style="left:{px:.1f}px;top:{y - 196:.0f}px"><p>{e(a4["gain"])}</p>'
                            f'<p class="gn">{e(a4.get("gain_note", ""))}</p></div>')
        lab = r.get('short') or r['label']
        html.append(f'<div class="lb" style="left:{x0 + w + 26:.1f}px;top:{y:.0f}px;height:{bh}px">'
                    f'<p class="v">{e(r["display"])}</p><p class="n">{e(lab)}</p></div>')
    svg.append(f'<rect x="{x0 - 8}" y="{top - 30}" width="8" height="{len(rows) * (bh + gap) - gap + 60}" fill="{INK}"/>')
    lines = a4.get('lines') or [a4.get('headline', s['headline'])]
    head = '<h1 data-overlap>' + ''.join(f'<span>{e(t)}</span>' for t in lines) + '</h1>'
    css = f"""h1{{position:absolute;left:96px;right:96px;top:178px;font:400 236px/.86 {SERIF};letter-spacing:-.01em}} h1 span{{display:block}}
.lb{{position:absolute;display:flex;flex-direction:column;justify-content:center;white-space:nowrap}}
.gain{{position:absolute;padding-left:0;color:{POINT};white-space:nowrap;font:800 76px/1 {COND}}} .gain .gn{{font:700 46px/1 {SANS};margin-top:20px}}"""
    return svg, head + ''.join(html), css


def _standings(s, ctx, a4):
    e, W, H = ctx['esc'], ctx['W'], ctx['H']
    rows = s.get('rows', [])[:5]
    n = len(rows)
    base, tallest = 1232, 690                # baseline y; the largest value rises 690 px
    gap = 40
    cw = (W - 192 - (n - 1) * gap) / n
    scale = max(r['value'] for r in rows)
    svg, html = [], []
    for i, r in enumerate(rows):
        x = 96 + i * (cw + gap)
        h = tallest * r['value'] / scale
        hi = r.get('highlight')
        svg.append(f'<rect x="{x:.1f}" y="{base - h:.1f}" width="{cw:.1f}" height="{h:.1f}" fill="{INK if hi else PAPER}"/>')
        html.append(f'<p class="v cv{" hi" if hi else ""}" style="left:{x:.1f}px;width:{cw:.1f}px;top:{base - h + 26:.0f}px">'
                    f'{e(r["display"])}</p>'
                    f'<p class="n cn" style="left:{x:.1f}px;width:{cw + gap:.1f}px;top:{base + 30}px">{e(r.get("short") or r["label"])}</p>')
    svg.append(f'<rect x="88" y="{base}" width="{W - 176}" height="8" fill="{INK}"/>')
    lead = f'<p class="lead">{e(a4["lead"])}</p>' if a4.get('lead') else ''
    head = f'<div class="hd">{lead}<h1>{e(a4.get("hero") or s["headline"])}</h1></div>'
    css = f""".hd{{position:absolute;right:96px;top:170px;text-align:right}}
.lead{{font:600 60px/1 {SANS}}}
h1{{font:400 280px/.82 {SERIF};letter-spacing:-.02em;color:{POINT};margin-top:78px}}
.cv{{position:absolute;text-align:center;font-size:84px;color:{INK}}} .cv.hi{{color:{PAPER}}}
.cn{{position:absolute;margin:0;white-space:nowrap}}"""
    return svg, head + ''.join(html), css


def design(s, ctx):
    e, f, W, H = ctx['esc'], ctx['fonts'], ctx['W'], ctx['H']
    a4 = s.get('a4', {})
    rows = s.get('rows', [])
    share = all(r['display'].endswith('%') for r in rows)
    svg, body, css = (_share if share else _standings)(s, ctx, a4)
    art = f'<svg class="art" width="{W}" height="{H}" viewBox="0 0 {W} {H}">{_frame(W, H)}{"".join(svg)}</svg>'
    html = (f'{art}<p class="meta">{e(s.get("form", "Tokenization"))}</p>{body}'
            f'<div class="foot"><p>{e(s["source"])}</p><p class="by">Rahil Bhavan</p></div>')
    return {'css': _fonts(f) + BASE + css, 'html': html, 'lines': 2}
