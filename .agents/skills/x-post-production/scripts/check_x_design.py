"""Check the personal X visual route before rendering."""
import argparse
import json
from pathlib import Path

FRAMES = frozenset({"asset", "fde", "test", "paper", "play"})
RENDERER = "tools/series_showcase"
THEME = "poster"


def validate_route(route):
    if not isinstance(route, dict):
        raise ValueError("Record a personal X design route before rendering")
    series = route.get("series")
    frame = route.get("frame")
    if not isinstance(frame, str) or frame not in FRAMES:
        raise ValueError("Choose an evidence-first X Poster frame before rendering")
    if series == "build-notes":
        if not isinstance(route.get("reason"), str) or not route["reason"].strip():
            raise ValueError("Build Notes needs the evidence-based reason for its frame")
    elif series != frame:
        raise ValueError("A registered X series must use its own Poster frame")
    if route.get("renderer") != RENDERER or route.get("theme") != THEME:
        raise ValueError("Use tools/series_showcase with theme poster for this X route")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("route", type=Path)
    args = parser.parse_args()
    try:
        validate_route(json.loads(args.route.read_text()))
    except (ValueError, OSError) as error:
        parser.exit(1, f"HOLD: {error}\n")
    print("PASS: X Poster route declared")


if __name__ == "__main__":
    main()
