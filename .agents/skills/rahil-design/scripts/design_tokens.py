"""Token access, contrast and colour-blindness simulation shared by the rahil-design checks."""
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from design_lint import GENERIC_FONTS  # noqa: E402

BUNDLE = Path(__file__).resolve().parents[1]
TOKENS = json.loads((BUNDLE / "assets/tokens.json").read_text())

TEXT, NON_TEXT = 4.5, 3.0
# (foreground, background, minimum). Decorative strokes (border, figure-border, chart-grid) are exempt by design:
# they separate surfaces and never carry information alone.
PAIRS = [
    ("color.ink", "color.canvas", TEXT), ("color.ink", "color.surface", TEXT),
    ("color.secondary", "color.canvas", TEXT), ("color.secondary", "color.surface", TEXT),
    ("color.canvas", "color.accent", TEXT), ("color.error", "color.error-surface", TEXT),
    ("color.figure-ink", "color.figure-surface", TEXT), ("color.figure-secondary", "color.figure-surface", TEXT),
    ("color.figure-secondary", "color.figure-canvas", TEXT), ("color.figure-ink", "chart.highlight", TEXT),
    ("color.figure-ink", "chart.highlight-tint", TEXT),
    ("color.accent", "color.canvas", NON_TEXT), ("chart.series-1", "color.figure-surface", NON_TEXT),
    ("chart.series-2", "color.figure-surface", NON_TEXT), ("chart.series-3", "color.figure-surface", NON_TEXT),
    ("chart.series-1", "chart.highlight", NON_TEXT),
    ("color.success", "color.canvas", TEXT), ("color.error", "color.canvas", TEXT),
    ("color.canvas", "color.selection", TEXT),
]
# Decorative strokes must stay visible but quiet against the surface they sit on.
QUIET = [("color.border", "color.canvas"), ("color.figure-border", "color.figure-surface"),
         ("chart.grid", "color.figure-surface")]
VERSION_DOCS = ("SKILL.md", "DESIGN.md", "references/*.md", ".impeccable/design.json", "examples/*.json", "examples/*.html",
                "examples/*.md", "assets/style-guide.html")
# Colours that only separate surfaces; every other colour token must appear in a contrast or CVD pair.
DECORATIVE = {"color.border", "color.figure-border", "chart.grid", "color.accent-dark", "color.figure-canvas"}
TEXT_ROLES = {"accent", "accent-dark", "canvas", "error", "figure-ink", "figure-secondary", "ink", "secondary",
              "selection", "success", "surface"}
# Approved local rebindings in components.css (figure surfaces and the prefers-contrast mode).
REBINDINGS = {("accent-dark", "figure-ink"), ("border", "figure-border"), ("border", "ink"), ("canvas", "figure-canvas"),
              ("figure-secondary", "figure-ink"), ("ink", "figure-ink"), ("secondary", "figure-secondary"),
              ("secondary", "ink"), ("selection", "accent")}
HEX = re.compile(r"(?<![\w&])#([0-9a-fA-F]{6}|[0-9a-fA-F]{3})\b")


def token(path):
    group, name = path.split(".", 1)
    return TOKENS[group][name]["$value"]


def hex6(value):
    value = value.upper()
    return "#" + "".join(c * 2 for c in value[1:]) if len(value) == 4 else value  # design-lint: allow hex normalisation code


def colors():
    return {hex6(e["$value"]) for g in TOKENS.values() for e in g.values() if e["$type"] == "color"}


def fonts():
    from exhibit_card import FAMILIES  # the 4.0 exhibit faces embed the same bundled files under these names
    return {n.lower() for e in TOKENS["font"].values() for n in e["$value"]} | GENERIC_FONTS | {f.lower() for f in FAMILIES}


def radii():
    return {f'{e["$value"]["value"]}{e["$value"]["unit"]}' for e in TOKENS["radius"].values()}


def font_files():
    return {p.name for p in (BUNDLE / "assets/fonts").iterdir()}


def luminance(color):
    rgb = [int(color[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    lin = [c / 12.92 if c <= .04045 else ((c + .055) / 1.055) ** 2.4 for c in rgb]
    return .2126 * lin[0] + .7152 * lin[1] + .0722 * lin[2]


def contrast(a, b):
    low, high = sorted((luminance(a), luminance(b)))
    return (high + .05) / (low + .05)


# Machado, Oliveira & Fernandes (2009), severity 1.0, applied to linear RGB.
CVD = {
    "protanopia": ((0.152286, 1.052583, -0.204868), (0.114503, 0.786281, 0.099216), (-0.003882, -0.048116, 1.051998)),
    "deuteranopia": ((0.367322, 0.860646, -0.227968), (0.280085, 0.672501, 0.047413), (-0.011820, 0.042940, 0.968881)),
    "tritanopia": ((1.255528, -0.076749, -0.178779), (-0.078411, 0.930809, 0.147602), (0.004733, 0.691367, 0.303900)),
}
# Fill pairs that carry meaning on their own. Yellow against the light figure surface is about 1.1-1.25:1 for every
# viewer, so those cues never rely on fill: a highlight has a charcoal outline, a tint zone a charcoal boundary line
# and a direct label (references/design.md, Color).
CVD_PAIRS = [("chart.highlight", "chart.series-3"), ("chart.highlight", "chart.series-2"),
             ("chart.series-1", "chart.series-2"), ("chart.series-2", "chart.series-3"),
             ("chart.series-1", "chart.series-3")]


def simulate(color, matrix):
    rgb = [int(color[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    lin = [c / 12.92 if c <= .04045 else ((c + .055) / 1.055) ** 2.4 for c in rgb]
    out = [min(1, max(0, sum(m * c for m, c in zip(row, lin)))) for row in matrix]
    srgb = [12.92 * c if c <= .0031308 else 1.055 * c ** (1 / 2.4) - .055 for c in out]
    return "#" + "".join(f"{round(c * 255):02X}" for c in srgb)  # design-lint: allow hex normalisation code


def cvd_errors():
    """Every meaningful chart pair keeps 1.1:1 luminance contrast and its sighted ordering under each simulation."""
    errors = []
    for fg, bg in CVD_PAIRS:
        a, b = hex6(token(fg)), hex6(token(bg))
        sighted = luminance(a) > luminance(b)
        for name, matrix in CVD.items():
            sa, sb = simulate(a, matrix), simulate(b, matrix)
            if contrast(sa, sb) < 1.1 or (luminance(sa) > luminance(sb)) != sighted:
                errors.append(f"{name}: {fg} vs {bg} collapses ({sa} vs {sb})")
    return errors
