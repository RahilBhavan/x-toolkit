"""Punched Card: monumental condensed caps on black over a manila card where every hole is one unit.

design-owner: X desk lane cards, Rahil's Nov 25, 2026 override of Proofline for these cards.
design-owner: rahil-design because voice, provenance and review stay rahil-design's; the look is the lane override.
design-lint: allow approved lane override

Idea: the oldest machine-readable record is the punched card, and an agent's work is still a stack of records. The
headline is set like Santioni's monument: tall condensed caps in bone on black, tiny corner meta, a lot of dark air.
Below, one manila card with a clipped corner carries the chart: every hole is one unit (1 point of share, or 1 pull
request), so the punched run is the bar, and the black of the desk shows through the holes. Holes for the key
figure are punched; the rest of the card stays printed but unpunched. One vermilion accent marks the answer.
Spec keys read: headline, dek, rows (label, value, display, highlight, parts[label, value, hl]), scale, lockup{big,
small}, note, source, form, form_right.
"""

BLACK, BONE, CARD, CARDINK, PRINT, VERM = '#121212', '#EEE7D8', '#E4D3A6', '#2A2418', '#C2AE7C', '#E0471D'


def _holes(n_total, punched, pitch, w, h, hl_set=None, gaps=()):
    """n_total printed slots; slot i is punched when i < punched. hl_set: indices drawn vermilion-edged."""
    out, x = [], 0.0
    for i in range(n_total):
        if i in gaps: x += pitch * 0.6
        if i < punched:
            out.append(f'<rect x="{x:.1f}" y="0" width="{w}" height="{h}" rx="1" fill="{BLACK}"/>')
        else:
            out.append(f'<rect x="{x+1:.1f}" y="1" width="{w-2}" height="{h-2}" rx="1" fill="none" stroke="{PRINT}" stroke-width="2"/>')
        x += pitch
    return ''.join(out), x


def _chart(s, e):
    rows, share = s.get('rows', []), s.get('scale') == 'share'
    out = []
    if share:  # 100 slots a row: each slot is one point of share
        pitch, w, h = 9.6, 5, 56
        for r in rows:
            hi = r.get('highlight')
            body, W = _holes(100, r['value'], pitch, w, h)
            out.append(f'<div class="row"><div class="rh"><span class="rl">{e(r["label"])}</span>'
                       f'<span class="rv{" hl" if hi else ""}">{e(r["display"])}</span></div>'
                       f'<svg width="{W:.0f}" height="{h}">{body}</svg></div>')
        return ''.join(out)
    top = max(r['value'] for r in rows)
    pitch = min(30.0, 860 / top)
    w, h = round(pitch * .5), 50
    for r in rows:
        parts = r.get('parts') or [{'label': '', 'value': r['value'], 'hl': r.get('highlight')}]
        cells, labels, x = [], [], 0.0
        for k, p in enumerate(parts):
            if k: x += pitch * .6
            x0 = x
            for _ in range(p['value']):
                if p.get('hl'):
                    cells.append(f'<rect x="{x:.1f}" y="0" width="{w}" height="{h}" rx="1" fill="{BLACK}"/>')
                else:
                    cells.append(f'<rect x="{x:.1f}" y="0" width="{w}" height="{h}" rx="1" fill="{CARDINK}" fill-opacity=".38"/>')
                x += pitch
            if len(parts) > 1 and p.get('hl'):
                labels.append(f'<span class="pl" style="left:{x0:.0f}px">{e(p["label"])}</span>')
        hi = r.get('highlight')
        pl = f'<div class="parts">{"".join(labels)}</div>' if labels else ''
        out.append(f'<div class="row"><div class="rh"><span class="rl">{e(r["label"])}</span></div>'
                   f'<div class="cb"><svg width="{max(x, 1):.0f}" height="{h}">{"".join(cells)}</svg>'
                   f'<span class="rv{" hl" if hi else ""}">{e(r["display"])}</span></div>{pl}</div>')
    return ''.join(out)


def design(s, ctx):
    e, f = ctx['esc'], ctx['fonts']
    lk, share = s.get('lockup', {}), s.get('scale') == 'share'
    legend = s.get('ai_c', {}).get('legend', '')
    css = f"""
@font-face{{font-family:SX;src:url('file://{f}/SofiaSansExtraCondensed-VF.ttf');font-weight:1 1000}}
@font-face{{font-family:HG;src:url('file://{f}/HankenGrotesk-VF.ttf');font-weight:100 900}}
.card{{background:{BLACK};color:{BONE};padding:46px 64px 0;display:flex;flex-direction:column}}
.meta{{display:flex;justify-content:space-between;font:600 34px/1 HG;letter-spacing:.14em;text-transform:uppercase;color:#9C978C}}
h1{{font:800 146px/.86 SX;text-transform:uppercase;letter-spacing:.5px;margin-top:40px}}
.lock{{display:flex;align-items:flex-end;gap:30px;margin-top:20px}}
.big{{font:800 250px/.8 SX;color:{VERM};white-space:nowrap;letter-spacing:-2px}}
.small{{font:500 40px/1.15 HG;color:{BONE};max-width:520px;padding-bottom:10px}}
.deck{{position:relative;margin:auto -24px 0;padding:34px 72px 40px;background:{CARD};color:{CARDINK};
  clip-path:polygon(64px 0,100% 0,100% 100%,0 100%,0 64px)}}
.dek{{font:600 34px/1.25 HG;letter-spacing:.01em;max-width:960px}}
.chart{{display:flex;flex-direction:column;gap:{'26' if share else '18'}px;margin-top:26px}}
.rh{{display:flex;justify-content:space-between;align-items:baseline;margin-bottom:10px}}
.rl{{font:700 36px/1.1 HG}}
.rv{{font:800 64px/.9 SX}} .hl{{color:{VERM}}}
.cb{{display:flex;align-items:center;gap:22px}} .cb .rv{{font-size:60px}}
.parts{{position:relative;height:40px;margin-top:4px}}
.pl{{position:absolute;top:0;font:700 34px/1.1 HG;white-space:nowrap}}
.leg{{font:500 34px/1.25 HG;margin-top:22px}}
.note{{font:700 36px/1.25 HG;margin-top:16px}}
.src{{font:400 34px/1.3 HG;color:#6E6350;margin-top:22px;padding-top:14px;border-top:2px solid {PRINT}}}
"""
    note = f'<p class="note">{e(s["note"])}</p>' if s.get('note') else ''
    leg = f'<p class="leg">{e(legend)}</p>' if legend else ''
    html = (f'<div class="meta"><span>Rahil Bhavan</span><span>{e(s.get("form", ""))}</span></div>'
            f'<h1>{e(s["headline"])}</h1>'
            f'<div class="lock" data-overlap="display glyph box"><span class="big">{e(lk.get("big", s.get("hero", "")))}</span>'
            f'<span class="small">{e(lk.get("small", ""))}</span></div>'
            f'<div class="deck"><p class="dek">{e(s["dek"])}</p><div class="chart">{_chart(s, e)}</div>{leg}{note}<p class="src">{e(s["source"])}</p></div>')
    return {'css': css, 'html': html, 'lines': 3}
