"""Munich 2 (round 6): each lane card is an Otl Aicher Munich-72 poster for a dark 2026 X feed.

design-owner: X desk lane cards, Rahil's Nov 25, 2026 override of Proofline for these cards.
design-owner: rahil-design because Rahil overrode Proofline per lane for these cards on Nov 25, 2026 (voice and provenance rules still apply).
design-lint: allow approved lane override

System:
  palette = eight flat Aicher-like colours, no red and no black: off-white, silver, sky, blue, navy, grass green,
            orange, violet. No field is off-white or navy-dark enough to vanish: every field keeps at least 1.4:1
            against both a black and a white feed.
  rule    = a lane owns a home hue (btc orange, rwa sky, ai green) that is in every one of its cards; the post number
            picks the pair: PAIRS[lane][n % 4] = (field, figure, second). Consecutive posts never repeat a pair,
            and no two lanes share one. Ink (text) is navy or off-white, whichever contrasts more with its ground.
  poster  = full-bleed field, one geometric data shape at huge scale, one huge number, small meta.
            squares: two squares whose areas are the amounts (tower against a pebble).
            step:    then and now as two zero-based blocks; the added part is the step.
            disc:    one disc = 100%; wedges at their true angle.
            towers:  ranked zero-based towers; the subject in the second colour.
            whole:   the card's width is 100%; the field is split at the true share.
            days:    one tower per day, zero-based; the days that matter in the figure colour.
Round 6 changes (charts, not identity):
            bars:    btc-001 now compares lengths on one zero baseline (C1 length) with exact navy notches every
                     'small bar' length along the big bar, so the 4x is counted, not guessed from areas.
            stack:   rwa-008 is a 100% stacked bar (W2) instead of a pie; Franklin's 30-day gain is the cream end of
                     its own segment, 18.27 -> 24.01; everyone after Ondo is one block (no rotated labels).
  round 7 = all text >= 4.5:1 (deep green ink on the green field); rank numerals on rwa-003 towers; ai-040 quiet
            floor with a tick per day; btc-001 bars butt on one axis.
            whole:   ai-037 prints the 17% rest (derived 100 - 83).
  hand    = at most two hand marks a card (Caveat lettering, wobbly arrow or underline); wobble only on non-data strokes.
Type: Archivo (wdth 62% for numbers, 100% for words), Caveat for the hand layer only (wdth axis: 62% for numbers, 100% for words). Spec key: munich2.{kind, lead/post/rest/others/then words, hand: {text, at}}.
  v9 (Nov 26) = layout from the data: every size and position is computed by the form from the top-level rows,
            series and the text (measured advance widths). The huge number is the data (row display, difference,
            multiple or hot-day total), fitted to the width and cap height its form's grid gives it; hand arrows
            are anchored by name to the mark they point at. Every data mark is tagged and measured (MEASURED).
"""
import html
import math
import re
from datetime import datetime

MEASURED = True
OFF, SILVER, SKY, BLUE, NAVY = '#F5F2EA', '#BFC4C8', '#5AAEE6', '#1F55A6', '#16275C'  # design-lint: allow approved lane override
GREEN, ORANGE, VIOLET = '#2E9E52', '#F08C1E', '#6E4FA6'  # design-lint: allow approved lane override
LILAC = '#8C74BF'  # design-lint: allow approved lane override
TINT = '#3F7FD0'  # design-lint: allow approved lane override  (Franklin blue, lighter)
DEEP = '#0A2614'  # design-lint: allow approved lane override  (ink on green only: 4.71:1; navy is 4.14:1 there)
PAIRS = {  # lane: [(field, figure, second)] indexed by post number % 4
    'btc': [(ORANGE, NAVY, OFF), (SILVER, ORANGE, NAVY), (BLUE, ORANGE, OFF), (NAVY, ORANGE, SKY)],
    'rwa': [(SKY, BLUE, OFF), (GREEN, SKY, NAVY), (NAVY, SKY, OFF), (BLUE, SKY, OFF)],
    'ai': [(VIOLET, GREEN, OFF), (GREEN, NAVY, OFF), (SKY, GREEN, NAVY), (SILVER, GREEN, VIOLET)],
}
LANE = {'btc': 'Bitcoin treasuries', 'rwa': 'Tokenized Treasuries', 'ai': 'AI engineering'}
M, MEAS, BASE, RIGHT = 72, 1056, 1300, 1128   # margin, measure, chart baseline, right margin edge
CAP, LAB, META, HAND = 56, 40, 34, 64          # type sizes (px); line heights 1.04, 1.05, 1, 1
CAP_LH, LAB_LH = 1.04 * CAP, 1.05 * LAB
# The poster grid of each form: where the huge number's glyphs start and the tallest its cap height may be. The
# number's size is then fitted to the narrower of that cap height and the width it has (from its own text).
GRID = {
    'bars': {'lead_y': 120, 'lead_max': 76, 'chart_gap': 113, 'big_cap': 420, 'big_pad': 22, 'notch': 50, 'b_thick': 330},
    'step': {'big_top': 162, 'big_cap': 231, 'arrow_room': 73.5, 'gap': 56},
    'towers': {'lead_y': 130, 'big_gap': 73.8, 'big_cap': 280, 'chart_gap': 118, 'gap': 32, 'rank_max': 230},
    'stack': {'lead_y': 130, 'big_gap': 92, 'big_cap': 294, 'chart_gap': 126, 'bar_bottom': 1260, 'gap': 8},
    'whole': {'big_top': 340, 'big_cap': 448, 'big_gap': 28, 'rest_px': 76, 'col': 84},
    'days': {'big_top': 170, 'big_cap': 294, 'chart_top': 300, 'post_w': 620, 'air': 100, 'gap': 8},
}

# Advance widths (1/1000 em) measured in Firefox from the bundled fonts, tabular lining figures, no kerning:
# big = Archivo 800 wdth 62%, w600/w500 = Archivo at wdth 100%, hand = Caveat 700, src = Archivo 400 wdth 88%.
# Kerning only narrows text, so a fit computed from these never overflows.
_CH = " !\"#$%&'()*+,-./0123456789:;<=>?@ABCDEFGHIJKLMNOPQRSTUVWXYZ[\\]^_`abcdefghijklmnopqrstuvwxyz{|}~×’‘“”–—·…€£"
_W = {k: dict(zip(_CH, v)) for k, v in {
    'big': [117,258,364,480,377,704,534,199,365,365,369,509,212,240,212,271,429,429,429,429,429,429,429,429,429,429,221,221,509,509,509,409,679,500,482,505,503,452,395,532,504,243,426,501,411,677,508,543,472,543,498,454,458,495,473,703,487,480,463,353,271,353,509,360,177,426,423,403,423,414,264,398,418,212,213,428,212,627,419,418,423,423,274,377,264,419,381,594,415,376,368,366,197,366,509,509,198,198,350,350,310,620,210,636,444,443],
    'w600': [200,292,444,583,541,966,729,246,357,357,407,636,300,333,300,298,579,579,579,579,579,579,579,579,579,579,336,336,636,636,636,613,998,709,706,721,728,672,609,794,732,282,585,695,570,844,732,782,670,782,717,667,619,724,671,954,686,677,634,339,298,339,636,507,209,556,592,547,592,561,307,591,584,252,250,543,252,861,584,598,592,592,362,541,314,583,529,758,546,529,509,394,245,394,636,636,280,280,482,482,500,1000,333,965,580,580],
    'w500': [205,282,407,582,524,958,710,227,356,356,407,630,288,333,288,296,573,573,573,573,573,573,573,573,573,573,315,315,630,630,630,595,1002,695,702,725,731,674,611,795,734,274,571,677,552,846,734,785,667,785,722,670,612,728,659,938,683,666,635,316,296,316,630,495,197,550,579,532,579,554,293,573,573,238,236,528,238,860,573,583,579,579,346,524,305,572,516,740,529,516,503,372,245,372,630,630,258,258,435,435,500,1000,333,901,580,574],
    'hand': [242,210,237,559,450,600,564,117,330,330,363,446,198,326,198,330,450,450,450,450,450,434,471,446,450,438,198,198,446,446,446,374,643,511,523,477,587,534,466,494,574,409,315,508,426,729,619,505,468,492,544,495,458,482,490,720,524,504,522,330,330,330,446,446,353,446,444,364,402,334,300,364,473,196,213,374,178,569,459,362,378,377,360,350,331,370,331,517,343,341,315,330,330,330,446,446,117,117,267,267,446,566,187,594,450,450],
    'src': [184,263,349,537,452,846,620,197,342,342,395,575,250,304,250,282,517,517,517,517,517,517,517,517,517,517,272,272,575,575,575,515,896,604,621,652,657,599,539,705,657,246,498,600,482,772,657,703,594,703,648,593,547,652,580,836,610,599,573,289,282,289,575,432,169,495,509,470,509,496,259,494,504,210,207,463,210,771,505,512,509,509,298,452,267,504,442,652,460,442,446,341,226,341,575,575,221,221,364,364,440,880,294,758,522,512],
}.items()}


def _tw(text, style, px, ls=0.0):
    w = _W[style]
    return px * (sum(w.get(c, 600) for c in text) / 1000 + ls * len(text))


TW = {  # class -> (table, px, letter-spacing em)
    'cap': ('w600', CAP, -.01), 'lab': ('w600', LAB, 0), 'meta': ('w500', META, 0), 'hand': ('hand', HAND, 0),
    'src': ('src', 34, 0)}


def width(text, cls, px=None):
    t, p, ls = TW[cls]
    return _tw(text, t, px or p, ls)


def wrap(text, cls, w, px=None):
    """Greedy word wrap to w px with the measured widths; the card prints these exact lines."""
    lines = []
    for word in text.split():
        if lines and width(lines[-1] + ' ' + word, cls, px) <= w:
            lines[-1] += ' ' + word
        else:
            lines.append(word)
    return lines or ['']


def big_em(text):
    return _tw(text, 'big', 1, -.02)


def fit_big(text, w, cap):
    """The huge number's font size: as large as its cap height allows, but no wider than w (glyph cap = .7 em)."""
    return math.floor(min(w / big_em(text), cap / .7))


def _lum(h):
    c = [int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    c = [x / 12.92 if x <= .04045 else ((x + .055) / 1.055) ** 2.4 for x in c]
    return .2126 * c[0] + .7152 * c[1] + .0722 * c[2]


def contrast(a, b):
    x, y = sorted((_lum(a), _lum(b)), reverse=True)
    return (x + .05) / (y + .05)


def ink(ground):
    if ground == GREEN:
        return DEEP
    return NAVY if contrast(ground, NAVY) >= contrast(ground, OFF) else OFF


def mix(a, b, t):
    ca, cb = ([int(h[i:i + 2], 16) for i in (1, 3, 5)] for h in (a, b))
    return '#' + ''.join(f'{round(x + (y - x) * t):02X}' for x, y in zip(ca, cb))


def _css(f, field):
    return f"""@font-face{{font-family:Caveat;src:url('file://{f}/Caveat-VF.ttf');font-weight:400 700}}
@font-face{{font-family:Archivo;src:url('file://{f}/Archivo-VF.ttf');font-weight:100 900;font-stretch:62% 125%}}
.card{{background:{field};color:{ink(field)};font-family:Archivo;font-variant-numeric:lining-nums tabular-nums}}
.a{{position:absolute;white-space:nowrap}}
.meta{{font:500 34px/1 Archivo}}
.big{{font-weight:800;font-stretch:62%;letter-spacing:-.02em;line-height:1}}
.cap{{font:600 56px/1.04 Archivo;letter-spacing:-.01em}}
.lab{{font:600 40px/1.05 Archivo}}
.hand{{font-family:Caveat;font-weight:700;font-size:64px;line-height:1}}
.src{{position:absolute;left:{M}px;bottom:52px;font:400 34px/1.2 Archivo;font-stretch:88%;white-space:normal;text-wrap:balance}}"""


def _mark(m, q, v, enc):
    return f' data-m="{m}" data-q="{q}" data-v="{v}" data-enc="{enc}"'


def _box(x, y, w, h, c, inner='', tag=''):
    return (f'<div{tag} style="position:absolute;left:{x:.1f}px;top:{y:.1f}px;width:{w:.1f}px;height:{h:.1f}px;'
            f'background:{c}">{inner}</div>')


def _t(x, y, text, cls, style='', right=False):
    pos = f'right:{1200 - x}px' if right else f'left:{x}px'
    return f'<p class="a {cls}" style="{pos};top:{y:.0f}px;{style}">{text}</p>'


def _lines(e, lines):
    return '<br>'.join(e(x) for x in lines)


def _big(x, gtop, text, P, color, e, tag='h1'):
    """Huge number placed by its glyph top (Archivo 800 at wdth 62%: cap top .134em, baseline .834em below the box
    top; the measured text box runs from -.044em to 1.044em). Returns (html, glyph_bottom, box_bottom)."""
    T = gtop - .134 * P
    out = f'<{tag} class="a big" style="left:{x}px;top:{T:.0f}px;font-size:{P}px;color:{color}">{e(text)}</{tag}>'
    return out, T + .834 * P, T + 1.044 * P


# ---------------------------------------------------------------- data access (top level of the spec, never the key)
NUM = re.compile(r'\d[\d,]*(?:\.\d+)?')
DAY = re.compile(r'\b(?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec) \d{1,2}\b')


def unsupported(why):
    return ValueError('unsupported: ' + why)


def subject(s):
    hits = [r for r in s.get('rows', []) if r.get('highlight')]
    if len(hits) != 1: raise unsupported(f'{len(hits)} highlighted rows; the form needs exactly one subject')
    return hits[0]


def like(display, value, sign=False):
    """value printed in the style of display: same prefix/suffix, decimals and thousands separator."""
    m = NUM.search(display or '')
    if not m: return f'{value:g}'
    s = m.group(0)
    dec = len(s.split('.')[1]) if '.' in s else 0
    txt = f'{abs(value):,.{dec}f}' if ',' in s or (dec == 0 and abs(value) >= 10000) else f'{abs(value):.{dec}f}'
    if sign: return ('+' if value >= 0 else '−') + txt
    return display[:m.start()] + txt + display[m.end():]


def bare(display, value, sign=False):
    """Only the number of a display (no unit), e.g. '851,305 BTC' -> '851,305'."""
    m = NUM.search(display or '')
    return like(m.group(0) if m else '', value, sign)


def label(r):
    return r.get('short') or r.get('label', '')


def parse_day(text, year=2026):
    return datetime.strptime(f'{text} {year}', '%b %d %Y')


def series(s):
    """(counts, hot day indexes) from the spec's series; hot days are the highlighted rows, named by date."""
    sr = s.get('series')
    if not sr or not sr.get('counts'): raise unsupported('no daily series')
    c = [int(x) for x in sr['counts']]
    d0 = parse_day(sr['start'])
    hot = []
    for r in s.get('rows', []):
        if not r.get('highlight'): continue
        m = DAY.search(r.get('label', ''))
        if not m: raise unsupported(f'highlighted row {r.get("label")!r} is not a date')
        k = (parse_day(m.group(0)) - d0).days % 365
        if not 0 <= k < len(c): raise unsupported(f'{r["label"]} is outside the series')
        hot.append(k)
    return c, sorted(set(hot))


def _check(s, kind):
    """Why the form cannot draw this data (None = it can). Fast: no layout, no render."""
    rows = s.get('rows', [])
    try:
        if kind == 'bars':
            if len(rows) != 2: return 'needs exactly two rows'
            a, b = sorted((r['value'] for r in rows), reverse=True)
            if b <= 0: return 'amounts must be positive'
            if a / b < 1.2: return f'the larger is only {a / b:.2f}x the smaller (needs 1.2x)'
        elif kind == 'step':
            if len(rows) != 2: return 'needs exactly two rows (then, now)'
            now = subject(s); then = next(r for r in rows if r is not now)
            if not 0 < then['value'] < now['value']: return 'the highlighted (later) row must be the larger'
            if then['value'] / now['value'] < .2: return 'then is under 20% of now'
        elif kind == 'towers':
            if not 3 <= len(rows) <= 6: return f'needs 3-6 rows, has {len(rows)}'
            subject(s)
            if min(r['value'] for r in rows) <= 0: return 'amounts must be positive'
        elif kind == 'stack':
            if len(rows) < 2: return 'needs the subject and at least one rival'
            sub = subject(s)
            if 'prior' not in sub: return 'the subject needs a prior share'
            if not 0 < sub['prior'] < sub['value']: return 'the subject\'s share must have risen since its prior'
            run = max((r for r in rows if r is not sub), key=lambda r: r['value'])
            if sub['value'] + run['value'] > 100: return 'shares add to more than 100%'
        elif kind == 'whole':
            v = subject(s)['value']
            if not 30 <= v <= 88: return f'the share {v} is outside 30-88% (above 88 the rest label meets the big number)'
        elif kind == 'days':
            c, hot = series(s)
            if not 7 <= len(c) <= 40: return f'needs 7-40 days, has {len(c)}'
            if not hot: return 'no highlighted day'
            if max(c) <= 0: return 'no counts'
        else:
            return f'unknown kind {kind}'
    except ValueError as x:
        return str(x).removeprefix('unsupported: ')
    return None


def need(s, kind):
    why = _check(s, kind)
    if why: raise unsupported(why)


# ---------------------------------------------------------------- hand layer (non-data strokes only)
def _wob(pts, seed=1, amp=2.6, step=14):
    """A hand stroke through the points: Catmull-Rom samples with a small deterministic wobble (non-data only)."""
    P = [pts[0]] + list(pts) + [pts[-1]]
    out = []
    k = 0
    for i in range(1, len(P) - 2):
        p0, p1, p2, p3 = P[i - 1], P[i], P[i + 1], P[i + 2]
        n = max(2, int(math.dist(p1, p2) / step))
        for j in range(n):
            t = j / n
            q = [0.5 * ((2 * p1[c]) + (-p0[c] + p2[c]) * t + (2 * p0[c] - 5 * p1[c] + 4 * p2[c] - p3[c]) * t * t
                        + (-p0[c] + 3 * p1[c] - 3 * p2[c] + p3[c]) * t ** 3) for c in (0, 1)]
            w = amp * (math.sin(k * 0.9 + seed) + 0.5 * math.sin(k * 2.3 + seed * 3))
            out.append((q[0] + w * 0.6, q[1] + w))
            k += 1
    out.append(pts[-1])
    return 'M' + ' L'.join(f'{x:.1f},{y:.1f}' for x, y in out)


def _hand_svg(paths, color, width=7):
    body = ''.join(f'<path d="{d}" fill="none" stroke="{color}" stroke-width="{width}" stroke-linecap="round" '
                   f'stroke-linejoin="round"/>' for d in paths)
    return f'<svg width="1200" height="1500" style="position:absolute;left:0;top:0">{body}</svg>'


def _arrow(pts, color, seed=2):
    """A hand arrow along pts; the head is two short strokes at the last point."""
    pts = [(round(x, 1), round(y, 1)) for x, y in pts]
    (x1, y1), (x2, y2) = pts[-2], pts[-1]
    a = math.atan2(y2 - y1, x2 - x1)
    heads = [_wob([(x2 - 34 * math.cos(a + d), y2 - 34 * math.sin(a + d)), (x2, y2)], seed + 5, 1.2, 8)
             for d in (0.5, -0.5)]
    return _hand_svg([_wob(pts, seed)] + heads, color)


def _hand(n, anchors):
    """The key's hand mark, anchored by name to a mark the form drew: {"at": "<anchor>"[, "text": "..."]}."""
    h = n.get('hand')
    if not h: return None
    if h.get('at') not in anchors:
        raise ValueError(f'munich2 hand.at must be one of {sorted(anchors)}, not {h.get("at")!r}')
    return h


# ---------------------------------------------------------------- forms
def _bars(s, n, e, P):
    """Two bars on one zero baseline, length = amount (C1 length). Notches along the big bar mark each multiple of
    the small bar's length, so 'about 4x' is counted. The huge multiple sits inside the big bar, fitted to it."""
    need(s, 'bars')
    G, (field, fig, sec) = GRID['bars'], P
    a, b = sorted(s['rows'], key=lambda r: -r['value'])
    k = a['value'] / b['value']
    big = n.get('big') or (f'{k:.0f}×' if k >= 3 else f'{k:.1f}×')
    px = min(G['lead_max'], math.floor(1.005 * MEAS / width(n['lead'], 'cap', 1)))
    lead = [n['lead']] if px >= 48 else wrap(n['lead'], 'cap', MEAS, px := 48)
    y0 = round(G['lead_y'] + len(lead) * 1.04 * px + G['chart_gap'])
    La, Lb = MEAS, MEAS * b['value'] / a['value']
    adw = width(a['display'], 'lab')
    Pb = fit_big(big, MEAS - 34 - (adw + 32 + 40), G['big_cap'])
    th = round(.7 * Pb) + G['big_pad'] + G['notch'] + 8
    bightml, _, _ = _big(M + 34, y0 + G['big_pad'], big, Pb, ink(fig), e)
    out = [_t(M, G['lead_y'], _lines(e, lead), 'cap', f'font-size:{px}px;width:{MEAS}px;color:{ink(field)}'),
           _box(M, y0, La, th, fig, tag=_mark('a', 'amount', a['value'], 'w')), bightml,
           _t(M + La - 32, y0 + 30, e(a['display']), 'lab', f'color:{ink(fig)}', right=True)]
    j = 1
    while j * Lb < La - 1:
        out.append(_box(M + j * Lb - 4, y0 + th - G['notch'], 8, G['notch'], sec))
        j += 1
    y1, tb = y0 + th, G['b_thick']
    lines = [n['post'], b['display']]
    lw = max(width(x, 'cap') for x in lines)
    if M + Lb + 40 + lw <= RIGHT:
        x, c = M + Lb + 40, ink(field)
    elif Lb >= lw + 64:
        x, c = M + 32, ink(sec)
    else:
        x, c = M + Lb + 40, ink(field)
        lines = wrap(n['post'], 'cap', RIGHT - x) + [b['display']]
    out += [_box(M, y1, Lb, tb, sec, tag=_mark('b', 'amount', b['value'], 'w')),
            _t(x, y1 + tb / 2 - len(lines) * CAP_LH / 2, _lines(e, lines), 'cap', f'color:{c}')]
    return out


def _step(s, n, e, P):
    """Then and now as two zero-based blocks on one scale; the part 'now' adds over 'then' is the step."""
    need(s, 'step')
    G, (field, fig, sec) = GRID['step'], P
    now = subject(s)
    then = next(r for r in s['rows'] if r is not now)
    big = n.get('big') or bare(now['display'], now['value'] - then['value'], sign=True)
    Pb = fit_big(big, MEAS + 6, G['big_cap'])
    bightml, _, bb = _big(M - 6, G['big_top'], big, Pb, fig, e)
    post = wrap(n['post'], 'cap', MEAS)
    pt = bb + 6
    Hm = BASE - round(pt + len(post) * CAP_LH + G['arrow_room'])
    w = (MEAS - G['gap']) / 2
    ha = Hm * then['value'] / now['value']
    x2 = M + w + G['gap']
    out = [bightml, _t(M, pt, _lines(e, post), 'cap', f'color:{ink(field)}'),
           _box(M, BASE - ha, w, ha, fig, tag=_mark('then', 'held', then['value'], 'h')),
           _box(x2, BASE - ha, w, ha, fig, tag=_mark('now', 'held', now['value'], 'h')),
           _box(x2, BASE - Hm, w, Hm - ha, sec, tag=_mark('now', 'held', now['value'], 'h'))]
    for x, r in ((M, then), (x2, now)):
        lines = wrap(label(r), 'lab', w - 64) + [r['display']]
        lh = len(lines) * LAB_LH
        if ha >= lh + 70:
            y, c = BASE - 46 - lines.__len__() * 42, ink(fig)
        elif r is now and Hm - ha >= lh + 40:
            y, c = BASE - ha - 20 - lh, ink(sec)
        else:
            y, c = BASE - ha - 20 - lh, ink(field)
            if r is now: raise unsupported('no room to label the now block')
        out.append(_t(x + 32, y, _lines(e, lines), 'lab', f'color:{c}'))
    h = _hand(n, {'gain'})
    if h:
        ex, ey = x2 + .464 * w, BASE - Hm - 12
        sx, sy = M + width(post[-1], 'cap') + 10, pt + (len(post) - 1) * CAP_LH + 52
        if sx > ex - 100:
            sx, sy = ex - 150, pt + len(post) * CAP_LH + 4
        out.append(_arrow([(sx, sy), (sx + .5625 * (ex - sx), sy + .235 * (ey - sy)), (ex, ey)], ink(field)))
    return out


def _towers(s, n, e, P):
    """Ranked amounts as zero-based towers on one scale, each with its rank in huge Munich numerals; only the
    subject's value is printed huge, and a hand arrow points from it to the subject's tower."""
    need(s, 'towers')
    G, (field, fig, sec) = GRID['towers'], P
    rows = sorted(s['rows'], key=lambda r: -r['value'])
    sub = subject(s)
    lead = wrap(n['lead'], 'cap', MEAS)
    gtop = round(G['lead_y'] + len(lead) * CAP_LH + G['big_gap'])
    big = n.get('big') or sub['display']
    Pb = fit_big(big, MEAS + 6, G['big_cap'])
    bightml, _, _ = _big(M - 6, gtop, big, Pb, sec, e)
    gb = gtop + .7 * Pb
    Hm = BASE - round(gb + G['chart_gap'])
    k, gap = len(rows), G['gap']
    w = (MEAS - gap * (k - 1)) / k
    out = [_t(M, G['lead_y'], _lines(e, lead), 'cap', f'color:{ink(field)}'), bightml]
    top = rows[0]['value']
    lab_px = LAB
    labs = [wrap(label(r), 'lab', w - 48) for r in rows]
    if any(width(x, 'lab') > w - 48 for L in labs for x in L):
        lab_px = META
        labs = [wrap(label(r), 'lab', w - 48, META) for r in rows]
        if any(width(x, 'lab', META) > w - 48 for L in labs for x in L):
            raise unsupported('a label is too wide for its tower')
    llh = 1.05 * lab_px
    ranks = [str(i + 1) for i in range(k)]
    R = min(G['rank_max'], math.floor((w - 36) / max(big_em(x) for x in ranks)))
    zones = [(66 if r is sub else 112) + (len(L) - 1) * llh for r, L in zip(rows, labs)]
    room = min((Hm * r['value'] / top - z - 28) / .91 for r, z in zip(rows, zones))
    R = max(min(R, math.floor(room)), min(R, 120))   # one rank size for all towers; under 120 px, short towers
    sub_top = None
    for i, r in enumerate(rows):
        h = Hm * r['value'] / top
        x = M + i * (w + gap)
        hi = r is sub
        c = sec if hi else fig
        L = labs[i]
        zone = (66 if hi else 112) + (len(L) - 1) * llh   # label block height above the baseline
        out.append(_box(x, BASE - h, w, h, c, tag=_mark(f'r{i}', 'amount', r['value'], 'h')))
        lab_in = h >= zone + 16
        above = BASE - h - 16          # labels and ranks that do not fit stack up above the tower
        if lab_in:
            ly = BASE - zone
            lc = ink(c)
        else:
            ly = above - zone + 4
            above = ly - 16
            lc = ink(field)
        out.append(_t(x + 24, ly, _lines(e, L), 'lab', f'font-size:{lab_px}px;color:{lc}'))
        if not hi:
            out.append(_t(x + 24, ly + zone - 62, e(r['display']), 'meta', f'color:{lc}'))
        rank_in = lab_in and h >= zone + 28 + .91 * R   # the numeral's text box ends .91 em below its top
        if rank_in:
            rt = BASE - h + 20 - .134 * R + 4
            rc = ink(c)
        else:
            rt = above - 1.044 * R
            rc = ink(field)
        out.append(f'<p class="a big" style="left:{x + 18:.0f}px;top:{rt:.0f}px;font-size:{R}px;color:{rc}">'
                   f'{e(ranks[i])}</p>')
        if hi:
            sub_top = min(BASE - h, ly if not lab_in else BASE, rt + .134 * R if not rank_in else BASE)
            sub_cx = x + w / 2
    h = _hand(n, {'subject'})
    if h:
        sx, sy, ex, ey = min(sub_cx + 52, 1170), gb + 98, sub_cx + 32, sub_top - 12
        if ey - sy < 120:
            sy = gb + 24
        if ey - sy >= 120:
            out.append(_arrow([(sx, sy), (min(sub_cx + 77, 1175), sy + .57 * (ey - sy)), (ex, ey)], ink(field)))
    return out


def _stack(s, n, e, P):
    """One 100% stacked bar (W2): subject, the largest rival, then everyone else as one block. The subject's
    segment is split at its prior share; the gain end is a lighter tint (exact positions). An 8 px gap before the
    rest comes out of the scale (1048 px = 100%), so every segment keeps its true length."""
    need(s, 'stack')
    G, (field, fig, sec) = GRID['stack'], P
    sub = subject(s)
    run = max((r for r in s['rows'] if r is not sub), key=lambda r: r['value'])
    rest = 100 - sub['value'] - run['value']
    lead = wrap(n['lead'], 'cap', MEAS)
    gtop = round(G['lead_y'] + len(lead) * CAP_LH + G['big_gap'])
    big = n.get('big') or sub['display']
    Pb = fit_big(big, MEAS + 6, G['big_cap'])
    bightml, _, _ = _big(M - 6, gtop, big, Pb, fig if contrast(fig, field) >= 4.5 else ink(field), e)
    S, gp = MEAS - G['gap'], G['gap']
    X = lambda v: M + S * v / 100
    x0, xp, x1, x2 = X(0), X(sub['prior']), X(sub['value']), X(sub['value'] + run['value'])
    x3 = x2 + gp
    fits_in = lambda lines, x, xe: max(width(t, 'lab') for t in lines) + 26 + 16 <= xe - x
    labs = [(x0, x1, [label(sub)], ink(fig)), (x1, x2, [label(run), run['display']], NAVY),
            (x3, M + MEAS, [n.get('others', 'Others')], NAVY)]
    labs = [(x, xe, L, c, fits_in(L, x, xe)) for x, xe, L, c in labs if xe > x]
    lift = max([len(L) * LAB_LH + 24 for x, xe, L, c, ok in labs if not ok] or [0])
    top = round(gtop + .7 * Pb + G['chart_gap'] + lift)   # labels that do not fit go above, so the bar moves down
    then = like(sub['display'], sub['prior'])
    word = n.get('then', 'then')
    then_in = fits_in([then, word], x0, xp)
    tw1 = width(then + ' ' + word, 'lab')
    then_left = not then_in and xp - 16 - tw1 >= M
    row2 = not then_in and not then_left   # prior label right of the tick, hand note on a second row below it
    bottom = G['bar_bottom'] - (56 if row2 else 0)
    H = bottom - top
    gain = TINT if fig == BLUE else mix(fig, OFF, .25)
    q = 'share'
    out = [_t(M, G['lead_y'], _lines(e, lead), 'cap', f'width:{MEAS}px;color:{ink(field)}'), bightml,
           _box(x0, top, xp - x0, H, fig, tag=_mark('sub', q, sub['value'], 'w')),
           _box(xp, top, x1 - xp, H, gain, tag=_mark('sub', q, sub['value'], 'w')),
           _box(x1, top, x2 - x1, H, SILVER, tag=_mark('run', q, run['value'], 'w'))]
    if rest > 0:
        out.append(_box(x3, top, M + MEAS - x3, H, SILVER, tag=_mark('rest', q, round(rest, 6), 'w')))
    out.append(_box(x0, top, xp - x0, H, fig, tag=_mark('prior', q, sub['prior'], 'w')))
    ends = []
    for x, xe, L, c, ok in labs:
        if ok:
            out.append(_t(x + 26, top + 26, _lines(e, L), 'lab', f'color:{c}'))
        else:   # too narrow: the label goes above its segment, on the field
            lx = max(x, ends[-1] + 24) if ends else x
            if lx + max(width(t, 'lab') for t in L) > RIGHT: raise unsupported('segments too narrow to label')
            out.append(_t(lx, top - 20 - len(L) * LAB_LH, _lines(e, L), 'lab', f'color:{ink(field)}'))
            ends.append(lx + max(width(t, 'lab') for t in L))
    ry = bottom + 30          # the row under the bar
    t0 = top   # the tick starts under the subject's label when that label crosses the prior seam
    if labs and labs[0][4] and x0 + 26 + width(labs[0][2][0], 'lab') + 8 > xp:
        t0 = top + 26 + LAB_LH + 12
    if then_in:               # tick, labelled inside the subject's segment (the approved card)
        out += [_box(xp - 1, t0, 2, top + H + 24 - t0, NAVY),
                _t(x0 + 26, top + H - 26 - 2 * LAB_LH, e(then) + '<br>' + e(word), 'lab', f'color:{ink(fig)}')]
        tick_end = bottom + 24
    elif then_left:           # under the bar, ending at the tick
        out += [_box(xp - 1, t0, 2, top + H + 24 - t0, NAVY), _t(xp - 16, ry, e(then + ' ' + word), 'lab', f'color:{ink(field)}', right=True)]
        tick_end = bottom + 24
    else:                     # under the bar, starting at the tick; the tick runs on to the hand row
        out += [_box(xp - 1, t0, 2, top + H + 96 - t0, NAVY), _t(xp + 16, ry, e(then + ' ' + word), 'lab', f'color:{ink(field)}')]
        tick_end = bottom + 96
    h = _hand(n, {'then'})
    if h:
        dec = len(NUM.search(sub['display']).group(0).partition('.')[2])
        text = h.get('text', '{gain}').replace('{gain}', f'+{sub["value"] - sub["prior"]:.{dec}f}')
        hw, hy, ey = width(text, 'hand'), ry + (56 if row2 else 0), tick_end - 12
        right = not then_left and (xp + 135 + hw <= RIGHT or xp - 135 - hw < M)
        if then_left and xp + 135 + hw > RIGHT: raise unsupported('no room for the hand note beside the prior tick')
        hx = min(xp + 135, RIGHT - hw) if right or then_left else xp - 135 - hw
        right = right or then_left
        sx = hx - 10 if right else hx + hw + 10
        d = -1 if right else 1
        out.append(f'<p class="a hand" style="left:{hx:.0f}px;top:{hy}px;color:{ink(field)}">{e(text)}</p>')
        end = (xp + 14, tick_end - 6) if row2 else (xp - d * 31, ey)   # row 2: at the tick's foot, under the label
        out.append(_arrow([(sx, hy + 32), (sx + d * 60, hy + 24), end], ink(field)))
    return out


def _whole(s, n, e, P):
    """The card's full width is 100%: the field is split at the subject's true share."""
    need(s, 'whole')
    G, (field, fig, sec) = GRID['whole'], P
    r = subject(s)
    cut = 1200 * r['value'] / 100
    restv = 100 - r['value']
    big = n.get('big') or r['display']
    Pb = fit_big(big, cut - G['big_gap'] - (M - 6), G['big_cap'])
    bightml, gb, bb = _big(M - 6, G['big_top'], big, Pb, ink(field) if ink(field) != fig else OFF, e)
    rest_big = like(r['display'], restv)
    inside = cut + 40 + G['col'] + 8 <= 1136
    rx, rc = (cut + 40, ink(fig)) if inside else (min(cut - 40, 1132) - G['col'], ink(field))
    post_w = cut - M - 60 if inside else rx - 40 - M
    post = wrap(n['post'], 'cap', post_w)
    out = [_box(0, 0, 1200, 1500, field, tag=_mark('whole', 'card', 100, 'w')),
           _box(cut, 0, 1200 - cut, 1500, fig, tag=_mark('rest', 'card', round(restv, 6), 'w')),
           f'<p class="a lab" style="left:{rx:.0f}px;top:{gb:.0f}px;writing-mode:vertical-rl;color:{rc}">'
           f'<span style="font-size:{G["rest_px"]}px;font-weight:800;font-stretch:62%">{e(rest_big)}</span> '
           f'{e(n["rest"])}</p>',
           bightml, _t(M, bb + 6, _lines(e, post), 'cap', f'width:{post_w:.0f}px;color:{ink(field)}')]
    return out


def _days(s, n, e, P):
    """One zero-based tower per calendar day: the hot days in the figure colour dominate, the other days are a quiet
    floor, and a faint tick under every day lets the empty days count. The huge number (the hot days' total) and its
    caption sit in the widest stretch of air between the hot towers, fitted to it."""
    need(s, 'days')
    G, (field, fig, sec) = GRID['days'], P
    quiet = LILAC if field == VIOLET else mix(field, OFF, .22)
    days, hot = series(s)
    big = n.get('big') or str(sum(days[i] for i in hot))
    gap, nd = G['gap'], len(days)
    w = (MEAS - gap * (nd - 1)) / nd
    top = max(days)
    X = lambda i: M + i * (w + gap)
    color = ink(field) if contrast(fig, field) < 4.5 else fig

    def place(Hm):
        """Best spot for the number + caption over runs of quiet days not next to a hot day: (P, x, lines, w)."""
        best = None
        ok = [all(abs(i - h) > 1 for h in hot) for i in range(nd)]
        i = 0
        while i < nd:
            if not ok[i]: i += 1; continue
            j = i
            while j + 1 < nd and ok[j + 1]: j += 1
            rx = X(i) + 3
            rw = X(j) + w - rx
            floor = min(BASE - Hm * days[k] / top for k in range(i, j + 1)) - G['air']
            post = wrap(n['post'], 'cap', min(G['post_w'], rw))
            if max(width(x, 'cap') for x in post) <= rw:
                Pb = math.floor(min(G['big_cap'] / .7, rw / big_em(big), floor - G['big_top'] - len(post) * CAP_LH))
                if not best or Pb > best[0]: best = (Pb, rx, post)
            i = j + 1
        return best

    Hm = BASE - G['chart_top']
    spot = place(Hm)
    out = []
    if spot and spot[0] >= 200:
        Pb, rx, post = spot
        bightml, gb, _ = _big(rx - 6, G['big_top'], big, Pb, color, e)
        out.append(_t(rx, gb + .3 * Pb, _lines(e, post), 'cap', f'color:{ink(field)}'))
    else:   # no air between the towers: the number takes a band above them, the caption beside it
        Pb = fit_big(big, MEAS / 2, G['big_cap'])
        bightml, gb, _ = _big(M - 6, G['big_top'], big, Pb, color, e)
        px = M + big_em(big) * Pb + 40
        post = wrap(n['post'], 'cap', RIGHT - px)
        py = gb - len(post) * CAP_LH
        if py < 110: raise unsupported('caption too long for the band beside the number')
        out.append(_t(px, py, _lines(e, post), 'cap', f'color:{ink(field)}'))
        Hm = BASE - round(gb + 52 + LAB_LH + 30)
    out.append(_box(M, BASE, MEAS, 4, quiet))
    for i, v in enumerate(days):
        x = X(i)
        out.append(_box(x + w / 2 - 3, BASE + 4, 6, 18, quiet))      # one faint tick per calendar day
        if v:
            h = Hm * v / top
            out.append(_box(x, BASE - h, w, h, fig if i in hot else quiet, tag=_mark(f'd{i}', 'count', v, 'h')))
            if i in hot:
                out.append(_t(x + w / 2, BASE - h - 52, str(v), 'lab', f'transform:translateX(-50%);color:{ink(field)}'))
    out.append(bightml)
    sr = s['series']
    out.append(_t(M, BASE + 34, e(sr['start']), 'lab', f'font-weight:500;color:{ink(field)}'))
    out.append(_t(RIGHT, BASE + 34, e(sr['end']), 'lab', f'font-weight:500;color:{ink(field)}', right=True))
    return out


KINDS = {'bars': _bars, 'step': _step, 'towers': _towers, 'stack': _stack, 'whole': _whole, 'days': _days}
FORMS = {   # preference order within a claim
    'bars': {'claim': 'multiple', 'needs': 'two positive amounts, the larger at least 1.2x the smaller'},
    'step': {'claim': 'growth', 'needs': 'two rows (then, highlighted now), now larger and then at least 20% of now'},
    'towers': {'claim': 'rank', 'needs': '3-6 positive amounts, one highlighted, short labels that fit a tower'},
    'stack': {'claim': 'lead_change', 'needs': 'shares (%) with a prior on the highlighted row, which rose; '
                                               'subject + largest rival at most 100%'},
    'whole': {'claim': 'shares', 'needs': 'one highlighted share (%) between 30 and 88'},
    'days': {'claim': 'days', 'needs': 'a series of 7-40 daily counts; highlighted rows are dates inside it'},
}


def fits(spec, kind):
    if kind not in FORMS: return f'munich2 has no form {kind!r}'
    return _check(spec, kind)


def _after(headline, lead):
    """The headline's words after its leading number (e.g. '45 of 71 PRs...' -> 'of 71 PRs...')."""
    m = re.match(r'\s*[+−-]?[$]?' + NUM.pattern + r'[%×BMK]?\s*', headline)
    return headline[m.end():] if m else headline


def draft(spec, kind):
    """A starting munich2 key from the data: words only; every size and position is computed by the form."""
    if kind not in FORMS: raise ValueError(f'munich2 has no form {kind!r}')
    h = spec.get('headline', '').strip()
    hero = spec.get('hero', '')
    if kind == 'bars':
        lead, _, post = h.partition(hero) if hero and hero in h else (h, '', '')
        return {'kind': kind, 'lead': lead.strip() or h, 'post': post.strip() or 'the other.'}
    if kind == 'step':
        return {'kind': kind, 'post': _after(h, hero), 'hand': {'at': 'gain'}}
    if kind == 'towers':
        return {'kind': kind, 'lead': h, 'hand': {'at': 'subject'}}
    if kind == 'stack':
        pd = subject(spec).get('prior_display', '')
        span = re.search(r'\d+ (days|weeks|months|years)', pd)
        return {'kind': kind, 'lead': h, 'others': 'Others', 'then': 'then',
                'hand': {'text': '{gain} pts' + (f' in {span.group(0)}' if span else ''), 'at': 'then'}}
    if kind == 'whole':
        return {'kind': kind, 'post': _after(h, hero), 'rest': 'everything else'}
    return {'kind': kind, 'post': _after(h, hero)}


def pair(lane, bank_id):
    return PAIRS[lane][int(bank_id.split('-')[1]) % 4]


def design(s, ctx):
    e, f, lane = ctx['esc'], ctx['fonts'], ctx['lane']
    n = s['munich2']
    if n.get('kind') not in KINDS: raise ValueError(f'munich2 kind must be one of {sorted(KINDS)}')
    P = pair(lane, s['bank'])
    field = P[0]
    body = KINDS[n['kind']](s, n, e, P)
    tx = ink(field)
    name_x = 1200 - M
    if n['kind'] == 'whole':
        name_x = min(name_x, int(1200 * subject(s)['value'] / 100) - 48)
    head = (f'<div data-meta><p class="a meta" style="left:{M}px;top:56px;color:{tx}">{e(LANE[lane])}</p>'
            f'<p class="a meta" style="right:{1200 - name_x}px;top:56px;color:{tx}">Rahil Bhavan</p></div>')
    src_w = MEAS if n['kind'] != 'whole' else name_x - M
    under = body[:1] if n['kind'] == 'whole' else []   # the 100% field box sits under the header too
    out = ''.join(under) + head + ''.join(body[len(under):]) + f'<p class="src" style="width:{src_w}px;color:{tx}">{e(s["source"])}</p>'
    return {'css': _css(f, field), 'html': out, 'lines': 0}
