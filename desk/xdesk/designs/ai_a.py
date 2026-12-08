"""Lab Notebook: an agent lab notebook on graph paper, pen-ruled hatched bars, a huge italic result.

design-owner: X desk lane cards, Rahil's Nov 25, 2026 override of Proofline for these cards.
design-owner: rahil-design because voice, provenance and review stay rahil-design's; the look is the lane override.
design-lint: allow approved lane override

Idea: every take is one notebook entry. Blue-black fountain-pen ink on squared paper with a red margin rule; the
result is written large in italic (Zero University's scale contrast: one huge italic word set against small words),
and the chart is hand-ruled: outlined boxes with pen hatching, the key value circled in red pen.
Spec keys read: headline, dek, rows (label, value, display, highlight, parts[label, value, hl]), scale ('share' draws
each row as a share of a whole box, 'count' draws bars from a common zero), lockup{big, small}, note, source,
form, form_right.
"""

PAPER, GRID, INK, RED, SOFT = '#F2EEE3', '#C3D3DA', '#16233F', '#B5321F', '#5B6478'


def _hatch(pid, colour, gap=11, w=3):
    return (f'<pattern id="{pid}" width="{gap}" height="{gap}" patternUnits="userSpaceOnUse" patternTransform="rotate(-38)">'
            f'<line x1="0" y1="0" x2="0" y2="{gap}" stroke="{colour}" stroke-width="{w}"/></pattern>')


def _chart(s, e):
    rows, share = s.get('rows', []), s.get('scale') == 'share'
    top = 100 if share else max(r['value'] for r in rows)
    W, BH = (1072, 66) if share else (920, 50)
    out = []
    for i, r in enumerate(rows):
        hi = r.get('highlight')
        col = RED if hi else INK
        svg = [f'<defs>{_hatch(f"h{i}", INK)}{_hatch(f"r{i}", RED)}</defs>']
        if share:  # the whole, ruled as an empty box; the share hatched inside it
            svg.append(f'<rect x="1.5" y="1.5" width="{W-3}" height="{BH-3}" fill="none" stroke="{INK}" stroke-width="3"/>')
            post = f'<line x1="{W/2}" y1="-4" x2="{W/2}" y2="{BH+4}" stroke="{INK}" stroke-width="2.5" stroke-dasharray="7 7"/>'
        parts = r.get('parts') or [{'value': r['value'], 'hl': hi}]
        x, labels = 0.0, []
        for k, p in enumerate(parts):
            w = W * p['value'] / top
            fill = f'r{i}' if p.get('hl') else f'h{i}'
            stroke = RED if p.get('hl') else INK
            if w > 0:
                svg.append(f'<rect x="{x+1.5:.1f}" y="1.5" width="{max(w-3,2):.1f}" height="{BH-3}" fill="url(#{fill})" stroke="{stroke}" stroke-width="3"/>')
            if r.get('parts') and len(parts) > 1:
                labels.append(f'<span class="pl{" hl" if p.get("hl") else ""}" style="left:{x:.0f}px;width:{w:.0f}px">'
                              f'{e(p["label"]) if p.get("hl") else ""}</span>')
            x += w
        if share: svg.append(post)  # pencil line at half of the whole
        bar = f'<svg width="{W}" height="{BH}" viewBox="0 0 {W} {BH}" style="overflow:visible">{"".join(svg)}</svg>'
        circ = ''
        if hi and share:  # red pen ring around the circled reading
            circ = '<svg class="ring" viewBox="0 0 220 120"><ellipse cx="110" cy="60" rx="104" ry="52" fill="none" stroke="#B5321F" stroke-width="4" transform="rotate(-4 110 60)"/></svg>'
        pl = f'<div class="parts">{"".join(labels)}</div>' if labels else ''
        if share:
            out.append(f'<div class="row{" hi" if hi else ""}"><div class="rh"><span class="rl">{e(r["label"])}</span>'
                       f'<span class="rw">{circ}<span class="rv" style="color:{col}">{e(r["display"])}</span></span></div>{bar}{pl}</div>')
        else:  # counts: the value sits at the end of its own bar
            end = W * r['value'] / top
            out.append(f'<div class="row{" hi" if hi else ""}"><div class="rh"><span class="rl">{e(r["label"])}</span></div>'
                       f'<div class="cb">{bar}<span class="rv cv" style="color:{col};left:{end+18:.0f}px">{e(r["display"])}</span></div>{pl}</div>')
    if share:
        out.insert(0, f'<span class="halfm" style="left:{W/2 - 44:.0f}px">half</span>')
    return ''.join(out)


def design(s, ctx):
    e, f = ctx['esc'], ctx['fonts']
    lk = s.get('lockup', {})
    css = f"""
@font-face{{font-family:IS;src:url('file://{f}/InstrumentSerif-Regular.ttf')}}
@font-face{{font-family:ISI;src:url('file://{f}/InstrumentSerif-Italic.ttf')}}
@font-face{{font-family:NR;src:url('file://{f}/Newsreader-opsz-wght.ttf');font-weight:200 800}}
@font-face{{font-family:NRI;src:url('file://{f}/Newsreader-Italic-opsz-wght.ttf');font-weight:200 800}}
.card{{background:{PAPER};color:{INK};padding:40px 64px 0 64px;display:flex;flex-direction:column;
  background-image:linear-gradient({GRID} 1.5px,transparent 1.5px),linear-gradient(90deg,{GRID} 1.5px,transparent 1.5px);
  background-size:40px 40px;background-position:-1px 19px}}
.margin{{position:absolute;top:0;bottom:0;left:30px;width:9px;border-left:2.5px solid {RED};border-right:2.5px solid {RED};opacity:.75}}
.punch{{position:absolute;left:0;width:22px;height:44px;border-radius:0 22px 22px 0;background:#D9D3C2}}
.meta{{display:flex;justify-content:space-between;align-items:baseline;font:400 34px/1 NRI;font-variation-settings:'opsz' 14;color:{SOFT};
  padding-bottom:14px;border-bottom:2.5px solid {INK}}}
.meta b{{font:600 34px/1 NR;font-variation-settings:'opsz' 14;color:{INK};letter-spacing:.01em}}
h1{{text-wrap:balance;font:400 104px/.96 IS;letter-spacing:-1.5px;margin-top:40px;max-width:1040px}}
.lock{{display:flex;align-items:flex-end;gap:30px;margin-top:36px}}
.big{{font:400 340px/.74 ISI;letter-spacing:-6px;color:{RED};white-space:nowrap;padding:0 16px 0 10px}}
.small{{font:400 46px/1.12 NRI;font-variation-settings:'opsz' 36;padding-bottom:6px;max-width:470px}}
.dek{{font:400 36px/1.25 NR;font-variation-settings:'opsz' 18;color:{SOFT};margin-top:44px}}
.chart{{position:relative;margin-top:22px;display:flex;flex-direction:column;gap:30px}}
.halfm{{position:absolute;top:-2px;width:88px;text-align:center;font:400 36px/1 NRI;color:{SOFT}}}
.key{{display:flex;align-items:center;gap:16px;font:400 36px/1.2 NRI;color:{RED};margin-top:16px}} .key i{{width:56px;height:34px;border:3px solid {RED};background:repeating-linear-gradient(-52deg,{RED} 0 3px,transparent 3px 11px)}}
.cb{{position:relative;height:50px;margin-top:4px}} .rv.cv{{position:absolute;top:50%;transform:translateY(-50%);font-size:54px}}
.rh{{display:flex;justify-content:space-between;align-items:baseline;margin-bottom:8px}}
.rl{{font:500 38px/1.1 NR;font-variation-settings:'opsz' 24}}
.rv{{position:relative;font:400 64px/1 ISI}}
.rw{{position:relative}} .ring{{position:absolute;left:-46px;top:-26px;width:190px;height:110px}}
.parts{{position:relative;height:42px;margin-top:2px}}
.pl{{position:absolute;top:0;font:500 34px/1.2 NRI;color:{RED};white-space:nowrap}}
.note{{font:400 40px/1.2 NRI;margin-top:18px}}
.body{{margin:auto 0}} .src{{margin-top:0;margin-bottom:42px;padding-top:14px;border-top:2.5px solid {INK};font:400 34px/1.25 NR;font-variation-settings:'opsz' 14;color:{SOFT}}}
"""
    punches = ''.join(f'<i class="punch" style="top:{y}px"></i>' for y in (300, 740, 1180))
    note = f'<p class="note">{e(s["note"])}</p>' if s.get('note') else ''
    k = s.get('ai_a', {}).get('key')
    key = f'<p class="key"><i></i>{e(k)}</p>' if k else ''
    html = (f'<i class="margin"></i>{punches}'
            f'<div class="meta"><b>Rahil Bhavan, agent notebook</b><span>{e(s.get("form_right", ""))}</span></div>'
            f'<h1>{e(s["headline"])}</h1>'
            f'<div class="lock" data-overlap="display glyph box"><span class="big">{e(lk.get("big", s.get("hero", "")))}</span><span class="small">{e(lk.get("small", ""))}</span></div>'
            f'<div class="body"><p class="dek">{e(s["dek"])}</p>{key}<div class="chart">{_chart(s, e)}</div>{note}</div>'
            f'<p class="src">{e(s["source"])}</p>')
    return {'css': css, 'html': html, 'lines': 2}
