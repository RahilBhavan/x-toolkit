#!/usr/bin/env python3
"""Enforce the public system: `system` checks the bundle for drift, `lint FILE...` rejects off-system values.

    python design_check.py system
    python design_check.py lint exports/charts/<slug>/make_chart.py exports/charts/<slug>/card.html
    python design_check.py feed exports/charts/<slug>/brief.json   # measured sizes, scaled to a 360px feed
    python design_check.py card exports/charts/<slug>/spec.json    # phone card form and title rules (card_rules.py)

Exit 1 on any error. Lint rules live in design_lint.py.
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from design_lint import lint_text  # noqa: E402
from design_system import system  # noqa: E402,F401
from design_tokens import BUNDLE, TOKENS, colors, font_files, fonts, radii  # noqa: E402,F401


def lint(paths):
    args, failed = (colors(), fonts(), font_files(), radii()), False
    for path in paths:
        try:
            text = Path(path).read_text(errors="ignore")
        except OSError as error:
            print(f"{path}: {error}"); failed = True; continue
        for error in lint_text(text, *args, suffix=Path(path).suffix.lower()):
            print(f"{path}:{error}"); failed = True
    return failed


def feed(briefs):
    """Scale inspect_render measurements to the narrowest feed image box and compare with the feed floors."""
    floor = {k: v["$value"]["value"] for k, v in TOKENS["feed"].items()}
    failed = False
    for path in briefs:
        brief = json.loads(Path(path).read_text())
        widths = [int(s.lower().split("x")[0]) for s in brief.get("sizes_checked") or []]
        if not widths or "min_label_px" not in brief or "point_px" not in brief:
            print(f"{path}: not measured; run present-data inspect_render.py --brief first"); failed = True
            continue
        basis = brief.get("measurement_basis") or ("canvas" if brief.get("measured_by") == "inspect_render" else
                                                   "displayed-feed" if "feed image scaling" in str(brief.get("measured_by")) else None)
        if basis not in ("canvas", "displayed-feed"):
            print(f"{path}: record measurement_basis (canvas or displayed-feed) beside min_label_px"); failed = True
            continue
        # canvas: CSS px at the inspected viewport; a feed-sized inspection (<= 400px) is close to displayed size,
        # otherwise the whole canvas shrinks into the feed box. displayed-feed: already measured inside the feed.
        base = min(w for w in widths if w <= 400) if min(widths) <= 400 else max(widths)
        scale = 1 if basis == "displayed-feed" else floor["content-width-min"] / base
        label, point = brief["min_label_px"] * scale, brief["point_px"] * scale
        problems = [f"labels {label:.1f}px < {floor['label-floor']}px"] * (label < floor["label-floor"]) + \
                   [f"point {point:.1f}px < {floor['point-floor']}px"] * (point < floor["point-floor"])
        failed |= bool(problems)
        print(f"{path}: at {floor['content-width-min']}px feed width ({basis}, {base}px inspection) "
              f"labels {label:.1f}px, point {point:.1f}px: {'; '.join(problems) or 'ok'}")
    return failed


def card(specs):
    from card_rules import rule_errors
    failed = False
    for path in specs:
        try:
            errors = rule_errors(json.loads(Path(path).read_text()))
        except (OSError, ValueError, KeyError, TypeError) as error:
            errors = [f"not a readable card spec: {error!r}"]
        for error in errors:
            print(f"{path}: {error}"); failed = True
    return failed


if __name__ == "__main__":
    if len(sys.argv) >= 2 and sys.argv[1] == "system":
        sys.exit(system())
    if len(sys.argv) >= 3 and sys.argv[1] == "lint":
        sys.exit(lint(sys.argv[2:]))
    if len(sys.argv) >= 3 and sys.argv[1] == "card":
        sys.exit(card(sys.argv[2:]))
    if len(sys.argv) >= 3 and sys.argv[1] == "feed":
        sys.exit(feed(sys.argv[2:]))
    sys.exit(__doc__)
