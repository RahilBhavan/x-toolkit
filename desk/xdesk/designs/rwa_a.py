"""Specimen Note: tokenized Treasuries engraved like a bearer security.

design-owner: X desk lane cards, Rahil's Nov 25, 2026 override of Proofline for these cards.
design-owner: rahil-design because Rahil overrode Proofline per lane for these cards on Nov 25, 2026 (voice and provenance rules still apply).
design-lint: allow approved lane override

Idea: a Treasury fund on a chain is still a security, so the card is printed like one. Banknote paper, a guilloche
border and an epitrochoid rosette (texture only, never data), one intaglio-red figure, and the ranking set as a
register of holdings with engraved (hatched) bars drawn to scale from zero. Gloock for the engraved display,
Source Serif 4 for the register. Spec keys read: headline, hero, form, form_right, dek, rows, note, source.
"""
import math

PAPER, INK, MUTE, SEAL = '#ECEADB', '#17352A', '#4E6458', '#A3301F'


def _band(x, y, w, h, horizontal=True, n=7, lam=46):
    """Guilloche braid: n phase-shifted sinusoids inside a w x h strip."""
    out = []
    L = w if horizontal else h
    A = (h if horizontal else w) / 2 - 2
    for fam, (lm, amp) in enumerate(((lam, 1.0), (lam * 1.5, 0.62))):
        for k in range(n):
            ph = 2 * math.pi * k / n
            pts = []
            for i in range(0, int(L) + 4, 4):
                v = A * amp * math.sin(2 * math.pi * i / lm + ph)
                pts.append((x + i, y + h / 2 + v) if horizontal else (x + w / 2 + v, y + i))
            d = 'M' + ' L'.join(f'{a:.1f},{b:.1f}' for a, b in pts)
            out.append(f'<path d="{d}" stroke-width="{1.1 if fam == 0 else .8}" opacity="{.7 if fam == 0 else .45}"/>')
    return ''.join(out)


def _rosette(cx, cy, rad):
    """Engraver's rosette: woven rings of phase-shifted polar waves (texture only)."""
    out = []
    rings = ((0.78, 0.13, 16, 30, .42), (0.50, 0.10, 10, 24, .36), (0.27, 0.06, 6, 16, .4))
    for base, amp, k, n, op in rings:
        for j in range(n):
            ph = 2 * math.pi * j / n
            pts = []
            for i in range(721):
                t = 2 * math.pi * i / 720
                r = rad * (base + amp * math.sin(k * t + ph) * math.cos(3 * t + ph / 2))
                pts.append((cx + r * math.cos(t), cy + r * math.sin(t)))
            d = 'M' + ' L'.join(f'{a:.1f},{b:.1f}' for a, b in pts)
            out.append(f'<path d="{d}" stroke-width=".8" opacity="{op}"/>')
    out.append(f'<circle cx="{cx}" cy="{cy}" r="{rad * .93:.0f}" stroke-width="1.4" opacity=".5"/>')
    out.append(f'<circle cx="{cx}" cy="{cy}" r="{rad * .955:.0f}" stroke-width=".8" opacity=".5"/>')
    return ''.join(out)


def design(s, ctx):
    e, f, W, H = ctx['esc'], ctx['fonts'], ctx['W'], ctx['H']
    rows = s.get('rows', [])
    mx = max(r['value'] for r in rows)
    bw = W - 192
    regs = []
    for r in rows:
        hi = r.get('highlight')
        w = bw * r['value'] / mx
        prior = ''
        if r.get('prior') is not None:
            pw = bw * r['prior'] / mx
            prior = f'<i class="prior" style="width:{pw:.1f}px"></i>'
        sub = f'<p class="psub">{e(r["prior_display"])}, dashed</p>' if r.get('prior_display') else ''
        regs.append(f'<div class="reg{" hi" if hi else ""}"><div class="rl"><span class="lab">{e(r["label"])}</span>'
                    f'<span class="lead"></span><span class="val">{e(r["display"])}</span></div>'
                    f'<div class="track"><i class="bar" style="width:{w:.1f}px"></i>{prior}</div>{sub}</div>')
    m = 18
    frame = (_band(m, m, W - 2 * m, 26) + _band(m, H - m - 26, W - 2 * m, 26)
             + _band(m, m, 26, H - 2 * m, False) + _band(W - m - 26, m, 26, H - 2 * m, False))
    svg = (f'<svg class="art" width="{W}" height="{H}" viewBox="0 0 {W} {H}" fill="none" stroke="{INK}">'
           f'{frame}<g stroke="{INK}">{_rosette(985, 372, 300)}</g>'
           f'<rect x="{m + 34}" y="{m + 34}" width="{W - 2 * m - 68}" height="{H - 2 * m - 68}" stroke-width="1.5" opacity=".7"/>'
           f'<rect x="{m + 40}" y="{m + 40}" width="{W - 2 * m - 80}" height="{H - 2 * m - 80}" stroke-width=".8" opacity=".5"/></svg>')
    css = f"""@font-face{{font-family:Gloock;src:url('file://{f}/Gloock-Regular.ttf')}}
@font-face{{font-family:SS4;src:url('file://{f}/SourceSerif4-VF.ttf');font-weight:200 900}}
@font-face{{font-family:Inst;src:url('file://{f}/InstrumentSerif-Italic.ttf');font-style:italic}}
.card{{background:{PAPER};color:{INK};font-family:SS4;font-variant-numeric:lining-nums tabular-nums}}
.card:before{{content:'';position:absolute;inset:0;background:repeating-linear-gradient(0deg,rgba(23,53,42,.055) 0 1px,transparent 1px 4px)}}
.art{{position:absolute;left:0;top:0}}
.in{{position:absolute;left:96px;right:96px;top:92px;bottom:92px;display:flex;flex-direction:column}}
.meta{{display:flex;justify-content:space-between;align-items:baseline;font:600 34px/1 SS4;letter-spacing:.14em;text-transform:uppercase}}
.meta .by{{font:italic 400 40px/1 Inst;letter-spacing:0;text-transform:none}}
.hero{{font:400 250px/.9 Gloock;color:{SEAL};letter-spacing:-.02em;margin-top:70px}}
.chg{{font:italic 400 46px/1 Inst;color:{SEAL};margin-top:52px}}
h1{{font:400 74px/1.04 Gloock;margin-top:40px;max-width:960px}}
.dek{{font:italic 400 36px/1.25 SS4;color:{MUTE};margin-top:18px}}
.regs{{margin-top:auto;border-top:2px solid {INK};padding-top:8px}}
.reg{{padding-top:20px}}
.rl{{display:flex;align-items:baseline;gap:16px}}
.lab{{font:600 38px/1.1 SS4}}
.lead{{flex:1;border-bottom:2px dotted {MUTE};transform:translateY(-8px)}}
.val{{font:400 48px/1 Gloock}}
.hi .val,.hi .lab{{color:{SEAL}}}
.track{{position:relative;height:24px;margin-top:12px}}
.bar{{position:absolute;left:0;top:0;bottom:0;background:repeating-linear-gradient(135deg,{INK} 0 2px,transparent 2px 6px);border-left:3px solid {INK}}}
.hi .bar{{background:repeating-linear-gradient(135deg,{SEAL} 0 3px,transparent 3px 6px);border-left-color:{SEAL}}}
.prior{{position:absolute;left:0;top:-6px;bottom:-6px;border:3px dashed {INK}}}
.psub{{font:italic 400 34px/1.2 SS4;color:{MUTE};margin-top:12px}}
.note{{font:italic 400 38px/1.2 SS4;margin-top:22px}}
.src{{font:400 34px/1.2 SS4;color:{MUTE};border-top:1px solid {INK};padding-top:16px;margin-top:26px}}"""
    html = (f'{svg}<div class="in"><div class="meta"><span>{e(s.get("form", "Tokenization"))}</span><span class="by">Rahil Bhavan</span></div>'
            f'<p class="hero">{e(s["hero"])}</p>'
            + (f'<p class="chg">{e(s["form_right"])}</p>' if s.get('form_right') else '')
            + f'<h1>{e(s["headline"])}</h1><p class="dek">{e(s["dek"])}</p>'
            f'<div class="regs">{"".join(regs)}</div>'
            + (f'<p class="note">{e(s["note"])}</p>' if s.get('note') else '')
            + f'<p class="src">{e(s["source"])}</p></div>')
    return {'css': css, 'html': html, 'lines': 2}
