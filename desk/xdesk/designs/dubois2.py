"""Du Bois data portraits, 2026: each card is one strange but exact form on warm paper, in flat 1900 colour.

design-owner: X desk lane cards, Rahil's Nov 25, 2026 override of Proofline for these cards.
design-owner: rahil-design because voice, provenance and review stay rahil-design's; the look is the lane override.
design-lint: allow approved lane override

After the Atlanta University plates for the 1900 Paris Exposition (bars that curl when they run out of room, squares
cut into parts, bent strips), drawn with exact geometry instead of watercolour: no paper texture, no aged edges.
Paper (luminance .66: 1.47:1 against a white feed, 14:1 against a black one).
Lane = dominant colour pair, and the lead colour swaps between a lane's posts so consecutive cards differ:
  bitcoin crimson + gold, tokenized Treasuries royal blue + green, AI black + pink. The spec's "hl" names the
  subject's colour; its lane partner (PARTNER) draws the rest.
One family, Archivo at its narrowest width, set in capitals (the plates' hand-lettered condensed gothic).
Forms (FORMS, in preference order per claim), all true to the numbers:
  spiral : (multiple) two bars on one scale; the long one runs out of card and coils, centreline at its true length.
  crook  : (growth) the newer total as one thick bar that folds back under itself; the earlier amount is the gold
           start of it and the gain is the crimson tail, lengths along the centreline from a zero mark.
  fan    : (rank) ranked amounts as blades from one pivot, length = amount; an arc sweeps the highlighted blade's
           length across the longer blades.
  flip   : (lead_change) two 100% strips on one scale, then above now, each sorted largest first from the left zero;
           the subject and the rival are joined by ribbons that cross where the lead changes hands.
  budget : (shares) a square cut into upright columns, one per measure, each filled from one zero line to its share.
  strip  : (days) one long bent strip whose length is the total count, cut into day segments in date order; empty days
           are zero-length ticks.
Round 9 (Nov 26, 2026): every size and position is computed from the data and the words. The text widths come from
a table of Archivo (62% width) and Caveat advance widths measured in Firefox (_WT), so labels, hero numbers and
titles are fitted to the room they have; the spec's system key holds only kind, words and named choices. The data
comes from the top level: rows (subject = the row with "highlight"), prior, rest_share, series. Every data mark is
tagged for the measured proportion check (data-m, data-q, data-v, data-enc).
Text tints: crimson and green are darkened for type only (CRIMSON_T, GREEN_T), >= 4.5:1 on paper.
Light lane colours (pink, gold) are too light for type on paper, so a starred title word is set in ink on a block.
Hand layer: Caveat lettering and wobbly ink strokes on non-data marks only, at most two per card, anchored by name.
"""
import datetime as dt
import math
import re

MEASURED = True
PAPER = '#E3D3B8'     # design-lint: allow approved lane override
INK = '#17120E'       # design-lint: allow approved lane override
CRIMSON = '#D41F3A'   # design-lint: allow approved lane override
GOLD = '#F2B320'      # design-lint: allow approved lane override
BLUE = '#2443B0'      # design-lint: allow approved lane override
GREEN = '#2E7D46'     # design-lint: allow approved lane override
BROWN = '#6B4226'     # design-lint: allow approved lane override
PINK = '#F4A3B4'      # design-lint: allow approved lane override
CREAM = '#FBF3E2'     # design-lint: allow approved lane override
CRIMSON_T = '#A8142E'  # design-lint: allow approved lane override  (crimson for type only: 5.1:1 on paper)
GREEN_T = '#1F6338'    # design-lint: allow approved lane override  (green for type only: 4.9:1 on paper)
TAN = '#CDB894'       # design-lint: allow approved lane override  (paper tint for the parts that are not the subject)
M, MEAS = 72, 1056
RIGHT = M + MEAS
LANE = {'btc': 'Bitcoin treasuries', 'rwa': 'Tokenized Treasuries', 'ai': 'AI engineering'}
COLOR = {'crimson': CRIMSON, 'gold': GOLD, 'blue': BLUE, 'green': GREEN, 'pink': PINK, 'ink': INK, 'brown': BROWN}  # design-lint: allow approved lane override
PARTNER = {'crimson': 'gold', 'gold': 'crimson', 'blue': 'green', 'green': 'blue', 'pink': 'ink', 'ink': 'pink',
           'brown': 'gold'}
LANE_HL = {'btc': ('crimson', 'crimson'), 'rwa': ('blue', 'green'), 'ai': ('pink', 'pink')}   # (even post, odd post)
HL = {'crimson': CRIMSON_T, 'blue': BLUE, 'green': GREEN_T, 'ink': INK, 'brown': BROWN}   # title word tints >= 4.5:1
CHIP = {'pink': PINK, 'gold': GOLD}   # light lane colours: ink type on a block of the colour instead of coloured type

FORMS = {
    'spiral': {'claim': 'multiple', 'needs': 'two positive amounts on one scale (rows), the bigger 1 to 40 times the smaller'},
    'crook': {'claim': 'growth', 'needs': 'two rows of one quantity, earlier and later (the highlighted row), the later larger'},
    'fan': {'claim': 'rank', 'needs': '3-6 positive amounts (rows), one highlighted'},
    'flip': {'claim': 'lead_change', 'needs': '2-6 rows of shares (%) with a prior on every row, one highlighted, total under 100'},
    'budget': {'claim': 'shares', 'needs': '2-4 rows, each the subject\'s share (0-100%) of one measure'},
    'strip': {'claim': 'days', 'needs': 'series {start, end, counts} of 7-62 days and 1-4 highlighted dated rows with counts > 0'},
}


def _css(f):
    return f"""@font-face{{font-family:Archivo;src:url('file://{f}/Archivo-VF.ttf');font-weight:100 900;font-stretch:62% 125%}}  /* design-lint: allow approved lane override */
@font-face{{font-family:Caveat;src:url('file://{f}/Caveat-VF.ttf');font-weight:400 700}}  /* design-lint: allow approved lane override */
.hand{{font-family:Caveat;font-weight:700;text-transform:none;letter-spacing:0;font-stretch:normal}}  /* design-lint: allow approved lane override */
.card{{background:{PAPER};color:{INK};font-family:Archivo;font-stretch:62%;text-transform:uppercase;
  font-variant-numeric:lining-nums tabular-nums}}
.a{{position:absolute;white-space:nowrap;line-height:1}}
.meta{{position:absolute;top:44px;left:{M}px;width:{MEAS}px;display:flex;justify-content:space-between;
  font:500 34px/1 Archivo;font-stretch:62%;letter-spacing:.14em}}
h1{{position:absolute;left:{M}px;width:{MEAS}px;text-align:center;font-weight:700;letter-spacing:.015em;line-height:.98}}
.src{{position:absolute;left:{M}px;width:{MEAS}px;bottom:46px;font:400 34px/1.15 Archivo;font-stretch:62%;
  letter-spacing:.06em;text-transform:none;text-align:center}}
.l{{font-weight:600;letter-spacing:.03em}}
svg{{position:absolute;left:0;top:0}}"""


# ---- text widths: advance widths in 1/1000 em, measured in Firefox for the card's exact fonts (round 9) ----
_CH = ' !"#$%&\'()*+,-./0123456789:;<=>?@ABCDEFGHIJKLMNOPQRSTUVWXYZ[\\]^_`abcdefghijklmnopqrstuvwxyz{|}~’·×–—…'
_WT = {
    'a400': '130 242 296 440 326 619 464 170 313 313 369 467 190 240 190 256 407 407 407 407 407 407 407 407 407 407 220 220 467 467 467 377 660 434 453 485 490 432 381 508 486 201 365 465 366 609 488 519 442 519 475 421 420 479 435 646 458 477 438 275 256 275 467 316 133 388 385 365 385 385 206 360 378 176 173 353 176 580 379 387 385 385 226 326 202 379 307 497 343 307 335 316 183 316 467 184 210 467 310 620 572',
    'a600': '125 249 327 458 349 658 496 183 337 337 369 486 200 240 200 263 417 417 417 417 417 417 417 417 417 417 220 220 486 486 486 392 669 464 464 495 496 441 387 519 494 220 394 491 387 644 497 530 457 530 484 436 437 486 452 672 471 478 449 311 263 311 486 336 156 405 402 382 402 398 228 377 396 193 190 387 192 601 397 401 402 402 248 349 230 397 341 541 376 339 350 339 189 339 486 190 210 486 310 620 601',
    'a700': '122 253 342 467 360 676 511 190 348 348 369 495 205 240 205 266 422 422 422 422 422 422 422 422 422 422 220 220 495 495 495 399 673 478 471 499 499 446 390 524 498 229 407 495 397 657 502 535 463 535 489 443 445 490 460 684 477 479 455 328 266 328 495 346 166 413 410 390 410 405 238 385 405 201 199 403 200 611 406 408 410 410 258 360 244 406 357 562 392 354 357 350 192 350 495 193 210 495 310 620 615',
    'a800': '117 258 364 480 377 704 534 199 365 365 369 509 212 240 212 271 429 429 429 429 429 429 429 429 429 429 221 221 509 509 509 409 679 500 482 505 503 452 395 532 504 243 426 501 411 677 508 543 472 543 498 454 458 495 473 703 487 480 463 353 271 353 509 360 182 426 423 403 423 414 254 398 418 212 213 428 212 627 419 418 423 423 274 377 264 419 381 594 415 376 368 366 197 366 509 198 210 509 310 620 636',
    'c700': '242 210 237 559 450 600 564 117 330 330 363 446 198 326 198 330 450 450 450 450 450 434 471 446 450 438 198 198 446 446 446 374 643 511 522 486 584 527 475 502 573 416 315 505 401 729 590 505 468 505 511 480 436 486 490 708 518 486 522 330 330 330 446 446 353 425 444 368 402 334 250 364 466 196 213 374 178 584 459 362 378 377 360 350 331 370 331 517 343 341 315 330 330 330 446 117 187 446 446 566 594',
}
_W = {k: dict(zip(_CH, map(int, v.split()))) for k, v in _WT.items()}


def _tw(text, px, wt=600, ls=.03, upper=True, hand=False):
    """Width in px of one line of text: Archivo at 62% width (weight wt, letter-spacing ls em) or the Caveat hand."""
    tab = _W['c700'] if hand else _W['a%d' % (400 if wt < 500 else 600 if wt < 650 else 700 if wt < 750 else 800)]
    t = text if hand or not upper else text.upper()
    return px * (sum(tab.get(ch, 560) for ch in t) / 1000 + (0 if hand else ls) * len(t))


def _fit(text, px, room, wt=600, ls=.03, lo=34, upper=True, hand=False):
    """The largest size <= px at which every '|' line of text fits in room px, or None below lo."""
    w = max(_tw(x, 1, wt, ls, upper, hand) for x in text.split('|'))
    f = min(px, math.floor(room / w)) if w else px
    return f if f >= lo else None


def _wrap(text, px, room, wt=600, ls=.03):
    """Break a label at spaces into as few lines as fit room (an explicit '|' is kept)."""
    if '|' in text or _tw(text, px, wt, ls) <= room:
        return text
    words, lines = text.split(), ['']
    for wd in words:
        t = (lines[-1] + ' ' + wd).strip()
        if lines[-1] and _tw(t, px, wt, ls) > room:
            lines.append(wd)
        else:
            lines[-1] = t
    return '|'.join(lines)


# ---- geometry: a path of straight runs and circular arcs, with exact length and point lookup ----
class Path:
    def __init__(self, x, y):
        self.x, self.y, self.segs, self.d = x, y, [], f'M{x:.2f},{y:.2f}'

    def line(self, x, y):
        self.segs.append(('L', (self.x, self.y), (x, y), math.hypot(x - self.x, y - self.y)))
        self.d += f' L{x:.2f},{y:.2f}'
        self.x, self.y = x, y
        return self

    def arc(self, cx, cy, r, a0, sweep):
        """Arc about (cx, cy) from angle a0 (radians, screen coords: y down) through `sweep` (+ = clockwise)."""
        self.segs.append(('A', (cx, cy, r, a0, sweep), None, abs(sweep) * r))
        n = max(1, math.ceil(abs(sweep) / math.pi - 1e-9))
        for k in range(1, n + 1):
            a = a0 + sweep * k / n
            x, y = cx + r * math.cos(a), cy + r * math.sin(a)
            self.d += f' A{r:.2f},{r:.2f} 0 0 {1 if sweep > 0 else 0} {x:.2f},{y:.2f}'
        self.x, self.y = cx + r * math.cos(a0 + sweep), cy + r * math.sin(a0 + sweep)
        return self

    @property
    def length(self):
        return sum(s[3] for s in self.segs)

    def at(self, s):
        """(x, y, kind, segment index) at distance s along the path."""
        for i, (k, a, b, ln) in enumerate(self.segs):
            if s <= ln or i == len(self.segs) - 1:
                t = s / ln if ln else 0
                if k == 'L':
                    return a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, k, i
                cx, cy, r, a0, sw = a
                return cx + r * math.cos(a0 + sw * t), cy + r * math.sin(a0 + sw * t), k, i
            s -= ln

    def frame(self, st):
        """Point, unit tangent and the unit normal pointing up the page, at distance st along the path."""
        x, yy, k, i = self.at(st)
        if k == 'L':
            a, b = self.segs[i][1], self.segs[i][2]
            tx, ty = (b[0] - a[0]) / self.segs[i][3], (b[1] - a[1]) / self.segs[i][3]
        else:
            cx_, cy_, r_, a0_, sw_ = self.segs[i][1]
            tx, ty = -(yy - cy_), (x - cx_)
            m = math.hypot(tx, ty)
            tx, ty = tx / m, ty / m
            if sw_ < 0:
                tx, ty = -tx, -ty
        nx, ny = ty, -tx
        if ny > 0 or (ny == 0 and nx > 0):
            nx, ny = -nx, -ny
        return x, yy, tx, ty, nx, ny


def _svg(body):
    return f'<svg width="1200" height="1500" viewBox="0 0 1200 1500">{body}</svg>'


def _m(mid, q, v, enc):
    """Attributes of a measured data mark (xdesk/card_checks.py)."""
    return f'data-m="{mid}" data-q="{q}" data-v="{v}" data-enc="{enc}"'


def _t(x, y, text, size, cls='l', color=INK, anchor='l', style=''):
    """Absolutely placed text. anchor l/c/r: x is the left edge, centre or right edge; y is the top of the line box."""
    if anchor == 'c':
        pos = f'left:{x - 500:.0f}px;width:1000px;text-align:center'
    elif anchor == 'r':
        pos = f'right:{1200 - x:.0f}px'
    else:
        pos = f'left:{x:.0f}px'
    return f'<p class="a {cls}" style="{pos};top:{y:.0f}px;font-size:{size}px;color:{color};{style}">{text}</p>'


def _lines(x, y, text, size, lh, color=INK, anchor='l', e=str):
    """A '|'-broken label block, left- or right-aligned at x, top at y."""
    pos = f'right:{1200 - x:.0f}px;text-align:right' if anchor == 'r' else f'left:{x:.0f}px'
    return (f'<p class="a l" style="{pos};top:{y:.0f}px;font-size:{size}px;line-height:{lh}px;color:{color}">'
            f'{"<br>".join(e(t) for t in text.split("|"))}</p>')


def _lum(c):
    v = [int(c[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    v = [x / 12.92 if x <= .03928 else ((x + .055) / 1.055) ** 2.4 for x in v]
    return .2126 * v[0] + .7152 * v[1] + .0722 * v[2]


def _on(fill):
    """Ink or cream type, whichever contrasts more with the fill."""
    lf = _lum(fill)
    return CREAM if (_lum(CREAM) + .05) / (lf + .05) > (lf + .05) / (_lum(INK) + .05) else INK


def _tint(hl):
    """A colour's type tint on paper (light colours read as ink)."""
    return HL.get(hl, INK)


def _wob(pts, seed=1, amp=3.0):
    """A hand stroke through pts: each point nudged by a seeded wobble, joined with smooth quadratic curves.
    Only for non-data marks (rules, arrows, underlines)."""
    import random
    rnd = random.Random(seed)
    q = [(x + rnd.uniform(-amp, amp), y + rnd.uniform(-amp, amp)) for x, y in pts]
    d = f'M{q[0][0]:.1f},{q[0][1]:.1f}'
    for i in range(1, len(q) - 1):
        mx, my = (q[i][0] + q[i + 1][0]) / 2, (q[i][1] + q[i + 1][1]) / 2
        d += f' Q{q[i][0]:.1f},{q[i][1]:.1f} {mx:.1f},{my:.1f}'
    d += f' L{q[-1][0]:.1f},{q[-1][1]:.1f}'
    return d


def _hand_text(x, y, text, size=58, anchor='l', rot=-3, color=INK):
    return _t(x, y, text, size, 'hand', color, anchor, f'transform:rotate({rot}deg)')


def _hand_w(text, px, rot):
    """Width of rotated hand lettering (its bounding box, as the safe-area check sees it)."""
    w = _tw(text, px, hand=True)
    return w * math.cos(math.radians(rot)) + px * abs(math.sin(math.radians(rot)))


# ---- data helpers ----
NUMRE = re.compile(r'\$?\d[\d,]*(?:\.\d+)?(?:[%×]|[BMKT]\b)?')
DATERE = re.compile(r'\b(Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]* (\d{1,2})\b')


def _bare(display):
    """The number in a display string with its $ and %/B/M, without trailing words ('672,497 BTC' -> '672,497')."""
    m = NUMRE.search(display or '')
    return m.group(0) if m else display


def _fmt_like(display, v):
    """v printed in the style of the number in display (decimals, thousands commas, $ and suffix)."""
    m = NUMRE.search(display or '')
    s = m.group(0) if m else ''
    core = re.search(r'\d[\d,]*(?:\.\d+)?', s).group(0) if s else '0'
    dec = len(core.split('.')[1]) if '.' in core else 0
    txt = f'{v:,.{dec}f}' if ',' in core or (not dec and abs(v) >= 10000) else f'{v:.{dec}f}'
    return s.replace(core, txt) if s else txt


MAX_WORDS = 20   # xdesk/card.py: visible words, source, name and lane excluded


def _words(title, *texts):
    """Visible words as the card check counts them (a token with a letter, digit, %, $ or ×). As the check reads the
    page, title lines join at the break and a starred (highlighted) run counts again on its own."""
    n = lambda t: sum(1 for w in t.split() if re.search(r'[\w%$×]', w))
    return (n(title.replace('|', '').replace('*', '')) + sum(n(x) for x in title.split('*')[1::2])
            + sum(n(t.replace('|', ' ')) for t in texts if t))


def _name(r):
    return r.get('short') or r['label']


def _subject(rows):
    hi = [r for r in rows if r.get('highlight')]
    if len(hi) != 1:
        raise ValueError('unsupported: needs exactly one highlighted row (the subject)')
    return hi[0]


def _src_top(s):
    lines = max(1, math.ceil(_tw(s.get('source', ''), 34, 400, .06, upper=False) / MEAS))
    return round(1454 - 39.1 * lines)


def _title(e, n, cap, top=None, bottom=None, lo=60, leading=.98):
    """The title in capitals; '|' breaks a line, *word* takes the subject colour. Fitted to the measure at <= cap px.
    Returns (html, top, bottom)."""
    text, hl = n['title'], n.get('hl')
    rows = text.split('|')
    w = max(_tw(x.replace('*', ''), 1, 700, .015) + (.2 * (x.count('*') // 2) if hl in CHIP else 0) for x in rows)
    px = min(cap, math.floor(MEAS / w))
    if px < lo:
        raise ValueError('unsupported: title too long for the card (break it with |)')
    h = len(rows) * px * leading
    if top is None:
        top = round(bottom - h)

    def run(x):
        parts = x.split('*')
        if hl in CHIP:
            sp = f'<span style="background:{CHIP[hl]};padding:0 .1em;box-decoration-break:clone">'
        else:
            sp = f'<span style="color:{HL.get(hl, INK)}">'
        return ''.join(f'{sp}{e(t)}</span>' if i % 2 else e(t) for i, t in enumerate(parts))
    html = (f'<h1 style="top:{top}px;font-size:{px}px;line-height:{leading};text-align:{n.get("align", "center")}">'
            f'{"<br>".join(run(x) for x in rows)}</h1>')
    return html, top, round(top + h)


def _cols(n, default='crimson'):
    hl = n.get('hl', default)
    return hl, COLOR.get(hl, CRIMSON), COLOR[PARTNER.get(hl, 'gold')]


# ---- forms ----
def _spiral(s, n, e, c):
    """Two bars on one scale. The short one is a stub; the long one runs right, then coils inward (clockwise).
    The coil's radius is the room between the bars and the title; the stub is as long as the coil can hold."""
    rows = s['rows']
    if len(rows) != 2 or min(r['value'] for r in rows) <= 0:
        raise ValueError('unsupported: spiral draws exactly two positive amounts')
    big, small = sorted(rows, key=lambda r: -r['value'])
    k = big['value'] / small['value']
    if k > 40:
        raise ValueError('unsupported: more than 40x apart; the stub would vanish')
    hl, cb, cs = _cols(n)
    sw, gap = 80, 20                        # bar width and the paper between turns
    d = (sw + gap) / 2
    title, ttop, _ = _title(e, n, 112, bottom=c['src_top'] - 85)
    yg = 170 + sw / 2                       # the stub's centre, under the meta line
    yc = yg + sw + 30
    R0 = min(280, (ttop - 190 - yc - sw / 2) / 2)
    xe = RIGHT - R0 - sw / 2                # the coil's outer edge touches the right margin
    run = xe - M
    hold, r = run, R0                       # how much bar the coil holds before its hole closes to 40 px
    while r - sw / 2 >= 40 - 1e-9:
        hold, r = hold + math.pi * r, r - d
    stub = min(run + 24, hold / k)          # the stub stops just past where the long bar starts to turn
    total = stub * k
    if total <= run:
        p = Path(M, yc).line(M + total, yc)
    else:
        p = Path(M, yc).line(xe, yc)
        left, cx, cy, r, a0 = total - run, xe, yc + R0, R0, -math.pi / 2
        while left > 1e-6:
            sweep = min(math.pi, left / r)
            p.arc(cx, cy, r, a0, sweep)
            left -= sweep * r
            ex, ey = p.x, p.y                   # two-centre spiral: next centre sits d closer along the radius
            cx, cy = ex + (cx - ex) * (r - d) / r, ey + (cy - ey) * (r - d) / r
            a0 += math.pi
            r -= d
    assert abs(p.length - total) < .5, (p.length, total)
    body = (f'<rect {_m(_name(small), "amt", small["value"], "w")} x="{M}" y="{yg - sw / 2}" width="{stub:.2f}" height="{sw}" fill="{cs}"/>'
            f'<path {_m(_name(big), "amt", big["value"], "len")} d="{p.d}" fill="none" stroke="{cb}" stroke-width="{sw}" stroke-linecap="butt"/>')
    out = [title]
    one = n.get('one')   # the stub's length marked on the long bar: where 1x ends and the rest begins
    x_after = M + stub + 18
    if one:
        body += (f'<line x1="{M + stub:.2f}" y1="{yg + sw / 2}" x2="{M + stub:.2f}" y2="{yc - sw / 2}" stroke="{INK}" stroke-width="4"/>'
                 f'<line x1="{M + stub:.2f}" y1="{yc - sw / 2}" x2="{M + stub:.2f}" y2="{yc + sw / 2}" stroke="{CREAM}" stroke-width="6"/>')
        out.append(_t(x_after, yg - 24, e(one), 46))
        x_after += _tw(one, 46) + 24
    lb, ls_ = f'{_name(big)} {big["display"]}', f'{_name(small)} {small["display"]}'
    xb, fb = M + 24, _fit(lb, 46, min(run, total) - 48)
    if one and fb and M + 24 + _tw(lb, fb) > M + stub - 16:   # never under the 1x tick: before it, else after it
        after = _fit(lb, 46, min(run, total) - stub - 48)
        before = _fit(lb, 46, stub - 40)
        xb, fb = (M + stub + 24, after) if after and (not before or after > before) else (M + 24, before)
    if not fb:
        raise ValueError('unsupported: the long bar\'s label does not fit on it')
    out.append(_t(xb, yc - fb / 2 + 1, e(lb), fb, color=_on(cb)))
    if _tw(ls_, 46) + 44 <= stub:
        out.append(_t(M + 24, yg - 22, e(ls_), 46, color=_on(cs)))
    else:                                    # a short stub: its label sits after it, on paper
        fs = _fit(ls_, 46, RIGHT - x_after)
        if not fs:
            raise ValueError('unsupported: the short bar\'s label does not fit beside it')
        out.append(_t(x_after, yg - fs / 2 + 1, e(ls_), fs))
    out.insert(0, _svg(body))
    return out


def _crook(s, n, e, c):
    """The newer total as one thick bar too long for the card: it runs right, folds back under itself round a
    half turn (the 1900 bars that fold when they run out of room) and runs left. The whole bar is the newer amount;
    its gold start is the earlier amount and the crimson tail is the gain (measured as the printed gain), lengths
    along the centreline on one scale from a zero mark. The straight layout uses the same comparison on one line."""
    rows = s['rows']
    if len(rows) != 2:
        raise ValueError('unsupported: crook draws one quantity at two dates')
    now = _subject(rows)
    then = rows[0] if rows[1] is now else rows[1]
    a, b = then['value'], now['value']
    if not 0 < a < b:
        raise ValueError('unsupported: crook needs the later amount larger than the earlier one')
    if n.get('layout') == 'straight':
        return _straight_growth(n, e, then, now)
    hl, cr, cg = _cols(n)
    L = n.get('labels', {})
    title, _, tb = _title(e, n, 100, top=120)
    then_n, then_l = _bare(then['display']), then['label']
    gain = '+' + _fmt_like(now['display'], b - a).lstrip('+')
    zero, pre = L.get('zero'), L.get('now', '')
    now_l = lambda: f'{pre} {_name(now)}: {_bare(now["display"])}'.strip()
    for drop in ('zero', 'pre', 'then'):     # over the word budget: drop the zero label, the prefix, then 'Held'
        if _words(n['title'], then_l, then_n, gain, now_l(), zero) <= MAX_WORDS:
            break
        zero, pre, then_l = (None if drop == 'zero' else zero), ('' if drop == 'pre' else pre), (_name(then) if drop == 'then' else then_l)
    then_px = _fit(then_n, 112, 640, 800, lo=60)
    sw = then_px + 108                       # label (44) and figure stacked inside the bar with their padding
    R = sw / 2 + 70                          # a 140 px gap of paper between the runs
    y1 = tb + 174 + sw / 2                   # room above for the zero tick and its label
    xr = RIGHT - R - sw / 2                  # the fold touches the right margin
    T = (xr - M) + math.pi * R + (xr - (M + .9 * sw))   # the lower run stops 0.9 bar widths short of the left margin
    T = 25 * round(T / 25)
    p = Path(M, y1).line(xr, y1).arc(xr, y1 + R, R, -math.pi / 2, math.pi)
    p.line(xr - (T - p.length), y1 + 2 * R)
    assert abs(p.length - T) < .01 and p.x > M + sw / 2
    Lg = T * a / b
    body = (f'<path {_m("then", "amt", a, "len")} d="{p.d}" stroke="{cg}" stroke-width="{sw}" fill="none" '
            f'pathLength="{T}" stroke-dasharray="{Lg:.3f} {T}"/>'
            f'<path {_m("gain", "amt", round(b - a, 9), "len")} d="{p.d}" stroke="{cr}" stroke-width="{sw}" fill="none" '
            f'pathLength="{T}" stroke-dasharray="{T - Lg:.3f} {T}" stroke-dashoffset="{-Lg:.3f}"/>'
            f'<line x1="{M + 3}" y1="{y1 - sw / 2 - 26}" x2="{M + 3}" y2="{y1 + sw / 2 + 26}" stroke="{INK}" stroke-width="6"/>')
    gx, gy, tx, ty, nx, ny = p.frame(Lg)
    h = sw / 2
    body += f'<line x1="{gx - nx * h:.2f}" y1="{gy - ny * h:.2f}" x2="{gx + nx * h:.2f}" y2="{gy + ny * h:.2f}" stroke="{PAPER}" stroke-width="6"/>'
    ex, ey = p.x, p.y
    top_gold = min(Lg, xr - M) - 56          # the gold length on the top run that can hold the earlier amount's words
    f_l = _fit(then_l, 44, top_gold)
    f_n = _fit(then_n, then_px, top_gold, 800, lo=60)
    if not (f_l and f_n):
        raise ValueError('unsupported: the earlier amount is too short a bar to carry its label')
    out = [title, _t(M + 30, y1 - sw / 2 + 22, e(then_l), f_l, color=_on(cg)),
           _t(M + 26, y1 - sw / 2 + 80, e(then_n), f_n, color=_on(cg), style='font-weight:800')]
    lower = xr - ex
    red_low = min(T - Lg, lower)             # the crimson on the lower run
    fg = _fit(gain, 96, red_low - 48, 800, lo=60)
    below = ey + sw / 2 + 50
    if fg:
        out.append(_t(ex + red_low / 2, ey - fg / 2 - 2, e(gain), fg, color=_on(cr), anchor='c', style='font-weight:800'))  # design-lint: allow approved lane override
    else:                                    # a thin gain: its figure sits under the bar, in the gain's type tint
        fg = _fit(gain, 96, RIGHT - ex, 800, lo=48)
        out.append(_t(ex - 3, below - 26, e(gain), fg, color=_tint(hl), style='font-weight:800'))
        below += fg + 4 - 26 + 24
    now_l = now_l()
    fn = _fit(now_l, 46, RIGHT - ex + 3)
    if not fn:
        raise ValueError('unsupported: the later amount\'s label does not fit under the bar')
    out.append(_t(ex - 3, below, e(now_l), fn))
    body += f'<line x1="{ex}" y1="{ey - sw / 2 - 26}" x2="{ex}" y2="{ey + sw / 2 + 40}" stroke="{INK}" stroke-width="6"/>'
    if zero:   # the zero tick at the start of the bar
        out.append(_t(M + 3, y1 - sw / 2 - 26 - 50, e(zero), 42, anchor='c'))
    out.insert(0, _svg(body))
    return out


def _straight_growth(n, e, then, now):
    """Show the earlier amount and net change as contiguous lengths from one zero."""
    _, gain_color, base_color = _cols(n)
    title, _, title_bottom = _title(e, n, 132, top=160, leading=1.12)
    earlier, later = then['value'], now['value']
    base_width = MEAS * earlier / later
    gain_width = MEAS - base_width
    split = M + base_width
    top, height = title_bottom + 118, 178
    bottom = top + height
    body = (
        f'<rect {_m("then", "amt", earlier, "w")} x="{M}" y="{top}" width="{base_width:.3f}" '
        f'height="{height}" fill="{base_color}"/>'
        f'<rect {_m("gain", "amt", later - earlier, "w")} x="{split:.3f}" y="{top}" width="{gain_width:.3f}" '
        f'height="{height}" fill="{gain_color}"/>'
        f'<rect x="{M}" y="{top}" width="{MEAS}" height="{height}" fill="none" stroke="{INK}" stroke-width="3"/>'
        f'<line x1="{M + 3}" x2="{M + 3}" y1="{top - 22}" y2="{bottom + 22}" stroke="{INK}" stroke-width="6"/>'
        f'<line x1="{RIGHT - 3}" x2="{RIGHT - 3}" y1="{bottom}" y2="{bottom + 50}" stroke="{INK}" stroke-width="6"/>'
    )
    return [
        _svg(body), title,
        _t(M + 3, top - 68, '0', 42, anchor='c'),
        _t(M + 32, top + 22, e(_name(then)), 46, color=_on(base_color)),
        _t(M + 30, top + 73, e(_bare(then['display'])), 82, color=_on(base_color), style='font-weight:800'),
        _t(split + gain_width / 2, top + 68, 'NET GAIN', 42, color=_on(gain_color), anchor='c'),
        _t(RIGHT, bottom + 74, e(_name(now)), 46, anchor='r'),
        _t(RIGHT, bottom + 130, e(_bare(now['display'])), 86, anchor='r', style='font-weight:800'),
    ]


def _fan(s, n, e, c):
    """Ranked amounts as blades from one pivot, sorted largest first from the left; blade length (from the pivot
    centre) = amount. The longest blade is as long as the room under the title allows for its label."""
    rows = sorted(s['rows'], key=lambda r: -r['value'])
    if not 3 <= len(rows) <= 6 or min(r['value'] for r in rows) <= 0:
        raise ValueError('unsupported: fan draws 3-6 positive amounts')
    hi = _subject(rows)
    hl, chi, cot = _cols(n, 'green')
    title, _, tb = _title(e, n, 100, top=128)
    nr, bw = len(rows), 116
    step = min(24, 96 / (nr - 1))
    angs = [(i - (nr - 1) / 2) * step for i in range(nr)]
    ox, oy = 600, c['src_top'] - 95
    mx = rows[0]['value']
    lab_h = 150                              # name (48) and amount (60) stacked above each tip
    lim = []
    for r, a in zip(rows, angs):
        f = r['value'] / mx
        lim.append((oy - lab_h - tb - 129) / (f * math.cos(math.radians(a))))
        if abs(math.sin(math.radians(a))) > 1e-9:
            lim.append((600 - M - 20) / (f * abs(math.sin(math.radians(a)))))
    names = n.get('names', {})
    ih = rows.index(hi)
    for shrink in (1, .92, .85, .78, .7, .62):   # labels that find no clear place shorten the fan and try again
        Lmax = math.floor(min(lim) * shrink)
        blades = [(math.radians(a), Lmax * r['value'] / mx) for r, a in zip(rows, angs)]
        rh = blades[ih][1]
        arc = None
        if ih > 0:   # the subject's length swept round the pivot across the longer blades: every tip beyond it is bigger
            arc = (round(angs[0] - 4), round(angs[ih] - math.degrees(math.atan(bw / 2 / rh)) - 1))

        def hit(x, y, pad=4):
            for t, Lb in blades:
                u = (x - ox) * math.sin(t) - (y - oy) * math.cos(t)
                v = (x - ox) * math.cos(t) + (y - oy) * math.sin(t)
                if -pad <= u <= Lb + pad and abs(v) <= bw / 2 + pad:
                    return True
            if arc and abs(math.hypot(x - ox, y - oy) - rh) < 8:
                return arc[0] <= math.degrees(math.atan2(x - ox, oy - y)) <= arc[1]
            return False

        def clear(cx, top, w, placed):
            x0_, x1_, y0_, y1_ = cx - w / 2, cx + w / 2, top, top + lab_h - 40
            if x0_ < M or x1_ > RIGHT or y0_ < tb + 24:
                return False
            if any(x0_ < q[1] + 32 and q[0] < x1_ + 32 and y0_ < q[3] + 8 and q[2] < y1_ + 8 for q in placed):
                return False
            xs = [x0_ + (x1_ - x0_) * k / 12 for k in range(13)]
            ys = [y0_ + (y1_ - y0_) * k / 8 for k in range(9)]
            return not any(hit(x, y) for x in xs for y in ys)

        labs, placed = [], []
        for r, (t, Lb) in zip(rows, blades):
            nm = names.get(_name(r)) or (_name(r) if _name(r)[:1].islower() else _name(r).upper())   # iBENJI keeps its case
            fn, fv = 48, 60
            w = max(_tw(nm, fn, upper=False), _tw(r['display'], fv, 800))
            if w > MEAS / nr * 1.6:                  # long names shrink to share the width
                k = MEAS / nr * 1.6 / w
                fn, fv, w = max(36, math.floor(fn * k)), max(44, math.floor(fv * k)), w * k
            for dl in range(0, 480, 12):             # at the tip, else further out along the blade until clear
                x, y = ox + (Lb + dl) * math.sin(t), oy - (Lb + dl) * math.cos(t)
                xx = min(max(x + 52 * math.sin(t), M + w / 2 + 4), RIGHT - w / 2 - 4)
                if clear(xx, y - lab_h, w, placed):
                    break
            else:
                break
            placed.append((xx - w / 2, xx + w / 2, y - lab_h, y - 40))
            labs.append((xx, y, nm, fn, fv, r))
        if len(labs) == nr:
            break
    else:
        raise ValueError('unsupported: no clear place for every blade label')
    body, out = '', [title]
    if arc:
        a0, a1 = math.radians(arc[0] - 90), math.radians(arc[1] - 90)
        body += (f'<path d="M{ox + rh * math.cos(a0):.2f},{oy + rh * math.sin(a0):.2f} A{rh:.2f},{rh:.2f} 0 0 1 '
                 f'{ox + rh * math.cos(a1):.2f},{oy + rh * math.sin(a1):.2f}" fill="none" stroke="{chi}" '
                 f'stroke-width="7" stroke-dasharray="20 14"/>')
    for r, a, (t, Lb) in zip(rows, angs, blades):
        body += (f'<rect {_m(_name(r), "amt", r["value"], "h")} x="{-bw / 2}" y="{-Lb:.2f}" width="{bw}" height="{Lb:.2f}" '
                 f'fill="{chi if r is hi else cot}" transform="translate({ox},{oy}) rotate({a})"/>')
    for xx, y, nm, fn, fv, r in labs:
        col = _tint(hl) if r is hi else INK
        out.append(_t(xx, y - lab_h, e(nm), fn, anchor='c', style='text-transform:none', color=col))  # design-lint: allow approved lane override
        out.append(_t(xx, y - lab_h + 50, e(r['display']), fv, anchor='c', color=col, style='font-weight:800'))  # design-lint: allow approved lane override
    body += f'<circle cx="{ox}" cy="{oy}" r="18" fill="{INK}"/>'
    out.insert(0, _svg(body))
    return out


def _flip(s, n, e, c):
    """Two 100% strips on one scale, the prior shares above and now below, each sorted largest first from the left
    zero. The subject and its rival (the other row with the largest prior: the leader it overtook) are joined across
    the two strips by thick ribbons that cross where the lead changes hands. Segment widths are exact shares; ribbons
    only connect a segment to itself. Labels that do not fit their segment move outside the strip."""
    rows = s['rows']
    if len(rows) < 2 or any('prior' not in r for r in rows):
        raise ValueError('unsupported: flip needs a prior share on every row')
    hi = _subject(rows)
    riv = max((r for r in rows if r is not hi), key=lambda r: r['prior'])
    if hi['value'] + riv['value'] > 100 or hi['prior'] + riv['prior'] > 100:
        raise ValueError('unsupported: shares over 100%')
    hl, chi, _ = _cols(n, 'blue')
    L = n.get('labels', {})
    title, _, tb = _title(e, n, 100, top=128)
    W, x0, gap = MEAS, M, 220
    ya = tb + 174
    bh = min(300, (c['src_top'] - 195 - ya - gap) / 2)
    if bh < 200:
        raise ValueError('unsupported: title too tall for the two strips')
    yb = ya + bh + gap
    body, out, segs = '', [title], []
    pri = lambda r: _bare(r.get('prior_display')) if r.get('prior_display') else _fmt_like(r['display'], r['prior'])
    rest, top_names = L.get('rest'), True
    wc = lambda: _words(n['title'], L.get('then'), L.get('now'), rest, pri(hi), pri(riv), hi['display'], riv['display'],
                        _name(hi), _name(riv), *((_name(hi), _name(riv)) if top_names else ()))
    if wc() > MAX_WORDS:                     # over the word budget: drop 'everyone else', then the upper strip's names
        rest = None                          # (the ribbons carry each name up from the lower strip)
    if wc() > MAX_WORDS:
        top_names = False
    for y, when, a, b, pa, pb, lab in ((ya, 'then', hi['prior'], riv['prior'], pri(hi), pri(riv), L.get('then', '')),
                                       (yb, 'now', hi['value'], riv['value'], hi['display'], riv['display'], L.get('now', ''))):
        order = [('hi', W * a / 100, a, chi, _name(hi), pa), ('riv', W * b / 100, b, BROWN, _name(riv), pb)]
        if order[1][1] > order[0][1]:
            order.reverse()
        x, seg, outside = x0, {}, []
        body += f'<rect {_m(when + "-all", "share", 100, "w")} x="{x0}" y="{y}" width="{W}" height="{bh}" fill="{TAN}"/>'
        for key, w, v, col, name, pct in order:
            body += f'<rect {_m(when + "-" + key, "share", v, "w")} x="{x:.2f}" y="{y}" width="{w:.2f}" height="{bh:.2f}" fill="{col}"/>'
            fn, fp = _fit(name, 42, w - 28), _fit(pct, 58, w - 28, 800, lo=40)
            if fn and fp:
                if when == 'now' or top_names:
                    out.append(_t(x + 22, y + 24, e(name), fn, color=_on(col)))
                out.append(_t(x + 20, y + bh - 86 + (58 - fp), e(pct), fp, color=_on(col), style='font-weight:800'))
            else:
                outside.append((x, f'{name} {pct}' if when == 'now' or top_names else pct, col))
            seg[key] = (x, x + w)
            x += w
        for k, (sx, txt, col) in enumerate(outside):   # narrow segments: named outside the strip, above or below
            fo = _fit(txt, 42, RIGHT - sx)
            yy = y - 24 - 42 * (k + 1) - 8 * k if when == 'then' else y + bh + 24 + 50 * k
            out.append(_t(sx, yy, e(txt), fo or 34))
        rx = x0 + W - x
        rest_c = x + rx / 2
        two = rest and when == 'then'
        fl = _fit(lab, 48, rx - 40, 700) or 34
        out.append(_t(rest_c, y + bh / 2 - (48 if two else 24), e(lab), fl, anchor='c', style='font-weight:700'))
        if two:
            out.append(_t(rest_c, y + bh / 2 + 10, e(rest), _fit(rest, 42, rx - 40) or 34, anchor='c'))
        segs.append(seg)
    top, bot = segs
    ytop, ybot = ya + bh, yb
    ym = (ytop + ybot) / 2

    def ribbon(k, col):
        (a0, a1), (b0, b1) = top[k], bot[k]
        return (f'<path d="M{a0:.2f},{ytop} L{a1:.2f},{ytop} C{a1:.2f},{ym:.2f} {b1:.2f},{ym:.2f} {b1:.2f},{ybot} '
                f'L{b0:.2f},{ybot} C{b0:.2f},{ym:.2f} {a0:.2f},{ym:.2f} {a0:.2f},{ytop} Z" fill="{col}"/>')
    body += ribbon('riv', BROWN) + ribbon('hi', chi)
    out.insert(0, _svg(body))
    return out


def _budget(s, n, e, c):
    """One square cut into upright columns, one per measure; each fills with the subject colour from the shared
    bottom edge up to its share (the rest stays ink). Sorted low to high, so the ink climbs as a staircase. Every fill
    starts at the same zero line: position on a common scale, so the shares compare exactly. The square is as large
    as the room left beside the hand note allows."""
    rows = sorted(s['rows'], key=lambda r: r['value'])
    if not 2 <= len(rows) <= 4 or not all(0 < r['value'] < 100 for r in rows):
        raise ValueError('unsupported: budget draws 2-4 shares between 0 and 100%')
    hl, cf, _ = _cols(n, 'pink')
    L, H = n.get('labels', {}), n.get('hand', {})
    title, _, tb = _title(e, n, 96, top=128)
    nc, g = len(rows), 10
    htxt = H.get('text') if H.get('at') == 'half' else None
    side = 1200 - 2 * (M + (_hand_w(htxt, 56, 6) + 44 if htxt else 0))
    labs = [_wrap(L.get(r['label'], r['label']), 42, (min(880, side) - (nc - 1) * g) / nc - 44) for r in rows]
    cat_h = max(26 + 46 * (x.count('|') + 1) for x in labs)
    y1 = c['src_top'] - 85
    S = min(880, 10 * math.floor(side / 10), y1 - tb - 120)
    cw = (S - (nc - 1) * g) / nc
    pct_px = min(_fit(r['display'], 96, cw - 44, 800, lo=48) or 48 for r in rows)
    need = 22 + pct_px + 20 + cat_h          # a fill must hold its figure and its name
    below = min(S * r['value'] / 100 for r in rows) < cat_h + 30
    if below:                                # some fill is too low for its name: every name goes under the square
        y1 -= cat_h - 10
        S = min(S, y1 - tb - 120)
        cw = (S - (nc - 1) * g) / nc
    y0, x0 = y1 - S, (1200 - S) / 2
    yh = y1 - S / 2
    body, out = '', [title]
    who = L.get('who')
    rest = L.get('rest')
    rest_lines = rest.count('|') + 1 if rest else 0
    for i, r in enumerate(rows):
        x = x0 + i * (cw + g)
        h = S * r['value'] / 100
        body += (f'<rect {_m(r["label"] + "-all", "share", 100, "h")} x="{x:.2f}" y="{y0}" width="{cw:.2f}" height="{S}" fill="{INK}"/>'
                 f'<rect {_m(r["label"], "share", r["value"], "h")} x="{x:.2f}" y="{y1 - h:.2f}" width="{cw:.2f}" height="{h:.2f}" fill="{cf}"/>')
        nm = labs[i]
        if below:
            out.append(_lines(x + 4, y1 + 16, nm, 42, 46, INK, e=e))
        else:
            out.append(_lines(x + 24, y1 - 26 - 46 * (nm.count('|') + 1), nm, 42, 46, _on(cf), e=e))
        block = pct_px + (52 if who and i == nc - 1 else 0)
        inside = h >= (block + 42 if below else need + (52 if who and i == nc - 1 else 0))
        if inside:                           # the figure hangs just under the fill line
            ty, col = y1 - h + 22, _on(cf)
            if ty < yh + 5 and ty + block > yh - 5:
                ty = yh + 8                  # never under the half rule
        else:                                # a low fill: the figure stands on the fill line, in the ink
            ty, col = y1 - h - 18 - block, CREAM
            if ty < yh + 5 and ty + block > yh - 5:
                ty = yh - 8 - block
            if i == 0 and rest and ty < y0 + 24 + 46 * rest_lines + 12:
                raise ValueError('unsupported: the smallest share leaves no room for its figure')
        out.append(_t(x + 22, ty, e(r['display']), pct_px, color=col, style='font-weight:800'))
        if who and i == nc - 1:
            out.append(_t(x + 26, ty + pct_px + 4, e(who), 48, color=col))
    if rest:
        out.append(_lines(x0 + 24, y0 + 24, rest, 42, 46, _on(INK), e=e))
    if htxt:   # the half rule: a hand-drawn dashed line at 50% across the square, lettered on the left
        xa, xb = x0 - 20, x0 + S + 14
        body += (f'<path d="{_wob([(xa + k * (xb - xa) / 10, yh) for k in range(11)], 7, 1.6)}" fill="none" stroke="{INK}" '
                 f'stroke-width="5" stroke-dasharray="14 12" stroke-linecap="round"/>')
        out.append(_hand_text(xa - 8, yh - 40, e(htxt), 56, anchor='r', rot=-6, color=INK))
    out.insert(0, _svg(body))
    return out


def _days(s):
    """[(date label, count)] for every day of the series, and the hot (highlighted) day labels."""
    S = s.get('series')
    if not S or not S.get('counts'):
        raise ValueError('unsupported: strip needs a daily series')
    m = DATERE.search(S['start'])
    if not m:
        raise ValueError('unsupported: series start is not a date')
    d0 = dt.datetime.strptime(f'{m.group(1)} {m.group(2)} 2026', '%b %d %Y')   # a non-leap year: day arithmetic only
    day = lambda k: (lambda d: f'{d:%b} {d.day}')(d0 + dt.timedelta(days=k))
    days = [(day(k), v) for k, v in enumerate(S['counts'])]
    have = dict(days)
    hot = {}
    for r in s['rows']:
        if not r.get('highlight'):
            continue
        m = DATERE.search(r['label'])
        key = m and f'{m.group(1)} {int(m.group(2))}'
        if key not in have or have[key] <= 0:
            raise ValueError(f'unsupported: highlighted row {r["label"]!r} is not a day of the series with merges')
        hot[key] = (r['label'], r['display'])
    if not 1 <= len(hot) <= 4:
        raise ValueError('unsupported: strip labels 1-4 highlighted days')
    return days, hot


def _strip(s, n, e, c):
    """One strip whose length is the whole count, bent into five rows; each day is a segment as long as its count.
    Days with no merges have no length, so each is a short ink tick (zero length) just off the edge where it falls."""
    days, hot = _days(s)
    total = sum(v for _, v in days)
    H = n.get('hand', {})
    end_txt = (H.get('text') or s['series']['end']) if H.get('at') == 'end' else None
    hot = {k: f'{a} · {b}' for k, (a, b) in hot.items()}
    if _words(n['title'], end_txt, *hot.values()) > MAX_WORDS:   # over the word budget: the end tick stays unlettered,
        end_txt = None                                            # then the hot days keep their dates only
    if _words(n['title'], *hot.values()) > MAX_WORDS:
        hot = {k: v.split(' · ')[0] for k, v in hot.items()}
    hl, chot, _ = _cols(n, 'pink')
    title, _, tb = _title(e, n, 96, top=128)
    sw, rows = 96, 5
    rho = .75 * sw                           # turn radius: a half-bar of paper between rows
    y0 = tb + 126 + sw / 2
    xl, xr = M + rho + sw / 2, RIGHT - rho - sw / 2
    p = Path(M + .375 * sw, y0).line(xr, y0)  # the start sits in from the turns' outer edge, so it reads as an end
    y = y0
    for k in range(1, rows):
        right = k % 2 == 1
        p.arc(xr if right else xl, y + rho, rho, -math.pi / 2 if right else math.pi * 1.5, math.pi if right else -math.pi)
        y += 2 * rho
        p.line(xl if right else xr, y)
    u = p.length / total
    sep = min(12, u / 5)
    body, out, pos = '', [title], 0.0
    seps, notes, alt = '', '', 0
    nz = [(d, v) for d, v in days if v > 0]
    zeros, lead, cur = {}, 0, None   # empty days after each day with merges (lead: before the first)
    for d, v in days:
        if v > 0:
            cur = d
        elif cur is None:
            lead += 1
        else:
            zeros[cur] = zeros.get(cur, 0) + 1

    def ticks(z, at):   # zero-length ticks just off the upper edge, centred on the boundary, one per empty day
        t = ''
        for q in range(z):
            X, Y, TX, TY, NX, NY = p.frame(at + (q - (z - 1) / 2) * 9)
            a_, b_ = sw / 2 + 7, sw / 2 + 7 + 26
            t += (f'<line x1="{X + NX * a_:.2f}" y1="{Y + NY * a_:.2f}" x2="{X + NX * b_:.2f}" y2="{Y + NY * b_:.2f}" '
                  f'stroke="{INK}" stroke-width="4" stroke-linecap="round"/>')
        return t
    notes += ticks(lead, 0)
    for j, (day, v) in enumerate(nz):
        if day in hot:
            col = chot
        else:
            col, alt = (INK if alt % 2 == 0 else BROWN), alt + 1
        body += (f'<path {_m(day, "days", v, "len")} d="{p.d}" fill="none" stroke="{col}" stroke-width="{sw}" pathLength="{total}" '
                 f'stroke-dasharray="{v} {total + 1}" stroke-dashoffset="{-pos}"/>')
        if day in hot:   # the label sits on the longest straight run of the segment, fitted to it
            best = []
            for st in range(int(pos * u) + 40, int((pos + v) * u) - 40, 8):
                x, yy, k, i = p.at(st)
                if k == 'L':
                    best.append((st, x, yy, i))
            if not best:
                raise ValueError(f'unsupported: {day} has no straight run to carry its label')
            i0 = max({b[3] for b in best}, key=lambda i: sum(1 for b in best if b[3] == i))
            pick = [b for b in best if b[3] == i0]
            f = _fit(hot[day], 56, len(pick) * 8 + 40, 800, lo=36)
            if not f:
                raise ValueError(f'unsupported: {day} is too short to carry its label')
            st, x, yy, _ = pick[len(pick) // 2]
            out.append(_t(x, yy - f / 2 - 0, e(hot[day]), f, anchor='c', color=_on(chot), style='font-weight:800'))
        pos += v
        if pos < total:
            x, yy, tx, ty, nx, ny = p.frame(pos * u)
            h = sw / 2 + 1
            both_hot = day in hot and nz[j + 1][0] in hot
            col, wid = (CREAM, 16) if both_hot else (PAPER, sep)
            seps += (f'<line x1="{x - nx * h:.2f}" y1="{yy - ny * h:.2f}" x2="{x + nx * h:.2f}" y2="{yy + ny * h:.2f}" '
                     f'stroke="{col}" stroke-width="{wid}"/>')
            if both_hot:   # a tick that sticks out past both edges so the boundary of two hot days reads at feed size
                t = h + 22
                seps += (f'<line x1="{x - nx * t:.2f}" y1="{yy - ny * t:.2f}" x2="{x + nx * t:.2f}" y2="{yy + ny * t:.2f}" '
                         f'stroke="{INK}" stroke-width="5"/>'
                         f'<line x1="{x - nx * h:.2f}" y1="{yy - ny * h:.2f}" x2="{x + nx * h:.2f}" y2="{yy + ny * h:.2f}" '
                         f'stroke="{CREAM}" stroke-width="{wid - 4}"/>')
        notes += ticks(zeros.get(day, 0), pos * u)
    if H.get('at') == 'end':   # end tick and the last date: the strip stops here
        ex, ey, tx, ty, nx, ny = p.frame(p.length)
        t = sw / 2 + 20
        seps += (f'<line x1="{ex - nx * t:.2f}" y1="{ey - ny * t:.2f}" x2="{ex + nx * t:.2f}" y2="{ey + ny * t:.2f}" '
                 f'stroke="{INK}" stroke-width="6"/>')
        txt = end_txt
        if txt:
            hx = min(ex, RIGHT - _hand_w(txt, 60, 4) / 2 - 4)
            out.append(_hand_text(hx, ey + sw / 2 + 26, e(txt), 60, anchor='c', rot=-4))
    out.insert(0, _svg(body + seps + notes))
    return out


KINDS = {'spiral': _spiral, 'crook': _crook, 'fan': _fan, 'flip': _flip, 'budget': _budget, 'strip': _strip}


def design(s, ctx):
    e, f = ctx['esc'], ctx['fonts']
    n = s['dubois2']
    if n['kind'] not in KINDS:
        raise ValueError(f'unsupported: no dubois2 form {n["kind"]!r}')
    c = {'lane': ctx['lane'], 'src_top': _src_top(s)}
    body = KINDS[n['kind']](s, n, e, c)
    html = (f'<div class="meta" data-meta><span>{e(LANE.get(ctx["lane"], ctx["lane"]))}</span><span>Rahil Bhavan</span></div>'
            + ''.join(body) + f'<p class="src" style="text-align:{n.get("align", "center")}">{e(s["source"])}</p>')
    return {'css': _css(f), 'html': html, 'lines': n['title'].count('|') + 1}


# ---- registry: what each form can draw, and a data-only starting key for a new take (tools/cardpick.py) ----
def fits(s, kind):
    """None if the form can draw this spec's data, else the reason (fast: no render)."""
    rows = s.get('rows', [])
    pct = rows and all('%' in r.get('display', '') for r in rows)
    hi = [r for r in rows if r.get('highlight')]
    if kind not in FORMS:
        return f'no form {kind}'
    if kind == 'spiral':
        if len(rows) != 2 or min(r['value'] for r in rows) <= 0:
            return 'needs exactly two positive amounts'
        k = max(r['value'] for r in rows) / min(r['value'] for r in rows)
        return None if k <= 40 else f'{k:.0f}x apart; over 40x the stub vanishes'
    if kind == 'crook':
        if len(rows) != 2 or len(hi) != 1:
            return 'needs two rows, the later one highlighted'
        then = rows[0] if rows[1] is hi[0] else rows[1]
        if not 0 < then['value'] < hi[0]['value']:
            return 'the later amount must be larger than the earlier one'
        gain = _fmt_like(hi[0]['display'], hi[0]['value'] - then['value']).lstrip('+')
        said = ' '.join([s.get('headline', ''), s.get('hero', '')] + [d.get('show', '') for d in s.get('derived', [])])
        return None if gain.replace(',', '') in said.replace(',', '') else f'the gain {gain} is not in the headline, hero or derived'
    if kind == 'fan':
        if not 3 <= len(rows) <= 6 or len(hi) != 1 or min(r['value'] for r in rows) <= 0:
            return 'needs 3-6 positive amounts, one highlighted'
        return None
    if kind == 'flip':
        if len(rows) < 2 or len(hi) != 1 or not pct or any('prior' not in r for r in rows):
            return 'needs shares (%) with a prior on every row, one highlighted'
        if sum(r['value'] for r in rows) > 100.01 or sum(r['prior'] for r in rows) > 100.01:
            return 'shares add to more than 100%'
        return None
    if kind == 'budget':
        if not 2 <= len(rows) <= 4 or not pct or not all(0 < r['value'] < 100 for r in rows):
            return 'needs 2-4 shares between 0 and 100%'
        return None
    if kind == 'strip':
        S = s.get('series') or {}
        if not 7 <= len(S.get('counts', [])) <= 62:
            return 'needs a series of 7-62 daily counts'
        try:
            _days(s)
        except ValueError as x:
            return str(x).replace('unsupported: ', '')
        return None


def _draft_title(s, hl):
    """The headline with the hero number (or the subject's name) starred, broken into two balanced lines when it is
    too long for one."""
    t = s.get('headline', '').strip()
    hero = (s.get('hero') or '').lstrip('+')
    hi = next((r for r in s.get('rows', []) if r.get('highlight')), None)
    for word in [hero, hi and hi.get('short'), hi and hi.get('label')]:
        if word and word in t:
            t = t.replace(word, f'*{word}*', 1)
            break
    if _tw(t.replace('*', ''), 100, 700, .015) <= MEAS:
        return t
    words = t.split()
    best = min(range(1, len(words)), key=lambda k: max(_tw(' '.join(words[:k]), 1, 700), _tw(' '.join(words[k:]), 1, 700)))
    a, b = ' '.join(words[:best]), ' '.join(words[best:])
    if a.count('*') % 2:   # never split a starred phrase
        a, b = a + '*', '*' + b
    return f'{a}|{b}'


def draft(s, kind):
    """A starting system key from the data: kind, words and named choices only (every size is computed)."""
    if kind not in FORMS:
        raise ValueError(f'unsupported: no dubois2 form {kind!r}')
    lane, _, num = s.get('bank', 'btc-0').partition('-')
    pair = LANE_HL.get(lane, ('crimson', 'crimson'))
    hl = pair[int(re.sub(r'\D', '', num) or 0) % 2]
    k = {'kind': kind, 'title': _draft_title(s, hl), 'hl': hl}
    units = {d['show'] for d in s.get('derived', []) if d.get('unit')}
    when = DATERE.search(' '.join([s.get('dek', ''), s.get('source', '')]))
    if kind == 'spiral':
        k['align'] = 'left'
        if '1×' in units:
            k['one'] = '1×'
    elif kind == 'crook':
        k['labels'] = {'now': 'Whole bar,', **({'zero': '0'} if '0' in units else {})}
    elif kind == 'flip':
        k['labels'] = {'then': '30 days ago', 'now': when.group(0) if when else 'Now', 'rest': 'everyone else'}
    elif kind == 'budget':
        who = re.match(r"\s*([A-Z][\w.-]*)['’]s share", s.get('dek', ''))
        k['labels'] = {**({'who': who.group(1)} if who else {}), 'rest': 'Others'}
        k['hand'] = {'text': 'half', 'at': 'half'}
    elif kind == 'strip':
        k['hand'] = {'at': 'end'}
    return k
