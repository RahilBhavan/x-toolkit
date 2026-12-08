"""Token values for chart scripts, so no chart types a colour or font by hand.

    import sys; sys.path.insert(0, "<repo>/.agents/skills/rahil-design/scripts")
    from chart_theme import T, SERIES, FONTS, DISPLAY, BODY, FIGURE, EXHIBIT

`T["figure-ink"]`, `T["chart-highlight"]` and so on come straight from assets/tokens.json.
"""
import json
from pathlib import Path

BUNDLE = Path(__file__).resolve().parents[1]
FONTS = BUNDLE / "assets/fonts"
VERSION = (BUNDLE / "VERSION").read_text().strip()
_TOKENS = json.loads((BUNDLE / "assets/tokens.json").read_text())

T = {**{k: v["$value"] for k, v in _TOKENS["color"].items()},
     **{f"chart-{k}": v["$value"] for k, v in _TOKENS["chart"].items()}}
SERIES = [T["chart-series-1"], T["chart-series-2"], T["chart-series-3"]]
DISPLAY = ", ".join(_TOKENS["font"]["display"]["$value"])
BODY = ", ".join(_TOKENS["font"]["body"]["$value"])
FIGURE = ", ".join(_TOKENS["font"]["figure"]["$value"])  # IBM Plex Mono for figures in tables and comparisons
EXHIBIT = {k: v["$value"]["value"] for k, v in _TOKENS["exhibit"].items()}  # 4.0 type scale at the 1200px reference
FLOOR = {k: v["$value"]["value"] for k, v in _TOKENS["feed"].items()}


def apply_matplotlib():
    """Point matplotlib at the token fonts and colours; call once before drawing (lint requires it)."""
    import matplotlib as mpl
    from matplotlib import font_manager
    for name in ("Archivo-VF.ttf", "IBMPlexMono-Regular.ttf", "IBMPlexSans-Regular.ttf", "IBMPlexSans-SemiBold.ttf"):
        font_manager.fontManager.addfont(str(FONTS / name))
    mpl.rcParams.update({  # design-lint: allow the theme itself
        "font.family": "Archivo", "axes.prop_cycle": mpl.cycler(color=SERIES),
        "figure.facecolor": T["figure-surface"], "axes.facecolor": T["figure-surface"],
        "savefig.facecolor": T["figure-surface"], "text.color": T["figure-ink"], "axes.labelcolor": T["figure-ink"],
        "axes.edgecolor": T["figure-border"], "xtick.color": T["figure-secondary"], "ytick.color": T["figure-secondary"],
        "grid.color": T["chart-grid"], "image.cmap": "Greys", "svg.fonttype": "none",
    })
