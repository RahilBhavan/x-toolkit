"""Green-Bar Printout, round 2: the finding as one printed line, the data as dots and one cell per item.

design-owner: X desk lane cards, Rahil's Nov 25, 2026 override of Proofline for these cards.
design-owner: rahil-design because voice, provenance and review stay rahil-design's; the look is the lane override.
design-lint: allow approved lane override

Round 2 of ai_b. Tractor-feed paper and one monospace (Martian Mono) stay. The headline and the number lockup are now
one statement: the spec headline begins with lockup.big, which prints huge; the rest of the sentence prints under it.
Red is reserved for the highlighted subject (rows/parts with `highlight`, lockup with `hl`). Green bands run only
through the masthead; the data sits on plain paper. No dek, legend or caption: the post carries the context.
Scales: 'share' = one dot field per row inside a faint dotted whole (0 to 100); 'whole' = one printed cell per item,
rows laid end to end as groups, highlighted groups red and labelled by name, the rest ink.
Spec keys read: ai_b2.chart_label (optional, share scale), headline, rows (label, value, display, highlight), scale, lockup{big, hl}, source.
"""

PAPER, BAND, INK, RED, MUTE, FAINT, HOLE = '#F4F1E7', '#E1ECDB', '#1D231E', '#C2321E', '#5C665B', '#C9CFC4', '#2E332D'
BH = 64          # band height = one print line
X0, XW = 84, 1052  # text column: left edge and width


def _dots(pid, colour):
    return (f'<pattern id="{pid}" width="10" height="10" patternUnits="userSpaceOnUse">'
            f'<circle cx="5" cy="5" r="3.6" fill="{colour}"/></pattern>')


def _share(s, e):
    out = []
    for i, r in enumerate(s['rows']):
        hi = r.get('highlight'); c = RED if hi else INK
        w = XW * r['value'] / 100
        svg = (f'<svg width="{XW}" height="90"><defs>{_dots(f"a{i}", c)}{_dots(f"m{i}", FAINT)}</defs>'
               f'<rect width="{XW}" height="90" fill="url(#m{i})"/><rect width="{w:.1f}" height="90" fill="url(#a{i})"/></svg>')
        out.append(f'<div class="row"><div class="rec"><span class="lab">{e(r["label"])}</span>'
                   f'<span class="val{" hl" if hi else ""}">{e(r["display"])}</span></div>{svg}</div>')
    cap = s.get('ai_b2', {}).get('chart_label')
    head = f'<p class="clab">{e(cap)}</p>' if cap else ''
    return f'<div class="chart share">{head}{"".join(out)}</div>'


def _whole(s, e):
    rows = s['rows']
    n, groups = sum(r['value'] for r in rows), len(rows)
    gapc = 1.6                                   # a group gap, in cells
    pitch = XW / (n + gapc * (groups - 1))
    cw, H = max(pitch - 5, 3), 300
    cells, labels, x = [], [], 0.0
    for k, r in enumerate(rows):
        if k: x += pitch * gapc
        x0, fill = x, RED if r.get('highlight') else INK
        for _ in range(r['value']):
            cells.append(f'<rect x="{x:.1f}" y="0" width="{cw:.1f}" height="{H}" fill="{fill}"/>'); x += pitch
        labels.append(f'<span class="gl{" hl" if r.get("highlight") else ""}" style="left:{x0:.0f}px">{e(r["label"])}</span>')
    svg = f'<svg width="{XW}" height="{H}">{"".join(cells)}</svg>'
    return f'<div class="chart whole">{svg}<div class="glabs">{"".join(labels)}</div></div>'


def design(s, ctx):
    e, f = ctx['esc'], ctx['fonts']
    lk = s.get('lockup', {})
    big = lk.get('big', '')
    rest = s['headline'][len(big):].strip() if big and s['headline'].startswith(big) else s['headline']
    holes = f'radial-gradient(circle at 26px 32px,{HOLE} 0 10px,transparent 11px)'
    chart = _whole(s, e) if s.get('scale') == 'whole' else _share(s, e)
    css = f"""
@font-face{{font-family:MM;src:url('file://{f}/MartianMono-VF.ttf');font-weight:100 800;font-stretch:75% 112.5%}}
.card{{background:{PAPER};color:{INK};font-family:MM;padding:0 64px 0 {X0}px;display:flex;flex-direction:column}}
.mast{{position:absolute;left:0;right:0;top:0;height:{BH*7}px;background:repeating-linear-gradient(180deg,{BAND} 0 {BH}px,{PAPER} {BH}px {BH*2}px)}}
.feed{{position:absolute;top:0;bottom:0;width:52px;background:{PAPER};background-image:{holes};background-size:52px {BH}px}}
.feed.l{{left:0;border-right:3px dashed {FAINT}}} .feed.r{{right:0;border-left:3px dashed {FAINT}}}
.hdr{{position:relative;display:flex;justify-content:space-between;align-items:center;height:{BH}px;margin-top:{BH//2}px;
  font:600 34px/1 MM;font-stretch:75%;letter-spacing:.06em;text-transform:uppercase}}
.hdr .nm{{color:{MUTE}}}
.lock{{position:relative;margin-top:{BH}px}}
.big{{display:block;height:{BH*4}px;font:800 330px/{BH*4}px MM;font-stretch:112.5%;letter-spacing:-18px;margin-left:-10px;color:{RED if lk.get('hl') else INK}}}
h1{{position:relative;font:800 64px/1.12 MM;font-stretch:75%;letter-spacing:-1.5px;margin-top:44px;max-width:900px}}
.body{{position:relative;margin:auto 0}}
.clab{{font:800 38px/1.1 MM;font-stretch:75%;text-transform:uppercase;letter-spacing:.04em;padding-bottom:12px;margin-bottom:28px;border-bottom:3px solid {INK}}}
.share .row+.row{{margin-top:52px}}
.rec{{display:flex;justify-content:space-between;align-items:baseline;margin-bottom:12px}}
.lab{{font:600 38px/1.1 MM;font-stretch:75%;color:{MUTE}}}
.val{{font:800 50px/1 MM;font-stretch:87.5%}} .hl{{color:{RED}}}
.glabs{{position:relative;height:56px;margin-top:16px}}
.gl{{position:absolute;top:0;font:700 36px/1.1 MM;font-stretch:75%;white-space:nowrap;color:{MUTE}}} .gl.hl{{color:{RED}}}
.foot{{margin:0 0 40px;border-top:3px dashed {FAINT};padding-top:14px;font:400 34px/1.3 MM;font-stretch:75%;color:{MUTE}}}
"""
    html = (f'<i class="mast"></i><i class="feed l"></i><i class="feed r"></i>'
            f'<div class="hdr"><span>AI engineering</span><span class="nm">Rahil Bhavan</span></div>'
            f'<div class="lock" data-overlap="numeral box"><span class="big">{e(big)}</span></div>'
            f'<h1>{e(rest)}</h1><div class="body">{chart}</div><p class="foot" data-meta="source">{e(s["source"])}</p>')
    return {'css': css, 'html': html, 'lines': 2}
