"""Du Bois monthly Strategy net BTC additions versus block subsidy."""
from .dubois2 import CRIMSON, CRIMSON_T, GOLD, INK, LANE, M, MEAS, RIGHT, _css
from .munich2 import _box, _mark, _t

MEASURED = True


def design(spec, ctx):
    rows = spec['monthly']
    net = [row[1] for row in rows]
    mined = [row[2] for row in rows]
    split = spec['split_month_index']
    if not 1 <= split < len(rows) <= 12 or max(net) <= 0 or min(mined) <= 0:
        raise ValueError('monthly flows need two periods with positive mined totals and positive net additions in at least one month')
    totals = [(sum(net[a:b]), sum(mined[a:b])) for a, b in ((0, split), (split, len(rows)))]
    early, late = (f'{n / m:.1f}×' for n, m in totals)
    e = ctx['esc']
    early_label, late_label = (e(label) for label in spec['period_labels'])
    cutoff = e(spec['final_month_label'])
    early_total, late_total = (f'{n:,} / {m:,.0f}' for n, m in totals)
    baseline, height = 1176, 590
    scale = height / max(*net, *mined)
    if min(net) < 0:
        scale = min(scale, 40 / abs(min(net)))
    step = MEAS / len(rows)
    paired_key = spec.get('rotation_variant') == 'dubois_monthly'
    mined_x = M + 385 if paired_key else RIGHT
    strategy_x = M + 38 if paired_key else M
    body = [
        '<div class="meta"><span>' + ctx['esc'](LANE[ctx['lane']]) + '</span><span>Rahil Bhavan</span></div>',
        f'<h1 style="top:137px;font-size:88px;line-height:1.14">{early_label}: '
        f'<span style="color:{CRIMSON_T}">{early}</span> MINED BTC.<br>'
        f'{late_label}: <span style="color:{CRIMSON_T}">{late}</span></h1>',
        _t(strategy_x, 360, 'Strategy net', 'l', 'font-size:44px;color:#9a1830'),
        _t(mined_x, 360, 'Mined', 'l', 'font-size:44px', right=not paired_key),
        _box(mined_x - (38 if paired_key else 160), 369, 26, 26, GOLD, tag=' class="mined-key"'),
        _t(M, 448, early_total, 'l', 'font-size:54px'),
        _t(M + step * split + 30, 448, late_total, 'l', 'font-size:54px'),
        _box(M, 522, step*split-12, 3, INK),
        _box(M+step*split+6, 522, step*(len(rows)-split)-6, 3, INK),
        _box(M, baseline, MEAS, 4, INK),
    ]
    if paired_key:
        body.append(_box(M, 369, 26, 26, CRIMSON))
        # Repeat the split above in the chart so the period totals map to the bars.
        split_x = M + split * step - 7
        body.append(_box(split_x, 550, 2, baseline - 550, '#907c65'))
    for index,(month, amount, subsidy) in enumerate(rows):
        x = M + index * step
        body.extend([
            _box(x + 5, baseline - max(amount,0)*scale, 37, abs(amount)*scale, CRIMSON,
                 tag=_mark(f'net-{index}', 'btc', abs(amount), 'h')),
            _box(x + 45, baseline - subsidy*scale, 37, subsidy*scale, GOLD,
                 tag=_mark(f'mined-{index}', 'btc', subsidy, 'h')),
        ])
        if index in (0, split - 1, split, len(rows) - 1):
            body.append(_t(x + (26 if index == len(rows) - 1 else 44), 1262, cutoff if index == len(rows) - 1 else e(month), 'l', 'font-size:36px;transform:translateX(-50%)'))
        if amount < 0:
            body.append(_t(x + 22, baseline+abs(amount)*scale+10, f'{amount:,}'.replace('-','−'),
                           'l', 'font-size:36px;color:#9a1830;transform:translateX(-50%)'))
    body.append(f'<p class="src" style="font-size:38px">{e(spec["source"])}</p>')
    outlines = f'[data-m^="mined-"],.mined-key{{outline:4px solid {INK};outline-offset:-4px}}'
    return {'css': _css(ctx['fonts']) + outlines, 'html': ''.join(body), 'lines': 2}
