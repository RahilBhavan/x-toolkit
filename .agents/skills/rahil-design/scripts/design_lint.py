"""Lint rules for rahil-design: reject any colour, font, radius or tiny type that is not a token.

Covers CSS/SVG/HTML, Python (matplotlib-style) and JS. Used by `design_check.py lint`. Lint is the fast early
warning; `pixel_audit.py` on the rendered file is the guarantee for colour, because source text has endless spellings.
`transparent` and `currentColor` are allowed: they inherit a colour that is itself linted. System colours are allowed
only on lines inside a forced-colors block. A deliberate exception needs `design-lint: allow <three-word reason>` on a
line under 300 characters.
"""
import re
from pathlib import Path

NAMED = set("""aliceblue antiquewhite aqua aquamarine azure beige bisque black blanchedalmond blue blueviolet brown
burlywood cadetblue chartreuse chocolate coral cornflowerblue cornsilk crimson cyan darkblue darkcyan darkgoldenrod
darkgray darkgreen darkgrey darkkhaki darkmagenta darkolivegreen darkorange darkorchid darkred darksalmon
darkseagreen darkslateblue darkslategray darkslategrey darkturquoise darkviolet deeppink deepskyblue dimgray dimgrey
dodgerblue firebrick floralwhite forestgreen fuchsia gainsboro ghostwhite gold goldenrod gray green greenyellow grey
honeydew hotpink indianred indigo ivory khaki lavender lavenderblush lawngreen lemonchiffon lightblue lightcoral
lightcyan lightgoldenrodyellow lightgray lightgreen lightgrey lightpink lightsalmon lightseagreen lightskyblue
lightslategray lightslategrey lightsteelblue lightyellow lime limegreen linen magenta maroon mediumaquamarine
mediumblue mediumorchid mediumpurple mediumseagreen mediumslateblue mediumspringgreen mediumturquoise
mediumvioletred midnightblue mintcream mistyrose moccasin navajowhite navy oldlace olive olivedrab orange orangered
orchid palegoldenrod palegreen paleturquoise palevioletred papayawhip peachpuff peru pink plum powderblue purple
rebeccapurple red rosybrown royalblue saddlebrown salmon sandybrown seagreen seashell sienna silver skyblue
slateblue slategray slategrey snow springgreen steelblue tan teal thistle tomato turquoise violet wheat white
whitesmoke yellow yellowgreen""".split())
SYSTEM_COLORS = set("""canvas canvastext linktext visitedtext activetext buttonface buttontext buttonborder field
fieldtext highlight highlighttext selecteditem selecteditemtext mark marktext graytext accentcolor
accentcolortext""".split())
SYSTEM_FONTS = {"caption", "icon", "menu", "message-box", "small-caption", "status-bar"}
GENERIC_FONTS = {"sans-serif", "monospace", "inherit"}
MARK = "design-lint" + ": allow"
HEX = re.compile(r"(?<![\w&])#([0-9a-fA-F]{8}|[0-9a-fA-F]{6}|[0-9a-fA-F]{4}|[0-9a-fA-F]{3})\b")
FUNC = re.compile(r"(?i)(?<![\w-])(?:rgba?|hsla?|hwb|lab|lch|oklab|oklch|color|color-mix|light-dark|device-cmyk)\(")
PAINT = r"[a-z-]*(?:color|background|fill|stroke|border|outline|shadow|decoration|rule|caret|accent|emphasis)[a-z-]*"
CSS_DECL = re.compile(r"(?i)(?<![\w])(" + PAINT + r"|--[\w-]+)\s*:\s*([^;}{\"<]+)")
ATTR = re.compile(r"""(?i)(?<![\w-])(fill|stroke|stop-color|flood-color|lighting-color|color|bgcolor|to|from|values)\s*=\s*"""
                  r"""(?:["']([^"']+)|([^\s"'>/]+))""")
CODE_KEY = re.compile(r"""(?i)(?<![\w.-])["']?(colou?rs?|c|fc|ec|mfc|mec|ecolor|facecolor|edgecolor|markerfacecolor|"""
                      r"""markeredgecolor|fillStyle|strokeStyle|backgroundColor|borderColor|textColor|cmap|palette)"""
                      r"""["']?\s*[=:]\s*(.*)""")
SETTER = re.compile(r"""\.set_\w*colou?r\w*\(\s*["']([^"']+)""")
PLOT_FMT = re.compile(r"""\.(?:plot|errorbar|step)\([^)]*?["']((?:[bgrcmykw]|C\d)[-.:o^v<>sp*+xXdD|_]*)["']""")
FONT_KEYS = re.compile(r"""(?i)(?:font-family|fontFamily|font_family|fontname|fontfamily|family|font\.[\w-]+['"]\])"""
                       r"""\s*[:=]\s*(\[[^\]]*\]|["'][^"']*["']|[^;"'{}<>\n]+)""")
FONT_ROLES = ("display", "body", "figure", "code", "editorial", "editorial-strong", "expressive", "poster")
TOKEN_FONT_VAR = re.compile(r"(?i)--font-(?:" + "|".join(FONT_ROLES) + r")\s*:\s*([^;}{<\n]+)")
SIZE_WORD = r"(?:xx?-small|small|medium|large|xx?-large|xxx-large|larger|smaller)"
FONT_SHORT = re.compile(r"(?i)(?<![\w-])font\s*:\s*([^;{}\n<>]+?)(?=[;}\n<>]|\"\s*>|\"\s+\w+=|$)")
CANVAS_FONT = re.compile(r"""\.font\s*=\s*["']([^"']+)""")
SIZE = re.compile(r"(?i)font-size\s*[:=]\s*[\"']?(calc\(|[\d.]+)(px|pt|rem|em)?")
PY_SIZE = re.compile(r"(?i)\b(?:fontsize|labelsize)\s*=\s*([\d.]+)")
RADIUS = re.compile(r"(?i)border(?:-[a-z]+)*-radius\s*:\s*([^;}{\"'<>]+)|(?<![\w-])r[xy]\s*=\s*[\"']?([\d.]+)")
CHART_LIBS = re.compile(r"(?m)^\s*(?:import|from)\s+(matplotlib|plotly|seaborn|altair|bokeh|pandas)\b|"
                        r"""(?:from\s+|require\()\s*["'](d3|chart\.js|recharts|plotly\.js|vega-lite|echarts)""")
THEME_IMPORT = re.compile(r"(?m)^\s*(?:from\s+chart_theme\s+import|import\s+chart_theme)\b")
MPL_SHORT = re.compile(r"^(?:[bgrcmykw]|C\d|tab:\w+|xkcd:.+|tableau:.+)$", re.I)
TO_PX = {"px": 1, None: 1, "pt": 4 / 3, "rem": 16, "em": 16}
LINE_RULES = [
    (r"(?i)(?<![\w-])(?:hue-rotate|saturate|sepia|invert)\(|filter\s*:[^;}]*(?:brightness|contrast|grayscale|drop-shadow)\(",
     "colour filter shifts token colours"),
    (r"(?i)(?<![\w-])(?:opacity|fill-opacity|stroke-opacity)\s*:\s*(?:[1-9]\d?(?:\.\d+)?%|0*\.\d)", "partial transparency; flatten it to a token"),
    (r"(?i)(?<![\w-])zoom\s*:\s*0*\.\d|(?<![\w-])scale\(\s*0*\.\d", "shrinks rendered text below its measured size"),
    (r"(?i)font-size\s*:\s*(?:max|min|clamp)\([^;}]*?(?<![\d.])(?:[0-9]|1[0-3])(?:\.\d+)?px", "font-size function with a size below 14px"),
    (r"(?i)DejaVu|Bitstream Vera", "matplotlib default font (glyphs or name); call chart_theme.apply_matplotlib()"),  # design-lint: allow rule pattern text
    (r"(?i)mix-blend-mode|background-blend-mode|<fe(?:ColorMatrix|Flood|ComponentTransfer)", "blend or SVG colour filter"),  # design-lint: allow rule pattern text
    (r"""["'`]#["'`]\s*[+,]|["']#["']\s*\+|\+\s*["']#[0-9a-fA-F]*["']|f["']#\{|`#\$\{""", "colour built from strings; use chart_theme"),
    (r"(?i)(?<![\w-])(?:fill-|stroke-|flood-|stop-)?opacity\s*[:=]\s*[\"']?0*\.\d|\balpha\s*=\s*0*\.\d",
     "partial transparency; flatten it to a token"),
    (r"""(?i)<script[^>]*src=["'][^"']*(?:chart\.js|chart\.umd|/d3|plotly|echarts|vega)""", "charting library from a CDN"),
    (r"(?i)colou?r\s*=\s*(?:np\.)?array\(", "colour array; use chart_theme"),
    (r"(?i)\bstyle\.use\(|\brcParams\b(?!.*chart_theme)", "matplotlib style or rcParams; use chart_theme"),
    (r"(?i)local\(\s*['\"]|src\s*:[^;]*url\(\s*['\"]?https?:", "font loaded from the system or a remote URL"),
    (r"(?i)\bfname\s*=", "FontProperties(fname=...) bypasses the token fonts"),  # design-lint: allow rule pattern text
    (r"(?i)<link\b[^>]*stylesheet|@import\b", "outside stylesheet; public visuals are self-contained"),  # design-lint: allow rule pattern text
]


def allowed_line(line):
    """An exception needs a real reason: three or more words of three or more letters, on a short line."""
    m = re.search(MARK + r"\s+(.*)", line)
    words = re.findall(r"[A-Za-z]{3,}", m.group(1)) if m else []
    return len(words) >= 3 and len(line) <= 300


def font_names(raw):
    raw = raw.strip().strip("[]")
    return [n.strip().strip("'\"\\ ") for n in raw.split(",") if n.strip().strip("'\"\\ ")]


def shorthand_family(value):
    """The family names in a `font:` shorthand, or a reason it is not allowed."""
    value = value.strip()
    if value.lower() in SYSTEM_FONTS:
        return [], f"system font keyword {value!r}"
    m = re.search(r"(?i)(?:[\d.]+(?:px|pt|em|rem|%)|" + SIZE_WORD + r")(?:\s*/\s*[\d.]+\w*)?\s+(.+)$", value)
    return (font_names(m.group(1)) if m else []), None


def colour_words(value):
    value = re.sub(r"var\([^)]*\)|url\([^)]*\)|\{[^}]*\}|\\[0-9a-fA-F]{1,6}", "", value)  # vars, urls, f-string slots
    return re.findall(r"[A-Za-z]+", value)


def hex_errors(number, line, colors):
    errors = []
    for m in HEX.finditer(line):
        if re.search(r"href=[\"']?$", line[:m.start()]):
            continue
        value = m.group(0).upper()
        base, alpha = (value[:7], value[7:]) if len(value) == 9 else (value[:4], value[4:]) if len(value) == 5 else (value, "")
        base = "#" + "".join(c * 2 for c in base[1:]) if len(base) == 4 else base  # design-lint: allow hex normalisation code
        if base not in colors or alpha not in ("", "F", "FF"):
            errors.append(f"{number}: colour {m.group(0)} is not a token (transparency must be flattened)")
    for m in re.finditer(r"(?<![\w&])#([0-9a-fA-F]{3,9})(?![0-9a-fA-F])", line):
        if len(m.group(1)) not in (3, 4, 6, 8) and not re.search(r"href=[\"']?$", line[:m.start()]):
            errors.append(f"{number}: malformed colour {m.group(0)}")
    return errors


def lint_text(text, colors, fonts, font_files, radii, suffix=""):
    import html
    errors = []
    text = re.sub(r"base64,[A-Za-z0-9+/=]+", "base64,", text)  # embedded font or image data is not markup
    if suffix in (".html", ".htm", ".svg", ".xhtml") and "&#" in text:
        text = html.unescape(text)  # &#114;ed is red once the browser parses it
    font_vars = {f"var(--font-{n})" for n in FONT_ROLES}
    css_like = suffix in (".css", ".scss", ".sass", ".less", ".html", ".htm", ".svg", ".vue", ".svelte")

    def bad_font(where, name):
        low = name.lower()
        if low.startswith("var(--font-"):
            if low not in font_vars:
                errors.append(f"{where}: font variable {name!r} is not a token")
        elif low not in fonts and not re.fullmatch(r"\{\w+\}", name):
            errors.append(f"{where}: font {name!r} is not a token family")

    for number, raw in enumerate(text.splitlines() or [""], 1):
        line = re.sub(r"(^|\s)#\s.*$", "", raw) if suffix == ".py" else raw  # prose in Python comments
        if MARK in raw:
            if allowed_line(raw):
                continue
            errors.append(f"{number}: {MARK} needs a three-word reason on a line under 300 characters")
        errors += hex_errors(number, line, colors)
        errors += [f"{number}: {why}" for pattern, why in LINE_RULES if re.search(pattern, line)]
        if FUNC.search(line):
            errors.append(f"{number}: literal colour function {FUNC.search(line).group(0)}; use a token")
        if css_like and re.search(r"(?i)" + PAINT + r"\s*:[^;{}]*\\[0-9a-fA-F]", line):
            errors.append(f"{number}: CSS escape inside a colour value")
        for m in list(CSS_DECL.finditer(line)) + list(ATTR.finditer(line)):
            value = m.group(2) or (m.group(3) if m.re is ATTR else "") or ""
            for word in colour_words(value):
                low = word.lower()
                if low in NAMED or (low in SYSTEM_COLORS and "forced-colors" not in line):
                    errors.append(f"{number}: colour keyword {word!r} in {m.group(1)}")
        for m in CODE_KEY.finditer(line):
            rest = re.split(r"[;}<]", m.group(2), maxsplit=1)[0]  # one value: class='c' later on the line is not a colour
            if re.match(r"[(\[]\s*[\d.]+\s*,", rest):
                errors.append(f"{number}: numeric colour tuple for {m.group(1)}; use chart_theme")
            for s in re.findall(r"""["']([^"']*)["']""", rest):
                if s.lower() in NAMED or MPL_SHORT.match(s) or (m.group(1).lower() in ("cmap", "palette") and s):
                    errors.append(f"{number}: colour {s!r} for {m.group(1)} is not a token")
        for regex, why in ((SETTER, "setter colour"), (PLOT_FMT, "plot format colour")):
            for m in regex.finditer(line):
                if not HEX.fullmatch(m.group(1)):
                    errors.append(f"{number}: {why} {m.group(1)!r}; use chart_theme")
        for m in FONT_KEYS.finditer(line):
            for name in font_names(m.group(1)):
                bad_font(number, name)
        for m in TOKEN_FONT_VAR.finditer(line):  # redefining a token font variable is a font choice too (round-7 F11)
            for name in font_names(m.group(1)):
                bad_font(number, name)
        for m in list(FONT_SHORT.finditer(line)) + list(CANVAS_FONT.finditer(line)):
            names, why = shorthand_family(m.group(1))
            if why:
                errors.append(f"{number}: {why}")
            for name in names:
                bad_font(number, name)
        for m in SIZE.finditer(line):
            if m.group(1) == "calc(":
                errors.append(f"{number}: font-size calc() hides the size; use a token")
            elif float(m.group(1)) * TO_PX[m.group(2) and m.group(2).lower()] < 14:
                errors.append(f"{number}: font-size {m.group(1)}{m.group(2) or ''} is below the 14px label size")
        if suffix == ".py":
            errors += [f"{number}: font size {m.group(1)} is below the 14px label size"
                       for m in PY_SIZE.finditer(line) if float(m.group(1)) < 14]
        for m in RADIUS.finditer(line):
            values = re.findall(r"var\([^)]*\)|\{[^}]*\}|[\d.]+[a-z%]*", m.group(1)) if m.group(1) else [m.group(2) + "px"]
            for value in values:
                if not (value.startswith(("var(", "{")) or value in radii or value in ("0", "0px") or value.endswith("%")):
                    errors.append(f"{number}: radius {value} is not a token")
    if css_like:  # any declaration value (e.g. @property initial-value), also when split across lines
        for m in re.finditer(r"(?i)(?<![\w-])(?!font-family|content|animation-name|grid-area)([a-z-]+)\s*:\s*([^;}{\"<]+)",
                             re.sub(r"\s+", " ", text)):
            for word in colour_words(m.group(2)):
                if word.lower() in NAMED and not any(repr(word) in e for e in errors):
                    errors.append(f"declaration {m.group(1)}: colour keyword {word!r}")
        for m in re.finditer(r"(?i)(--[\w-]+)\s*:\s*([\d.]+)px", text):
            if float(m.group(2)) < 14 and re.search(r"font-size\s*:\s*var\(" + re.escape(m.group(1)), text):
                errors.append(f"custom property {m.group(1)} sets a {m.group(2)}px font size")
        for m in CSS_DECL.finditer(re.sub(r"\s+", " ", text)):
            for word in colour_words(m.group(2)):
                if word.lower() in NAMED and not any(repr(word) in e for e in errors):
                    errors.append(f"multi-line declaration: colour keyword {word!r} in {m.group(1)}")
    for m in re.finditer(r"(?is)@font-face\s*\{([^}]*)\}", text):
        for url in re.findall(r"url\(\s*['\"]?([^)'\"]+)", m.group(1)):
            if not url.startswith(("data:", "{")) and Path(url.split("?")[0]).name not in font_files:
                errors.append(f"@font-face loads {url!r}, not a bundled font file")
    lib = CHART_LIBS.search(text)
    if lib and not THEME_IMPORT.search(text) and "tokens.json" not in text:
        errors.append(f"charting library {lib.group(1) or lib.group(2)!r} without importing chart_theme: "
                      "its default colours and fonts leak")
    elif lib and lib.group(1) in ("matplotlib", "seaborn", "pandas") and "apply_matplotlib()" not in text:
        errors.append(f"{lib.group(1)} without chart_theme.apply_matplotlib(): its default colours and fonts leak")
    return errors
