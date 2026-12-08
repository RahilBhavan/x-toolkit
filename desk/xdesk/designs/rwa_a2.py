"""Specimen Note II: tokenized Treasuries engraved like a bearer security, in banknote green.

design-owner: X desk lane cards, Rahil's Nov 25, 2026 override of Proofline for these cards.
design-owner: rahil-design because Rahil overrode Proofline per lane for these cards on Nov 25, 2026 (voice and provenance rules still apply).
design-lint: allow approved lane override

Round 2 refinement of rwa_a. A Treasury fund on a chain is still a security, so the card is printed like one:
banknote-green paper, an intaglio-green guilloche border, an engraved seal in the top corner that no text touches
(texture only, never data), one Gloock hero, and the ranking as a register of holdings. Share takes draw every bar
against a faint full-width track that is 100% of the market; amount takes share one zero-based amount scale.
"Everyone else" stays a text line. Spec keys read: headline, hero, form, form_right, dek, rows, note, source, and
a2.{hero, beside, headline} overrides.
"""
import math

PAPER, INK, MUTE, GREEN, TRACK = '#E4EADB', '#14261F', '#4A5E53', '#0B6A48', '#C9D6C3'


def _band(x, y, w, h, horizontal=True, n=6, lam=48):
    """Guilloche braid: n phase-shifted sinusoids inside a w x h strip."""
    out = []
    L = w if horizontal else h
    A = (h if horizontal else w) / 2 - 2
    for fam, (lm, amp) in enumerate(((lam, 1.0), (lam * 1.5, 0.6))):
        for k in range(n):
            ph = 2 * math.pi * k / n
            pts = []
            for i in range(0, int(L) + 4, 4):
                v = A * amp * math.sin(2 * math.pi * i / lm + ph)
                pts.append((x + i, y + h / 2 + v) if horizontal else (x + w / 2 + v, y + i))
            d = 'M' + ' L'.join(f'{a:.1f},{b:.1f}' for a, b in pts)
            out.append(f'<path d="{d}" stroke-width="{1.6 if fam == 0 else 1.1}" opacity="{.9 if fam == 0 else .6}"/>')
    return ''.join(out)


def _seal(cx, cy, rad):
    """Engraved seal: two woven rings of few, heavy polar waves inside a double rim (texture only)."""
    out = [f'<circle cx="{cx}" cy="{cy}" r="{rad}" stroke-width="5"/>',
           f'<circle cx="{cx}" cy="{cy}" r="{rad - 12}" stroke-width="2"/>']
    for base, amp, k, n, sw in ((0.64, 0.13, 10, 4, 2.6), (0.34, 0.09, 6, 3, 2.4)):
        for j in range(n):
            ph = 2 * math.pi * j / n
            pts = []
            for i in range(721):
                t = 2 * math.pi * i / 720
                r = rad * (base + amp * math.sin(k * t + ph))
                pts.append((cx + r * math.cos(t), cy + r * math.sin(t)))
            d = 'M' + ' L'.join(f'{a:.1f},{b:.1f}' for a, b in pts) + 'Z'
            out.append(f'<path d="{d}" stroke-width="{sw}"/>')
    out.append(f'<circle cx="{cx}" cy="{cy}" r="{rad * .14:.0f}" fill="{GREEN}" stroke-width="0"/>')
    return ''.join(out)


def design(s, ctx):
    e, f, W, H = ctx['esc'], ctx['fonts'], ctx['W'], ctx['H']
    a2 = s.get('a2', {})
    rows = s.get('rows', [])[:5]
    share = all(r['display'].endswith('%') for r in rows)
    scale = 100 if share else max(r['value'] for r in rows)
    bw = W - 192
    hero = a2.get('hero', s['hero'])
    regs = []
    for r in rows:
        hi = r.get('highlight')
        w = bw * r['value'] / scale
        lab = r.get('short') if (len(r['label']) > 16 and r.get('short')) else r['label']
        val = '' if (share and r['display'] == hero) else r['display']
        mark = ''
        if r.get('prior') is not None:
            px = bw * r['prior'] / scale
            mark = (f'<i class="tick" style="left:{px - 2:.1f}px"></i>'
                    f'<p class="plab" style="left:{px + 14:.1f}px">{e(a2.get("prior_mark", r.get("prior_display", "")))}</p>')
        if share:   # value sits at the bar's end: then-vs-now and the 100% track carry the point
            body = (f'<p class="lab">{e(lab)}</p><div class="track full"><i class="bar" style="width:{w:.1f}px"></i>{mark}'
                    + (f'<span class="end" style="left:{w + 18:.1f}px">{e(val)}</span>' if val else '') + '</div>')
        else:       # amounts: shared zero-based scale, value at the right of the name line
            body = (f'<div class="rl"><span class="lab">{e(lab)}</span><span class="val">{e(val)}</span></div>'
                    f'<div class="track"><i class="bar" style="width:{w:.1f}px"></i>{mark}</div>')
        regs.append(f'<div class="reg{" hi" if hi else ""}{" wm" if mark else ""}">{body}</div>')
    m = 18
    frame = (_band(m, m, W - 2 * m, 28) + _band(m, H - m - 28, W - 2 * m, 28)
             + _band(m, m, 28, H - 2 * m, False) + _band(W - m - 28, m, 28, H - 2 * m, False))
    svg = (f'<svg class="art" width="{W}" height="{H}" viewBox="0 0 {W} {H}" fill="none" stroke="{GREEN}">'
           f'{frame}{_seal(1036, 164, 84)}'
           f'<rect x="{m + 36}" y="{m + 36}" width="{W - 2 * m - 72}" height="{H - 2 * m - 72}" stroke-width="2"/></svg>')
    hsize = min(300, int(740 / (0.47 * len(hero))))
    lead = a2.get('lead', '')
    css = f"""@font-face{{font-family:Gloock;src:url('file://{f}/Gloock-Regular.ttf')}}
@font-face{{font-family:SS4;src:url('file://{f}/SourceSerif4-VF.ttf');font-weight:200 900}}
.card{{background:{PAPER};color:{INK};font-family:SS4;font-variant-numeric:lining-nums tabular-nums}}
.card:before{{content:'';position:absolute;inset:0;background:repeating-linear-gradient(0deg,{TRACK} 0 1px,transparent 1px 4px);opacity:.55}}
.art{{position:absolute;left:0;top:0}}
.in{{position:absolute;left:96px;right:96px;top:92px;bottom:86px;display:flex;flex-direction:column}}
.meta{{font:700 34px/1 SS4;letter-spacing:.16em;text-transform:uppercase;color:{GREEN}}}
.lead{{font:600 44px/1.1 SS4;margin-top:120px}}
.hero{{font:400 {hsize}px/.9 Gloock;color:{GREEN};letter-spacing:-.02em;margin-top:80px}}
.lead + .hero{{margin-top:64px}}
h1{{font:400 76px/1.04 Gloock;margin-top:64px;max-width:900px}}
.regs{{margin-top:auto;border-top:3px solid {INK};padding-top:8px}}
.reg{{padding-top:34px}} .reg.wm{{padding-bottom:46px}}
.rl{{display:flex;justify-content:space-between;align-items:baseline;gap:24px}}
.lab{{font:600 40px/1.1 SS4}}
.val{{font:400 52px/1 Gloock}}
.hi .val,.hi .lab,.hi .end{{color:{GREEN}}}
.track{{position:relative;height:38px;margin-top:14px}}
.track.full{{background:{TRACK};margin-top:30px}}
.bar{{position:absolute;left:0;top:0;bottom:0;background:{INK}}}
.hi .bar{{background:{GREEN}}}
.end{{position:absolute;top:50%;transform:translateY(-50%);font:400 50px/1 Gloock;white-space:nowrap}}
.tick{{position:absolute;top:-12px;height:92px;width:4px;background:{INK}}}
.plab{{position:absolute;top:46px;font:400 34px/1.1 SS4;color:{INK};white-space:nowrap}}
.foot{{display:flex;justify-content:space-between;align-items:baseline;gap:24px;border-top:1px solid {INK};padding-top:16px;margin-top:36px}}
.src{{font:400 34px/1.2 SS4;color:{MUTE}}} .by{{font:600 34px/1.2 SS4;color:{GREEN};white-space:nowrap}}"""
    head = '' if a2.get('hero') else f'<h1>{e(a2.get("headline", s["headline"]))}</h1>'
    html = (f'{svg}<div class="in"><p class="meta">{e(s.get("form", "Tokenization"))}</p>'
            + (f'<p class="lead">{e(lead)}</p>' if lead else '')
            + f'<p class="hero">{e(hero)}</p>{head}'
            f'<div class="regs">{"".join(regs)}</div>'
            f'<div class="foot"><p class="src">{e(s["source"])}</p><p class="by">Rahil Bhavan</p></div></div>')
    return {'css': css, 'html': html, 'lines': 2}
