#!/usr/bin/env python3
"""Check a rendered image against the tokens, whatever produced it.

    uv run --with pillow --with numpy python pixel_audit.py card.png [--max-off 0.2]

Every pixel must sit within a small distance of a token colour or of a straight blend between two token colours
(anti-aliased edges and text). The card palette leaves out the error and success interface colours. Exit 1 when
more than --max-off percent of pixels are off-system. This is the
backstop for source lint: named colours, filters, library defaults or escapes all show up in the pixels.
"""
import argparse
import itertools
import json
import sys
from pathlib import Path

from PIL import Image

BUNDLE = Path(__file__).resolve().parents[1]
TOLERANCE = 10  # RGB distance; covers PNG rounding and sub-pixel blending
UI_ONLY = {"error", "error-surface", "success"}  # interface states, never chart or card colours


def token_colors():
    tokens = json.loads((BUNDLE / "assets/tokens.json").read_text())
    values = {e["$value"].upper() for g in tokens.values() for n, e in g.items()
              if e["$type"] == "color" and n not in UI_ONLY}
    return [tuple(int(v[i:i + 2], 16) for i in (1, 3, 5)) for v in sorted(values)]


def distance_to_segment(p, a, b):
    ab = [b[i] - a[i] for i in range(3)]
    ap = [p[i] - a[i] for i in range(3)]
    denom = sum(x * x for x in ab) or 1
    t = max(0.0, min(1.0, sum(ap[i] * ab[i] for i in range(3)) / denom))
    return sum((ap[i] - t * ab[i]) ** 2 for i in range(3)) ** 0.5


def solid_blend_blocks(image, palette, blend_colors, size=4):
    """Anti-aliasing scatters intermediate shades; a painted area repeats one. Count solid size x size blocks of a
    colour that is only a blend (not itself a token)."""
    import numpy as np
    pixels = np.asarray(image, dtype=np.int32)
    flat = pixels.reshape(-1, 3)
    token = np.zeros(len(flat), dtype=bool)
    for c in palette:
        token |= (np.abs(flat - np.array(c)).sum(axis=1) <= TOLERANCE)
    blend = ~token.reshape(pixels.shape[:2])
    code = pixels[..., 0] * 65536 + pixels[..., 1] * 256 + pixels[..., 2]
    h, w = code.shape
    same = blend[: h - size + 1, : w - size + 1].copy()
    base = code[: h - size + 1, : w - size + 1]
    for dy in range(size):
        for dx in range(size):
            same &= code[dy: h - size + 1 + dy, dx: w - size + 1 + dx] == base
    return int(same.sum())


def audit(path, max_off):
    image = Image.open(path).convert("RGB")
    counts = image.getcolors(maxcolors=image.width * image.height)
    palette = token_colors()
    segments = list(itertools.combinations(palette, 2)) + [(c, c) for c in palette]
    total = image.width * image.height
    off = {}
    for count, color in counts:
        if min(distance_to_segment(color, a, b) for a, b in segments) > TOLERANCE:
            off[color] = count
    blocks = solid_blend_blocks(image, palette, None)
    if blocks:
        print(f"{path}: {blocks} solid 4x4 blocks of a blended (non-token) colour, e.g. olive between yellow and charcoal")
    share = 100 * sum(off.values()) / total
    worst = sorted(off.items(), key=lambda kv: -kv[1])[:5]
    print(f"{path}: {share:.2f}% of pixels off-system (limit {max_off}%)"
          + ("; most common: " + ", ".join(f"#{r:02X}{g:02X}{b:02X} x{n}" for (r, g, b), n in worst) if worst else ""))  # design-lint: allow report formatting only
    return share > max_off or blocks > 0


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("images", nargs="+")
    ap.add_argument("--max-off", type=float, default=0.01)
    args = ap.parse_args()
    sys.exit(any([audit(p, args.max_off) for p in args.images]))
