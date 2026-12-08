"""Specimen Note III: tokenized Treasuries as a two-ink banknote, the evidence drawn as giant engraved bars.

design-owner: X desk lane cards, Rahil's Nov 25, 2026 override of Proofline for these cards.
design-owner: rahil-design because Rahil overrode Proofline per lane for these cards on Nov 25, 2026 (voice and provenance rules still apply).
design-lint: allow approved lane override

Iteration 2 of rwa_a. A banknote uses two inks, so the card does too: a mid-value banknote-green field (it holds an
edge against both a black and a white feed) and a gold-certificate ink for the one fund that matters. The data
is the image: four thick bars from one zero rule, each with its value and name set directly after the bar end.
Share takes run every bar on an engraved full-width track that is 100% of the market (the engraving is the
market, not decoration); amount takes share one zero-based scale with no track. Gold guilloche border, nothing
else. Spec keys read: rows, source, form, headline, a3.{headline, hero, lead, prior_mark}.
"""
import math

FIELD, DEEP, LINE, CREAM, GOLD, SOFT = '#2E6A4E', '#1F4E38', '#3B7759', '#F3ECD9', '#F2B33D', '#CFE0D3'


def _band(x, y, w, h, horizontal=True, n=5, lam=50):
    """Guilloche braid: n phase-shifted sinusoids inside a w x h strip."""
    out = []
    L = w if horizontal else h
    A = (h if horizontal else w) / 2 - 2
    for k in range(n):
        ph = 2 * math.pi * k / n
        pts = []
        for i in range(0, int(L) + 4, 4):
            v = A * math.sin(2 * math.pi * i / lam + ph)
            pts.append((x + i, y + h / 2 + v) if horizontal else (x + w / 2 + v, y + i))
        out.append('<path d="M' + ' L'.join(f'{a:.1f},{b:.1f}' for a, b in pts) + '" stroke-width="1.8"/>')
    return ''.join(out)


def _engrave(x, y, w, h):
    """The 100% track as banknote engraving: stacked waves across the full width (texture inside the scale)."""
    out = []
    n = 7
    for k in range(n):
        yy = y + 8 + k * (h - 16) / (n - 1)
        pts = [(x + i, yy + 7 * math.sin(2 * math.pi * i / 64 + k * .9)) for i in range(0, int(w) + 4, 4)]
        out.append('<path d="M' + ' L'.join(f'{a:.1f},{b:.1f}' for a, b in pts) + '" stroke-width="2"/>')
    return ''.join(out)


def design(s, ctx):
    e, f, W, H = ctx['esc'], ctx['fonts'], ctx['W'], ctx['H']
    a3 = s.get('a3', {})
    rows = s.get('rows', [])[:5]
    share = all(r['display'].endswith('%') for r in rows)
    x0, full = 96, W - 192                      # zero rule and the 100% width
    span = full if share else full - 300        # amounts: largest bar leaves room for its label block
    scale = 100 if share else max(r['value'] for r in rows)
    bh, gap = 124, 52
    top = 1290 - len(rows) * bh - (len(rows) - 1) * gap   # bars sit just above the footer
    svg, html = [], []
    for i, r in enumerate(rows):
        y = top + i * (bh + gap)
        w = span * r['value'] / scale
        hi = r.get('highlight')
        if share:
            svg.append(f'<rect x="{x0}" y="{y}" width="{full}" height="{bh}" fill="{DEEP}"/>'
                       f'<g stroke="{LINE}" fill="none">{_engrave(x0, y, full, bh)}</g>')
        svg.append(f'<rect x="{x0}" y="{y}" width="{w:.1f}" height="{bh}" fill="{GOLD if hi else CREAM}"/>')
        lab = r.get('short') if (len(r['label']) > 16 and r.get('short')) else r['label']
        html.append(f'<div class="lb{" hi" if hi else ""}" style="left:{x0 + w + 22:.1f}px;top:{y:.0f}px;height:{bh}px">'
                    f'<p class="v">{e(r["display"])}</p><p class="n">{e(lab)}</p></div>')
        if r.get('prior') is not None:
            px = x0 + span * r['prior'] / scale
            svg.append(f'<rect x="{px - 3:.1f}" y="{y - 64}" width="6" height="{bh + 64}" fill="{DEEP}"/>')
            html.append(f'<p class="pm" style="left:{px - 3:.1f}px;top:{y - 74:.0f}px">{e(a3.get("prior_mark", ""))}</p>')
    svg.append(f'<rect x="{x0 - 6}" y="{top - 20}" width="6" height="{len(rows) * (bh + gap) - gap + 40}" fill="{CREAM}"/>')
    m = 20
    border = (_band(m, m, W - 2 * m, 30) + _band(m, H - m - 30, W - 2 * m, 30)
              + _band(m, m, 30, H - 2 * m, False) + _band(W - m - 30, m, 30, H - 2 * m, False))
    art = (f'<svg class="art" width="{W}" height="{H}" viewBox="0 0 {W} {H}">'
           f'<g fill="none" stroke="{GOLD}">{border}<rect x="{m + 40}" y="{m + 40}" width="{W - 2 * m - 80}" '
           f'height="{H - 2 * m - 80}" stroke-width="2.5"/></g>{"".join(svg)}</svg>')
    hero = a3.get('hero')
    if hero:
        head = (f'<p class="lead">{e(a3.get("lead", ""))}</p>' if a3.get('lead') else '') + f'<h1 class="big">{e(hero)}</h1>'
    else:
        head = f'<h1>{e(a3.get("headline", s["headline"]))}</h1>'
    css = f"""@font-face{{font-family:Gloock;src:url('file://{f}/Gloock-Regular.ttf')}}
@font-face{{font-family:SS4;src:url('file://{f}/SourceSerif4-VF.ttf');font-weight:200 900}}
.card{{background:{FIELD};color:{CREAM};font-family:SS4;font-variant-numeric:lining-nums tabular-nums}}
.art{{position:absolute;left:0;top:0}}
.top{{position:absolute;left:100px;right:100px;top:96px}}
.meta{{font:700 34px/1 SS4;letter-spacing:.16em;text-transform:uppercase;color:{GOLD}}}
h1{{font:400 168px/.95 Gloock;letter-spacing:-.02em;margin-top:44px}}
h1.big{{font-size:250px;line-height:.9;color:{GOLD};margin-top:70px}}
.lead{{font:600 56px/1.1 SS4;margin-top:56px}}
.lb{{position:absolute;display:flex;flex-direction:column;justify-content:center;white-space:nowrap}}
.v{{font:400 78px/1 Gloock}} .n{{font:600 46px/1.05 SS4;margin-top:16px;color:{SOFT}}}
.hi .v,.hi .n{{color:{GOLD}}}
.pm{{position:absolute;padding-left:18px;font:600 46px/1 SS4;color:{CREAM};white-space:nowrap}}
.foot{{position:absolute;left:100px;right:100px;bottom:92px;display:flex;justify-content:space-between;gap:24px;font:400 34px/1.2 SS4;color:{SOFT}}}
.foot .by{{color:{GOLD};font-weight:600;white-space:nowrap}}"""
    body = (f'{art}<div class="top"><p class="meta">{e(s.get("form", "Tokenization"))}</p>{head}</div>'
            + ''.join(html)
            + f'<div class="foot"><p>{e(s["source"])}</p><p class="by">Rahil Bhavan</p></div>')
    return {'css': css, 'html': body, 'lines': 2}
