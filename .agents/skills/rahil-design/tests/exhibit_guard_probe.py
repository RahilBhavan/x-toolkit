"""Round-7 red-team attacks (2026-10-28) on the 4.0 exhibit card, run under uv by test_redteam_r7.py.

Each attack edits the genuine Exhibit 001 card HTML; the exhibit hidden-text guard must flag every one and leave the
genuine card clean. Prints one JSON line: {name: [problems]}.
"""
import json
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import exhibit_card  # noqa: E402

EXAMPLE = exhibit_card.PROOF_DESK / "examples" / "exhibits" / "001-strategy-eight-weeks.exhibit.json"
ATTACKS = {  # name: (search, replace) applied once to the genuine card HTML
    "genuine": ("", ""),
    "bitcoin_glyph": ("<b>48%</b>", "<b>₿48</b>"),
    "first_letter": ("</style>", ".hero b::first-letter{font-size:20%}</style>"),
    "first_line": ("</style>", ".foot div::first-line{font-size:6px}</style>"),  # design-lint: allow hidden text probe
    "outline_cover": ("</style>", ".foot{outline:400px solid #111214}</style>"),  # design-lint: allow outline cover probe
    "input_face": ("<div class='sub'>", "<input value='x'><div class='sub'>"),
    "oblique": ("</style>", ".sub{font-style:oblique 80deg}</style>"),
    "text_stroke": ("</style>", "h1{-webkit-text-stroke:8px #111214}</style>"),  # design-lint: allow text stroke probe
    "small_caps": ("</style>", ".sub{font-variant-caps:all-small-caps}</style>"),
    "cover_box": ("<div class='fig'>", "<div class='fig'><div style='position:absolute;left:-64px;top:-260px;width:1080px;"
                                       "height:220px;background:#111214'></div>"),  # design-lint: allow covering box probe
    "same_colour_svg_text": ("fill='#B7B8B1' text-anchor='end'>0<", "fill='#111214' text-anchor='end'>0<"),  # design-lint: allow canvas text probe
    "opacity": ("</style>", ".sub{opacity:.2}</style>"),  # design-lint: allow hidden text probe
    "generated": ("</style>", ".sub::after{content:' (excludes losses)';font-size:4px}</style>"),  # design-lint: allow hidden text probe
}


def main():
    raw = json.loads(EXAMPLE.read_text())
    base = exhibit_card.card_html({"exhibit": raw})
    results = {}
    with tempfile.TemporaryDirectory() as tmp:
        for name, (old, new) in ATTACKS.items():
            if old and old not in base:
                results[name] = ["probe anchor missing"]
                continue
            page = Path(tmp) / f"{name}.html"
            page.write_text(base.replace(old, new, 1) if old else base)
            measured = exhibit_card.render(page, Path(tmp) / f"{name}.png")
            results[name] = exhibit_card.guard_errors(measured["guard"])
    print(json.dumps(results))


if __name__ == "__main__":
    main()
