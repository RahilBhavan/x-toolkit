"""Signage: each lane card reads like a 1976 NASA / Vignelli transit sign seen from across a room.

design-owner: X desk lane cards, Rahil's Nov 25, 2026 override of Proofline for these cards.
design-owner: rahil-design because Rahil overrode Proofline per lane for these cards on Nov 25, 2026 (voice and provenance rules still apply).
design-lint: allow approved lane override

System (identical on every lane, as one agency across many centres):
  field  = a light warm neutral wall (#CFCBC2: 1.62:1 against a white feed, 13:1 against a black one), so the card
           keeps an edge in both feeds; no all-black or all-white field.
  bands  = black sign plates with white Inter Medium; their lengths are the data (zero at the left margin, one scale
           per card). Red (#E03C31) marks the one thing that matters and only ever sits on the light field or white.
  numeral= one element at cover scale (black on the field); everything else is small and hangs from the grid.
  lane   = a signage index in the black header plate, like a line or room number: 01 Bitcoin treasuries,
           02 Tokenized Treasuries, 03 AI engineering. Same look everywhere; only the index changes.
  arrows = data only: up/down for a share that rose or fell, right for from-to.
Grid: 72 px margins, 6 columns of 156 px with 24 px gutters on a 1056 px measure. Inter, two weights (300, 500).
Spec keys read: rows, source, nasa_sign.{kind, pre, big, big_px, post, lead, then, priors, rest, gap_label}.
"""

FIELD, INK, PAPER, RED = '#CFCBC2', '#111111', '#FFFFFF', '#E03C31'  # design-lint: allow approved lane override
M, MEAS = 72, 1056
LANE = {'btc': ('01', 'Bitcoin treasuries'), 'rwa': ('02', 'Tokenized Treasuries'), 'ai': ('03', 'AI engineering')}


def _css(f):
    return f"""@font-face{{font-family:Inter;src:url('file://{f}/Inter-VF.ttf');font-weight:100 900}}
.card{{background:{FIELD};color:{INK};font-family:Inter;font-variant-numeric:lining-nums tabular-nums;font-feature-settings:'tnum','ss01'}}
.a{{position:absolute;white-space:nowrap}}
.plate{{position:absolute;left:0;width:1200px;top:72px;height:120px;background:{INK};color:{PAPER}}}
.idx{{position:absolute;left:{M}px;top:24px;font:500 72px/1 Inter;letter-spacing:-.03em}}
.ln{{position:absolute;left:{M + 156 + 24}px;top:46px;font:500 40px/1 Inter}}
.by{{position:absolute;right:{M}px;top:49px;font:300 34px/1 Inter}}
.tick{{position:absolute;left:{M + 156}px;top:24px;width:4px;height:72px;background:{PAPER}}}
.src{{position:absolute;left:{M}px;width:{MEAS}px;bottom:64px;font:300 34px/1.2 Inter;letter-spacing:-.012em;white-space:normal;text-wrap:balance}}
.big{{font-weight:500;letter-spacing:-.055em;line-height:.8}}
.cap{{font:500 52px/1.12 Inter;letter-spacing:-.01em}}
.b{{position:absolute;display:flex;align-items:center;justify-content:space-between;padding:0 28px;color:{PAPER}}}
.b p{{font:500 52px/1 Inter;white-space:nowrap}}
.b .l{{font-weight:300}}
.k{{font:300 40px/1 Inter}}"""


def _band(x, y, w, h, red=False, left='', right='', lw=500, rw=500):
    l = f'<p class="{"l" if lw == 300 else ""}">{left}</p>' if left else '<span></span>'
    r = f'<p class="{"l" if rw == 300 else ""}">{right}</p>' if right else ''
    return (f'<div class="b" style="left:{x:.1f}px;top:{y:.1f}px;width:{w:.1f}px;height:{h}px;'
            f'background:{RED if red else INK}">{l}{r}</div>')


def _rect(x, y, w, h, c):
    return f'<div style="position:absolute;left:{x:.1f}px;top:{y:.1f}px;width:{w:.1f}px;height:{h:.1f}px;background:{c}"></div>'


def _t(x, y, text, cls='', style='', right=False):
    pos = f'right:{1200 - x}px' if right else f'left:{x}px'
    return f'<p class="a {cls}" style="{pos};top:{y}px;{style}">{text}</p>'


def _big(y, n, e, x=M, color=INK, tag='p'):
    """Giant line whose measured text box (Inter ascent .969 + descent .242 at line-height .8) starts at y.
    Returns (html, box_bottom, baseline)."""
    P = n.get('big_px', 560)
    t = y + .205 * P
    html = f'<{tag} class="a big" style="left:{x}px;top:{t:.0f}px;font-size:{P}px;color:{color}">{e(n["big"])}</{tag}>'
    return html, t + 1.005 * P, t + .764 * P


def _pair(s, n, e):
    """Two amounts, two plates, one scale: the larger plate spans the measure. Red = the larger (the point)."""
    a, b = s['rows'][:2]
    big, end, base = _big(318, n, e, tag='h1')
    out = [_t(M, 252, e(n['pre']), 'cap'), big,
           f'<p class="a cap" style="left:{M + 4 * 180}px;width:336px;bottom:{1500 - base + 4:.0f}px;white-space:normal">{e(n["post"])}</p>']
    top, h, gap = end + 40, 120, 20
    for i, r in enumerate((a, b)):
        w = MEAS * r['value'] / a['value']
        y = top + i * (h + gap)
        if w > 600:
            out.append(_band(M, y, w, h, r.get('highlight'), e(r['short']), e(r['display']), 300))
        else:
            out.append(_band(M, y, w, h, r.get('highlight'), right=e(r['display'])))
            out.append(_t(M + w + 28, y + 40, e(r['short']), '', 'font:300 52px/1 Inter'))
    return out


def _fromto(s, n, e):
    """Then and now: two plates on one zero-based scale; the added part of 'now' is the red segment."""
    a, b = s['rows'][:2]
    big, end, _ = _big(300, n, e, color=RED, tag='h1')
    out = [big, _t(M, end + 4, e(n['post']), 'cap')]
    top, h, gap, cut = 840, 150, 40, 12
    wa = MEAS * a['value'] / b['value']
    out.append(_band(M, top, wa, h, False, e(a['display']), e(a['short']), 500, 300))
    y = top + h + gap
    out.append(_band(M, y, wa, h, False, e(b['display']), e(b['short']), 500, 300))
    out.append(_rect(M + wa + cut, y, MEAS - wa - cut, h, RED))
    return out


def _board(s, n, e):
    """A directory board: one plate per entry in rank order, length = value; red = the entry the card is about.
    With nasa_sign.priors, an up/down arrow says which way each share moved and a right column gives the prior."""
    rows = s['rows'][:4]
    pri = n.get('priors')
    lead = n.get('lead')
    out = []
    if lead:
        out.append(_t(M, 252, e(lead), 'cap'))
    big, end, _ = _big(318 if lead else 252, n, e, tag='h1')
    out.append(big)
    if n.get('post'):
        out.append(_t(M, end + 4, e(n['post']), 'cap'))
    span = 760 if pri else MEAS
    scale = max(r['value'] for r in rows)
    h, gap = (150, 26) if pri else (128, 24)
    top = 1336 - len(rows) * h - (len(rows) - 1) * gap
    if pri:
        out.append(_t(1200 - M, top - 62, e(n['then']), 'k', right=True))
    for i, r in enumerate(rows):
        y = top + i * (h + gap)
        w = span * r['value'] / scale
        name = e(r.get('short') or r['label'])
        if pri:
            p = pri[r.get('short') or r['label']]
            arrow = '&#8593;' if r['value'] > p else '&#8595;'
            out.append(f'<div class="b" style="left:{M}px;top:{y}px;width:{w:.1f}px;height:{h}px;flex-direction:column;'
                       f'align-items:flex-start;justify-content:center;gap:12px;background:{RED if r.get("highlight") else INK}">'
                       f'<p>{arrow}&#8202;{name}</p><p class="l">{e(r["display"])}</p></div>')
            out.append(_t(1200 - M, y + h / 2 - 22, e(f'{p:.2f}%'), '', 'font:300 44px/1 Inter', right=True))
        else:
            out.append(_band(M, y, w, h, r.get('highlight'), e(n.get('names', {}).get(r['label'], r['label'])),
                             e(r['display']), 300))
    return out


def _share(s, n, e):
    """Shares of a whole: white plate = 100%, black (red for the point) = the share. Red sits on white."""
    rows = s['rows'][:3]
    big, end, _ = _big(252, n, e, tag='h1')
    out = [big, _t(M, end + 4, e(n['post']), 'cap')]
    h, gap = 128, 24
    top = 1336 - len(rows) * h - (len(rows) - 1) * gap
    for i, r in enumerate(rows):
        y = top + i * (h + gap)
        out.append(_rect(M, y, MEAS, h, PAPER))
        out.append(_band(M, y, MEAS * r['value'] / 100, h, r.get('highlight'), e(r['label']), e(r['display']), 300))
    return out


def _split(s, n, e):
    """One whole as one plate cut into its parts, widths true to count; the parts that matter in red."""
    rows = s['rows']
    tot = sum(r['value'] for r in rows)
    gap = 12
    unit = (MEAS - gap * (len(rows) - 1)) / tot
    big, end, base = _big(252, n, e, tag='h1')
    out = [big, f'<p class="a cap" style="left:{M + 4 * 180}px;width:336px;bottom:{1500 - base + 4:.0f}px;white-space:normal">'
           f'{e(n["post"])}</p>']
    x, y, h = M, end + 80, 220
    for r in rows:
        w = r['value'] * unit
        out.append(f'<div class="b" style="left:{x:.1f}px;top:{y}px;width:{w:.1f}px;height:{h}px;align-items:flex-end;'
                   f'padding:0 0 24px 22px;background:{RED if r.get("highlight") else INK}"><p>{e(r["display"])}</p></div>')
        lab = r['label'] if r.get('highlight') else n.get('rest', r['label'])
        out.append(_t(round(x), y + h + 26, e(lab), 'k', 'font-size:40px'))
        x += w + gap
    if n.get('span'):
        out.append(_t(M, y - 70, e(n['span']), 'k'))
    return out


KINDS = {'pair': _pair, 'fromto': _fromto, 'board': _board, 'share': _share, 'split': _split}


def design(s, ctx):
    e, f = ctx['esc'], ctx['fonts']
    n = s.get('nasa_sign', {})
    idx, name = LANE.get(ctx['lane'], ('00', ctx['lane']))
    body = KINDS[n['kind']](s, n, e)
    html = (f'<div class="plate" data-meta><p class="idx">{idx}</p><div class="tick"></div><p class="ln">{e(name)}</p>'
            f'<p class="by">Rahil Bhavan</p></div>' + ''.join(body) + f'<p class="src">{e(s["source"])}</p>')
    return {'css': _css(f), 'html': html, 'lines': 1}
