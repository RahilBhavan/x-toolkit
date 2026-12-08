#!/usr/bin/env python3
"""Design review records for finished public visuals, keyed by the file's SHA-256.

    python review_record.py record card.png --status passed --reviewer NAME --source card.html --feed "read at 360px"

A pass re-renders the source card (social_bars.render, Firefox), requires identical PNG bytes, re-measures text
against the feed floors, audits pixels against the tokens and lints the source. Video cannot pass yet. A pass goes
`stale` when tokens.json changes.
    python review_record.py status FILE...        # exit 1 unless every file has a passed record

Records live in the ignored `data/design-reviews/<sha256>.json`, so a copy of the same bytes (for example inside
a content package) keeps its review and any edit needs a new one. A record never implies publication.
"""
import argparse
import hashlib
import json
import sys
from datetime import datetime, timezone
from html.parser import HTMLParser
from pathlib import Path

BUNDLE = Path(__file__).resolve().parents[1]
LEDGER = BUNDLE.parents[2] / "data/design-reviews"
STATUSES = ("pending", "changes_requested", "passed")


def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def tokens_digest():
    return digest(BUNDLE / "assets/tokens.json")


def state(sha256, image=None):
    """Latest review status for these bytes: missing, pending, changes_requested, passed, stale (tokens changed) or
    invalid. Given the image path, a pass is re-checked: the ledger is local JSON, so a forged pass still has to
    survive a fresh pixel audit of the exact bytes."""
    import subprocess
    path = LEDGER / f"{sha256}.json"
    if not path.exists():
        return "missing"
    entry = json.loads(path.read_text())
    if entry.get("status") != "passed":
        return entry.get("status", "invalid")
    if entry.get("series"):  # an X series card is judged against its own series system
        import series_review
        return series_review.state(entry, sha256, image)
    if entry.get("tokens_sha256") != tokens_digest():
        return "stale"
    if not {"re-render:identical", "pixels"} <= set(entry.get("checks_run") or []) and \
            not any("re-render:identical" in e.get("checks_run", []) for e in entry.get("history", [])):
        return "invalid"
    if image is not None:
        if digest(image) != sha256:
            return "invalid"
        audit = subprocess.run(["uv", "run", "--quiet", "--with", "pillow", "--with", "numpy", "python",
                                str(Path(__file__).parent / "pixel_audit.py"), str(image)], capture_output=True)
        if audit.returncode:
            return "invalid"
    return "passed"


# Rahil, 2026-10-26: unreviewed images are refused at handoff (kit and connector) from the day after the posting trial.
DESIGN_REVIEW_FROM = "2026-11-03"


def review_required(flag=False, today=None):
    """True once refusing unreviewed images is the default (America/Detroit date), or earlier when asked."""
    from datetime import date, datetime
    from zoneinfo import ZoneInfo
    today = today or datetime.now(ZoneInfo("America/Detroit")).date()
    return bool(flag) or today >= date.fromisoformat(DESIGN_REVIEW_FROM)


def unreviewed(root, assets, flag=False, today=None):
    """Package images that lack a passed, re-audited review while the refusal is in force."""
    if not review_required(flag, today):
        return []
    return [a["path"] for a in assets if a["path"].lower().endswith(MEDIA)
            and state(a["sha256"], Path(root) / a["path"]) != "passed"]


MEDIA = (".png", ".jpg", ".jpeg", ".webp", ".gif", ".avif", ".svg", ".mp4", ".mov", ".webm")
RASTER = (".png", ".jpg", ".jpeg", ".webp", ".avif")
VIDEO = (".mp4", ".mov", ".webm", ".gif")
UV = ["uv", "run", "--quiet", "--with", "playwright==1.63.0", "--with", "pillow", "--with", "numpy", "--with", "fonttools",
      "python"]


def verify_render(file, source):
    """Run under uv: re-render the source card, compare bytes, measure text and audit pixels. Prints JSON."""
    import tempfile
    from pixel_audit import audit
    from social_bars import face_errors, missing_glyphs, png_width, render
    import exhibit_card
    exhibit = exhibit_card.is_exhibit(Path(source).read_text(errors="ignore"))
    with tempfile.TemporaryDirectory() as tmp:
        fresh = Path(tmp) / "fresh.png"
        measured = (exhibit_card.render if exhibit else render)(source, fresh, png_width(file))
        same = fresh.read_bytes() == Path(file).read_bytes()
    if exhibit:
        sizes = [px for _, px in measured["sizes"]]
        print(json.dumps({"same_bytes": same, "min_label_px": min(sizes), "point_px": max(sizes),
                          "fonts": [], "problems": exhibit_card.render_errors(measured), "overflow": [], "pixels_off": audit(file, 0.01)}))
        return
    sizes = [px for _, px in measured["sizes"]]
    print(json.dumps({"same_bytes": same, "min_label_px": min(sizes), "point_px": max(sizes), "fonts": measured["fonts"] + [f"no glyph for {g}" for g in missing_glyphs(measured["glyphs"])] +
                      face_errors(measured["faces"]),
                      "overflow": measured["overflow"], "pixels_off": audit(file, 0.01)}))


class HandlerFinder(HTMLParser):
    """Attributes as a browser reads them: `<body/onload=` and `<body title=">" onload=` beat a regex (r9 R9-2)."""

    def __init__(self):
        super().__init__()
        self.found = []

    def handle_starttag(self, tag, attrs):
        self.found += [name for name, value in attrs if name.startswith("on") or
                       "javascript:" in "".join((value or "").split()).lower()]


def source_errors(source):
    """A card source may embed only the bundled font files and may not pull in outside styles or scripts."""
    import base64
    import re
    text = Path(source).read_text(errors="ignore")
    fonts = BUNDLE / "assets/fonts"
    roles = {"Rahil Display": {"Archivo-VF.ttf", "Archivo-Italic-VF.ttf", "Anton-Regular.ttf"}, "Rahil Mono": {"IBMPlexMono-Regular.ttf"}, "Rahil Plex": {"IBMPlexSans-Regular.ttf", "IBMPlexSans-SemiBold.ttf"},
             "Archivo": {"Archivo-VF.ttf", "Archivo-Italic-VF.ttf"}, "Plex Mono": {"IBMPlexMono-Regular.ttf"}}  # exhibit cards (4.0)
    role_sha = {fam: {hashlib.sha256((fonts / n).read_bytes()).hexdigest() for n in names} for fam, names in roles.items()}
    errors = []
    for block in re.findall(r"(?is)@font-face\s*\{([^}]*)\}", text):
        descriptors = {d.strip().lower() for d in re.findall(r"(?:^|;)\s*([\w-]+)\s*:", block)}
        if descriptors - {"font-family", "font-weight", "font-stretch", "font-style", "font-display", "src"}:
            errors.append(f"@font-face uses {sorted(descriptors - {'font-family', 'font-weight', 'font-stretch', 'font-style', 'font-display', 'src'})}; "
                          "only family, weight, stretch, style, display and src are allowed")
        fam = re.search(r"font-family\s*:\s*['\"]?([^;'\"]+)", block)
        for data in re.findall(r"base64,([A-Za-z0-9+/=]+)", block):
            sha = hashlib.sha256(base64.b64decode(data)).hexdigest()
            if not fam or sha not in role_sha.get(fam.group(1).strip(), set()):
                errors.append(f"@font-face {fam and fam.group(1)!r} embeds a file that is not its bundled role font")
    exhibit = "data-exhibit=" in text  # an exhibit draws its figure as inline SVG; it still may not embed anything else
    banned = r"(?i)<(?:img|iframe|object|embed|canvas|video|picture|frame|script|image|foreignobject|use)\b|srcdoc=|href=" if exhibit \
        else r"(?i)<(?:img|iframe|object|embed|svg|canvas|video|picture|frame|script)\b|srcdoc="
    if re.search(banned, text):  # design-lint: allow rule pattern text
        errors.append("the card embeds images, frames, SVG, canvas or scripts; cards are plain HTML text")
    finder = HandlerFinder()
    finder.feed(text)
    if finder.found or re.search(r"(?i)<[^>]*\son[a-z]+\s*=|javascript:", text):  # round-8 N1/N2: a handler ran script that blinded the guard
        errors.append("the card has an event handler or javascript: URL; card sources are static, script-free HTML")
    if re.search(r"(?i)<link\b|@import|<script\b[^>]*\bsrc=|url\(\s*['\"]?(?!data:|#)[^)'\"]+\)", text):  # design-lint: allow rule pattern text
        errors.append("the card loads outside files (link, @import, script src or url()); cards must be self-contained")  # design-lint: allow rule pattern text
    return errors


# Anton (3.x) passes only for card sources that existed before 4.0 (round-7 F10). The frozen list lives beside the
# local ledger; without it every Anton source is refused.
LEGACY = BUNDLE.parents[2] / "data/design-reviews/legacy-3x-sources.json"


def uses_anton(source):
    import base64
    anton = base64.b64encode((BUNDLE / "assets/fonts/Anton-Regular.ttf").read_bytes()).decode()[200:260]
    return anton in Path(source).read_text(errors="ignore")


def legacy_sources():
    return set(json.loads(LEGACY.read_text())) if LEGACY.exists() else set()


def freeze_legacy(args):
    """One-off: list the SHA-256 of every Anton card source under ROOT last written before BEFORE. Never overwrites."""
    from datetime import datetime
    if LEGACY.exists():
        sys.exit(f"{LEGACY} exists; the 3.x list is frozen")
    cut = datetime.fromisoformat(args.before).timestamp()
    found = {digest(p): str(p) for p in Path(args.root).rglob("*.htm*")
             if p.is_file() and p.stat().st_mtime < cut and uses_anton(p)}
    LEGACY.parent.mkdir(parents=True, exist_ok=True)
    LEGACY.write_text(json.dumps(found, indent=0, sort_keys=True))
    print(f"froze {len(found)} Anton sources from {args.root} before {args.before} in {LEGACY}")


def run_checks(args):
    """Run every check a pass depends on, on the exact files; return their names or exit naming the failure."""
    import subprocess
    from design_check import TOKENS, lint
    suffix = Path(args.file).suffix.lower()
    if suffix in VIDEO:
        sys.exit("The gate cannot verify video or animation frames yet; record changes_requested or pending.")
    if suffix not in RASTER:
        sys.exit("Only a rendered PNG/JPEG/WebP can pass; review the image a reader sees, with --source pointing at its card.")
    import series_review
    if series_review.is_series_source(args.source):
        return series_review.run_checks(args.file, args.source)
    source = args.source
    if not source or Path(source).suffix.lower() not in (".html", ".htm"):
        sys.exit("A pass on an image needs --source: the 390px card HTML it was rendered from.")
    if lint([source]):
        sys.exit(f"Refused: {source} fails design_check lint above.")
    if source_errors(source):
        sys.exit("Refused: " + "; ".join(source_errors(source)))
    if uses_anton(source) and digest(source) not in legacy_sources():
        sys.exit("Refused: the source embeds Anton, the retired 3.x face; only card sources frozen before 4.0 may pass "
                 f"with it ({LEGACY}). New cards use Archivo.")
    ran = [f"lint:{Path(source).name}", "self-contained source"]
    result = subprocess.run(UV + [__file__, "_verify", str(Path(args.file).resolve()), str(Path(source).resolve())],
                            capture_output=True, text=True,
                            cwd=Path(__file__).parent, timeout=300)
    if result.returncode:
        sys.exit(f"Refused: could not re-render {source}: {result.stderr.strip()[-400:]}")
    m = json.loads(result.stdout.strip().splitlines()[-1])
    floor = {k: v["$value"]["value"] for k, v in TOKENS["feed"].items()}
    import exhibit_card  # an exhibit is measured on its 1080 canvas; a 3.x card on its 390 one
    scale = floor["content-width-min"] / (exhibit_card.CANVAS if "problems" in m else 390)
    problems = (["the image is not what this source renders"] * (not m["same_bytes"]) +
                [f"labels {m['min_label_px'] * scale:.1f}px at feed size"] * (m["min_label_px"] * scale < floor["label-floor"]) +
                [f"headline {m['point_px'] * scale:.1f}px at feed size"] * (m["point_px"] * scale < floor["point-floor"]) +
                [f"overflow: {o}" for o in m["overflow"]] + ["off-system pixels"] * bool(m["pixels_off"]) +
                [f"font {f!r} in use" for f in set(m["fonts"])] + m.get("problems", []))
    if problems:
        sys.exit("Refused: " + "; ".join(problems))
    return ran + ["re-render:identical", f"feed:{m['min_label_px'] * scale:.1f}/{m['point_px'] * scale:.1f}px", "pixels"]


def record(args):
    if args.status == "passed" and not (args.reviewer and args.feed):
        sys.exit("A pass needs --reviewer and --feed (what you saw at 360px/390px feed size).")
    ran = run_checks(args) if args.status == "passed" else []
    sha = digest(args.file)
    path = LEDGER / f"{sha}.json"
    entry = json.loads(path.read_text()) if path.exists() else {"sha256": sha, "history": []}
    event = {"at": datetime.now(timezone.utc).isoformat(timespec="seconds"), "status": args.status,
             "reviewer": args.reviewer, "checks_run": ran, "checks_noted": [c for c in (args.checks or "").split(",") if c],
             "source": args.source and str(Path(args.source).resolve()),
             "source_sha256": args.source and digest(args.source),
             "feed_inspection": args.feed, "note": args.note, "brief": args.brief, "file": str(Path(args.file).resolve()),
             "system_version": (BUNDLE / "VERSION").read_text().strip(), "tokens_sha256": tokens_digest()}
    import series_review
    if series_review.is_series_source(args.source):
        series, _ = series_review.load(args.source)
        event.update(series=series, system_version=f"series/{series} (STANDARD v2)",
                     tokens_sha256=series_review.tokens_digest(series))
    entry["history"].append(event)
    entry.update(status=args.status, reviewer=args.reviewer, system_version=event["system_version"], series=event.get("series"),
                 tokens_sha256=event["tokens_sha256"], checks_run=ran)
    LEDGER.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(entry, indent=2) + "\n")
    print(f"{args.file}: {args.status} ({sha[:12]})")


def status(args):
    failed = False
    for file in args.files:
        current = state(digest(file), file)
        failed |= current != "passed"  # stale and changes_requested both count as not passed
        print(f"{file}: {current if current == 'passed' else 'design review pending (' + current + ')'}")
    return failed


def main():
    if sys.argv[1:2] == ["_verify"]:
        sys.path.insert(0, str(Path(__file__).parent))
        return verify_render(*sys.argv[2:4])
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="command", required=True)
    rec = sub.add_parser("record")
    rec.add_argument("file")
    rec.add_argument("--status", choices=STATUSES, default="pending")
    rec.add_argument("--reviewer")
    rec.add_argument("--checks", help="extra checks you ran by hand (lint and feed are run automatically)")
    rec.add_argument("--source", help="HTML/SVG/script the image or video was rendered from (required to pass one)")
    rec.add_argument("--feed", help="what was inspected at 360px/390px feed size")
    rec.add_argument("--brief", help="brief.json, recorded for reference; the gate re-measures and does not trust it")
    rec.add_argument("--note")
    st = sub.add_parser("status")
    st.add_argument("files", nargs="+")
    fr = sub.add_parser("freeze-legacy")
    fr.add_argument("root")
    fr.add_argument("--before", required=True, help="ISO date-time; 4.0.0 shipped on 2026-10-27")
    args = ap.parse_args()
    sys.exit(record(args) if args.command == "record" else freeze_legacy(args) if args.command == "freeze-legacy" else status(args))


if __name__ == "__main__":
    main()
