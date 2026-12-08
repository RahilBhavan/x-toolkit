"""One design per lane, each drawn from its subject. Data is always to scale; texture never encodes data.

btc "Filing ledger": weekly 8-K money as $100M blocks (bitcoin is built from blocks) on the ink ledger field.
rwa "Share register": a paper certificate (double rule, ringed seal) on the sky field; platforms listed like a share
    register; the earlier share is a hollow "then" bar behind the solid "now" bar.
ai  "Run receipt": a torn paper receipt on the citrus field; one line item per measure with a 0-100% gauge and one
    shared "half" mark.
"""
import math
from .card_page import INK, MID, SIGNAL, PAPER, TINT, RWA_FIELD, _e, icon

SCAN = 'repeating-linear-gradient(90deg,{c} 0 4px,transparent 4px 10px)'
META = 'font:600 34px Plex;letter-spacing:.12em;text-transform:uppercase'


def _meta(lane_label, ic, dark=False):
    return (f'<div class="meta"><span class="lane">{icon(ic, 52)}{_e(lane_label)}</span><span>Rahil Bhavan</span></div>')


# ---------- btc: Filing ledger ----------
def ledger(s):
    unit = s['unit']                       # {"value": 100, "show": "$100M"}; values are in the same units as rows
    per_row = 10
    rows = []
    for r in s['rows']:
        n = r['value'] / unit['value']
        hi = r.get('highlight')
        cells = []
        for k in range(math.ceil(n)):
            frac = min(1, n - k)
            fill = SIGNAL if hi else SCAN.format(c='rgba(244,245,239,.75)')
            cells.append(f'<i class="blk{" hi" if hi else ""}"><b style="width:{frac * 100:.1f}%;background:{fill}"></b></i>')
        rows.append(f'<div class="lrow{" hi" if hi else ""}"><div class="lhead"><span class="ll">{_e(r["label"])}</span>'
                    f'<span class="lv">{_e(r["display"])}</span></div><div class="grid">{"".join(cells)}</div></div>')
    css = f"""
.stage{{margin:0 -64px;padding:40px 64px 44px;background:{INK};color:{PAPER};flex:1;display:flex;flex-direction:column}}
.meta{{display:flex;justify-content:space-between;align-items:center;{META}}} .lane{{display:flex;align-items:center;gap:18px}}
.form{{margin-top:36px;padding:14px 0;border-top:3px solid {PAPER};border-bottom:1px solid rgba(244,245,239,.5);display:flex;justify-content:space-between;{META};font-size:34px;color:rgba(244,245,239,.8)}}
.stage .body{{margin:auto 0;color:{PAPER}}}
.lrow{{margin-top:36px}} .lhead{{display:flex;justify-content:space-between;align-items:baseline;gap:24px}}
.ll{{font:600 38px Plex}} .lv{{font:900 112px/0.9 Archivo;font-stretch:62%;color:rgba(244,245,239,.75)}} .hi .lv{{color:{SIGNAL}}}
.grid{{display:grid;grid-template-columns:repeat({per_row},1fr);gap:8px;margin-top:18px}}
.blk{{display:block;aspect-ratio:1;border:2px solid rgba(244,245,239,.75);position:relative}} .blk.hi{{border-color:{SIGNAL}}}
.blk b{{position:absolute;inset:0 auto 0 0;display:block}}
.key{{display:flex;align-items:center;gap:14px;margin-top:28px;font:400 34px Plex;color:rgba(244,245,239,.85)}}
.key i{{width:40px;height:40px;border:2px solid {SIGNAL};background:{SIGNAL};display:inline-block}}
.note{{font:400 36px/1.3 Plex;margin-top:24px;color:rgba(244,245,239,.85)}}
h1{{font:900 108px/0.92 Archivo;font-stretch:62%;text-transform:uppercase;margin-top:40px}}
.dek{{font:400 36px/1.3 Plex;color:{MID};margin-top:16px}}
.src{{font:400 34px/1.3 Plex;color:{MID};border-top:3px solid {INK};padding:20px 0 48px;margin-top:28px}}"""
    html = (f'<div class="stage">{_meta("Bitcoin treasuries", "icon-evidence")}'
            f'<div class="form"><span>{_e(s.get("form", ""))}</span><span>{_e(s.get("form_right", ""))}</span></div>'
            f'<div class="body">{"".join(rows)}<div class="key"><i></i>= {_e(unit["show"])} each block, drawn to scale</div>'
            + (f'<p class="note">{_e(s["note"])}</p>' if s.get('note') else '') + '</div></div>'
            f'<h1>{_e(s["headline"])}</h1><p class="dek">{_e(s["dek"])}</p><p class="src">{_e(s["source"])}</p>')
    return css, html, 3


# ---------- rwa: Share register ----------
def register(s):
    top = max(r['value'] for r in s['rows'])
    scale = lambda v: f'{v / top * 100:.3f}%'
    rows = []
    for r in s['rows']:
        hi = r.get('highlight')
        then = (f'<div class="then" style="width:{scale(r["prior"])}"></div>') if 'prior' in r else ''
        fill = INK if hi else SCAN.format(c=INK)
        rows.append(f'<div class="rg{" hi" if hi else ""}"><div class="rh"><span class="rn">{_e(r["label"])}</span><span class="dots"></span>'
                    f'<span class="rv">{_e(r["display"])}</span></div><div class="rb">{then}<div class="now" style="width:{scale(r["value"])};background:{fill}"></div></div>'
                    + (f'<div class="thenlab">Outline: {_e(r["prior_display"])}</div>' if 'prior' in r else '') + '</div>')
    css = f"""
html,body{{background:{RWA_FIELD}}}
.card{{padding:0 48px}}
.top{{height:128px;display:flex;justify-content:space-between;align-items:center;{META};color:{INK}}} .lane{{display:flex;align-items:center;gap:18px}}
.cert{{flex:1;margin-bottom:48px;background:{PAPER};border:4px solid {INK};outline:2px solid {INK};outline-offset:-16px;padding:56px 56px 0;display:flex;flex-direction:column;position:relative}}
.seal{{position:absolute;right:48px;top:44px;width:150px;height:150px;border-radius:50%;border:3px solid {INK};
  background:repeating-radial-gradient(circle,{RWA_FIELD} 0 5px,{PAPER} 5px 10px);display:grid;place-items:center}}
.seal span{{width:84px;height:84px;border-radius:50%;background:{PAPER};border:3px solid {INK};display:grid;place-items:center}}
.kicker{{{META};font-size:34px;color:{MID}}}
h1{{font:900 76px/1.0 Archivo;letter-spacing:-1px;margin-top:20px;max-width:820px}}
.dek{{font:400 34px/1.3 Plex;color:{MID};margin-top:20px}}
.body{{margin:auto 0}}
.rg{{padding:14px 0}} .rh{{display:flex;align-items:baseline;gap:16px}}
.rn{{font:600 36px Plex}} .dots{{flex:1;border-bottom:3px dotted {MID};transform:translateY(-10px)}}
.rv{{font:900 52px Archivo;color:{MID}}} .hi .rv{{color:{INK}}}
.rb{{position:relative;height:44px;margin-top:10px}} .hi .rb{{height:64px}}
.now{{position:absolute;left:0;top:0;bottom:0}}
.then{{position:absolute;left:0;top:-10px;bottom:-10px;border:4px solid {INK};background:{RWA_FIELD};z-index:0}}
.hi .now{{z-index:1;top:10px;bottom:10px;opacity:1}}
.thenlab{{font:600 34px Plex;margin-top:14px}}
.rest{{font:400 34px Plex;border-top:2px solid {INK};padding-top:14px;margin-top:8px;display:flex;justify-content:space-between}}
.src{{font:400 34px/1.3 Plex;color:{MID};border-top:3px double {INK};padding:20px 0 40px;margin-top:24px}}"""
    rest = (f'<div class="rest"><span>{_e(s["note"])}</span></div>') if s.get('note') else ''
    html = (f'<div class="top meta"><span class="lane">{icon("icon-decision", 52)}Tokenization</span><span>Rahil Bhavan</span></div>'
            f'<div class="cert"><div class="seal"><span>{icon("icon-decision", 56)}</span></div>'
            f'<div class="kicker">{_e(s.get("form", "Share register"))}</div><h1>{_e(s["headline"])}</h1><p class="dek">{_e(s["dek"])}</p>'
            f'<div class="body">{"".join(rows)}{rest}</div><p class="src">{_e(s["source"])}</p></div>')
    return css, html, 2


# ---------- ai: Run receipt ----------
def run_receipt(s):
    items = ''.join(f'<div class="it{" hi" if r.get("highlight") else ""}"><div class="ih"><span class="in">{_e(r["label"])}</span>'
                    f'<span class="dots"></span><span class="iv">{_e(r["display"])}</span></div>'
                    f'<div class="g"><div class="gf" style="width:{r["value"]:.2f}%"></div><i class="tick"></i></div></div>' for r in s['rows'])
    zig = ','.join(f'{x}% {0 if i % 2 else 14}px' for i, x in enumerate(range(0, 101, 4)))
    zigb = ','.join(f'{x}% calc(100% - {0 if i % 2 else 14}px)' for i, x in reversed(list(enumerate(range(0, 101, 4)))))
    css = f"""
.meta{{display:flex;justify-content:space-between;align-items:center;margin-top:40px;{META}}} .lane{{display:flex;align-items:center;gap:18px}}
h1{{font:900 76px/1.0 Archivo;font-stretch:112%;letter-spacing:-1px;margin-top:40px}}
.dek{{font:400 34px/1.3 Plex;color:{MID};margin-top:18px}}
.stage{{margin:36px -64px 0;padding:44px 0;background:{SIGNAL};flex:1;display:flex;align-items:center;justify-content:center}}
.rc{{width:900px;background:{PAPER};padding:56px 48px;clip-path:polygon({zig},{zigb})}}
.rtitle{{text-align:center;{META};font-size:34px}} .rs{{text-align:center;font:400 34px Plex;color:{MID};margin-top:6px}}
.dash{{border-top:3px dashed {INK};margin:24px 0}}
.wrap{{position:relative;padding-top:44px}}
.halflab{{position:absolute;top:0;left:50%;transform:translateX(-50%);font:600 34px Plex}}
.it{{padding:12px 0 16px}} .ih{{display:flex;align-items:baseline;gap:14px}}
.in{{font:600 36px Plex}} .dots{{flex:1;border-bottom:3px dotted {MID};transform:translateY(-10px)}}
.iv{{font:900 52px Archivo;font-stretch:112%;color:{MID}}} .hi .iv{{color:{INK}}}
.g{{position:relative;height:28px;background:{TINT};margin-top:8px}} .tick{{position:absolute;left:50%;top:-10px;bottom:-10px;border-left:4px solid {INK};outline:2px solid {PAPER}}} .gf{{height:100%;background:{MID}}} .hi .gf{{background:{INK}}}
.sc{{display:flex;justify-content:space-between;font:400 34px Plex;color:{MID};margin-top:10px}}
.src{{font:400 34px/1.3 Plex;color:{MID};padding:20px 0 44px}}"""
    html = (f'{_meta("AI engineering", "icon-experiment")}<h1>{_e(s["headline"])}</h1><p class="dek">{_e(s["dek"])}</p>'
            f'<div class="stage"><div class="rc body"><div class="rtitle">{_e(s.get("form", "Run receipt"))}</div>'
            f'<div class="rs">{_e(s.get("form_right", ""))}</div><div class="dash"></div>'
            f'<div class="wrap"><div class="halflab">half</div>{items}</div>'
            f'<div class="sc"><span>0%</span><span>100%</span></div></div></div><p class="src">{_e(s["source"])}</p>')
    return css, html, 2


LANE_DESIGN = {'btc': ledger, 'rwa': register, 'ai': run_receipt}
