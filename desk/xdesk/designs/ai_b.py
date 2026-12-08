"""Green-Bar Printout: the machine's own report, on tractor-feed paper, in a two-colour ribbon.

design-owner: X desk lane cards, Rahil's Nov 25, 2026 override of Proofline for these cards.
design-owner: rahil-design because voice, provenance and review stay rahil-design's; the look is the lane override.
design-lint: allow approved lane override

Idea: the agents write, so the card is what they print. Continuous-feed green-bar paper with sprocket strips and
perforations, every word in one monospace (Martian Mono, widened for the lockup), black ribbon for the record and
red ribbon for the one figure that matters. The number lockup borrows Son Daven's "UP TO 30%" pattern: a tiny
caption sitting on a monumental number. Charts are dot-matrix: shares print as a dot field inside a dotted whole;
counts print one cell per item on the monospace grid, so the bar is literally a tally.
Spec keys read: headline, dek, rows (label, value, display, highlight, parts[label, value, hl]), scale, lockup{big,
small}, note, source, form, form_right.
"""

PAPER, BAND, INK, RED, MUTE, HOLE = '#F4F1E7', '#DDEAD6', '#1D231E', '#C2321E', '#566055', '#2E332D'
BH = 64  # band height = the print line


def _dots(pid, colour):
    return (f'<pattern id="{pid}" width="10" height="10" patternUnits="userSpaceOnUse">'
            f'<circle cx="5" cy="5" r="3.6" fill="{colour}"/></pattern>')


def _chart(s, e):
    rows, share = s.get('rows', []), s.get('scale') == 'share'
    out = []
    if share:
        W, H = 1050, 60
        for i, r in enumerate(rows):
            hi = r.get('highlight'); c = RED if hi else INK
            w = round(W * r['value'] / 100 / 10) * 10 if False else W * r['value'] / 100
            svg = (f'<svg width="{W}" height="{H}"><defs>{_dots("a"+str(i), c)}{_dots("m"+str(i), "#B9C2B6")}</defs>'
                   f'<rect width="{W}" height="{H}" fill="url(#m{i})"/><rect width="{w:.1f}" height="{H}" fill="url(#a{i})"/></svg>')
            out.append(f'<div class="row"><div class="rec"><span class="lab{" hl" if hi else ""}">{e(r["label"])}</span>'
                       f'<span class="lead"></span><span class="val{" hl" if hi else ""}">{e(r["display"])}</span></div>{svg}</div>')
        return ''.join(out)
    top = max(r['value'] for r in rows)
    pitch = min(30, int(900 / top))
    cw, H = pitch - 8, 46
    for i, r in enumerate(rows):
        parts = r.get('parts') or [{'label': '', 'value': r['value'], 'hl': r.get('highlight')}]
        cells, labels, n = [], [], 0
        gap = 0
        for k, p in enumerate(parts):
            if k: gap += pitch // 2  # a half-cell gap between days
            x0 = n * pitch + gap
            for _ in range(p['value']):
                cells.append(f'<rect x="{n*pitch+gap}" y="0" width="{cw}" height="{H}" fill="{RED if p.get("hl") else INK}"/>'); n += 1
            if len(parts) > 1 and p.get('hl'):
                labels.append(f'<span class="pl" style="left:{x0}px">{e(p["label"])}</span>')
        W = max(n * pitch + gap - 8, pitch)
        svg = f'<svg width="{W}" height="{H}">{"".join(cells)}</svg>'
        hi = r.get('highlight')
        pl = f'<div class="parts">{"".join(labels)}</div>' if labels else ''
        out.append(f'<div class="row"><div class="rec"><span class="lab">{e(r["label"])}</span></div>'
                   f'<div class="tally">{svg}<span class="val{" hl" if hi else ""}">{e(r["display"])}</span></div>{pl}</div>')
    return ''.join(out)


def design(s, ctx):
    e, f = ctx['esc'], ctx['fonts']
    lk = s.get('lockup', {})
    holes = 'radial-gradient(circle at 26px 32px,{h} 0 11px,transparent 12px)'.format(h=HOLE)
    css = f"""
@font-face{{font-family:MM;src:url('file://{f}/MartianMono-VF.ttf');font-weight:100 800;font-stretch:75% 112.5%}}
.card{{background:repeating-linear-gradient(180deg,{BAND} 0 {BH}px,{PAPER} {BH}px {BH*2}px);color:{INK};
  font-family:MM;padding:32px 64px 0 84px;display:flex;flex-direction:column}}
.feed{{position:absolute;top:0;bottom:0;width:52px;background:{PAPER};background-image:{holes};background-size:52px {BH}px}}
.feed.l{{left:0;border-right:3px dashed #A9B3A6}} .feed.r{{right:0;border-left:3px dashed #A9B3A6}}
.hdr{{display:flex;justify-content:space-between;font:600 34px/{BH}px MM;font-stretch:75%;letter-spacing:.04em;text-transform:uppercase;height:{BH}px}}
.lock{{margin-top:{BH//2}px;display:flex;align-items:flex-end;gap:36px;height:{BH*4}px}}
.cap{{font:600 36px/1.3 MM;font-stretch:75%;text-transform:uppercase;letter-spacing:.02em;padding-bottom:30px;flex:1}}
.big{{font:800 300px/1 MM;font-stretch:112.5%;letter-spacing:-16px;color:{RED};white-space:nowrap;padding-bottom:0}}
h1{{font:800 60px/{BH}px MM;font-stretch:75%;letter-spacing:-1px;margin-top:{BH//2}px;max-width:1050px;text-wrap:balance}}
.dek{{font:400 34px/1.3 MM;font-stretch:75%;color:{MUTE};margin-top:{BH//4}px}}
.chart{{margin-top:34px;display:flex;flex-direction:column;gap:{'34' if s.get('scale') == 'share' else '22'}px}} .body{{margin:auto 0}}
.rec{{display:flex;align-items:baseline;gap:14px;font:600 36px/1.2 MM;font-stretch:75%;margin-bottom:8px}}
.lead{{flex:1;border-bottom:4px dotted {MUTE};transform:translateY(-8px)}}
.val{{font:800 44px/1 MM;font-stretch:100%}} .hl{{color:{RED}}}
.tally{{display:flex;align-items:center;gap:22px}} .tally .val{{font-size:46px}}
.parts{{position:relative;height:40px;margin-top:4px}}
.pl{{position:absolute;top:0;font:600 34px/1.1 MM;font-stretch:75%;color:{RED};white-space:nowrap}}
.note{{font:600 36px/1.3 MM;font-stretch:75%;margin-top:22px}}
.foot{{margin-top:0;margin-bottom:40px;border-top:4px dashed {INK};padding-top:12px;font:400 34px/1.3 MM;font-stretch:75%;color:{INK}}}
"""
    note = f'<p class="note">{e(s["note"])}</p>' if s.get('note') else ''
    html = (f'<i class="feed l"></i><i class="feed r"></i>'
            f'<div class="hdr"><span>Rahil Bhavan</span><span>{e(s.get("form_right", ""))}</span></div>'
            f'<div class="lock" data-overlap="caption sits on the number"><span class="big">{e(lk.get("big", s.get("hero", "")))}</span>'
            f'<span class="cap">{e(lk.get("small", ""))}</span></div>'
            f'<h1>{e(s["headline"])}</h1><div class="body"><p class="dek">{e(s["dek"])}</p>'
            f'<div class="chart">{_chart(s, e)}</div>{note}</div><p class="foot">{e(s["source"])}</p>')
    return {'css': css, 'html': html, 'lines': 2}
