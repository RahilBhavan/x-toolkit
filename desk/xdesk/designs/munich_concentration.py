"""Daily activity and concentration in one Munich-72 card."""
from .munich2 import LANE, M, MEAS, RIGHT, _box, _css, _mark, _t, ink, series

MEASURED = True


def design(spec, ctx):
    counts, selected = series(spec)
    total = sum(counts)
    if len(counts) > 24 or min(counts) < 0 or not total or not 0 < len(selected) < len(counts):
        raise ValueError('unsupported: the concentration chart needs up to 24 days and a highlighted subset')
    chosen = sum(counts[i] for i in selected)
    field, accent, light = '#594383', '#43bd76', '#f5f2ea'
    quiet = '#d8cce8'
    outline = f'outline:4px solid {light};outline-offset:-4px'
    fg = ink(field)
    e = ctx['esc']
    y_zero, chart_height = 827, 350
    step = MEAS / len(counts)
    body = [
        '<div data-meta>' + _t(M, 55, e(LANE[ctx['lane']]), 'meta')
        + _t(RIGHT, 55, 'Rahil Bhavan', 'meta', right=True) + '</div>',
        _t(M, 117, str(chosen), 'big', 'font-size:245px'),
        _t(M + 258, 199, f'of {total} merges<br>on {len(selected)} days', 'cap',
           'font-size:70px;font-weight:750;line-height:1.02'),
        _t(RIGHT, 365, 'Merges/day', 'lab', 'font-size:48px', right=True),
        _box(M, y_zero, MEAS, 4, fg),
        _t(M, 850, e(spec['series']['start']), 'lab'),
    ]
    peak_window = spec.get('peak_window_label')
    if peak_window:
        last_pair = selected[-2:]
        if len(last_pair) != 2 or last_pair[1] - last_pair[0] != 1:
            raise ValueError('the dated peak window must refer to two consecutive highlighted days')
        center = M + sum(last_pair) * step / 2 + (step - 6) / 2
        body.append(_t(center, 850, e(peak_window), 'lab', 'transform:translateX(-50%)'))
    else:
        body.append(_t(RIGHT, 850, e(spec['series']['end']), 'lab', right=True))
    for day, count in enumerate(counts):
        x = M + day * step
        height = chart_height * count / max(counts)
        body.append(_box(x, y_zero + 4, 2, 9, fg))
        if count:
            mark = _mark(f'day-{day}', 'daily-merges', count, 'h')
            shape = _box(x, y_zero - height, step - 6, height,
                         accent if day in selected else quiet, tag=mark)
            if day in selected:
                shape = shape.replace(f'background:{accent}', f'background:{accent};{outline}')
            body.append(shape)
        if day in selected:
            body.append(_t(x + (step - 6)/2, y_zero - height - 54,
                           str(count), 'lab', 'transform:translateX(-50%)'))

    for name, label, part, whole, y in (
        ('days', 'Days', len(selected), len(counts), 910),
        ('merges', 'Merges', chosen, total, 1095),
    ):
        width = MEAS * part / whole
        body.extend([
            _t(M, y, label, 'cap', 'font-size:47px'),
            _t(RIGHT, y, f'{part}/{whole}', 'cap', 'font-size:49px', right=True),
            _box(M, y + 66, width, 76, accent,
                 tag=_mark(f'{name}-selected', name, part, 'w')).replace(
                     f'background:{accent}', f'background:{accent};{outline}'),
            _box(M + width, y + 66, MEAS - width, 76, quiet,
                 tag=_mark(f'{name}-other', name, whole - part, 'w')),
        ])
    body.append('<p class="src" style="font-size:44px">Source: GitHub · Oct 25–Nov 14, 2026 UTC</p>')
    return {'css': _css(ctx['fonts'], field), 'html': ''.join(body), 'lines': 2}
