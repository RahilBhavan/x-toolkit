#!/usr/bin/env python3
"""Design review checks for X series cards (series/STANDARD.md v2), used by review_record.py.

An X series card is judged against its own series system, not the 4.0 tokens: Rahil gave the six series their own
looks on Oct 31, 2026. The source of a series card is the weekly pack's `series-card.json` (x-weekly-pack
series_spec.py), which names the series and the card JSON its renderer reads. A pass needs the series renderer to
re-render that JSON to the exact reviewed bytes (the renderer exits non-zero on any series rule it enforces), and the
pixels to sit on the series' own palette. A recorded pass stays valid only while the series' tokens are unchanged
and the bytes still pass the pixel audit.

    uv run --with pillow --with numpy python series_review.py _pixels IMAGE SLUG   # exit 1 when off-palette
"""
import hashlib
import itertools
import json
import re
import subprocess
import sys
import tempfile
from pathlib import Path

BUNDLE = Path(__file__).resolve().parents[1]
ROOT = BUNDLE.parents[2]
SERIES = BUNDLE / "series"
PYTHON = ROOT / ".venv/bin/python"
MAX_OFF = 0.01  # percent of pixels, as for 4.0 cards
REQUIRED = {"re-render:identical", "pixels"}
SAFE_TAG = re.compile(r"</?(?:sub|sup)>|<br\s*/?>", re.I)  # all a card JSON label may carry; the renderers' pages run script
PIXELS = ["uv", "run", "--quiet", "--with", "pillow", "--with", "numpy", "python", str(Path(__file__).resolve()), "_pixels"]


def is_series_source(source):
    return bool(source) and Path(source).name == "series-card.json"


def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def known_series(slug):
    """A plain folder name under series/ with its tokens and renderer; a path here would run another render.py (r9 R9-1)."""
    return isinstance(slug, str) and bool(re.fullmatch(r"[a-z][a-z-]*", slug)) \
        and (SERIES / slug / "tokens.json").is_file() and (SERIES / slug / "render.py").is_file()


def markup_errors(value):
    """Tags in card JSON text beyond sub, sup and br. Renderers write some fields raw, so a tag could redraw the card (r9 R9-3)."""
    if isinstance(value, dict):
        return [e for v in value.values() for e in markup_errors(v)]
    if isinstance(value, list):
        return [e for v in value for e in markup_errors(v)]
    return re.findall(r"<[a-zA-Z/!?][^>]*>?", SAFE_TAG.sub("", value)) if isinstance(value, str) else []


def load(source):
    """The series-card.json record, checked: a known series and the card JSON its hash names. Exits on refusal."""
    record = json.loads(Path(source).read_text())
    slug = record.get("series", "")
    if not known_series(slug):
        sys.exit(f"Refused: {source} names series {slug!r}, which has no system under {SERIES}")
    card = (ROOT / str(record.get("card_json", ""))).resolve()
    if not card.is_relative_to(ROOT) or not card.is_file() or digest(card) != record.get("card_json_sha256"):
        sys.exit(f"Refused: the card JSON in {source} is outside the hub, missing or changed since series_spec.py recorded it")
    tags = markup_errors(json.loads(card.read_text()))
    if tags:
        sys.exit(f"Refused: the card JSON in {source} carries markup, which can redraw the card: {tags[:3]}")
    return slug, card


def tokens_digest(slug):
    return digest(SERIES / slug / "tokens.json")


def palette(slug):
    colours = json.loads((SERIES / slug / "tokens.json").read_text())["color"]
    return sorted({tuple(int(v[i:i + 2], 16) for i in (1, 3, 5)) for v in colours.values()
                   if isinstance(v, str) and v.startswith("#") and len(v) == 7})


def pixels_off(image, slug, max_off=MAX_OFF):
    """True when the image strays from the series palette (the 4.0 pixel audit, run on that palette)."""
    from PIL import Image
    sys.path.insert(0, str(Path(__file__).parent))
    from pixel_audit import TOLERANCE, distance_to_segment, solid_blend_blocks
    img = Image.open(image).convert("RGB")
    pal = palette(slug)
    segments = list(itertools.combinations(pal, 2)) + [(c, c) for c in pal]
    off = sum(n for n, colour in img.getcolors(img.width * img.height)
              if min(distance_to_segment(colour, a, b) for a, b in segments) > TOLERANCE)
    share = 100 * off / (img.width * img.height)
    blocks = solid_blend_blocks(img, pal, None)
    print(f"{image}: {share:.3f}% of pixels off the {slug} palette (limit {max_off}%), {blocks} solid blend blocks")
    return share > max_off or blocks > 0


def pixels_pass(image, slug):
    return subprocess.run(PIXELS + [str(image), slug], capture_output=True).returncode == 0


def run_checks(image, source):
    """Every check a series pass depends on, on the exact files; the check names, or exit naming the failure."""
    slug, card = load(source)
    render = SERIES / slug / "render.py"
    with tempfile.TemporaryDirectory() as out:
        run = subprocess.run([str(PYTHON), str(render), str(card), "--out", out, "--name", "review"],
                             cwd=render.parent, capture_output=True, text=True, timeout=600)
        if run.returncode:
            sys.exit(f"Refused: the {slug} renderer refuses this card: {(run.stdout + run.stderr).strip()[-400:]}")
        reviewed = digest(image)
        if reviewed not in {digest(p) for p in (Path(out) / "review.png", Path(out) / "review-square.png") if p.exists()}:
            sys.exit(f"Refused: the image is not what the {slug} renderer draws from {card}")
    if not pixels_pass(image, slug):
        sys.exit(f"Refused: off-palette pixels for {slug}")
    return [f"series:{slug}", "renderer:exit 0", "re-render:identical", "pixels"]


def state(entry, sha256, image=None):
    """Status of a recorded series pass: stale when the series tokens changed, invalid when checks or bytes fail."""
    slug = entry["series"]
    if not known_series(slug):
        return "invalid"
    if entry.get("tokens_sha256") != tokens_digest(slug):
        return "stale"
    if not REQUIRED <= set(entry.get("checks_run") or []):
        return "invalid"
    if image is not None and (digest(image) != sha256 or not pixels_pass(image, slug)):
        return "invalid"
    return "passed"


if __name__ == "__main__" and sys.argv[1:2] == ["_pixels"]:
    sys.exit(1 if pixels_off(sys.argv[2], sys.argv[3]) else 0)
