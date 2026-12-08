"""Facade (r2): the 8-K numbers as the columns of a bank front.

design-owner: X desk lane cards, Rahil's Nov 25, 2026 override of Proofline for these cards.

Monumental finance, read literally: each amount is a classical column on one shared stepped base (the zero baseline).
Only the shaft is data: its top is drawn to scale from the baseline. The capital (above the shaft top) and the base
moulding (over the shaft foot) are identical decoration on every column. Every column uses the same fill; in a growth
take the part held at the earlier date is outline and the part added since is solid, on both columns alike.
Each value lockup sits directly above its own capital. Fluting is texture only. Word budget: the card carries the
answer (headline + direct labels, at most 20 words); dek, note and context live in the post.
Type: two families only. Gloock caps for the headline and values (× and + set in Source Serif 4 Bold, since Gloock's are
hairline maths glyphs); Hanken Grotesk for labels, meta and source. Colour: bone on soot.
Spec keys read: headline, rows[label|short, value, display], hero, source, form, growth (bool: rows are
before/after holdings). dek/note are deliberately not printed.
"""

BONE, SOOT, DIM, LINE = '#ECE4D3', '#141312', '#A39B8A', 'rgba(236,228,211,.42)'
BASE_Y, TOP_Y = 1250, 760           # stylobate top (zero) and the tallest shaft's top (px)
COL_W, CAP, FOOT = 300, 34, 30      # column width; capital and base-moulding heights (same on every column)
XS = (90, 490)


def _column(x, top, held=None):
    """Shaft from the baseline up to `top` (data). Capital sits above `top`, base moulding over the foot (decoration).
    held: y of the earlier holding; shaft below it is outline, above it solid. None: whole shaft solid."""
    o = []
    split = BASE_Y if held is None else held
    # solid part of the shaft (added, or everything)
    o.append(f'<rect x="{x}" y="{top:.2f}" width="{COL_W}" height="{split - top:.2f}" fill="{BONE}"/>')
    if held is not None:
        o.append(f'<rect x="{x + 1.5}" y="{held:.2f}" width="{COL_W - 3}" height="{BASE_Y - held:.2f}" fill="none" stroke="{BONE}" stroke-width="3"/>')
    for k in range(1, 9):
        fx = x + COL_W * k / 9
        if split - top > 24:
            o.append(f'<line x1="{fx:.1f}" y1="{top + 10:.1f}" x2="{fx:.1f}" y2="{min(split, BASE_Y - FOOT) - 10:.1f}" stroke="{SOOT}" stroke-width="4" stroke-linecap="round"/>')
        if held is not None:
            o.append(f'<line x1="{fx:.1f}" y1="{held + 12:.1f}" x2="{fx:.1f}" y2="{BASE_Y - FOOT - 10:.1f}" stroke="{LINE}" stroke-width="2" stroke-linecap="round"/>')
    # capital: abacus + echinus, above the shaft top
    o.append(f'<rect x="{x - 18}" y="{top - CAP:.2f}" width="{COL_W + 36}" height="{CAP * .5:.2f}" fill="{BONE}"/>'
             f'<rect x="{x - 6}" y="{top - CAP * .5:.2f}" width="{COL_W + 12}" height="{CAP * .5 - 3:.2f}" fill="{SOOT}" stroke="{BONE}" stroke-width="3"/>')
    # base moulding over the shaft foot
    o.append(f'<rect x="{x - 12}" y="{BASE_Y - FOOT}" width="{COL_W + 24}" height="{FOOT}" fill="{SOOT}" stroke="{BONE}" stroke-width="3"/>'
             f'<line x1="{x - 12}" y1="{BASE_Y - FOOT / 2}" x2="{x + COL_W + 12}" y2="{BASE_Y - FOOT / 2}" stroke="{BONE}" stroke-width="2"/>')
    return ''.join(o)


def _caps(e, text):
    """Escape, then set the multiplication sign at cap size (Gloock's own glyph is maths-sized)."""
    return e(text).replace('×', '<span class="x">×</span>').replace('+', '<span class="x">+</span>')


def design(s, ctx):
    e, f = ctx['esc'], ctx['fonts']
    rows, growth = s['rows'], s.get('growth')
    top = max(r['value'] for r in rows)
    span = BASE_Y - TOP_Y
    y = lambda v: BASE_Y - span * v / top
    svg = [f'<svg class="fac" width="1200" height="1500" viewBox="0 0 1200 1500">']
    for k in range(3):  # stylobate: three steps, full bleed; its top edge is zero
        svg.append(f'<rect x="-10" y="{BASE_Y + k * 22}" width="1220" height="14" fill="{BONE if k == 0 else "none"}" stroke="{BONE}" stroke-width="3"/>')
    held = y(rows[0]['value']) if growth else None
    labels, extra = [], ''
    for i, r in enumerate(rows):
        t = y(r['value'])
        svg.append(_column(XS[i], t, held))
        labels.append(f'<div class="lab" style="left:{XS[i] - 18}px;bottom:{1500 - (t - CAP - 18):.0f}px">'
                      f'<span class="v">{e(r["display"])}</span><span class="k">{e(r.get("short", r["label"]))}</span></div>')
    if growth:
        t = y(rows[-1]['value'])
        bx = XS[-1] + COL_W + 30
        svg.append(f'<line x1="{XS[0] - 30}" y1="{held:.1f}" x2="{bx + 22}" y2="{held:.1f}" stroke="{BONE}" stroke-width="3" stroke-dasharray="10 10"/>'
                   f'<path d="M{bx} {t:.1f} h22 V{held:.1f} h-22" fill="none" stroke="{BONE}" stroke-width="3"/>')
        extra = f'<div class="hero" style="left:{bx + 36}px;top:{(t + held) / 2:.0f}px">{_caps(e, s.get("hero", ""))}</div>'
    svg.append('</svg>')
    css = f"""@font-face{{font-family:Gloock;src:url('file://{f}/Gloock-Regular.ttf')}}
@font-face{{font-family:SSerif;src:url('file://{f}/SourceSerif4-VF.ttf');font-weight:200 900}}
@font-face{{font-family:Hanken;src:url('file://{f}/HankenGrotesk-VF.ttf');font-weight:100 900}}
.card{{background:{SOOT};color:{BONE};font-family:Hanken}}
.fac{{position:absolute;inset:0}}
.meta{{position:absolute;left:64px;right:64px;top:52px;display:flex;justify-content:space-between;font:600 34px/1.2 Hanken;
  letter-spacing:.14em;text-transform:uppercase;color:{DIM}}}
.meta b{{font-weight:600;color:{BONE}}} .meta em{{font-style:normal;margin-left:28px;padding-left:28px;border-left:2px solid {LINE}}}
h1{{position:absolute;left:64px;right:64px;top:176px;font:400 120px/0.94 Gloock;text-transform:uppercase;letter-spacing:.005em;text-wrap:balance}}
h1 .x,.hero .x{{font:900 1em/0 SSerif;vertical-align:.04em;margin:0 .01em}}
.lab{{position:absolute;display:flex;flex-direction:column;gap:12px}}
.lab .v{{font:400 66px/1.05 Gloock;color:{BONE}}}
.lab .k{{font:500 38px/1.1 Hanken;color:{BONE}}}
.hero{{position:absolute;font:400 62px/1.05 Gloock;transform:translateY(-50%)}}
.src{{position:absolute;left:64px;right:64px;bottom:48px;font:500 34px/1.2 Hanken;color:{DIM};text-wrap:balance}}
"""
    html = (''.join(svg) +
            f'<div class="meta"><span><b>Bitcoin treasuries</b><em>{e(s.get("a2_form", "Form 8-K"))}</em></span><span>Rahil Bhavan</span></div>'
            f'<h1>{_caps(e, s["headline"])}</h1>{"".join(labels)}{extra}<p class="src" data-meta>{e(s["source"])}</p>')
    return {'css': css, 'html': html, 'lines': 3}
