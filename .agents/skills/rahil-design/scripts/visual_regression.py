#!/usr/bin/env python3
"""Pixel regression for the system: render the example brief, screenshot each scene plus the site and explainer at 1200/390px, compare with baseline hashes.

    uv run --with playwright==1.63.0 python visual_regression.py            # exit 1 on any changed scene
    uv run --with playwright==1.63.0 python visual_regression.py --update   # after an intended visual change

Uses Playwright's Firefox (local Chromium screenshots hang on box). Hashes depend on the Firefox build, which is
recorded in the baseline; a different build reports a mismatch to inspect, not proof of a regression.
"""
import argparse
import hashlib
import json
import subprocess
import sys
import tempfile
from pathlib import Path

BUNDLE = Path(__file__).resolve().parents[1]
BASELINE = BUNDLE / "examples/visual-baseline.json"
FIREFOX = Path.home() / ".cache/ms-playwright/firefox-1555/firefox/firefox"


def shoot(out, firefox):
    def scenes_for(preset):
        target = out / preset
        subprocess.run([sys.executable, str(BUNDLE / "scripts/render.py"), str(BUNDLE / "examples/learning-notes.json"),
                        "--out", str(target), "--preset", preset], check=True, capture_output=True)
        return next(target.rglob("scenes"))
    scenes = scenes_for("landscape")
    pages = [(f"{s.stem}", s, 1200, 675) for s in sorted(scenes.glob("*.html"))]
    pages += [(f"{p}-{w}", scenes.parent / f"{p}.html", w, 675) for p in ("index", "artefact") for w in (1200, 390)]
    for preset, (w, h) in (("square", (1080, 1080)), ("portrait", (1080, 1920))):
        pages += [(f"{preset}-{s.stem}", s, w, h) for s in sorted(scenes_for(preset).glob("*.html"))[:2]]
    from playwright.sync_api import sync_playwright
    hashes = {}
    with sync_playwright() as p:
        browser = p.firefox.launch(headless=True, executable_path=str(firefox), timeout=180_000)  # box is often loaded
        page = browser.new_page()
        for name, path, width, height in pages:
            page.set_viewport_size({"width": width, "height": height})
            page.goto(path.as_uri())
            page.add_style_tag(content=".footer{visibility:hidden}")  # version text changes every release
            page.evaluate("document.fonts.ready")
            page.wait_for_timeout(400)
            hashes[name] = hashlib.sha256(page.screenshot(full_page=True, animations="disabled")).hexdigest()
        version = browser.version
        browser.close()
    return {"firefox": version, "scenes": hashes}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--update", action="store_true")
    ap.add_argument("--firefox", default=str(FIREFOX))
    args = ap.parse_args()
    with tempfile.TemporaryDirectory(dir=Path.home() / "scratch") as tmp:
        current = shoot(Path(tmp), args.firefox)
    if args.update:
        BASELINE.write_text(json.dumps(current, indent=2) + "\n")
        print(f"baseline updated: {len(current['scenes'])} scenes, Firefox {current['firefox']}")
        return 0
    base = json.loads(BASELINE.read_text())
    changed = sorted(k for k in base["scenes"].keys() | current["scenes"].keys()
                     if base["scenes"].get(k) != current["scenes"].get(k))
    if base["firefox"] != current["firefox"]:
        print(f"note: baseline Firefox {base['firefox']}, now {current['firefox']}")
    print(f"{len(current['scenes'])} scenes, changed: {', '.join(changed) or 'none'}")
    return 1 if changed else 0


if __name__ == "__main__":
    sys.exit(main())
