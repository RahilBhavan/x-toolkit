#!/usr/bin/env python3
# design-owner: rahil-design because this is rahil-design 4.0's exhibit card, the look Rahil approved on Oct 27, 2026
"""Cards of kind "exhibit": rahil-design 4.0's research exhibits inside the weekly X pack.

The exhibit itself (frame, forms, rules) lives in Proof Desk (`proofdesk/research`, default ~/projects/proof-desk, or
$RBR_PROOF_DESK). A hub card spec carries it under "exhibit"; `pd research hubspec` writes that spec, with the
gridlines as "scale" and an alt that names every labelled value and date. social_bars, card_rules, cold_read_score and
review_record call the functions here for that kind, so the release gate, the cold read and the design review keep
working unchanged.

Exhibit floors follow present-data (references/design.md): the point at 40 canvas px or more and every label at 18 or
more on the 1080 canvas. They replace the 3.x phone-card floor (22px on a 390 canvas) for this kind only.
"""
from __future__ import annotations

import os
import sys
from functools import lru_cache
from pathlib import Path

PROOF_DESK = Path(os.environ.get("RBR_PROOF_DESK", Path.home() / "projects" / "proof-desk"))
FIREFOX = Path.home() / ".cache/ms-playwright/firefox-1555/firefox/firefox"
CANVAS = 1080
LABEL_PX, POINT_PX = 18, 40
FAMILIES = {"Archivo", "Plex Mono"}

MEASURE = r"""() => {
  const out = {sizes: [], fonts: [], overflow: [], title_lines: 0};
  const card = document.querySelector('.c').getBoundingClientRect();
  for (const el of document.querySelectorAll('.c *')) {
    const own = [...el.childNodes].some(n => n.nodeType === 3 && n.textContent.trim());
    if (!own) continue;
    const cs = getComputedStyle(el);
    const r = el.getBoundingClientRect();
    if (r.width === 0) continue;
    out.sizes.push([el.textContent.trim().slice(0, 40), parseFloat(cs.fontSize)]);
    out.fonts.push(cs.fontFamily.split(',')[0].replace(/['"]/g, '').trim());
    if (r.right > card.right + 0.5 || r.bottom > card.bottom + 0.5 || r.left < card.left - 0.5) out.overflow.push(el.textContent.trim().slice(0, 40));
  }
  const h1 = document.querySelector('h1');
  out.title_lines = Math.round(h1.getBoundingClientRect().height / parseFloat(getComputedStyle(h1).lineHeight));
  return out;
}"""


@lru_cache(maxsize=1)
def hubcard():
    if str(PROOF_DESK) not in sys.path:
        sys.path.insert(0, str(PROOF_DESK))
    from proofdesk.research import hubcard as module
    return module


def is_exhibit(spec_or_html) -> bool:
    if isinstance(spec_or_html, dict):
        return spec_or_html.get("kind") == "exhibit"
    return "data-exhibit=" in str(spec_or_html)


def card_html(spec: dict) -> str:
    """The square exhibit, or Proof Desk's phone variant (feed-scale type) when the spec says "size": "phone"."""
    if spec.get("size") == "phone":
        return hubcard().phone_card_html(spec["exhibit"])
    return hubcard().card_html(spec["exhibit"])


def rule_errors(spec: dict, alt_chars: int) -> list[str]:
    """The exhibit rules (R1 to R13) plus the pack's own: the title and alt match the exhibit, the alt fits X."""
    errors = list(hubcard().errors(spec["exhibit"])) + sign_errors(spec["exhibit"]) + receipt_errors(spec["exhibit"])
    errors += spec_glyph_errors(spec["exhibit"])
    if spec.get("title") != spec["exhibit"].get("title"):
        errors.append("the card title must equal the exhibit title")
    if len(spec.get("alt", "")) > alt_chars:
        errors.append(f"alt text has {len(spec['alt'])} characters; X allows {alt_chars} per image")
    return errors



from exhibit_guard import GUARD, guard_errors  # noqa: E402,F401  (split for size)
from exhibit_rules import receipt_errors, sign_errors, spec_glyph_errors  # noqa: E402,F401


def highlights(spec: dict) -> tuple[int, str]:
    """One accent, named by the exhibit's highlighted title words."""
    return 1, spec["exhibit"].get("key")


def accented_texts(spec: dict) -> list[str]:
    ex = spec["exhibit"]
    return [t for t in (ex.get("key"), ex.get("hero", ["", ""])[0]) if t]


def render(html_path, png_path, export_px: int = CANVAS) -> dict:
    """Render the 1080 square in Firefox at export_px, write the PNG and measure text, fonts and overflow."""
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        browser = p.firefox.launch(headless=True, executable_path=str(FIREFOX), timeout=180_000)  # box is often loaded
        page = browser.new_page(viewport={"width": CANVAS, "height": CANVAS}, device_scale_factor=export_px / CANVAS)
        page.goto(Path(html_path).resolve().as_uri())
        page.evaluate("document.fonts.ready")
        page.wait_for_timeout(300)
        measured = page.evaluate(MEASURE)
        measured["guard"] = page.evaluate(GUARD)
        page.screenshot(path=str(png_path))
        browser.close()
    return measured


def render_errors(m: dict) -> list[str]:
    sizes = [px for _, px in m["sizes"]]
    errors = [f"overflow: {o}" for o in m["overflow"]]
    errors += [f"font {f!r} is not an exhibit font" for f in sorted(set(m["fonts"]) - FAMILIES)]
    errors += [f"text below {LABEL_PX}px on the {CANVAS} canvas"] * (min(sizes) < LABEL_PX)
    errors += [f"the point is under {POINT_PX}px"] * (max(sizes) < POINT_PX)
    errors += [f"title wraps to {m['title_lines']} lines; keep it to 2"] * (m["title_lines"] > 2)
    errors += guard_errors(m["guard"]) if "guard" in m else ["the hidden-text guard did not run"]
    return errors
