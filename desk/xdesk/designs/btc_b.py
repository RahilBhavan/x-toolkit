"""Late Edition: the weekly 8-K read as the financial page of a broadsheet.

design-owner: X desk lane cards, Rahil's Nov 25, 2026 override of Proofline for these cards.

Newsprint, a masthead with a dateline, a banner headline in Newsreader at display optical size, and bars printed as
press work: the subject in one spot red, everything else in a black halftone screen (an even dot screen, texture only,
never encoding). Bars run from one zero rule and are drawn to scale from the spec values. Labels in Plex Mono caps
like a stock table. Borrows Son Daven's two-tone screened texture and number lockups, and Era's tiny corner meta.
Spec keys read: headline, dek, note, rows[label, value, display, highlight], hero, source, form, form_right,
growth (bool: rows are before/after holdings; the later bar prints the added part in red with the hero over it).
"""

PAPER, INK, RED, GREY = '#EDE8DC', '#171614', '#D2232A', '#5E5A52'
DOTS = f'radial-gradient(circle at 50% 50%,{INK} 0 2.6px,transparent 3.1px) 0 0/9px 9px'


def design(s, ctx):
    e, f = ctx['esc'], ctx['fonts']
    rows = s['rows']
    top = max(r['value'] for r in rows)
    growth = s.get('growth')
    out = []
    for i, r in enumerate(rows):
        w = r['value'] / top * 100
        hi = r.get('highlight')
        if growth and i == len(rows) - 1:
            base = rows[0]['value'] / top * 100
            bar = (f'<div class="bar" style="width:{w:.3f}%">'
                   f'<i class="ht" style="width:{base / w * 100:.3f}%"></i><i class="red" style="left:{base / w * 100:.3f}%"></i></div>')
            add = (f'<div class="add" style="right:{100 - w:.3f}%"><span>{e(s.get("hero", ""))}</span>'
                   f'<em>{e(s.get("added_label", ""))}</em></div>')
        else:
            bar = f'<div class="bar" style="width:{w:.3f}%"><i class="{"red" if hi and not growth else "ht"}" style="left:0"></i></div>'
            add = ''
        out.append(f'<div class="row{" hi" if hi else ""}{" grow" if add else ""}"><div class="rh"><span class="lab">{e(r["label"])}</span>'
                   f'<span class="val">{e(r["display"])}</span></div><div class="track">{add}{bar}</div></div>')
    css = f"""@font-face{{font-family:News;src:url('file://{f}/Newsreader-opsz-wght.ttf');font-weight:200 800}}
@font-face{{font-family:NewsI;src:url('file://{f}/Newsreader-Italic-opsz-wght.ttf');font-weight:200 800}}
@font-face{{font-family:PMono;src:url('file://{f}/IBMPlexMono-Regular.ttf')}}
.card{{background:{PAPER};color:{INK};padding:40px 64px 44px;display:flex;flex-direction:column}}
.mast{{display:flex;justify-content:space-between;align-items:baseline;
  font:400 40px/1.15 NewsI;font-variation-settings:'opsz' 48;padding-bottom:14px;border-bottom:8px solid {INK}}}
.mast b{{font:700 40px/1.15 News;font-variation-settings:'opsz' 48;letter-spacing:.01em}}
.date{{display:flex;justify-content:space-between;
  font:400 34px/1.3 PMono;text-transform:uppercase;letter-spacing:.02em;padding:10px 0 12px;border-bottom:2px solid {INK}}}
h1{{margin-top:30px;font:700 128px/0.92 News;font-variation-settings:'opsz' 72;
  letter-spacing:-.025em;text-wrap:balance}}
.dek{{margin-top:18px;font:400 46px/1.15 NewsI;font-variation-settings:'opsz' 36;color:{GREY}}}
.chart{{margin-top:auto;border-left:4px solid {INK}}}
.row{{padding:14px 0}} .rh{{display:flex;justify-content:space-between;align-items:baseline;padding-left:24px;gap:24px}}
.lab{{font:400 34px/1.2 PMono;text-transform:uppercase;letter-spacing:.02em}}
.val{{font:700 84px/1.0 News;font-variation-settings:'opsz' 72;letter-spacing:-.02em;color:{GREY}}} .hi .val{{color:{INK}}}
.track{{position:relative;margin-top:14px}}
.bar{{position:relative;height:136px}} .bar i{{position:absolute;top:0;bottom:0;right:0}}
.bar .ht{{left:0;background:{DOTS}}} .bar .red{{background:{RED}}}
.add{{position:absolute;top:136px;padding:14px 18px 0 0;border-right:4px solid {RED};display:flex;align-items:baseline;gap:18px;white-space:nowrap}}
.add em{{font:400 40px/1 NewsI;color:{RED}}}
.add span{{font:700 56px/1.05 News;font-variation-settings:'opsz' 72;color:{RED};letter-spacing:-.01em;margin-right:0}}
.grow .track{{margin-bottom:76px}}
.note{{margin-top:28px;font:400 40px/1.2 News;font-variation-settings:'opsz' 24;
  padding-top:18px;border-top:2px solid {INK}}}
.src{{margin-top:26px;font:400 34px/1.25 NewsI;color:{GREY};text-wrap:balance}}
"""
    html = (f'<div class="mast"><b>Bitcoin treasuries</b><span>Rahil Bhavan</span></div>'
            f'<div class="date"><span>{e(s.get("form", ""))}</span><span>{e(s.get("form_right", ""))}</span></div>'
            f'<h1>{e(s["headline"])}</h1><p class="dek">{e(s["dek"])}</p>'
            f'<div class="chart">{"".join(out)}</div>'
            + (f'<p class="note">{e(s["note"])}</p>' if s.get('note') else '') +
            f'<p class="src">{e(s["source"])}</p>')
    return {'css': css, 'html': html, 'lines': 3}
