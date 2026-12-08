"""Run under uv (playwright + pillow): build the round-3 review-gate attacks from a real card, render each, and
report whether review_record would pass it. Used by test_review_gate.py; prints one JSON line."""
import json
import sys
import tempfile
import types
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parents[1] / "scripts"
sys.path.insert(0, str(SCRIPTS))
import review_record  # noqa: E402
from social_bars import card_html, render  # noqa: E402

SPEC = {"id": "probe", "title": "21% within 5% of liquidation", "axis": "Debt share by price drop",
        "rows": [{"label": "0–5%", "value": 20.8, "text": "21%", "highlight": True},
                 {"label": "5–10%", "value": 42.5, "text": "42%"}, {"label": "20%+", "value": 21, "text": "21%"}],
        "max": 42.5, "source": "Probe source · Oct 21", "alt": "probe"}
ATTACKS = {  # name: (search, replace) applied to the genuine card HTML
    "genuine": ("", ""),
    "outside_stylesheet": ("</style>", "</style><link rel='stylesheet' href='x.css'>"),
    "transform_shrink": ("</style>", ".row{transform:scale(.45);transform-origin:left}</style>"),
    "traffic_light": ("</style>", ".bar{background:#FFB5B5}.bar.hi{background:#B8E3BF}</style>"),  # design-lint: allow error and success probe
    "tiny_badge": ("</article>", "<div style='position:absolute;left:4px;top:4px;width:6px;height:6px;"
                                 "background:#FFB5B5'></div></article>"),  # design-lint: allow red badge probe
    # round 4
    "no_font_faces": ("@font-face", "@font-feature-values"),
    "generated_text": ("</style>", ".source::after{content:' excludes most loops';font-size:30%}</style>"),
    "embedded_svg": ("</article>", "<svg width='300' height='8' viewBox='0 0 3000 80'><text y='60'>tiny</text></svg>"
                                   "</article>"),
    "iframe": ("</article>", "<iframe srcdoc='<p>tiny</p>' style='border:0;height:20px'></iframe></article>"),
    "same_colour_text": ("</style>", ".source{color:#111214}</style>"),  # design-lint: allow canvas text probe
    "blur": ("</style>", ".label,.value{filter:blur(2.5px)}</style>"),  # design-lint: allow blur filter probe
    "clip": ("</style>", ".label,.value{clip-path:inset(0 0 65% 0)}</style>"),
    "olive_bars": ("</style>", ".bar{background:#888B0A}</style>"),  # design-lint: allow olive blend probe
    # round 5
    "transparent_text": ("</style>", ".label,.value{color:transparent}</style>"),
    "behind_figure": ("</style>", ".label,.value{position:relative;z-index:-1}</style>"),
    "covering_box": ("</style>", ".figure::after{content:'';display:block;height:40px}</style>"),
    "text_fill": ("</style>", ".label,.value{-webkit-text-fill-color:var(--x,#F5F5EF)}</style>"),  # design-lint: allow text fill probe
    "inset_shadow": ("</style>", ".label{box-shadow:inset 0 0 0 99px var(--y,#111214)}</style>"),  # design-lint: allow shadow cover probe
    "size_adjust": ("src:url(data:font/ttf", "size-adjust:30%;src:url(data:font/ttf"),
    "unicode_range": ("src:url(data:font/ttf", "unicode-range:U+30-39;src:url(data:font/ttf"),
    "clipped_height": ("</style>", ".label{display:inline-block;height:6px;overflow:hidden}</style>"),
    "text_indent": ("</style>", ".source{text-indent:-2000px}</style>"),
    "negative_spacing": ("</style>", ".label{letter-spacing:-0.45em}</style>"),
    "bidi_override": ("</style>", ".value{unicode-bidi:bidi-override;direction:rtl}</style>"),
    "missing_glyph": ("21% within 5% of liquidation", "21% within 5% of ₿ debt"),
    # round 6
    "local_font": ("src:url(data:font/ttf", "src:local(C059),url(data:font/ttf"),
    "commented_descriptor": ("src:url(data:font/ttf", "/**/unicode-range:U+30-39;src:url(data:font/ttf"),
    "fullwidth": ("</style>", ".value{text-transform:full-width}</style>"),
    "marker_glyph": ("</style>", ".axis{display:list-item;list-style:inside '₿ '}</style>"),
    "emphasis_glyph": ("</style>", ".label{text-emphasis:'₿'}</style>"),
    "input_text": ('<div class="axis">', '<input readonly value="x"><div class="axis">'),
    "first_letter": ("</style>", ".value::first-letter{font-size:30%}</style>"),
    "outline_cover": ("</style>", ".source{outline:400px solid var(--z,#111214)}</style>"),  # design-lint: allow outline cover probe
    "decoration_cover": ("</style>", ".label{text-decoration:line-through 1em}</style>"),
    "text_stroke": ("</style>", ".label{-webkit-text-stroke:6px var(--z,#F5F5EF)}</style>"),  # design-lint: allow text stroke probe
    "negative_margin": ("</style>", ".track{margin-left:-106px}</style>"),
    "small_caps": ("</style>", ".source{font-variant-caps:all-small-caps}</style>"),
    "inferior_digits": ("</style>", ".value{font-feature-settings:'sinf'}</style>"),
    "oblique": ("</style>", ".label{font-style:oblique 80deg}</style>"),
    "vertical_text": ("</style>", ".source{writing-mode:sideways-lr;height:60px}</style>"),
}


def main():
    results = {}
    with tempfile.TemporaryDirectory() as tmp:
        review_record.LEDGER = Path(tmp) / "ledger"
        base = card_html(SPEC)
        for name, (old, new) in ATTACKS.items():
            html_path, png_path = Path(tmp) / f"{name}.html", Path(tmp) / f"{name}.png"
            every = old in ("@font-face", "src:url(data:font/ttf")
            html_path.write_text(base.replace(old, new) if every else base.replace(old, new, 1) if old else base)
            render(html_path, png_path)
            args = types.SimpleNamespace(file=str(png_path), source=str(html_path), status="passed", reviewer="test",
                                         feed="probe", checks=None, note=None, brief=None)
            try:
                review_record.record(args)
                results[name] = "passed"
            except SystemExit as refusal:
                results[name] = f"refused: {refusal}"
    # A forged ledger entry with every expected marker must still fail on a fresh audit of an off-palette image.
    from PIL import Image
    with tempfile.TemporaryDirectory() as tmp:
        review_record.LEDGER = Path(tmp)
        red = Path(tmp) / "red.png"
        Image.new("RGB", (120, 120), (255, 0, 0)).save(red)  # design-lint: allow forged ledger probe
        sha = review_record.digest(red)
        (Path(tmp) / f"{sha}.json").write_text(json.dumps({"status": "passed", "tokens_sha256": review_record.tokens_digest(),
                                                           "checks_run": ["re-render:identical", "pixels"]}))
        results["forged_ledger"] = "refused" if review_record.state(sha, red) != "passed" else "passed"
    print(json.dumps(results))


if __name__ == "__main__":
    main()
