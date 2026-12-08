"""Shared HTML, CSS and SVG figure markup for the Rahil design renderer."""
import base64
import html
import json

from render_brief import BUNDLE


def css():
    tokens = json.loads((BUNDLE / "assets/tokens.json").read_text())
    declarations = []
    for group, entries in tokens.items():
        for key, entry in entries.items():
            value = entry["$value"]
            if entry["$type"] == "dimension":
                value = f'{value["value"]}{value["unit"]}'
            elif entry["$type"] == "fontFamily":
                value = ",".join(f"'{name}'" if " " in name else name for name in value)
            elif entry["$type"] == "typography":
                parts = (("size", "fontSize"), ("weight", "fontWeight"), ("line", "lineHeight"), ("tracking", "letterSpacing"))
                declarations.extend(f"--{group}-{key}-{short}:{value[field]}" for short, field in parts if field in value)
                continue
            declarations.append(f"--{group}-{key}:{value}")
    fonts = []
    b64 = lambda name: base64.b64encode((BUNDLE / f"assets/fonts/{name}").read_bytes()).decode()
    for family, weight, name in (("Rahil Plex", 400, "IBMPlexSans-Regular.ttf"), ("Rahil Plex", 600, "IBMPlexSans-SemiBold.ttf"), ("Rahil Mono", 400, "IBMPlexMono-Regular.ttf")):
        fonts.append(f"@font-face{{font-family:'{family}';font-weight:{weight};font-style:normal;"
                     f"font-display:block;src:url(data:font/ttf;base64,{b64(name)}) format('truetype')}}")
    # Archivo is one variable file: weight and width are axes, so the descriptors give the ranges. The italic file
    # (exhibit callouts) is not embedded in explainers, which never set italic display text.
    fonts.append(f"@font-face{{font-family:'Rahil Display';font-weight:100 900;font-stretch:62% 125%;font-style:normal;"
                 f"font-display:block;src:url(data:font/ttf;base64,{b64('Archivo-VF.ttf')}) format('truetype')}}")
    return ":root{" + ";".join(declarations) + "}" + "".join(fonts) + (BUNDLE / "assets/components.css").read_text()


def esc(value):
    return html.escape(str(value), quote=True)


def font_licenses():
    return "\n\n".join((BUNDLE / f"assets/fonts/{name}").read_text() for name in ("LICENSE.txt", "OFL-Archivo.txt", "OFL-IBMPlexMono.txt"))


def document(title, body, extra_css="", body_class="", script=""):
    # Font license is embedded as well as copied to export directories.
    license_text = font_licenses().replace("--", "—")
    return (f'<!doctype html><html lang="en"><head><meta charset="utf-8">'
            f'<meta name="viewport" content="width=device-width, initial-scale=1">'
            f'<title>{esc(title)}</title><style>{css()}{extra_css}</style>'
            f'<!-- Embedded IBM Plex Sans, Archivo and IBM Plex Mono licenses:\n{license_text}\n--></head>'
            f'<body class="{esc(body_class)}">{body}{script}</body></html>')


def svg_text(x, y, value, size=24, cls=""):
    return f'<text x="{x}" y="{y}" font-size="{size}" class="{cls}">{esc(value)}</text>'


def wrap_label(value, width=19):
    words = value.split()
    lines, line = [], ""
    for word in words:
        if line and len(line + " " + word) > width:
            lines.append(line)
            line = word
        else:
            line = (line + " " + word).strip()
    return lines + [line]


def label(x, y, value, size=24, width=19):
    return "".join(svg_text(x, y + i * (size + 7), part, size) for i, part in enumerate(wrap_label(value, width)))


def fmt(value):
    return f"{value:,.3g}"


def compact_draw(card):
    data = card["diagram"]
    marks = []
    if data["type"] == "flow":
        height = len(data["nodes"]) * 160 - 20
        for i, node in enumerate(data["nodes"]):
            y = i * 160
            marks.append(f'<g data-stage="{i}"><rect class="{"emphasis" if i == len(data["nodes"])-1 else "box"}" x="10" y="{y+10}" width="380" height="100" rx="12"/>'
                         + label(30, y + 55, node, 27, 24) + '</g>')
            if i < len(data["nodes"]) - 1:
                marks.append(f'<g data-stage="{i+1}"><path class="line" d="M 200 {y+116} V {y+156} m -7 -9 l 7 9 l 7 -9"/>'
                             + svg_text(225, y + 143, data["labels"][i], 20) + '</g>')
    elif data["type"] == "ratio":
        height = 550
        for i, side in enumerate(("before", "after")):
            y = i * 275
            entry = data[side]
            marks.append(f'<g data-stage="{i}"><rect class="{"box" if i == 0 else "emphasis"}" x="10" y="{y+10}" width="380" height="250" rx="12"/>'
                         + svg_text(34, y + 55, side.title(), 26)
                         + svg_text(34, y + 112, f'{fmt(entry["assets"])} ÷ {fmt(entry["shares"])}', 40)
                         + svg_text(34, y + 178, f'{fmt(entry["assets"]/entry["shares"])} per share', 38)
                         + svg_text(34, y + 225, data["unit"], 24, "muted") + '</g>')
    elif data["type"] == "comparison":
        height = 580
        for i, side in enumerate(("left", "right")):
            y = i * 290
            entry = data[side]
            marks.append(f'<g data-stage="{i}"><rect class="{"box" if i == 0 else "emphasis"}" x="10" y="{y+10}" width="380" height="275" rx="12"/>'
                         + label(34, y + 60, entry["title"], 28, 22)
                         + ''.join(label(34, y + 130 + j * 46, v, 24, 25) for j, v in enumerate(entry["lines"])) + '</g>')
    else:
        values = data["values"]
        height = len(values) * 95 + 45
        maximum = max(v["value"] for v in values) or 1
        marks.append(svg_text(10, 28, data["unit"], 23, "muted"))
        for i, entry in enumerate(values):
            y = 65 + i * 95
            marks.append(f'<g data-stage="{i}">' + svg_text(10, y, entry["label"], 24)
                         + svg_text(335, y, fmt(entry["value"]), 24)
                         + f'<rect class="bar" x="10" y="{y+20}" width="{350*entry["value"]/maximum}" height="20" rx="4"/></g>')
    return (f'<svg class="diagram compact" viewBox="0 0 400 {height}" role="img" '
            f'aria-label="{esc(card["alt"])}">' + ''.join(marks) + '</svg>')


def draw(card):
    data = card["diagram"]
    kind = data["type"]
    marks = []
    height = 260
    if kind == "none":
        return ""
    if kind == "flow":
        nodes = data["nodes"]
        step = 760 / len(nodes)
        box = step - 40
        for i, node in enumerate(nodes):
            x = 20 + i * step
            marks.append(f'<g data-stage="{i}"><rect class="{"emphasis" if i == len(nodes)-1 else "box"}" x="{x}" y="70" width="{box}" height="120" rx="12"/>'
                         + label(x + 18, 115, node, 25, max(9, int(box / 14))) + '</g>')
            if i < len(nodes) - 1:
                start, end = x + box + 6, x + step - 6
                marks.append(f'<g data-stage="{i+1}"><path class="line" d="M {start} 135 H {end} m -9 -7 l 9 7 l -9 7"/>'
                             + label(x + box - 15, 38, data["labels"][i], 20, 16) + '</g>')
    elif kind == "ratio":
        for i, side in enumerate(("before", "after")):
            x = 20 + i * 390
            entry = data[side]
            ratio = entry["assets"] / entry["shares"]
            marks.append(f'<g data-stage="{i}"><rect class="{"box" if i == 0 else "emphasis"}" x="{x}" y="10" width="360" height="235" rx="12"/>'
                         + svg_text(x + 24, 52, side.title(), 24)
                         + svg_text(x + 24, 108, f'{fmt(entry["assets"])} ÷ {fmt(entry["shares"])}', 38)
                         + svg_text(x + 24, 170, f'{fmt(ratio)} per share', 36)
                         + svg_text(x + 24, 215, data["unit"], 22, "muted") + '</g>')
    elif kind == "comparison":
        for i, side in enumerate(("left", "right")):
            x = 20 + i * 390
            entry = data[side]
            marks.append(f'<g data-stage="{i}"><rect class="{"box" if i == 0 else "emphasis"}" x="{x}" y="10" width="360" height="240" rx="12"/>'
                         + label(x + 24, 58, entry["title"], 28, 21)
                         + ''.join(label(x + 24, 118 + j * 45, v, 23, 25) for j, v in enumerate(entry["lines"])) + '</g>')
    elif kind == "bars":
        height = 350
        values = data["values"]
        maximum = max(v["value"] for v in values) or 1
        marks.append(svg_text(20, 30, data["unit"], 22, "muted"))
        marks.append('<path class="line" d="M 70 65 V 270 H 770"/>')
        marks.append(svg_text(35, 278, "0", 20))
        step = 680 / len(values)
        for i, entry in enumerate(values):
            x = 90 + i * step
            bar_height = 160 * entry["value"] / maximum
            marks.append(f'<g data-stage="{i}"><rect class="bar" x="{x}" y="{270-bar_height}" width="{step*.55}" height="{bar_height}" rx="4"/>'
                         + svg_text(x, 250-bar_height, fmt(entry["value"]), 26)
                         + label(x, 310, entry["label"], 23, max(10, int(step / 13))) + '</g>')
    return (f'<svg class="diagram wide" viewBox="0 0 800 {height}" role="img" '
            f'aria-label="{esc(card["alt"])}">' + ''.join(marks) + '</svg>') + compact_draw(card)
