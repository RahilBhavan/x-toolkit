"""Isotype 2: every card counts its number in symbols built from squares, discs, notes and coins, after Neurath and Arntz.

design-owner: X desk lane cards, Rahil's Nov 25, 2026 override of Proofline for these cards.
design-owner: rahil-design because Rahil overrode Proofline per lane for these cards on Nov 25, 2026 (voice and provenance rules still apply).
design-lint: allow approved lane override

Round 6 of the round-5 Isotype system (same palette, field rotation and Jost type); v9 (Nov 26, 2026): every layout
number is computed from the data and the words, so a new take draws without hand tuning.
  unit    = one symbol is one round, declared amount printed once ("= $100M", "= $0.25B", "= 100,000 BTC", "= 1%").
            A symbol is cut only where the take's number ends inside it; the fill stops at the exact value.
  shape   = each arrangement is one figure: a tower of notes over a pebble, a coin stack with a new crown, a square of
            100, a staircase of coin stacks, a rising stair of filled cells, spikes over a flat floor.
  colour  = one accent per card for the subject (F2); every other symbol shares one neutral colour.
  hand    = at most two hand marks (Caveat lettering, wobbly SVG strokes) on non-data marks only; data edges stay exact.
  layout  = symbol size from the tallest count and the free height; text sizes fit the widest label or number in the
            room it has; labels sit on the mark they name; the big number goes where the marks leave room.
  measure = every symbol carries data-m/q/v/enc (its row's mark); the renderer fits one scale per group (Lie factor 1).
Data read from the top level: rows (subject = the row with "highlight"), prior, rest_share, series, hero, headline,
dek, source. System key (isotype2): kind, words (top, big, sub, unit, rest, other, hand), named colour choices (fills,
order) and the declared unit_value / per_row. FORMS, fits() and draft() let tools/cardpick.py start a new card.
"""
import datetime as dt
import html
import math
import random
import re

MEASURED = True
CREAM, INK = '#F7EEDB', '#17140F'  # design-lint: allow approved lane override
VERM, SAFF, ULTRA, SKY, GREEN, PINK = '#E5432A', '#F2A900', '#2B44C8', '#79BEEA', '#1C9A5B', '#F59BBE'  # design-lint: allow approved lane override
LANE = {'btc': ('Bitcoin treasuries', (SAFF, VERM)), 'rwa': ('Tokenized Treasuries', (ULTRA, SKY)),
        'ai': ('AI engineering', (PINK, GREEN))}
PARTNERS = {VERM: [CREAM, INK, SAFF, ULTRA], SAFF: [INK, VERM, CREAM, ULTRA], ULTRA: [SAFF, CREAM, VERM, SKY, PINK],
            SKY: [VERM, ULTRA, CREAM, SAFF, INK], GREEN: [INK, CREAM, PINK, SAFF], PINK: [INK, ULTRA, CREAM, VERM, GREEN]}
NAMED = {'cream': CREAM, 'sky': SKY, 'ink': INK, 'ultra': ULTRA, 'verm': VERM, 'saff': SAFF, 'green': GREEN,
         'pink': PINK, 'ring': 'ring'}
M = 72
R = 1128                # right margin
DEEP, AMBER = '#1E2F9A', '#FFC21A'   # text-strength variants: deep blue on saffron, lifted amber on ultramarine  # design-lint: allow approved lane override
TOP = 160               # baseline of the small top line (its box: 117-175); nothing else may start above 176
TOP_FLOOR = 176

FORMS = {
    'towers': {'claim': 'multiple', 'needs': 'two positive amounts; the subject (highlight) at least 2x the other'},
    'stack': {'claim': 'growth', 'needs': 'one quantity at two dates (2 rows); the later (highlight) larger than the earlier'},
    'stairs': {'claim': 'rank', 'needs': '3-6 positive amounts, one highlighted, drawn in the given order (largest first)'},
    'shares': {'claim': 'lead_change', 'needs': '2-6 shares (%) with a prior on every row, sum <= 100; the highlighted '
                                                 'row leads now and another row led before'},
    'levels': {'claim': 'shares', 'needs': "one subject's share (0-100%) of 2-4 measures, one highlighted, at least one under 90%"},
    'spikes': {'claim': 'days', 'needs': 'a daily series of 7-40 counts (max 60 a day) with the hot days as highlighted, dated rows'},
}

# ---------- text measurement: Jost/Caveat advance widths per 1000 px, measured in Firefox (tabular lining digits) ----------
_CH = '0123456789 !"#$%&\'()*+,-./:;<=>?@ABCDEFGHIJKLMNOPQRSTUVWXYZ[\\]^_`abcdefghijklmnopqrstuvwxyz{|}~×–—’‘“”é·→←…•±−'
_TAB = {
    'Jost400': '949494949494949494944e4I7h9t94bLaz4t4S4S9g9D4Q3i4I834I5aa09Da08Jc2ak8KaJaE8C7Qc7bb3R3M8R72cGc7cm8Acm8M8A7h9Oakfu8H8N8x4I834I7+7Q5T7x8W7u8W834u8W8d443W6U3Ccc8d8y8W8W5n6j3M8d6UaE6A6U7c4T4i4T8/9kbAdW4j4j7r7r834IfEfEe44I9D9e',
    'Jost500': '9o9o9o9o9o9o9o9o9o9o4e4Z7C9S9lcOb24C52529g9/4W3n4R8E4R5za09Ha099c2aO9oaPaZ8X89cnbE4j4k9H7xdacecy92cP9j937UagaOfY9v9p8/558f557+805T7U9d7A9d8q4R9a8u4a437L3Scs8x8P9d9d5O6E4f8x7rb87h7o7B5q4N5q8/9kbRee4F4F7+7+8q4RfEfEee4I9K9f',
    'Jost600': '9C9C9C9C9C9C9C9C9C9C4e5a7Ra89xdzbo4I5b5b9gag4/3r4X934X5Ra09La09tc2b79TaUbc9a8ocybY4E4Kai7UdyckcH9nd99I9p8jaBb7gha59R9k5n8o5n7+895T899q7F9q8H569m8H4f498m42cE8L909q9q666T4C8L7Qbw7N7M7T5P585P8/9kc2es4W4W8n8n8H4XfEfEel4I9Q9g',
    'Jost700': '9S9S9S9S9S9S9S9S9S9S4e5o86ar9KenbM4P5l5l9gay543u529w5269a09Oa09Pc2bvaoaZbt9r8FcKci505aaX8gdXcqcR9Ldva79N8NaZbvgFaKak9I5G8y5G7+8j5T8r9F7K9F8Z5o9y8V4k4g914ecQ8/9e9F9F6r784+8/8fbV8k898a6e5w6e8/9kcgeI5b5b8O8O8Z52fEfEet4I9W9h',
    'Caveat600': '72727272726T7g6/726W3O3i3J8L729o8Q1R5a5a5H6+3656365a36366+6+6+5Sa37Y8a7r988k7e7I8W6m4U7V6Gbm9A7S7j7L8u7I7a7y7Gbg8c7U8a5a5a5a6+6+5x6X6V5F6f5b4F5F7m313i5P2L8S785D5W5V5E5r5b5O5b855n5l4X5a5a5a6+6+6+8S1R1R4b4b552XfEfE9i2X6+6+',
}
_B64 = '0123456789abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ+/'
_W = {k: {c: _B64.index(v[2 * i]) * 64 + _B64.index(v[2 * i + 1]) for i, c in enumerate(_CH)} for k, v in _TAB.items()}
BIG_LS = -.04           # letter-spacing of the big numbers (em)
ASC, DESC = 1.0725, .3775   # a Jost line box (what the collision check measures) around the baseline, in em


def tw(text, px, wt=500, fam='Jost', ls=0.0):
    """Width in px of one line of text (no kerning; within about 1% of Firefox)."""
    t = _W[f'{fam}{wt}']
    return (sum(t.get(c, 560) for c in str(text)) / 1000 + ls * len(str(text))) * px


def fit(text, px, room, wt=500, fam='Jost', ls=0.0, lo=34):
    """The largest size <= px at which the text fits `room` px (2% slack), never under lo."""
    w = tw(text, px, wt, fam, ls) * 1.02
    return px if w <= room else max(lo, math.floor(px * room / w))


def wrap(text, px, room, wt=500, fam='Jost'):
    lines, cur = [], ''
    for word in str(text).split():
        nxt = f'{cur} {word}'.strip()
        if cur and tw(nxt, px, wt, fam) * 1.01 > room:
            lines.append(cur); cur = word
        else:
            cur = nxt
    return lines + ([cur] if cur else [])


def tbox(x, base, text, px, wt=500, fam='Jost', ls=0.0, right=False):
    """The text's line box (x0, y0, x1, y1), as the collision check sees it."""
    w = tw(text, px, wt, fam, ls)
    x0 = x - w if right else x
    return (x0, base - ASC * px, x0 + w, base + DESC * px)


def hit(a, b, tol=4):
    return min(a[2], b[2]) - max(a[0], b[0]) > tol and min(a[3], b[3]) - max(a[1], b[1]) > tol


def src_top(s):
    """Top of the source line block (34 px, line-height 1.15, 56 px off the bottom, 1056 px wide)."""
    return 1500 - 56 - 34 * 1.15 * len(wrap(s.get('source', ''), 34, 1056, 400))


def _unsupported(why):
    raise ValueError('unsupported: ' + why)


# ---------- drawing primitives ----------
def _on(c):
    return CREAM if c in (ULTRA, INK) else INK


def _mk(mid, q, v, enc='area'):
    """Data-mark attributes: parts of one mark share data-m and are summed by the proportion check."""
    return f' data-m="{html.escape(str(mid))}" data-q="{q}" data-v="{v:g}" data-enc="{enc}"'


def _box(x, y, w, h, c, r=0, extra='', mark=''):
    rad = f';border-radius:{r}px' if r else ''
    return (f'<div{mark} style="position:absolute;left:{x:.2f}px;top:{y:.2f}px;width:{w:.2f}px;height:{h:.2f}px;'
            f'background:{c}{rad}{extra}"></div>')


def _ring(x, y, w, h, c, r=0, sw=4):
    """Outline only (box-sizing border-box, so the outer edge is the symbol's true edge)."""
    return (f'<div style="position:absolute;left:{x:.2f}px;top:{y:.2f}px;width:{w:.2f}px;height:{h:.2f}px;'
            f'box-sizing:border-box;border:{sw}px solid {c};border-radius:{r}px"></div>')


def _t(x, base, text, px, wt=500, c=None, right=False, extra='', fam=None):
    """Text placed by its baseline (Jost: line top sits .8475 em above the baseline at line-height 1)."""
    pos = f'right:{1200 - x:.0f}px;text-align:right' if right else f'left:{x:.0f}px'
    col = f';color:{c}' if c else ''
    ff = f';font-family:{fam}' if fam else ''
    return (f'<p class="a" style="{pos};top:{base - .8475 * px:.1f}px;font-size:{px}px;font-weight:{wt}{col}{ff};{extra}">{text}</p>')


def _big(x, base, text, px, c=None, tag='h1', right=False):
    return _t(x, base, text, px, 700, c, right, 'letter-spacing:-.04em').replace('<p ', f'<{tag} ', 1).replace('</p>', f'</{tag}>')


def _cut(x, y, w, h, c, frac, r=0, punch=None, field=None, mark=''):
    """One symbol of size w x h, filled from the bottom to `frac` of its height; a cut symbol is simply cut (its flat
    cut edge against the symbol's own shape shows the cut). The fill's top edge is the exact value. The outer box is
    the visible symbol, so it carries the data mark."""
    body = _box(0, 0, w, h, c, r) + (punch(w, h, field) if punch else '')
    if frac >= 1:
        return f'<div{mark} style="position:absolute;left:{x:.2f}px;top:{y:.2f}px;width:{w:.2f}px;height:{h:.2f}px">{body}</div>'
    k = h * frac
    return (f'<div{mark} style="position:absolute;left:{x:.2f}px;top:{y + h - k:.2f}px;width:{w:.2f}px;height:{k:.2f}px;'
            f'overflow:hidden"><div style="position:absolute;left:0;top:{k - h:.2f}px;width:{w:.2f}px;height:{h:.2f}px">{body}</div></div>')


def _bundle(band):
    """A bundle of banknotes: an inset bill border in the field colour and a paper band round the middle."""
    def draw(w, h, field):
        i = max(5, h * .14)
        return (_ring(i, i, w - 2 * i, h - 2 * i, field, 0, 3) +
                _box(w / 2 - w * .06, 0, w * .12, h, band))
    return draw


# ---------- the hand layer: wobbly strokes on non-data marks only ----------
def _wob(pts, seed, amp=2.2):
    rnd = random.Random(seed)
    out = []
    for i, (x, y) in enumerate(pts):
        j = 0 if i in (0, len(pts) - 1) else 1
        out.append((x + j * rnd.uniform(-amp, amp), y + j * rnd.uniform(-amp, amp)))
    d = f'M{out[0][0]:.1f},{out[0][1]:.1f}'
    for (x0, y0), (x1, y1) in zip(out, out[1:]):
        d += f' Q{x0:.1f},{y0:.1f} {(x0 + x1) / 2:.1f},{(y0 + y1) / 2:.1f}'
    return d + f' L{out[-1][0]:.1f},{out[-1][1]:.1f}'


def _svg(paths, c, sw=6):
    ps = ''.join(f'<path d="{d}" fill="none" stroke="{c}" stroke-width="{sw}" stroke-linecap="round" stroke-linejoin="round"/>'
                 for d in paths)
    return (f'<svg style="position:absolute;left:0;top:0" width="1200" height="1500" viewBox="0 0 1200 1500" '
            f'aria-hidden="true">{ps}</svg>')


def _hand_ellipse(cx, cy, rx, ry, seed):
    n = 40
    pts = [(cx + rx * (1 + .04 * math.sin(3 * t)) * math.cos(t), cy + ry * (1 + .05 * math.cos(2 * t)) * math.sin(t))
           for t in (-2.3 + 2 * math.pi * 1.1 * i / n for i in range(n + 1))]
    return _wob(pts, seed, 1.6)


def _hand_line(x0, y0, x1, y1, seed, n=12, bow=0.0):
    pts = []
    for i in range(n + 1):
        u = i / n
        pts.append((x0 + (x1 - x0) * u, y0 + (y1 - y0) * u + bow * math.sin(math.pi * u)))
    return _wob(pts, seed)


def _hand_text(x, base, text, px, c, right=False):
    """Hand-lettered aside in Caveat (HTML text, counted by the checks like any other word)."""
    return _t(x, base, text, px, 600, c, right, 'letter-spacing:0', fam='Caveat')


# ---------- data helpers ----------
def _rows(s):
    rows = s.get('rows') or []
    if not rows: _unsupported('no rows')
    return rows


def _subject(rows):
    hi = [r for r in rows if r.get('highlight')]
    return hi[0] if hi else None


def _name(r):
    return r.get('short') or r.get('label', '')


def _num(text):
    """The bare number in a display string ('$1.75B' -> 1.75), or None."""
    m = re.search(r'\d[\d,]*(?:\.\d+)?', text or '')
    return float(m.group(0).replace(',', '')) if m else None


def _pct(rows):
    return all('%' in r.get('display', '') for r in rows)


MONTHS = 'Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec'.split()


def _date(label):
    m = re.search(r'\b([A-Z][a-z]{2})[a-z]*\.? (\d{1,2})\b', label or '')
    if not m or m.group(1) not in MONTHS: return None
    return MONTHS.index(m.group(1)) + 1, int(m.group(2))


def _day_index(start, label):
    a, b = _date(start), _date(label)
    if not a or not b: return None
    d0, d1 = dt.date(2001, *a), dt.date(2001, *b)
    return (d1 - d0).days % 365


def _day_label(start, k):
    d = dt.date(2001, *_date(start)) + dt.timedelta(days=k)
    return d.month, d.day


def _span_label(start, ks):
    """'Oct 25' for one day, 'Nov 10–11' for a run in one month, 'Oct 31–Nov 1' across months."""
    (m0, d0), (m1, d1) = _day_label(start, ks[0]), _day_label(start, ks[-1])
    if len(ks) == 1: return f'{MONTHS[m0 - 1]} {d0}'
    return f'{MONTHS[m0 - 1]} {d0}–{d1}' if m0 == m1 else f'{MONTHS[m0 - 1]} {d0}–{MONTHS[m1 - 1]} {d1}'


def _top(n, e, room):
    """The small top line (optional: the word budget drops it first)."""
    return _t(M, TOP, e(n['top']), fit(n['top'], 40, room)) if n.get('top') else ''


def _disp(r, n):
    """A row's display; under the word budget the unit word is left to the key ('851,305 BTC' -> '851,305')."""
    d = r['display']
    m = re.search(r'\s+([A-Za-z]+)$', d)
    if n.get('_bare') and m and m.group(1) in n.get('unit', '').split(): return d[:m.start()]
    return d


def words(*texts):
    """Words as the render check counts them (tokens with a letter, digit, %, $ or ×)."""
    return sum(1 for t in texts for w in str(t or '').split() if re.search(r'[\w%$×]', w))


def _printed(s, n, kind):
    """Every text the form will print (except the meta line and the source)."""
    rows = s.get('rows') or []
    if kind in ('towers', 'stack'):
        return [n.get('top'), n.get('big') or s.get('hero'), *(n.get('sub') if isinstance(n.get('sub'), list) else [n.get('sub')]),
                n.get('unit'), *(n.get('labels') or [_name(r) for r in rows]), *(_disp(r, n) for r in rows)]
    if kind == 'shares':
        sub = _subject(rows)
        return [n.get('top'), n['big'], n.get('unit'), (n.get('hand') or {}).get('text'), n.get('rest', 'Others'),
                *(r['display'] if r is sub else f"{_name(r)} {r['display']}" for r in rows)]
    if kind == 'stairs':
        return [n.get('top'), n.get('unit'), *n['big'], *(r['display'] for r in rows), *(_name(r) for r in rows)]
    if kind == 'levels':
        o = n.get('other') or 'the rest'
        return [n.get('top'), n.get('unit'), ' '.join(o) if isinstance(o, list) else o,
                *(n.get('labels') or [r.get('label', '') for r in rows]), *(r['display'] for r in rows)]
    if kind == 'spikes':
        se = s.get('series') or {}
        hot = sorted({_day_index(se.get('start', ''), r['label']) for r in rows if r.get('highlight')} - {None})
        runs = sum(1 for i, k in enumerate(hot) if i == 0 or k != hot[i - 1] + 1)
        return [n.get('top'), 'or', n.get('unit'), n.get('big'), n.get('sub'), *(['Mon 1'] * runs)]
    return []


def budget(s, n, kind, cap=20):
    """Keep the card at <= cap words: drop the top line first, then leave the unit word of values to the key.
    (If it is still over, the render check reports it: the words are the writer's to cut.)"""
    n = dict(n)
    for step in ('top', '_bare'):
        if words(*_printed(s, n, kind)) <= cap: break
        if step == 'top': n['top'] = ''
        else: n['_bare'] = True
    return n


# ---------- data checks (fits() and the forms share them) ----------
def _check(s, kind):
    rows = s.get('rows') or []
    sub = _subject(rows)
    if kind == 'towers':
        if len(rows) != 2: return 'towers draw exactly two amounts'
        if not sub: return 'no highlighted row (the subject)'
        other = rows[1] if sub is rows[0] else rows[0]
        if min(sub['value'], other['value']) <= 0: return 'amounts must be positive'
        if sub['value'] < 2 * other['value']: return 'the subject is under 2x the other amount'
    elif kind == 'stack':
        if len(rows) != 2: return 'a stack draws one quantity at two dates (two rows)'
        if not sub: return 'no highlighted row (the later date)'
        other = rows[1] if sub is rows[0] else rows[0]
        if not 0 < other['value'] < sub['value']: return 'the highlighted (later) value must exceed the earlier one'
    elif kind == 'stairs':
        if not 3 <= len(rows) <= 6: return 'stairs draw 3-6 amounts'
        if not sub: return 'no highlighted row'
        if min(r['value'] for r in rows) <= 0: return 'amounts must be positive'
    elif kind == 'shares':
        if not 2 <= len(rows) <= 6: return 'shares draw 2-6 rows'
        if not _pct(rows): return 'rows must be shares (%)'
        if not all('prior' in r for r in rows): return 'every row needs a prior'
        if not sub: return 'no highlighted row'
        if sum(r['value'] for r in rows) > 100.001: return 'shares add to more than 100%'
        if max(rows, key=lambda r: r['value']) is not sub: return 'the highlighted row does not lead now'
        if max(rows, key=lambda r: r['prior']) is sub: return 'the highlighted row also led before (no lead change)'
    elif kind == 'levels':
        if not 2 <= len(rows) <= 4: return 'levels draw 2-4 measures'
        if not sub: return 'no highlighted row'
        if not all(0 < r['value'] <= 100 for r in rows): return 'each share must be in 0-100%'
        if min(r['value'] for r in rows) > 90: return 'every share is over 90%: no frame has room to name the rest'
    elif kind == 'spikes':
        se = s.get('series') or {}
        c = se.get('counts') or []
        if not 7 <= len(c) <= 40: return 'spikes draw a series of 7-40 days'
        if max(c) > 60 or min(c) < 0: return 'daily counts must be 0-60'
        if not _date(se.get('start', '')): return 'series start must be a date like "Oct 25"'
        hot = [_day_index(se['start'], r.get('label')) for r in rows if r.get('highlight')]
        if not hot or any(k is None or k >= len(c) for k in hot): return 'hot days must be highlighted rows dated inside the series'
    else:
        return f'unknown kind {kind}'
    return None


def fits(spec, kind):
    """None when the form can draw the spec's data, else the reason (fast: no render)."""
    return _check(spec, kind)


def _need(s, kind):
    why = _check(s, kind)
    if why: _unsupported(why)


# ---------- btc-001: a tower of $100M notes over a pebble of them ----------
def _towers(s, n, e, col, txt, field):
    _need(s, 'towers')
    rows = _rows(s)
    a = _subject(rows)
    b = rows[1] if a is rows[0] else rows[0]
    unit = n['unit_value']
    va, vb = a['value'] / unit, b['value'] / unit
    base = round(min(1318, src_top(s) - 46))
    lab_a, lab_b = n.get('labels', [_name(a), _name(b)])
    dis_a, dis_b = _disp(a, n), _disp(b, n)
    # symbol width: the text column beside tower B must hold its label and value
    need_b = max(tw(lab_b, 44), tw(dis_b, 72, 700))
    w = max(220, min(300, (1056 - 56 - need_b) / 2))
    xr = xb = M + w + 28
    xl = xb + w + 28
    # symbol pitch: tower A fills the height from its top (272) to the base; notes are 5:1 with a 1/6 gap
    fa = va - math.floor(va)
    p = min(120, (base - 273) / (math.floor(va) + fa * 5 / 6))
    th, gap = p * 5 / 6, p / 6
    band = {col[0]: col[1], col[1]: col[0]}

    def stack(x, v, c, mid):
        out = []
        for i in range(math.ceil(v - 1e-9)):
            out.append(_cut(x, base - i * p - th, w, th, c, min(1, v - i), punch=_bundle(band[c]), field=field,
                            mark=_mk(mid, 'money', a['value'] if mid == 'a' else b['value'])))
        return out

    ya = base - (math.floor(va) * p + fa * th)
    out = stack(M, va, col[0], 'a') + stack(xb, vb, col[1], 'b')
    ghost_b = base - math.ceil(vb - 1e-9) * p + gap          # top of the highest (cut) note's slot
    # legend, bottom right: two small notes of the same 6:1 shape and the unit
    lw, lh = w * .6, th * .6
    unit_base = base - lh - 26
    unit_top = unit_base - ASC * 40
    # label A and its value sit beside tower A's top
    pva = fit(dis_a, 110, R - xr, 700)
    yla, yva = ya + 30, ya + 30 + 136 * pva / 110
    # label B and its value beside tower B's top, kept above the legend
    pvb = fit(dis_b, 72, R - xl, 700)
    plb = fit(lab_b, 44, R - xl)
    ylb = min(ghost_b + 44, unit_top - 4 - 92 * pvb / 72 - DESC * pvb)
    yvb = ylb + 92 * pvb / 72
    # the big number and its words: centred in the free column between value A and tower B / label B
    sub0, sub1 = (n.get('sub') or ['', ''])[:2]
    big = n.get('big') or s.get('hero', '')
    x_big = xr + (round(tw(sub0, 46) + 14) if sub0 else 0)
    p1 = fit(sub1, 46, R - xr)
    top_lim = yva + DESC * pva
    P = 300
    for P in range(300, 99, -4):
        P = min(P, fit(big, P, R - x_big, 700, ls=BIG_LS, lo=60))
        width = max(x_big + tw(big, P, 700, ls=BIG_LS), xr + tw(sub1, p1))
        obst = [(xb, ghost_b, xb + w, base)] + [tbox(xl, ylb, lab_b, plb)]
        bot_lim = min([o[1] for o in obst if o[0] < width and o[2] > xr] + [base])
        hgt = (ASC + DESC) * P + 15.4 + (ASC + DESC) * p1
        if bot_lim - top_lim - 8 >= hgt: break
    else:
        _unsupported('no room between the two towers for the big number')
    y0 = top_lim + (bot_lim - top_lim - hgt) / 2
    ybig = y0 + ASC * P
    ysub = ybig + DESC * P + 15.4 + ASC * p1
    return out + [
        _top(n, e, 1056),
        _t(xr, yla, e(lab_a), fit(lab_a, 44, R - xr)), _t(xr, yva, e(dis_a), pva, 700),
        _t(xr, ybig, e(sub0), 46) if sub0 else '',
        _big(x_big, ybig, e(big), P),
        _t(xr, ysub, e(sub1), p1),
        _t(xl, ylb, e(lab_b), plb), _t(xl, yvb, e(dis_b), pvb, 700),
        _cut(R - 2 * lw - 12, base - lh, lw, lh, col[0], 1, punch=_bundle(col[1]), field=field),
        _cut(R - lw, base - lh, lw, lh, col[1], 1, punch=_bundle(col[0]), field=field),
        _t(R, unit_base, e(n['unit']), fit(n['unit'], 40, 2 * lw + 12), right=True)]


# ---------- btc-004: a coin stack; the coins added since the first date in the accent ----------
def _coin(x, y, w, th, keep, lo, c_lo, c_hi, field, m_lo='', m_hi=''):
    """One coin seen edge-on (a pill). lo = share of it (from the bottom) held before; keep < 1 cuts the coin at the
    true total, keeping its bottom part. Each coloured piece is drawn only as tall as it shows, so its box is the
    measured part of its mark."""
    r = th / 2
    seam = (_box(0, th - th * lo - 3, w, 6, field) if 0 < lo < 1 else '')
    inner = ((_box(0, th - th * lo, w, th * lo, c_lo, mark=m_lo) if lo > 0 else '') +
             (_box(0, th * (1 - keep), w, th * (keep - lo), c_hi, mark=m_hi) if keep > lo else '') + seam)
    pill = (f'<div style="position:absolute;left:0;top:0;width:{w:.2f}px;height:{th:.2f}px;border-radius:{r:.2f}px;overflow:hidden">'
            f'{inner}</div>')
    if keep >= 1:
        return f'<div style="position:absolute;left:{x:.2f}px;top:{y:.2f}px;width:{w:.2f}px;height:{th:.2f}px">{pill}</div>'
    k = th * keep
    return (f'<div style="position:absolute;left:{x:.2f}px;top:{y + th - k:.2f}px;width:{w:.2f}px;height:{k:.2f}px;overflow:hidden">'
            f'<div style="position:absolute;left:0;top:{k - th:.2f}px;width:{w:.2f}px;height:{th:.2f}px">{pill}</div></div>')


def _stack(s, n, e, col, txt, field):
    _need(s, 'stack')
    rows = _rows(s)
    now = _subject(rows)
    then = rows[1] if now is rows[0] else rows[0]
    unit = n['unit_value']
    tot, seam = now['value'] / unit, then['value'] / unit
    big = n.get('big') or s.get('hero', '')
    P = fit(big, 228, 1064, 700, ls=BIG_LS, lo=120)
    ybig = TOP + 184 * P / 228
    y_top = ybig + 50
    base = round(min(1318, src_top(s) - 46))
    lab_now, lab_then = n.get('labels', [_name(then), _name(now)])[::-1]
    d_now, d_then = _disp(now, n), _disp(then, n)
    # coin width: the column beside the stack must hold the widest value
    need = max(tw(d_now, 72, 700), tw(d_then, 72, 700), tw(lab_now, 40), tw(lab_then, 40)) * 1.02
    w = max(400, min(540, 1008 - need))
    x, xr = M, M + w + 48
    pv = min(fit(d_now, 72, R - xr, 700), fit(d_then, 72, R - xr, 700))
    nc = math.ceil(tot - 1e-9)
    dv = 96 * pv / 72                                   # label baseline to value baseline
    big_bot = ybig + DESC * P + 4                       # nothing climbs into the big number's line box
    block = dv + DESC * pv + ASC * 40 - 4               # a label + value pair, label baseline to the next label's box
    units = lambda v: math.floor(v) + (v - math.floor(v)) * 92 / 104   # a level, in pitches above the base
    # each label pair sits under its tick; the pitch fills the height (slot top at y_top) but keeps the later
    # label clear of the big number
    p = min(130, (base - y_top) / (nc - 12 / 104), (base - (big_bot + ASC * 40 - 46)) / units(tot))
    above = (units(tot) - units(seam)) * p < block
    if above:                                           # levels too close for two pairs between them: the later
        p = min(p, (base - (big_bot + ASC * 40 + block + 14)) / units(tot))   # pair goes above its tick
    th, gap = p * 92 / 104, p * 12 / 104
    out = [_coin(x, base - (i + 1) * p + gap, w, th, min(1, tot - i), max(0.0, min(1.0, seam - i)), col[1], col[0], field,
                 _mk('before', 'held', then['value']), _mk('added', 'held', now['value'] - then['value']))
           for i in range(nc)]
    ylev = lambda v: base - units(v) * p
    ytop, yseam = ylev(tot), ylev(seam)
    ln = ytop - 10 - DESC * pv - dv if above else ytop + 46
    lt = yseam + 46
    free_top = lt + dv + DESC * pv + 8
    # key: one small coin and the unit, on the base
    key_top = base - 76
    unit_base = base - 46
    free_bot = min(key_top, unit_base - ASC * 40) - 8
    sw = R - xr + 2
    sp = 44
    while True:
        lines = wrap(n['sub'], sp, sw)
        hs = (len(lines) - 1) * 1.15 * sp + 1.43 * sp     # a 1.15 line-height paragraph's text box
        if hs <= free_bot - free_top or sp <= 34: break
        sp -= 2
    if hs > free_bot - free_top: _unsupported('no room for the words between the labels and the key')
    ysub = free_top + (free_bot - free_top - hs) / 2 + .989 * sp   # centred; _t places it by its first baseline
    return out + [_big(M - 8, ybig, e(big), P, col[0]),
                  _box(x + w + 8, ytop - 3, 28, 6, txt), _box(x + w + 8, yseam - 3, 28, 6, txt),   # level ticks
                  _t(xr, ln, e(lab_now), fit(lab_now, 40, R - xr)), _t(xr, ln + dv, e(d_now), pv, 700),
                  _t(xr, lt, e(lab_then), fit(lab_then, 40, R - xr)), _t(xr, lt + dv, e(d_then), pv, 700),
                  _t(xr, ysub, e(n['sub']), sp, extra=f'width:{sw}px;white-space:normal;line-height:1.15'),
                  _coin(xr, key_top, 120, 40, 1, 0, col[1], col[1], field),
                  _t(xr + 140, unit_base, e(n['unit']), fit(n['unit'], 40, R - xr - 140))]


# ---------- rwa-008: 100 one-percent blocks, ten to a row; each company starts a new row on one left edge ----------
def _shares(s, n, e, col, txt, field):
    _need(s, 'shares')
    rows = sorted(_rows(s), key=lambda r: -r['value'])
    sub = _subject(rows)
    rest_v = (s.get('rest_share') or {}).get('value', round(100 - sum(r['value'] for r in rows), 2))
    big = n['big']
    P = fit(big, 140, 1062, 700, ls=BIG_LS, lo=80)
    ybig = TOP + 170 * P / 140
    y0 = ybig + 70
    default = PARTNERS[field][1:]
    fills = [NAMED[c] for c in n['fills']] if n.get('fills') else default
    neutral = (fills[:-1] * 6)[:len(rows) - 1] + [fills[-1] if n.get('fills') else 'ring']
    parts = [(r['value'], col[0] if r is sub else neutral[i - 1], _name(r), r['display'], r) for i, r in enumerate(rows)]
    readable = n.get('readable')
    if rest_v > 0:
        rest_label = s.get('rest_share', {}).get('display', '') if readable else ''
        parts.append((rest_v, neutral[-1], n.get('rest', 'Others'), rest_label, None))
    nrows = sum(math.ceil(math.ceil(v - 1e-9) / 10) for v, *_ in parts)
    bg = 22
    floor = src_top(s) - 40
    p = min(67, (floor - y0 - (len(parts) - 1) * bg) / (nrows - 7 / 67))
    sz, gap = p * 60 / 67, p * 7 / 67
    grid_r = M + 10 * p - gap
    out, boxes, y = [], [tbox(M - 6, ybig, big, P, 700, ls=BIG_LS)], y0
    lead_before = max(rows, key=lambda r: r['prior'])
    hand = n.get('hand') or {}
    anchor = None
    cobalt = n.get('cobalt')
    for v, c, nm, disp, r in parts:
        mid = nm if r is not None else 'rest'
        nb = math.ceil(v - 1e-9)
        for i in range(nb):
            rr, cc = divmod(i, 10)
            fw = min(1, v - i) * sz                     # the last block is cut at the exact share
            bx, by = M + cc * p, y + rr * p
            mk = _mk(mid, 'share', v)
            if readable and fw < sz:
                mk += ' data-cut'
            if c == 'ring':
                cut = 'border-right:0;' if fw < sz else ''
                out.append(f'<div{mk} style="position:absolute;left:{bx:.2f}px;top:{by:.2f}px;width:{fw:.2f}px;height:{sz:.2f}px;'
                           f'box-sizing:border-box;border:3px solid {txt};{cut}"></div>')
            else:
                out.append(_box(bx, by, fw, sz, c, mark=mk))
        last = nb - 1
        lr, lc = divmod(last, 10)
        hi = r is sub
        lab = disp if hi and not cobalt else (f'{nm} {disp}' if disp else nm)
        ly = y + lr * p + sz / 2 + 14
        lx = M + lc * p + min(1, v - last) * sz + 22    # label starts on the free cells right after the last block
        px = 40
        if lx + tw(lab, px, 600) > R:                   # no room after the last block: beside the grid instead
            lx = grid_r + 22
            px = fit(lab, 40, R - lx, 600)
        if lx + tw(lab, px, 600) > R: _unsupported(f'label "{lab}" does not fit beside the grid')
        out.append(_t(lx, ly, e(lab), px, 600, col[0] if hi else None))
        boxes.append(tbox(lx, ly, lab, px, 600))
        if r is lead_before:
            anchor = (lx + tw(lab, px, 600), ly, y + lr * p)
        y += (lr + 1) * p + bg
    if hand.get('text') and anchor and hand.get('at', 'prior_leader') == 'prior_leader':
        ht = 'Led 30d ago' if readable else ('Prior leader' if cobalt else hand['text'])
        family = 'Jost' if cobalt else 'Caveat'
        note_size = 38 if readable else 46
        hx, hp = anchor[0] + 46, fit(ht, note_size, R - anchor[0] - 46, 600, family, lo=36)
        gp = fit(ht, note_size, R - grid_r - 22, 600, family, lo=36)
        cands = [(hx, anchor[1] + 2, hp)] + [(grid_r + 22, anchor[1] + 2 + d, gp) for d in (0, -p, p, -2 * p)]
        for cx, cy, cp in cands:
            bx = tbox(cx, cy, ht, cp, 600, family)
            if bx[2] <= R and not any(hit(bx, o) for o in boxes):
                out.append(_t(cx, cy, e(ht), cp, 600, txt) if cobalt else _hand_text(cx, cy, e(ht), cp, txt))
                boxes.append(bx)
                break
        else:
            _unsupported('no room for the hand note beside the earlier leader')
    # key, bottom right on the last row: one block (2/3 size) and the unit
    ut, ks = n['unit'], sz * 2 / 3
    uw = tw(ut, 40)
    last_bottom = y - bg
    kx = R - uw - 16.5 - ks
    for k in range(6):                                  # move up a row while a label is in the way
        ub = last_bottom - 14 - k * p
        ky = last_bottom - sz + 10 - k * p
        if not any(hit(tbox(R, ub, ut, 40, right=True), o, 0) or hit((kx, ky, kx + ks, ky + ks), o, 0) for o in boxes): break
    return out + [_top(n, e, 1056),
                  _big(M - 6, ybig, e(big), P, col[0]),
                  _box(kx, ky, ks, ks, col[0]), _t(R, ub, e(ut), 40, right=True)]


# ---------- rwa-003: piles of chunky coins on one baseline, one pile per fund, in the given (ranked) order ----------
ORD = ['first', 'second', 'third', 'fourth', 'fifth', 'sixth']


def _stairs(s, n, e, col, txt, field):
    _need(s, 'stairs')
    rows = _rows(s)
    N = len(rows)
    unit = n['unit_value']
    per = n.get('per_row', 2)
    th0, vg0, hg = (50, 12, 12) if per == 2 else (80, 16, 0)
    p0 = th0 + vg0
    sgap = 24
    w = (1056 - (N - 1) * sgap) / N
    cw = (w - hg) / per
    xs = [M + k * (w + sgap) for k in range(N)]
    # labels under the piles: fit the column, two lines if one will not do
    lpx = min(fit(_name(r), 38, w, 600) for r in rows)
    two = any(tw(_name(r), lpx, 600) * 1.02 > w for r in rows)
    base = round(src_top(s) - 105 - (50 if two else 0))
    # the big words: top right, over the piles that leave room
    b0, b1 = n['big']
    k0 = max([k for k in range(1, N) if R - (xs[k] - 8) >= tw(b0, 150, 700, ls=BIG_LS) * 1.02] or [1])
    xh = xs[k0] - 8
    P0 = fit(b0, 150, R - xh, 700, ls=BIG_LS, lo=90)
    P1 = fit(b1, 84, R - M, 700, ls=BIG_LS, lo=50)
    yb0 = TOP + 178 * P0 / 150
    yb1 = yb0 + DESC * P0 + ASC * P1 + 5.3
    w1 = tw(b1, P1, 700, ls=BIG_LS)
    ul = (R - w1 + 44, R - 4)
    blk_bot = yb1 + 26 + 4
    blk_left = min(xh, R - w1)

    def level(v, p):                                     # top of a pile of v coins at pitch p
        th = p * th0 / p0
        if per == 1:
            return base - (math.floor(v + 1e-9) * p + (v - math.floor(v + 1e-9)) * th)
        return base - math.ceil(v / 2 - 1e-9) * p + p * vg0 / p0

    vals = [r['value'] / unit for r in rows]
    vpx = min(fit(r['display'], 48, w + sgap - 4, 700) for r in rows)
    lab_up = 22 + ASC * vpx                             # value label box top above the pile top
    p = p0
    for k, v in enumerate(vals):                        # each pile's value label must clear the line above it
        lim = blk_bot + 8 if xs[k] + w > blk_left else TOP_FLOOR + 10
        for _ in range(40):
            if level(v, p) - lab_up >= lim or p < 8: break
            p *= .98
    if p < 12: _unsupported('the piles do not fit under the big words')
    th, vg = p * th0 / p0, p * vg0 / p0
    out = []
    for k, r in enumerate(rows):
        x = xs[k]
        hi = r is _subject(rows)
        c = col[0] if hi else n.get('neutral_c') or col[-1]
        v = vals[k]
        mk = _mk(_name(r), 'amount', r['value'])
        for i in range(math.ceil(v - 1e-9)):
            row, cc = divmod(i, per)
            f = min(1, v - i)
            y = base - (row + 1) * p + vg
            if per == 1:                                 # one fat coin a row: a cut coin keeps its bottom part
                out.append(_cut(x, y, cw, th, c, f, r=th / 2, mark=mk))
                continue
            fw, ry = cw * f, th / 2
            rx = min(ry, fw)
            rad = f'{ry:.2f}px' if f >= 1 else f'{rx:.2f}px 0 0 {rx:.2f}px / {ry:.2f}px 0 0 {ry:.2f}px'
            out.append(f'<div{mk} style="position:absolute;left:{x + cc * (cw + hg):.2f}px;top:{y:.2f}px;width:{fw:.2f}px;'
                       f'height:{th:.2f}px;background:{c};border-radius:{rad}"></div>')
        out.append(_t(x, level(v, p) - 22, e(r['display']), vpx, 700))
        name = _name(r)
        if two and tw(name, lpx, 600) * 1.02 > w:
            l1, *l2 = wrap(name, lpx, w, 600)
            out += [_t(x, base + 52, e(l1), lpx, 600), _t(x, base + 102, e(' '.join(l2)), lpx, 600)]
        else:
            out.append(_t(x, base + 52, e(name), lpx, 600))
    hand = _svg([_hand_line(ul[0], yb1 + 26, ul[1], yb1 + 20, 11, 14, 5)], col[0], 8)
    pw = 120 if per == 2 else 96
    uw = tw(n['unit'], 40)
    px_ = R - uw - 34 - pw
    return out + [_top(n, e, px_ - 30 - M),
                  _box(px_, TOP - 34, pw, 40, n.get('neutral_c') or col[-1], 20), _t(R, TOP, e(n['unit']), 40, right=True),
                  _big(xh, yb0, e(b0), P0), _big(R, yb1, e(b1), P1, tag='p', right=True), hand]


# ---------- ai-037: towers of 100 cells side by side; the subject's cells filled, the rest outlined ----------
def _lines(text, px, room):
    words = str(text).split()
    if len(words) <= 2 and all(tw(x, px) <= room for x in words): return words
    return wrap(text, px, room)


def _levels(s, n, e, col, txt, field):
    _need(s, 'levels')
    rows = _rows(s)
    N = len(rows)
    tg, cols = 36, 5
    w = (1056 - 18 - (N - 1) * tg) / N               # frames fill the width; cells are wider than tall
    x0 = M + 9
    xs = [x0 + k * (w + tg) for k in range(N)]
    labels = n.get('labels') or [r.get('label', '') for r in rows]
    lpx = min(fit(x, 36, w) for l in labels for x in l.split())
    ll = [_lines(l, lpx, w) for l in labels]
    L = max(max(len(x) for x in ll), len(ll[0]) + 1)  # the key takes the line under the first label
    base = round(src_top(s) - (46 + 52 * (L - 1)) - 42)
    p = min(47, (base - 292) / (20 - 6 / 47))
    sz, gap = p * 41 / 47, p * 6 / 47
    cw = (w + gap) / cols - gap
    px = cw + gap
    top = base - 20 * p + gap
    dpx = min(fit(r['display'], 84, w + tg - 8, 700, ls=BIG_LS) for r in rows)
    out = [_top(n, e, 1056)]
    hi = None
    for k, r in enumerate(rows):
        x = xs[k]
        mk = _mk(r.get('label', k), 'share', r['value'])
        v = r['value']
        for i in range(math.ceil(v - 1e-9)):
            row, cc = divmod(i, cols)
            y = base - (row + 1) * p + gap
            f = min(1, v - i)                          # a cut cell keeps its left part
            out.append(_box(x + cc * px, y, cw * f, sz, col[0], mark=mk))
        out.append(_ring(x - 9, top - 9, w + 18, 20 * p - gap + 18, txt, 0, 3))   # the frame of 100 cells
        for j, word in enumerate(ll[k]):
            out.append(_t(x, base + 46 + 52 * j, e(word), lpx))
        out.append(_big(x - 4, top - 24, e(r['display']), dpx, None, tag='p'))
        if r is _subject(rows):
            dw = tw(r['display'], dpx, 700, ls=BIG_LS)
            hi = (x - 4 + dw / 2, top - 24 - 28 * dpx / 84, dw / 2 + 32, 56 * dpx / 84)
    ut = n['unit']
    ub = base + 46 + 52 * len(ll[0])
    upx = fit(ut, 36, w + tg - 56)
    out += [_box(x0 + 4, ub - 28, 40, 28, col[0]), _t(x0 + 56, ub, e(ut), upx)]   # key under the first label
    # the rest: named inside the frame with the most empty room
    other = n.get('other') or 'the rest'
    if isinstance(other, list): other = ' '.join(other)
    k = min(range(N), key=lambda k: rows[k]['value'])
    room = (20 - math.ceil(rows[k]['value'] / cols - 1e-9)) * p - gap
    ol = _lines(other, 34, w - 8)
    if (len(ol) - 1) * 50 + 50 + DESC * 34 + 6 > room:
        ol = [other] if tw(other, 34) <= w - 8 else ol
    if (len(ol) - 1) * 50 + 50 + DESC * 34 + 6 > room: _unsupported('no frame has room to name the rest')
    out += [_t(xs[k] + 4, top + 50 + 50 * j, e(x), 34) for j, x in enumerate(ol)]
    if hi:
        out.append(_svg([_hand_ellipse(hi[0], hi[1], hi[2], hi[3], 5)], txt, 6))
    return out


# ---------- ai-040: one disc per item, stacked by day; the hot days in the accent ----------
def _spikes(s, n, e, col, txt, field):
    _need(s, 'spikes')
    se = s['series']
    days = se['counts']
    nd = len(days)
    hot = sorted({_day_index(se['start'], r['label']) for r in _rows(s) if r.get('highlight')})
    base = round(src_top(s) - 76)
    m = max(days)
    sz = min(40, .79 * 1056 / (nd - 1 + .79), (base - 251) / (1.2 * m - .2))
    vp = sz * 1.2
    pitch = (1056 - sz) / (nd - 1)
    hs = set(hot)
    out = []
    tops = []
    for d, cnt in enumerate(days):
        x = M + d * pitch
        out.append(_box(x, base + 16, sz, 8, txt))
        mk = _mk(f'day {d + 1}', 'items', cnt)
        for i in range(cnt):
            out.append(_box(x, base - (i + 1) * vp + sz * .2, sz, sz, col[0] if d in hs else col[1], sz / 2, mark=mk))
        tops.append(base - cnt * vp + sz * .2 if cnt else base)
    # hot days in runs; each run labelled above its tallest disc, on the side away from the card's edge
    runs, cur = [], []
    for k in hot:
        if cur and k != cur[-1] + 1: runs.append(cur); cur = []
        cur.append(k)
    runs.append(cur)
    boxes = []
    for ks in runs:
        lab = _span_label(se['start'], ks)
        lw = tw(lab, 40, 700)
        xl, xr_ = M + ks[0] * pitch, M + ks[-1] * pitch + sz
        right = (xl + xr_) / 2 > 600
        if right and xr_ - lw < M: right = False
        if not right and xl + lw > R: right = True
        x0 = xr_ - lw if right else xl
        under = [tops[d] for d in range(nd) if M + d * pitch < x0 + lw and M + d * pitch + sz > x0]
        yb = min(under) - 22
        out.append(_t(xr_ if right else xl, yb, e(lab), 40, 700, right=right))
        boxes.append(tbox(x0, yb, lab, 40, 700))
    # the big number and its words: the widest gap above the discs and labels
    big, sub = n['big'], n['sub']
    for P in range(420, 159, -10):
        bw = tw(big, P, 700, ls=BIG_LS)
        spx = fit(sub, 56, 1056 - 12)
        W = max(bw, 12 + tw(sub, spx))
        ybig = TOP_FLOOR - 1 + ASC * P
        ysub = ybig + DESC * P + ASC * spx
        bot = ysub + DESC * spx + 8
        obst = boxes + [(M + d * pitch - 8, tops[d] - 8, M + d * pitch + sz + 8, base) for d in range(nd) if days[d]]
        free, x = [], M
        for xx in range(M, int(R - W) + 1, 2):
            ok = not any(o[0] < xx + W and o[2] > xx and o[1] < bot for o in obst)
            if ok and (not free or free[-1][1] != xx - 2): free.append([xx, xx])
            elif ok: free[-1][1] = xx
        if free: break
    else:
        _unsupported('no room above the discs for the big number')
    a, b = max(free, key=lambda f: f[1] - f[0])
    xb = round((a + b) / 2)
    # key, top right: hot disc "or" other disc "= unit"
    ut = n['unit']
    ux = R - tw(ut, 40) - 8
    d2 = ux - 52
    ox = d2 - tw('or', 40) - 37
    d1 = ox - 46
    keys = [_box(d1, TOP - 32, 34, 34, col[0], 17), _t(ox, TOP, 'or', 40), _box(d2, TOP - 32, 34, 34, col[1], 17)]
    if not set(range(nd)) - hs or all(days[d] == 0 for d in range(nd) if d not in hs):
        keys, d1 = [_box(d2, TOP - 32, 34, 34, col[0], 17)], d2
    return out + [_top(n, e, d1 - 30 - M)] + keys + [
        _t(ux, TOP, e(ut), 40),
        _big(xb, ybig, e(big), P, col[0]),
        _t(xb + 12, ysub, e(sub), spx)]


KINDS = {'towers': _towers, 'stack': _stack, 'shares': _shares, 'stairs': _stairs, 'levels': _levels, 'spikes': _spikes}


# ---------- drafts for new takes (tools/cardpick.py) ----------
def _nice_unit(top, target):
    """A round unit (1, 2, 2.5 or 5 x 10^k) giving about `target` symbols for the largest value."""
    raw = top / target
    k = 10 ** math.floor(math.log10(raw))
    return min((m * k for m in (1, 2, 2.5, 5, 10)), key=lambda u: abs(math.log(top / u / target)))


def _unit_text(rows, unit):
    """'= $100M' / '= $0.25B' / '= 100,000 BTC' / '= 1%': the unit written the way the rows' displays write values."""
    r = max(rows, key=lambda r: r['value'])
    d = r.get('display', '')
    m = re.search(r'\d[\d,]*(?:\.\d+)?', d)
    pre, post = (d[:m.start()], d[m.end():]) if m else ('', '')
    shown = _num(d) or r['value']
    scale = shown / r['value'] if r['value'] else 1
    for rr in rows:   # pick the row whose display writes the value 1:1 (e.g. '$425M' for 425)
        x = _num(rr.get('display', ''))
        if x and abs(x - rr['value']) < 1e-9:
            m2 = re.search(r'\d[\d,]*(?:\.\d+)?', rr['display'])
            pre, post, scale = rr['display'][:m2.start()], rr['display'][m2.end():], 1
            break
    u = unit * scale
    txt = f'{u:,.0f}' if u >= 1000 else f'{u:g}'
    return f'= {pre}{txt}{post}'


def draft(spec, kind):
    """A starting system key from the spec's data and headline: words only, every size computed by the form."""
    why = _check(spec, kind)
    if why: _unsupported(why)
    rows = spec['rows']
    sub = _subject(rows)
    hero, head = spec.get('hero', ''), spec.get('headline', '').rstrip('.')
    pre, _, post = head.partition(hero.lstrip('+')) if hero and hero.lstrip('+') in head else (head, '', '')
    top = spec.get('dek', '')
    out = {'kind': kind}
    if kind == 'towers':
        u = _nice_unit(max(r['value'] for r in rows), 18)
        out.update(top=top, sub=[pre.strip().split()[-1] if pre.strip() else '', post.strip()], unit_value=u,
                   unit=_unit_text(rows, u))
    elif kind == 'stack':
        u = _nice_unit(max(r['value'] for r in rows), 9)
        out.update(sub=(pre + ' ' + post).strip(), unit_value=u, unit=_unit_text(rows, u))
    elif kind == 'stairs':
        u = _nice_unit(max(r['value'] for r in rows), 10)
        out.update(top=top, big=[_name(sub), f'is {ORD[rows.index(sub)]}'], unit_value=u, unit=_unit_text(rows, u), per_row=1)
    elif kind == 'shares':
        before = re.sub(r'^\s*[\d.,]+%?\s*', '', max(rows, key=lambda r: r['prior']).get('prior_display', '')).strip()
        out.update(top=top, big=f'{_name(sub)} leads', rest='Others', unit='= 1%',
                   hand={'text': f'led {before}' if before else 'led before', 'at': 'prior_leader'})
    elif kind == 'levels':
        out.update(top=top, unit='= 1%', other='the rest')
    elif kind == 'spikes':
        big = re.match(r'\+?[\d,.]+', hero)
        b = big.group(0) if big else hero
        rest = head.split(b, 1)[1].strip() if b and b in head else ''
        out.update(top=top, big=b, sub=rest, unit='= 1')
    return out


def palette(lane, bank):
    num = int(re.sub(r'\D', '', bank) or 0)
    field = LANE[lane][1][num % 2]
    lead, rest = PARTNERS[field][0], PARTNERS[field][1:]
    k = (num // 2) % len(rest)
    return field, [lead] + rest[k:] + rest[:k]


def design(s, ctx):
    e, f = ctx['esc'], ctx['fonts']
    n = s['isotype2']
    lane = ctx['lane']
    field, col = palette(lane, s.get('bank', ''))
    if n.get('order'):
        col = [col[i] for i in n['order']]
    if field == SAFF:
        col = [DEEP if c == ULTRA else c for c in col]
    if field == ULTRA:
        col = [AMBER if c == SAFF else c for c in col]
    txt = _on(field) if field in (ULTRA,) else INK
    jost, cav = (f"url('file://{f}/{x}')" for x in ('Jost-VF.ttf', 'Caveat-VF.ttf'))   # both bundled in desk/xdesk/fonts
    css = f"""@font-face{{font-family:Jost;src:{jost};font-weight:100 900}} /* design-lint: allow approved lane override */
@font-face{{font-family:Caveat;src:{cav};font-weight:400 700}} /* design-lint: allow approved lane override */
.card{{background:{field};color:{txt};font-family:Jost;font-variant-numeric:lining-nums tabular-nums}} /* design-lint: allow approved lane override */
.a{{position:absolute;white-space:nowrap;line-height:1}}
.meta{{position:absolute;left:{M}px;right:{M}px;top:44px;display:flex;justify-content:space-between;font:500 34px/1 Jost}} /* design-lint: allow approved lane override */
.src{{position:absolute;left:{M}px;width:1056px;bottom:56px;font:400 34px/1.15 Jost;white-space:normal}} /* design-lint: allow approved lane override */"""
    name = LANE[lane][0]
    if n['kind'] not in KINDS: _unsupported(f'unknown kind {n["kind"]}')
    body = KINDS[n['kind']](s, budget(s, n, n['kind']), e, col, txt, field)
    html_ = (f'<div class="meta" data-meta><span>{e(name)}</span><span>Rahil Bhavan</span></div>'
             + ''.join(body) + f'<p class="src">{e(s["source"])}</p>')
    return {'css': css, 'html': html_, 'lines': 0}
