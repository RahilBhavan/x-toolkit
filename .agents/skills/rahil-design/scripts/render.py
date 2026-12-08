#!/usr/bin/env python3
"""Independent, offline authoring/exporter for Rahil's learning design system."""
import argparse
import json
import math
from pathlib import Path
import shutil
import subprocess
import sys

# Sibling modules resolve when this file is run directly or loaded by path.
sys.path.insert(0, str(Path(__file__).resolve().parent))

from render_brief import (BUNDLE, IDENTIFIER, PRESETS, canonical, diagram, digest,  # noqa: E402
                          identifier, number, parse_brief, sources, text)
from render_markup import (compact_draw, css, document, draw, esc, fmt, font_licenses,  # noqa: E402
                           label, svg_text, wrap_label)
from render_pages import (FILTER_SCRIPT, case_fields, case_status, explainer, figure,  # noqa: E402
                          header, notice, paragraphs, provenance, scene, source_block, story,
                          style_guide, website)
from render_output import (acquire_lock, build, file_hashes, media_export,  # noqa: E402
                           system_fingerprint, write)

# Re-exported so callers that load render.py keep the original module surface.
__all__ = ['BUNDLE', 'FILTER_SCRIPT', 'IDENTIFIER', 'PRESETS', 'acquire_lock', 'build', 'canonical', 'case_fields', 'case_status', 'compact_draw', 'css', 'diagram', 'digest', 'document', 'draw', 'esc', 'explainer', 'figure', 'file_hashes', 'fmt', 'font_licenses', 'header', 'identifier', 'label', 'media_export', 'notice', 'number', 'paragraphs', 'parse_brief', 'provenance', 'scene', 'source_block', 'sources', 'story', 'style_guide', 'svg_text', 'system_fingerprint', 'text', 'website', 'wrap_label', 'write']


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("brief", type=Path, help="JSON brief following references/rendering.md")
    parser.add_argument("--out", type=Path, default=Path("exports/rahil-design"))
    parser.add_argument("--guide", type=Path, help="Write a component guide to this path instead of artifact outputs")
    parser.add_argument("--preset", choices=PRESETS, default="landscape")
    parser.add_argument("--cards", nargs="+", help="Stable card IDs to export; all by default")
    parser.add_argument("--images", action="store_true")
    parser.add_argument("--video", action="store_true")
    parser.add_argument("--hold", type=float, default=6, help="Scene seconds, 2–60")
    parser.add_argument("--motion", choices=("none", "reveal"), default="reveal")
    parser.add_argument("--space", choices=("none", "bottom", "right"), default="none")
    parser.add_argument("--chromium", default=shutil.which("chromium"), help="Local Chromium path; omit to use Playwright's browser")
    args = parser.parse_args()
    try:
        if not math.isfinite(args.hold) or not 2 <= args.hold <= 60:
            raise ValueError("--hold must be between 2 and 60 seconds")
        if args.space != "none" and args.preset != "portrait":
            raise ValueError("Presenter space is supported on the portrait preset")
        brief = parse_brief(json.loads(args.brief.read_text()))
        if args.guide:
            write(args.guide, style_guide(brief))
            print(f"Component guide: {args.guide.resolve()}")
        else:
            options = {"preset": args.preset, "cards": args.cards, "images": args.images,
                       "video": args.video, "hold": args.hold, "motion": args.motion,
                       "space": args.space, "chromium": args.chromium}
            root, reused = build(brief, args.out, options)
            print(json.dumps({"output": str(root), "reused": reused, "status": brief["status"]}))
    except (ValueError, OSError, json.JSONDecodeError, subprocess.SubprocessError) as exc:
        parser.exit(2, f"Cannot render: {exc}\n")


if __name__ == "__main__":
    main()
