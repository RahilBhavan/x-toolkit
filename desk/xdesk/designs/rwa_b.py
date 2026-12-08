"""The Bridge: paper above, chain below, the line where one becomes the other.

design-owner: X desk lane cards, Rahil's Nov 25, 2026 override of Proofline for these cards.
design-owner: rahil-design because Rahil overrode Proofline per lane for these cards on Nov 25, 2026 (voice and provenance rules still apply).
design-lint: allow approved lane override

Idea: a tokenized Treasury is a paper claim carried onto a chain. The top of the card is offchain paper, set with a
huge Instrument Serif italic word against small sans words (scale contrast); the paper's lower edge dissolves into
the black onchain field as line-scan threads (texture only). The data stands in that field as line-scan columns drawn
to scale from a zero baseline, in two warm tones. Spec keys read: headline, b.big (word to enlarge), form, form_right,
dek, rows (short used when the label is long), note, source.
"""
import math

PAPER, NIGHT, TAN, DIM, INKP, MUTEP = '#EFE9DD', '#13110E', '#D9B26F', '#8C7A5B', '#1A1714', '#6B6256'


def _dissolve(y0, W):
    """Paper threads hanging into the dark field: deterministic sum-of-sines lengths."""
    out = []
    for i, x in enumerate(range(0, W + 7, 7)):
        L = 46 + 30 * math.sin(x / 61) + 22 * math.sin(x / 23 + 1.3) + 14 * math.sin(x / 9.7 + .4)
        L = max(6, L)
        out.append(f'<rect x="{x}" y="{y0}" width="{3 if i % 3 else 4}" height="{L:.0f}"/>')
    return ''.join(out)


def design(s, ctx):
    e, f, W, H = ctx['esc'], ctx['fonts'], ctx['W'], ctx['H']
    rows = [dict(r) for r in s.get('rows', [])]
    share = all(r['display'].endswith('%') for r in rows)
    if share and s.get('note'):
        rest = round(100 - sum(r['value'] for r in rows), 2)
        if f'{rest:.2f}' in s['note']:
            rows.append({'label': 'Everyone else', 'value': rest, 'display': f'{rest:.2f}%', 'rest': True})
    mx = max(r['value'] for r in rows)
    n = len(rows)
    left, span = 64, W - 128
    pitch = span / n
    cw = min(150, pitch - 44)
    base, top = 1250, 860          # zero baseline and the tallest column's top
    hmax = base - top
    cols, labs = [], []
    for i, r in enumerate(rows):
        x = left + i * pitch
        h = hmax * r['value'] / mx
        cls = 'hi' if r.get('highlight') else ('rest' if r.get('rest') else '')
        cols.append(f'<div class="col {cls}" style="left:{x:.1f}px;top:{base - h:.1f}px;width:{cw:.0f}px;height:{h:.1f}px"></div>')
        cols.append(f'<p class="v {cls}" style="left:{x:.1f}px;top:{base - h - 58:.1f}px">{e(r["display"])}</p>')
        lab = r.get('short') if len(r['label']) > 16 and r.get('short') else r['label']
        labs.append(f'<p class="lab {cls}" style="left:{x:.1f}px;width:{pitch - 12:.0f}px">{e(lab)}</p>')
        if r.get('prior') is not None:
            ph = hmax * r['prior'] / mx
            cols.append(f'<i class="prior" style="left:{x - 10:.1f}px;top:{base - ph:.1f}px;width:{cw + 20:.0f}px"></i>')
    prior_key = next((r['prior_display'] for r in rows if r.get('prior_display')), '')
    head = s['headline']
    big = s.get('b', {}).get('big', head.split()[0])
    i = head.find(big)
    before, after = head[:i].strip(), head[i + len(big):].strip()
    h1 = ((f'<span class="sm">{e(before)}</span>' if before else '') + f'<span class="big">{e(big)}</span>'
          + (f'<span class="sm">{e(after)}</span>' if after else ''))
    css = f"""@font-face{{font-family:ISerif;src:url('file://{f}/InstrumentSerif-Italic.ttf');font-style:italic}}
@font-face{{font-family:ISans;src:url('file://{f}/InstrumentSans-VF.ttf');font-weight:400 700}}
@font-face{{font-family:Mart;src:url('file://{f}/MartianMono-VF.ttf');font-weight:100 800;font-stretch:75% 112.5%}}
.card{{background:{NIGHT};color:{TAN};font-family:ISans}}
.paper{{position:absolute;left:0;top:0;width:{W}px;height:600px;background:{PAPER};display:flex;flex-direction:column;padding:48px 64px 0;color:{INKP}}}
.paper:after{{content:'';position:absolute;inset:0;background:repeating-linear-gradient(90deg,rgba(26,23,20,.05) 0 1px,transparent 1px 7px)}}
.threads{{position:absolute;left:0;top:600px}}
.meta{{display:flex;justify-content:space-between;font:500 34px/1 Mart;font-stretch:80%;letter-spacing:.02em;text-transform:uppercase;color:{MUTEP}}}
h1{{margin-top:64px;display:flex;flex-wrap:wrap;align-items:flex-end;column-gap:30px;font:500 48px/1.08 ISans;color:{INKP}}}
h1 .big{{font:italic 400 240px/.8 ISerif;letter-spacing:-.025em;padding-bottom:6px}}
h1 .sm{{max-width:300px;padding-bottom:22px;letter-spacing:-.01em}}
.dek{{margin-top:62px;font:400 36px/1.25 ISans;color:{MUTEP}}}
.chg{{margin-top:16px;font:italic 400 52px/1 ISerif;color:{INKP}}}
.col{{position:absolute;background:repeating-linear-gradient(90deg,{DIM} 0 3px,transparent 3px 7px);border-top:5px solid {DIM}}}
.col.hi{{background:repeating-linear-gradient(90deg,{TAN} 0 4px,transparent 4px 7px);border-top-color:{TAN}}}
.col.rest{{background:repeating-linear-gradient(90deg,#4A4235 0 2px,transparent 2px 7px);border-top:3px solid #4A4235}}
.prior{{position:absolute;height:0;border-top:4px dashed {PAPER}}}
.v{{position:absolute;font:500 38px/1 Mart;font-stretch:78%;color:{DIM};white-space:nowrap}}
.v.hi{{color:{TAN};font-weight:700}} .v.rest{{color:#7A6E5B}}
.axis{{position:absolute;left:0;right:0;top:{base}px;height:2px;background:{DIM}}}
.lab{{position:absolute;top:{base + 18}px;font:500 34px/1.1 ISans;color:{DIM}}} .lab.hi{{color:{TAN};font-weight:700}} .lab.rest{{color:#7A6E5B}}
.foot{{position:absolute;left:64px;right:64px;bottom:44px;font:400 34px/1.25 ISans;color:#8E826C}}
.key{{position:absolute;left:64px;right:64px;top:742px;font:400 34px/1.2 ISans;color:{PAPER};display:flex;gap:18px;align-items:center}}
.key i{{display:inline-block;width:64px;border-top:4px dashed {PAPER}}}
.note{{font:italic 400 44px/1.1 ISerif;color:{PAPER};position:absolute;left:64px;right:64px;top:736px}}"""
    top_html = (f'<div class="meta"><span>{e(s.get("form", "Tokenization"))}</span><span>Rahil Bhavan</span></div>'
                f'<h1>{h1}</h1><p class="dek">{e(s["dek"])}</p>'
                + (f'<p class="chg">{e(s["form_right"])}</p>' if s.get('form_right') and s.get('b', {}).get('form_right') else ''))
    key = (f'<p class="key"><i></i>{e(prior_key)}</p>' if prior_key else
           (f'<p class="note">{e(s["note"])}</p>' if s.get('note') and not share else ''))
    html = (f'<div class="paper">{top_html}</div><svg class="threads" width="{W}" height="120" fill="{PAPER}">{_dissolve(0, W)}</svg>'
            + key + '<div class="axis"></div>' + ''.join(cols) + ''.join(labs)
            + f'<p class="foot">{e(s["source"])}</p>')
    return {'css': css, 'html': html, 'lines': 6}
