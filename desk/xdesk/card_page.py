"""HTML for lane cards. Styles: split (v2), monument, lockup, scan. Charts are drawn to scale from spec values.

Colour roles are CSS variables so a chart can sit on paper or on a lane field:
--hi (the card's subject), --lo (other data), --tx (text), --mu (muted text).
"""
import html, json, re
from pathlib import Path

from .lane_palettes import apply_palette

KIT = Path.home() / '.t3/projects/brand-systems-lab/output/rahil-proofline'
W, H = 1200, 1500
INK, MID, SIGNAL, PAPER, TINT = '#142E28', '#466357', '#DFFF5E', '#F4F5EF', '#C9D3CD'
# Tokenization's field: a card-only extension Rahil asked for on Nov 25, 2026 (not a Proofline token).
RWA_FIELD = '#B8D4E6'
LANES = {  # label, field, text on field, icon, rule-only (paper) field
    'btc': ('Bitcoin treasuries', INK, PAPER, 'icon-evidence', False),
    'rwa': ('Tokenization', RWA_FIELD, INK, 'icon-decision', False),
    'ai': ('AI engineering', SIGNAL, INK, 'icon-experiment', False),
}
STYLES = ('lane', 'lane-v1', 'scan', 'split', 'monument', 'lockup')
# Rahil, Nov 26 2026: approved the 18 v8 cards (cards/reference/) and asked to rotate all three systems. The `lane`
# style picks the system by the post's place among the made posts in made.json, so consecutive made posts never share
# a system; a spec can pin one with "system". Ids not in made.json get a stable pick from their number and lane.
SYSTEMS = ('dubois2', 'isotype2', 'munich2')
ROTATION_VARIANTS = {
    'dubois_monthly': 'dubois2',
    'isotype_cobalt': 'isotype2',
    'munich_bridge': 'munich2',
    'munich_concentration': 'munich2',
    'dubois_delta': 'dubois2',
}


def is_lane_style(style):
    return style == 'lane' or (
        style.startswith('lane:') and style.partition(':')[2] in SYSTEMS
    )
# The claim a card makes; each system has one form per claim (FORMS in each module, chosen by tools/cardpick.py).
CLAIMS = {
    'multiple': 'two amounts, the bigger about k times the smaller',
    'growth': 'one quantity at two dates; the gain is the story',
    'rank': '3-6 items ranked by amount; where the highlighted subject sits',
    'lead_change': 'shares now and 30 days earlier (prior on every row); the leader changed',
    'shares': 'one subject\'s share (%) of several measures',
    'proceeds_bridge': 'reconcile opening proceeds, deductions and retained cash',
    'monthly_flows': 'paired monthly additions and mined supply',
    'days': 'a daily series (spec "series") where a few days hold most of the total',
}


def made_sequence():
    """Bank ids of the made posts in date order (made.json)."""
    from .core import HERE
    p = HERE / 'made.json'
    if not p.exists(): return []
    days = sorted(json.loads(p.read_text()).get('days', []), key=lambda d: d['date'])
    return [d['id'] for d in days if d.get('kind') == 'bank' and d.get('id')]


def system_for(bank_id, spec):
    if spec.get('system'):
        if spec['system'] not in SYSTEMS: raise ValueError(f'unknown system {spec["system"]}')
        return spec['system']
    seq = made_sequence()
    if bank_id in seq: return SYSTEMS[seq.index(bank_id) % len(SYSTEMS)]
    lane, _, num = bank_id.partition('-')
    return SYSTEMS[(int(re.sub(r'\D', '', num) or 0) + ('btc', 'rwa', 'ai').index(lane) if lane in ('btc', 'rwa', 'ai') else 0) % len(SYSTEMS)]
ON_PAPER = f'--hi:{INK};--lo:{TINT};--tx:{INK};--mu:{MID}'
ON_FIELD = {INK: f'--hi:{SIGNAL};--lo:rgba(244,245,239,.38);--tx:{PAPER};--mu:rgba(244,245,239,.78)',
            SIGNAL: f'--hi:{INK};--lo:rgba(20,46,40,.30);--tx:{INK};--mu:{MID}', PAPER: ON_PAPER}
LIGHT_FIELD = f'--hi:{INK};--lo:rgba(20,46,40,.28);--tx:{INK};--mu:{INK}'
SCAN = 'repeating-linear-gradient(90deg,var(--c) 0 4px,transparent 4px 10px)'


def _e(x): return html.escape(x)


def _fill(hi, scan):
    c = 'var(--hi)' if hi else 'var(--lo)'
    if scan and not hi: return f'background:{SCAN.replace("var(--c)", "var(--tx)")};opacity:.55'
    return f'background:{c}'


def bars(s, scan=False):
    top = max(r['value'] for r in s['rows'])
    rows = ''.join(f'<div class="row{" hi" if r.get("highlight") else ""}"><div class="lab">{_e(r["label"])}</div><div class="track">'
                   f'<div class="bar" style="width:calc({r["value"] / top:.4f} * (100% - 300px));{_fill(r.get("highlight"), scan)}"></div>'
                   f'<div class="val">{_e(r["display"])}</div></div></div>' for r in s['rows'])
    note = f'<p class="note">{_e(s["note"])}</p>' if s.get('note') else ''
    return f'<div class="bars">{rows}</div>{note}'


def rank(s, scan=False):
    top = max(r['value'] for r in s['rows'])
    out = []
    for r in s['rows']:
        x = f'calc({r["prior"] / top:.4f} * (100% - 260px))' if 'prior' in r else ''
        prior = f'<div class="prior" style="left:{x}"></div>' if x else ''
        plab = f'<div class="priorlab" style="margin-left:{x}">{_e(r["prior_display"])}</div>' if x else ''
        out.append(f'<div class="row{" hi" if r.get("highlight") else ""}"><div class="lab">{_e(r["label"])}</div>{plab}<div class="track">'
                   f'<div class="bar" style="width:calc({r["value"] / top:.4f} * (100% - 260px));{_fill(r.get("highlight"), scan)}"></div>'
                   f'<div class="val">{_e(r["display"])}</div>{prior}</div></div>')
    note = f'<p class="note">{_e(s["note"])}</p>' if s.get('note') else ''
    return f'<div class="bars tight">{"".join(out)}</div>{note}'


def receipt(s, scan=False):
    rows = ''.join(f'<div class="rrow{" hi" if r.get("highlight") else ""}"><div class="rl">{_e(r["label"])}</div>'
                   f'<div class="rv">{_e(r["display"])}</div><div class="rt"><div class="rf" style="width:{r["value"]:.2f}%;'
                   f'{_fill(r.get("highlight"), scan) if scan else ""}"></div></div></div>' for r in s['rows'])
    return (f'<div class="receipt"><div class="halflab">half</div>{rows}<div class="halfline"></div>'
            f'<div class="scale"><span style="left:0">0%</span><span style="right:0">100%</span></div></div>')


def icon(name, px=56):
    svg = (KIT / 'svg' / f'{name}.svg').read_text()
    return re.sub(r'<title>.*?</title>', '', svg).replace('width="64" height="64"', f'width="{px}" height="{px}"')


BASE = """@font-face{{font-family:Archivo;src:url('file://{f}/Archivo-VF.ttf');font-weight:100 900;font-stretch:62% 125%}}
@font-face{{font-family:Plex;src:url('file://{f}/IBMPlexSans-Regular.ttf');font-weight:400}}
@font-face{{font-family:Plex;src:url('file://{f}/IBMPlexSans-SemiBold.ttf');font-weight:600}}
*{{box-sizing:border-box;margin:0;padding:0}}
html,body{{width:{W}px;height:{H}px;background:{PAPER};color:{INK};font-family:Plex;font-variant-numeric:tabular-nums}}
.card{{position:relative;width:{W}px;height:{H}px;padding:0 64px;display:flex;flex-direction:column;{onp}}}
.band{{margin:0 -64px;height:104px;padding:0 64px;background:{field};color:{ftext};display:flex;align-items:center;justify-content:space-between;font:600 38px Plex}}
.lane{{display:flex;align-items:center;gap:20px}}
.dek{{font:400 38px/1.3 Plex;color:var(--mu);margin-top:24px}}
.body{{margin:auto 0;color:var(--tx)}}
.src{{font:400 34px/1.3 Plex;color:{MID};border-top:3px solid {INK};padding:24px 0 52px}}
.bars{{border-left:4px solid var(--tx)}}
.row{{position:relative;padding:16px 0}} .lab{{font:600 38px Plex;padding-left:24px}}
.bars.tight .row{{padding:8px 0}} .bars.tight .bar{{height:64px}} .bars.tight .val{{font-size:52px}}
.track{{position:relative;display:flex;align-items:center;gap:24px;margin-top:12px}}
.bar{{height:128px}} .val{{font:900 60px Archivo;white-space:nowrap;color:var(--mu)}} .hi .val{{color:var(--tx)}}
.prior{{position:absolute;top:-10px;bottom:-10px;border-left:6px dashed {SIGNAL};outline:3px solid {INK}}}
.priorlab{{font:600 34px Plex;padding-top:8px;transform:translateX(-24px);white-space:nowrap}}
.note{{font:400 38px/1.3 Plex;margin-top:40px}}
.receipt{{position:relative;border-top:4px solid var(--tx);padding-top:56px}}
.halflab{{position:absolute;top:8px;left:50%;transform:translateX(-50%);font:600 34px Plex}}
.halfline{{position:absolute;left:50%;top:56px;bottom:52px;border-left:3px solid var(--tx)}}
.rrow{{display:grid;grid-template-columns:1fr auto;row-gap:12px;padding:20px 0 28px}}
.rl{{font:600 38px Plex;align-self:end}} .rv{{font:900 60px/1 Archivo;text-align:right;color:var(--mu)}} .hi .rv{{color:var(--tx)}}
.rt{{grid-column:1/3;height:44px;background:var(--lo)}} .rf{{height:100%;background:var(--mu)}} .hi .rf{{background:var(--hi)}}
.scale{{position:relative;height:44px;font:400 34px Plex;color:var(--mu);margin-top:8px}} .scale span{{position:absolute;top:0}}
"""


def page(s, lane, style='split'):
    name, field, ftext, ic, ruled = LANES[lane]
    chart = {'bars': bars, 'rank': rank, 'receipt': receipt}.get(s.get('layout'))   # legacy styles only
    rule = f'border-bottom:12px solid {INK};' if ruled else ''
    css = BASE.format(f=KIT / 'fonts', W=W, H=H, PAPER=PAPER, INK=INK, MID=MID, SIGNAL=SIGNAL, field=field, ftext=ftext, onp=ON_PAPER)
    band = f'<div class="band"><span class="lane">{icon(ic)}{_e(name)}</span><span>Rahil Bhavan</span></div>'
    src = f'<p class="src">{_e(s["source"])}</p>'
    lines = 2
    lane_style = is_lane_style(style)
    if lane_style:
        override = style.partition(':')[2]
        name = override or system_for(s.get('bank', ''), s)
        variant = s.get('rotation_variants', {}).get(name, s.get('rotation_variant'))
        if variant and variant not in ROTATION_VARIANTS:
            raise ValueError(f'unknown rotation variant {variant}')
        if s.get('rotation_variants', {}).get(name) and ROTATION_VARIANTS[variant] != name:
            raise ValueError(f'{variant} does not belong to {name}')
        if variant and ROTATION_VARIANTS[variant] == name:
            name = variant
        elif name not in s:
            raise ValueError(f'{s.get("bank", "?")} has no {name} design key. Run tools/cardpick.py.')
        style = 'd:' + name
    if style.startswith('d:'):  # a design module: xdesk/designs/<name>.py with design(spec, ctx) -> {css, html, lines}
        import importlib
        variant = style[2:]
        mod = importlib.import_module(f'xdesk.designs.{variant}')
        out = mod.design(s, {'lane': lane, 'fonts': Path(__file__).parent / 'fonts', 'esc': _e, 'icon': icon, 'W': W, 'H': H})
        palette = s.get('rotation_palettes', {}).get(variant) if lane_style else None
        if palette:
            out = apply_palette(out, variant, palette)
        return (f'<!doctype html><meta charset="utf-8"><style>*{{box-sizing:border-box;margin:0;padding:0}}'
                f'html,body{{width:{W}px;height:{H}px;overflow:hidden}}{out["css"]}</style>'
                f'<div class="card" data-lines="{out.get("lines", 0)}"{' data-measured' if getattr(mod, 'MEASURED', False) else ''} style="position:relative;width:{W}px;height:{H}px;overflow:hidden">{out["html"]}</div>')
    if style == 'lane-v1':      # the earlier Proofline lane designs (xdesk/card_lanes.py)
        from .card_lanes import LANE_DESIGN
        extra, inner, lines = LANE_DESIGN[lane](s)
        return (f'<!doctype html><meta charset="utf-8"><style>{css}{extra}</style>'
                f'<div class="card" data-lines="{lines}">{inner}</div>')
    if style == 'split':
        css += (f'.field{{margin:0 -64px;padding:0 64px 56px;background:{field};color:{ftext};{rule}}} .band{{{rule and "border:0"}}}'
                f'.field .dek{{color:{ftext};opacity:.85}} h1{{font:900 80px/1.0 Archivo;letter-spacing:-1px;margin-top:56px}}')
        top = f'<div class="field">{band}<h1>{_e(s["headline"])}</h1><p class="dek">{_e(s["dek"])}</p></div>'
        mid = f'<div class="body">{chart(s)}</div>'
    elif style == 'monument':   # Era / Santioni: condensed monumental caps, corner meta, lane seal, lots of air
        lines = 3
        css += (f'.top{{margin:0 -64px;height:28px;background:{field};{rule and "border-bottom:6px solid " + INK}}}'
                f'.meta{{display:flex;justify-content:space-between;align-items:center;margin-top:40px;font:600 34px Plex;letter-spacing:.08em;text-transform:uppercase}}'
                f'.seal{{width:104px;height:104px;border:3px solid {INK};border-radius:50%;display:grid;place-items:center;background:{field}}}'
                f'h1{{font:900 116px/0.9 Archivo;font-stretch:62%;text-transform:uppercase;letter-spacing:0;margin-top:40px}}'
                f'.dek{{text-transform:none}}')
        top = (f'<div class="top"></div><div class="meta"><span class="lane"><span class="seal">{icon(ic, 64)}</span>{_e(name)}</span>'
               f'<span>Rahil Bhavan</span></div><h1>{_e(s["headline"])}</h1><p class="dek">{_e(s["dek"])}</p>')
        mid = f'<div class="body">{chart(s)}</div>'
    elif style == 'lockup':     # Sondaven number lockups + Zero scale contrast; scan texture on the other bars
        css += (f'.lock{{display:flex;flex-wrap:wrap;column-gap:40px;row-gap:36px;align-items:flex-end;margin-top:64px}} .lock h1{{flex:1 1 420px}}'
                f'.hero{{font:900 260px/0.8 Archivo;font-stretch:62%;letter-spacing:-2px}}'
                f'h1{{font:600 46px/1.15 Plex;padding-bottom:8px}}')
        top = f'{band}<div class="lock"><div class="hero">{_e(s.get("hero", ""))}</div><h1>{_e(s["headline"])}</h1></div><p class="dek">{_e(s["dek"])}</p>'
        mid = f'<div class="body">{chart(s, scan=True)}</div>'
    elif style == 'scan':       # Son Daven chart field + Era/Santioni condensed caps; reading text on paper
        lines = 3
        css += (f'.stage{{margin:0 -64px;padding:0 64px 48px;background:{field};color:{ftext};{ON_FIELD.get(field, LIGHT_FIELD)};{rule}}}'
                f'.stage{{flex:1;display:flex;flex-direction:column}} .stage .band{{border:0}} .stage .body{{margin:auto 0}}'
                f'h1{{font:900 104px/0.92 Archivo;font-stretch:62%;text-transform:uppercase;margin-top:44px}} .dek{{color:{MID}}}')
        top = f'<div class="stage">{band}<div class="body">{chart(s, scan=True)}</div></div><h1>{_e(s["headline"])}</h1><p class="dek">{_e(s["dek"])}</p>'
        mid = '<div style="height:40px"></div>'
    else:
        raise ValueError(f'style must be one of {STYLES}')
    return (f'<!doctype html><meta charset="utf-8"><style>{css}</style>'
            f'<div class="card" data-lines="{lines}">{top}{mid}{src}</div>')
