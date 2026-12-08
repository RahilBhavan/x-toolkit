"""Munich-72 lane-card prototype for reconciling proceeds to a remainder.

Design owner: Rahil Design via Rahil's Munich-72 lane-card selection.
"""
from decimal import Decimal

from .munich2 import LANE, M, MEAS, RIGHT, _box, _css, _mark, _t, ink

MEASURED = True


def design(spec, ctx):
    rows = spec['rows']
    if not 3 <= len(rows) <= 4:
        raise ValueError('unsupported: the bridge needs opening, one or two uses, and closing rows')

    amounts = [Decimal(str(row['value'])) for row in rows]
    opening, *uses, closing = amounts
    if any(amount <= 0 for amount in amounts) or opening - sum(uses) != closing:
        raise ValueError('unsupported: opening minus uses must reconcile to a positive closing value')

    field, figure = '#efa43c', '#16275c'
    color = ink(field)
    context = '#715031'
    escape = ctx['esc']
    title = '<br>'.join(escape(line) for line in spec['munich_bridge']['title'])
    body = [
        '<div data-meta>'
        + _t(M, 56, escape(LANE[ctx['lane']]), 'meta')
        + _t(RIGHT, 56, 'Rahil Bhavan', 'meta', right=True)
        + '</div>',
        _t(M, 151, title, 'cap',
           'font-size:100px;line-height:1.02;font-weight:800;letter-spacing:-.04em'),
        _t(M, 411, 'Net proceeds and uses', 'lab', 'font-size:46px'),
    ]

    baseline, chart_height, gap = 1160, 600, 30
    width = (MEAS - gap * (len(rows) - 1)) / len(rows)
    balance = opening
    for index, (row, amount) in enumerate(zip(rows, amounts)):
        is_opening = index == 0
        is_closing = index == len(rows) - 1
        top = amount if is_opening or is_closing else balance
        bottom = 0 if is_opening or is_closing else balance - amount
        x = M + index * (width + gap)
        y = baseline - chart_height * float(top / opening)
        fill = figure if is_closing else context
        body.append(_box(x, y, width, chart_height * float(amount / opening), fill,
                         tag=_mark(f'bridge-{index}', 'usd-millions', amount, 'h')))
        body.append(_t(x + width / 2, y - 70, escape(row['display']), 'lab',
                       'font-size:50px;transform:translateX(-50%)'))
        label = '<br>'.join(escape(line) for line in row['short'].split('|'))
        body.append(_t(x + width / 2, baseline + 38, label, 'lab',
                       'font-size:43px;line-height:1.12;text-align:center;transform:translateX(-50%)'))
        if not is_closing:
            balance = opening if is_opening else bottom
            connector_y = baseline - chart_height * float(balance / opening)
            body.append(_box(x + width, connector_y - 2, gap, 4, figure))

    body.append(_box(M, baseline, MEAS, 4, figure))
    body.append(f'<p class="src" style="width:{MEAS}px;color:{color};font-size:42px">{escape(spec["source"])}</p>')
    opening_outline = f'[data-m="bridge-0"]{{background:transparent!important;outline:5px solid {context};outline-offset:-5px}}'
    return {'css': _css(ctx['fonts'], field) + opening_outline, 'html': ''.join(body), 'lines': 0}
