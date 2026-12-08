"""Phone-first, two-column social comparison within Rahil's owning tokens.

The caller owns facts, source dates and export/review state. Nothing is clipped,
shrunk or silently truncated to fit: measure the exact HTML after font loading.
"""
import base64
import html


def text(value):
    return html.escape(value).replace('\n', '<br>')


def value_markup(row):
    value, highlight = row['value'], row.get('highlight')
    if not highlight:
        return text(value)
    if highlight not in value:
        raise ValueError('Highlighted text must occur in the displayed value.')
    before, _, after = value.partition(highlight)
    return text(before) + '<span class="focus">' + text(highlight) + '</span>' + text(after)


def card_html(card, tokens, fonts):
    colors = {name: entry['$value'] for name, entry in tokens['color'].items()}
    archivo = base64.b64encode((fonts / 'Archivo-VF.ttf').read_bytes()).decode()
    plex = base64.b64encode((fonts / 'IBMPlexSans-Regular.ttf').read_bytes()).decode()
    label_width = card.get('label_width', 55)
    rows = ''.join('<tr><th scope="row">' + text(row['label']) + '</th><td>' +
                   value_markup(row) + '</td></tr>' for row in card['rows'])
    css = f"""
@font-face{{font-family:'Rahil Display';font-weight:100 900;font-stretch:62% 125%;src:url(data:font/ttf;base64,{archivo})}}
@font-face{{font-family:'Rahil Plex';src:url(data:font/ttf;base64,{plex})}}
*{{box-sizing:border-box}}html,body{{margin:0}}
body{{width:390px;height:390px;background:{colors['canvas']};color:{colors['ink']};font-family:'Rahil Plex'}}
article{{width:390px;height:390px;padding:20px;display:grid;grid-template-rows:auto minmax(0,1fr) auto;gap:18px}}
h1{{font:800 48px/1.04 'Rahil Display';font-stretch:62%;margin:0;text-transform:uppercase}}
.figure{{background:{colors['figure-surface']};color:{colors['figure-ink']};padding:14px;display:flex;flex-direction:column;justify-content:center;gap:10px}}
.context{{font-size:22px;line-height:1.15;margin:0;color:{colors['figure-secondary']}}}
table{{width:100%;table-layout:fixed;border-collapse:collapse;font-size:22px;line-height:1.15;font-variant-numeric:tabular-nums}}
th,td{{padding:4px 0;vertical-align:middle;font-weight:400}}
th{{width:{label_width}%;text-align:left;padding-right:22px;overflow-wrap:normal}}
td{{text-align:right;white-space:nowrap}}
.focus{{display:inline-block;background:{colors['accent']};color:{colors['figure-ink']};outline:1px solid {colors['figure-ink']};padding:1px 5px}}
.source{{font-size:22px;line-height:1.15;color:{colors['secondary']};margin:0}}
"""
    body = ('<article><h1>' + text(card['title']) + '</h1><section class="figure" aria-label="' +
            html.escape(card['context'], quote=True) + '"><p class="context">' +
            text(card['context']) + '</p><table>' + rows + '</table></section><p class="source">' +
            text(card['source']) + '</p></article>')
    return '<!doctype html><html lang="en"><head><meta charset="utf-8"><style>' + css + '</style></head><body>' + body + '</body></html>'
