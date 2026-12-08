#!/usr/bin/env python3
"""Measure the X series cards for the standards manual, inside each series' own renderer.

Saved card HTML is not always what gets photographed (Requested and others fit type in the page after load), so this
runs each series' render.py on its example cards into a scratch folder and hooks Playwright's screenshot call: the
moment a 1080-wide card is shot, it records every text run's box and computed type (size, weight, family, tracking,
line height, colour, painted background), the graphic boxes, and a JPEG of exactly that frame.
Output: OUT/measure.json + OUT/cards/*.jpg. `series_manual.py` turns that into the manual.

  .venv/bin/python .agents/skills/rahil-design/scripts/series_manual_measure.py OUT [--only SLUG]
"""
import json
import runpy
import subprocess
import sys
from pathlib import Path

SERIES_DIR = Path(__file__).resolve().parents[1] / "series"
# (label, series, renderer args) - the round 6 cards, rendered the way each MAKER.md records
RUNS = [
    ("a", "sat-math", ["examples/sat-math-a-btc-yield-2026.json", "--name", "sat-math-a"]),
    ("b", "sat-math", ["examples/sat-math-b-share-since-may-high.json", "--name", "sat-math-b"]),
    ("a", "wei-math", ["examples/a-eth-per-diluted-share-may-oct.json", "--name", "wei-math-a"]),
    ("a", "wei-math", ["examples/a-eth-per-diluted-share-may-oct.json", "--name", "wei-math-a-square", "--size", "square"]),
    ("b", "wei-math", ["examples/b-staked-run-11.json", "--name", "wei-math-b"]),
    ("b", "wei-math", ["examples/b-staked-run-11.json", "--name", "wei-math-b-square", "--size", "square"]),
    ("a", "receipts", ["examples/x402-four-payments.json", "--name", "receipts-a"]),
    ("b", "receipts", ["examples/mev-slippage-taken.json", "--name", "receipts-b"]),
    ("a", "requested", ["examples/requested-a.json", "--name", "requested-a"]),
    ("b", "requested", ["examples/requested-b.json", "--name", "requested-b"]),
    ("a", "held-out", ["examples/held-out-a-peeked.json", "--name", "held-out-a", "--square"]),
    ("b", "held-out", ["examples/held-out-b-two-questions.json", "--name", "held-out-b", "--square"]),
    ("a", "one-lever", ["examples/mev-batch-clearing.json", "--square"]),
    ("b", "one-lever", ["examples/coinbase-take-rate-cut.json", "--square"]),
]
FACES_JS = """() => [...document.styleSheets].flatMap(s => [...s.cssRules])
  .filter(r => r instanceof CSSFontFaceRule).map(r => r.cssText)"""
CARD_SIZES = {(1080, 1350): "portrait", (1080, 1080): "square"}

MEASURE_JS = """() => {
  const runs = [];
  const opaque = (c) => c && c !== 'none' && c !== 'transparent' && !/rgba\\(.*,\\s*0\\)$/.test(c);
  // what is painted behind the text's centre, including fills drawn by siblings or SVG shapes underneath it
  const painted = (el, r) => {
    const x = Math.min(innerWidth - 1, Math.max(0, r.left + r.width / 2));
    const y = Math.min(innerHeight - 1, Math.max(0, r.top + r.height / 2));
    const stack = document.elementsFromPoint(x, y);
    const self = stack.findIndex(n => n === el || el.contains(n));
    for (const n of stack.slice(self + 1)) {  // only layers painted below the text, never a strike drawn over it
      if (el.contains(n)) continue;
      const cs = getComputedStyle(n);
      const shape = n instanceof SVGGeometryElement;
      if (shape && opaque(cs.fill)) return cs.fill;
      if (!shape && opaque(cs.backgroundColor)) return cs.backgroundColor;
    }
    return null;
  };
  for (const el of document.querySelectorAll('body *')) {
    const own = [...el.childNodes].filter(n => n.nodeType === 3 && n.textContent.trim());
    if (!own.length) continue;
    const cs = getComputedStyle(el);
    if (cs.visibility === 'hidden' || cs.display === 'none') continue;
    const range = document.createRange();
    range.selectNodeContents(el);
    const r = range.getBoundingClientRect();
    if (!r.width || !r.height) continue;
    const parentHasText = el.parentElement && [...el.parentElement.childNodes]
      .some(n => n.nodeType === 3 && n.textContent.trim());
    const inline = cs.display === 'inline' && parentHasText;
    runs.push({
      text: (inline ? own.map(n => n.textContent.trim()).join(' ') : el.textContent.trim().replace(/\\s+/g, ' ')).slice(0, 60),
      tag: el.tagName.toLowerCase(),
      cls: (el.getAttribute('class') || '').trim(),
      inline,
      x: r.left, y: r.top, w: r.width, h: r.height,
      size: parseFloat(cs.fontSize), weight: cs.fontWeight, family: cs.fontFamily.split(',')[0].replace(/["']/g, ''),  // design-lint: allow reads measured family
      tracking: cs.letterSpacing, transform: cs.textTransform, line: cs.lineHeight, style: cs.fontStyle, stretch: cs.fontStretch,
      color: cs.color, bg: painted(el, r),
    });
  }
  // graphics (dot grids, bars, rules, zips) count as filled space; full-bleed grounds and bands do not
  const graphics = [];
  const area = innerWidth * innerHeight;
  for (const el of document.querySelectorAll('body *')) {
    if (el.closest('svg') && el.tagName.toLowerCase() !== 'svg') continue;
    const cs = getComputedStyle(el);
    const r = el.getBoundingClientRect();
    if (!r.width || !r.height || cs.display === 'none') continue;
    const media = ['svg', 'img', 'canvas'].includes(el.tagName.toLowerCase());
    const bg = cs.backgroundColor && cs.backgroundColor !== 'transparent' && !/rgba\\(.*,\\s*0\\)$/.test(cs.backgroundColor);
    const border = parseFloat(cs.borderTopWidth) + parseFloat(cs.borderBottomWidth) > 0 && r.height < 40;
    const textless = !el.textContent.trim();
    if ((media && r.width * r.height < area * 0.6) || (textless && (bg || border) && r.width * r.height < area * 0.25))
      graphics.push({x: r.left, y: r.top, w: r.width, h: r.height, tag: el.tagName.toLowerCase()});
  }
  return {runs, graphics};
}"""


def hook(label, slug, out, args):
    """Child process: patch Playwright's screenshots, then run the series renderer as __main__."""
    from playwright.sync_api import ElementHandle, Locator, Page

    out = Path(out)
    found = json.loads((out / "measure.json").read_text()) if (out / "measure.json").exists() else {}

    def capture(page):
        size = page.viewport_size or {}
        fmt = CARD_SIZES.get((size.get("width"), size.get("height")))
        if not fmt or getattr(page, "_manual_busy", False):
            return
        page._manual_busy = True
        key = f"{slug}-{label}" + ("" if fmt == "portrait" else "-square")
        image = out / "cards" / f"{key}.jpg"
        ORIGINAL[Page](page, path=str(image), type="jpeg", quality=82)
        found[key] = {"slug": slug, "card": label, "format": fmt, "w": size["width"], "h": size["height"],
                      "source": f"series/{slug}/" + args[0], "image": image.name,
                      "name": args[args.index("--name") + 1] if "--name" in args else None, **page.evaluate(MEASURE_JS),
                      "faces": page.evaluate(FACES_JS)}
        (out / "measure.json").write_text(json.dumps(found, indent=1))
        page._manual_busy = False

    ORIGINAL = {cls: cls.screenshot for cls in (Page, Locator, ElementHandle)}

    def patched(cls, page_of):
        def shot(self, *a, **k):
            capture(page_of(self))
            return ORIGINAL[cls](self, *a, **k)
        return shot
    Page.screenshot = patched(Page, lambda s: s)
    Locator.screenshot = patched(Locator, lambda s: s.page)
    ElementHandle.screenshot = patched(ElementHandle, lambda s: s.owner_frame().page)
    sys.path.insert(0, str(SERIES_DIR / slug))
    sys.argv = ["render.py", *args, "--out", str(out / "render" / slug)]
    runpy.run_path(str(SERIES_DIR / slug / "render.py"), run_name="__main__")


def runs():
    """Schema v2 series list their own showcase cards in tokens.json; older series fall back to RUNS."""
    found = []
    for slug in dict.fromkeys(s for _, s, _ in RUNS):
        tokens = json.loads((SERIES_DIR / slug / "tokens.json").read_text())
        if tokens.get("schema") == 2 and tokens.get("showcase"):
            found += [(c["label"], slug, [c["card"], "--name", c["name"]]) for c in tokens["showcase"]]
        else:
            found += [r for r in RUNS if r[1] == slug]
    return found


def main(out, only=None):
    out = Path(out)
    (out / "cards").mkdir(parents=True, exist_ok=True)
    (out / "measure.json").unlink(missing_ok=True)
    failed = []
    for label, slug, args in runs():
        if only and slug != only:
            continue
        run = subprocess.run([sys.executable, __file__, "--hook", label, slug, str(out), *args],
                             cwd=SERIES_DIR / slug, capture_output=True, text=True)
        if run.returncode:
            failed.append(f"{slug} {label} {args[-1]}: exit {run.returncode}\n{run.stdout[-600:]}{run.stderr[-600:]}")
    result = json.loads((out / "measure.json").read_text())
    for key, value in sorted(result.items()):
        print(f"{key}: {len(value['runs'])} text runs, {len(value['graphics'])} graphics")
    print("\n".join(failed) or "all renderers exited 0")
    return 1 if failed else 0


if __name__ == "__main__":
    if sys.argv[1] == "--hook":
        sys.exit(hook(*sys.argv[2:5], sys.argv[5:]))
    sys.exit(main(sys.argv[1], sys.argv[3] if len(sys.argv) > 3 and sys.argv[2] == "--only" else None))
