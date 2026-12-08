"""Green-Bar Printout, iteration 3: the evidence is the image, printed full-bleed on tractor-feed paper.

design-owner: X desk lane cards, Rahil's Nov 25, 2026 override of Proofline for these cards.
design-owner: rahil-design because voice, provenance and review stay rahil-design's; the look is the lane override.
design-lint: allow approved lane override

Iteration 3 of ai_b. The whole sheet is green-bar paper (quiet bands everywhere, sprocket strips in a darker
mid-grey so the card has an edge in both dark and light feeds). One monospace, Martian Mono, with tightened word
spacing. Hero: the spec headline starts with lockup.big, printed huge; the rest of the sentence follows.
The data is the giant shape:
- scale 'share': three thick solid bars on a 0-100 track (red only for the highlighted row), values printed inside.
- scale 'whole': one continuous row of tall cells, one per item, grouped by row; highlighted groups red with their
  counts printed large above and labels below; the rest ink.
Spec keys read: headline, lockup{big, hl}, rows (label, value, display, highlight), scale, source.
"""

PAPER, BAND, INK, RED, MUTE, TRACK, STRIP, HOLE = ('#F1EFE4', '#D9E7D1', '#1D231E', '#C2321E', '#4E584D',
                                                  '#C4CDBE', '#A3B19E', '#1D231E')
BH = 64
XW = 1052


def _share(s, e):
    out = []
    for r in s['rows']:
        hi = r.get('highlight')
        w = XW * r['value'] / 100
        out.append(f'<div class="srow"><p class="lab">{e(r["label"])}</p>'
                   f'<div class="track"><div class="fill{" hl" if hi else ""}" style="width:{w:.1f}px">'
                   f'<span class="sv">{e(r["display"])}</span></div></div></div>')
    return f'<div class="chart share">{"".join(out)}</div>'


def _whole(s, e):
    rows = s['rows']
    n = sum(r['value'] for r in rows)
    gapc = 1.4
    pitch = XW / (n + gapc * (len(rows) - 1) - 0.3)
    cw = pitch * .7
    H = 680
    cells, tops, bots, x = [], [], [], 0.0
    for k, r in enumerate(rows):
        if k: x += pitch * gapc
        x0, fill, hi = x, RED if r.get('highlight') else INK, r.get('highlight')
        for _ in range(r['value']):
            cells.append(f'<rect x="{x:.1f}" y="0" width="{cw:.1f}" height="{H}" fill="{fill}"/>'); x += pitch
        tops.append(f'<span class="gc{" hl" if hi else ""}" style="left:{x0:.0f}px">{e(r["display"])}</span>')
        bots.append(f'<span class="gl{" hl" if hi else ""}" style="left:{x0:.0f}px">{e(r["label"])}</span>')
    svg = f'<svg width="{XW}" height="{H}" style="display:block">{"".join(cells)}</svg>'
    return f'<div class="chart whole"><div class="gtop">{"".join(tops)}</div>{svg}<div class="gbot">{"".join(bots)}</div></div>'


def design(s, ctx):
    e, f = ctx['esc'], ctx['fonts']
    lk = s.get('lockup', {})
    big = lk.get('big', '')
    rest = s['headline'][len(big):].strip() if big and s['headline'].startswith(big) else s['headline']
    whole = s.get('scale') == 'whole'
    chart = _whole(s, e) if whole else _share(s, e)
    holes = f'radial-gradient(circle at 26px 32px,{HOLE} 0 10px,transparent 11px)'
    css = f"""
@font-face{{font-family:MM;src:url('file://{f}/MartianMono-VF.ttf');font-weight:100 800;font-stretch:75% 112.5%}}
.card{{background:repeating-linear-gradient(180deg,{BAND} 0 {BH}px,{PAPER} {BH}px {BH*2}px);color:{INK};font-family:MM;
  padding:0 64px 0 84px;display:flex;flex-direction:column}}
.feed{{position:absolute;top:0;bottom:0;width:54px;background:{STRIP};background-image:{holes};background-size:54px {BH}px}}
.feed.l{{left:0}} .feed.r{{right:0;background-position:2px 0}}
.hdr{{position:relative;display:flex;justify-content:space-between;align-items:center;height:{BH}px;
  font:700 34px/1 MM;font-stretch:75%;letter-spacing:.06em;text-transform:uppercase}}
.hdr .nm{{color:{MUTE}}}
.lock{{display:flex;align-items:flex-end;gap:30px;margin-top:{BH//2}px}}
.big{{font:800 {'250' if whole else '300'}px/.78 MM;font-stretch:112.5%;letter-spacing:-16px;margin-left:-10px;white-space:nowrap;
  color:{RED if lk.get('hl') else INK}}}
h1{{font:800 54px/1.08 MM;font-stretch:75%;letter-spacing:-1.5px;word-spacing:-.32em;text-wrap:balance;max-width:{'600' if whole else '560'}px;padding-bottom:4px}}
.body{{margin:auto 0}}
.srow+.srow{{margin-top:34px}}
.lab{{font:700 40px/1 MM;font-stretch:75%;word-spacing:-.3em;margin-bottom:12px}}
.track{{height:172px;background:{TRACK}}}
.fill{{height:100%;background:{INK};display:flex;align-items:center;justify-content:flex-end;padding-right:22px}}
.fill.hl{{background:{RED}}}
.sv{{font:800 76px/1 MM;font-stretch:87.5%;letter-spacing:-3px;color:{PAPER}}}
.gtop,.gbot{{position:relative;height:84px}} .gbot{{height:52px;margin-top:14px}}
.gc{{position:absolute;bottom:10px;font:800 76px/1 MM;font-stretch:87.5%;letter-spacing:-3px}}
.gl{{position:absolute;top:0;font:700 36px/1.1 MM;font-stretch:75%;word-spacing:-.3em;white-space:nowrap}}
.hl{{color:{RED}}} .fill.hl{{color:inherit}}
.foot{{margin:0 0 40px;font:400 34px/1.25 MM;font-stretch:75%;word-spacing:-.25em;color:{MUTE};padding-top:14px}}
"""
    html = (f'<i class="feed l"></i><i class="feed r"></i>'
            f'<div class="hdr" style="margin-top:{BH//2}px"><span>AI engineering</span><span class="nm">Rahil Bhavan</span></div>'
            f'<div class="lock" data-overlap="numeral box"><span class="big">{e(big)}</span><h1>{e(rest)}</h1></div>'
            f'<div class="body">{chart}</div><p class="foot" data-meta="source">{e(s["source"])}</p>')
    return {'css': css, 'html': html, 'lines': 3}
