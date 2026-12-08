"""Du Bois lane-card prototype for signed changes in market share.

Design owner: Rahil Design via Rahil's Du Bois lane-card selection.
"""
from decimal import Decimal

from .dubois2 import BLUE, BROWN, INK, LANE, M, MEAS, RIGHT, _css, _fit
from .munich2 import _box, _mark, _t

MEASURED = True


def design(spec, ctx):
    rows = spec['rows']
    if not 2 <= len(rows) <= 4 or any(
        'prior' not in row or not 0 <= row['prior'] <= 100 or not 0 <= row['value'] <= 100
        for row in rows
    ):
        raise ValueError('unsupported: signed share changes need two to four valid endpoint pairs')
    changes = [(row, Decimal(str(row['value'])) - Decimal(str(row['prior']))) for row in rows]
    maximum = max(abs(delta) for _, delta in changes)
    if not maximum:
        raise ValueError('unsupported: a signed-change chart needs at least one nonzero movement')

    escape = ctx['esc']
    words = spec['dubois_delta']
    title = '<br>'.join(escape(line) for line in words['title'])
    headline_size = _fit('|'.join(words['title']), 157, MEAS, wt=800)
    zero, first_bar_y = M + MEAS * .61, 647
    stride = 170 if len(rows) == 4 else 205
    body = [
        f'<div class="meta"><span>{escape(LANE[ctx["lane"]])}</span><span>Rahil Bhavan</span></div>',
        f'<h1 style="top:142px;font-size:{headline_size}px;font-weight:800;color:{BLUE}">{title}</h1>',
        _t(M, 483, '30-day change (pp)', 'l',
           'font-size:54px;'),
        _box(zero - 2, first_bar_y - 33, 4, (len(rows) - 1) * stride + 133, INK),
    ]

    for index, (row, delta) in enumerate(sorted(changes, key=lambda item: -item[1])):
        color = BLUE if row.get('highlight') else INK
        fill = BLUE if row.get('highlight') else BROWN
        y = first_bar_y + index * stride
        endpoints = f'{row["prior"]:.2f}%→{row["value"]:.2f}%'
        amount = f'{delta:+.2f}'.replace('-', '−') if delta else '0.00'
        width = (MEAS * .39 - 172) * float(abs(delta) / maximum)
        body.extend([
            _t(M, y - 62, escape(row['short']), 'l', f'font-size:50px;color:{color}'),
            _t(M, y, endpoints, 'l', 'font-size:42px;letter-spacing:.025em;'),
            _t(zero + width + 13 if delta >= 0 else zero - width - 13, y + 12,
               amount, 'l', f'font-size:45px;color:{color}', right=delta < 0),
        ])
        if width:
            body.append(_box(zero if delta > 0 else zero - width, y, width, 77, fill,
                             tag=_mark(f'change-{index}', 'absolute-point-change', abs(delta), 'w')))

    body.append(_t(zero, first_bar_y + stride * (len(rows) - 1) + 112, '0', 'l',
                   'font-size:42px;transform:translateX(-50%)'))
    body.append(f'<p class="src" style="font-size:43px">{escape(words.get("source", spec["source"]))}</p>')
    colors = {'#E3D3B8': '#e2cfb9', INK: '#221712', BLUE: '#354693', BROWN: '#74523c'}
    css, html = _css(ctx['fonts']), ''.join(body)
    for original, selected in colors.items():
        css = css.replace(original, selected)
        html = html.replace(original, selected)
    return {'css': css, 'html': html, 'lines': len(words['title'])}
