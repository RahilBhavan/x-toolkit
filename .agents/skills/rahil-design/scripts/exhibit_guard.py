#!/usr/bin/env python3
# design-owner: rahil-design because this is rahil-design 4.0's exhibit review-gate guard
"""The exhibit hidden-text guard run in the browser, and its glyph and font-byte checks (round 7, 2026-10-28).

Split from exhibit_card.py (size limit). exhibit_card.render evaluates GUARD; render_errors calls guard_errors.
"""
from __future__ import annotations

from pathlib import Path

# The 3.10 gate checks for hidden, faked or covered text, with the exhibit look's own allowances: positioned blocks,
# italic callouts, letter-spacing down to -0.05em, variable width and the highlighter gradient on <mark>.
GUARD = r"""() => {
  const out = {problems: [], glyphs: [], faces: []};
  const allowedFace = ['font-family', 'font-weight', 'font-stretch', 'font-width', 'font-style', 'font-display', 'src'];
  for (const sheet of document.styleSheets) for (const rule of sheet.cssRules) {
    if (rule instanceof CSSFontFaceRule) {
      const props = [...rule.style].filter(p => !allowedFace.includes(p));
      if (props.length) out.problems.push('@font-face uses ' + props.join(', '));
      const src = rule.style.getPropertyValue('src');
      if (!/^url\("?data:font\/[\w-]+;base64,/.test(src.trim()) || /local\(/.test(src)) out.problems.push('@font-face src is not an embedded bundled font');
      out.faces.push([rule.style.getPropertyValue('font-family').replace(/["']/g, '').trim(), src]);
    } else if (rule.selectorText && /::?(first-letter|first-line|marker|selection|placeholder|backdrop|before|after)/.test(rule.selectorText)) {
      out.problems.push('pseudo-element styling ' + rule.selectorText);
    } else if (!(rule instanceof CSSStyleRule)) {
      out.problems.push('unsupported CSS rule ' + rule.constructor.name);
    }
  }
  for (const el of document.querySelectorAll('input, textarea, select, button, option, li, summary, details, marquee, img, iframe, object, embed, canvas, video, foreignObject, use, image'))
    out.problems.push('embedded or interactive element ' + el.tagName);
  const rgb = c => (c.match(/[\d.]+/g) || []).map(Number);
  const lum = c => { const v = rgb(c).slice(0, 3).map(x => { x /= 255; return x <= .04045 ? x / 12.92 : ((x + .055) / 1.055) ** 2.4; });  // design-lint: allow measurement parsing code
                     return .2126 * v[0] + .7152 * v[1] + .0722 * v[2]; };
  const opaque = c => rgb(c).length === 3 || (rgb(c)[3] ?? 0) > 0;  // design-lint: allow measurement parsing code
  const behind = el => { for (let e = el; e; e = e.parentElement) { const cs = getComputedStyle(e);
                         if (e.tagName === 'MARK' && /^linear-gradient\(/.test(cs.backgroundImage)) return cs.backgroundImage.match(/rgba?\([^)]*\)/)[0];
                         if (opaque(cs.backgroundColor)) return cs.backgroundColor; } return 'rgb(17, 18, 20)'; };  // design-lint: allow measurement parsing code
  const OK = {fontStyle: ['normal', 'italic'], writingMode: ['horizontal-tb'], textOrientation: ['mixed'],
    fontVariantPosition: ['normal'], fontVariantNumeric: ['normal', 'tabular-nums', 'lining-nums tabular-nums', 'tabular-nums lining-nums'],
    fontVariantEastAsian: ['normal'], fontVariantAlternates: ['normal'], fontVariantLigatures: ['normal'], fontVariantCaps: ['normal'],
    fontFeatureSettings: ['normal'], fontVariationSettings: ['normal'], textEmphasisStyle: ['none'], textDecorationLine: ['none'],
    webkitTextStrokeWidth: ['0px'], textShadow: ['none'], boxShadow: ['none'], textIndent: ['0px'], direction: ['ltr'],
    unicodeBidi: ['normal', 'isolate'], textTransform: ['none', 'uppercase'], transform: ['none'], zoom: ['1', 'normal', undefined],
    filter: ['none'], clipPath: ['none'], mask: ['none', undefined], mixBlendMode: ['normal'], visibility: ['visible'],
    display: ['block', 'inline', 'inline-block', 'flex', 'inline-flex', 'grid', 'none', 'contents'], strokeWidth: ['1px', '1.6px', '0px', '1.5px', '2px', '3px'],
    paintOrder: ['normal'], fontSizeAdjust: ['none', undefined]};
  const own = el => [...el.childNodes].filter(n => n.nodeType === 3).map(n => n.textContent).join('');
  for (const el of document.querySelectorAll('body, body *')) {
    const cs = getComputedStyle(el), text = own(el), svgText = el instanceof SVGElement;
    for (const [prop, ok] of Object.entries(OK)) {
      if (svgText && ['display', 'strokeWidth'].includes(prop)) continue;
      if (!svgText && prop === 'strokeWidth') continue;
      if (!ok.includes(cs[prop])) out.problems.push(`${prop} ${cs[prop]} on ${el.tagName}`);
    }
    if (cs.backgroundImage !== 'none' && !(el.tagName === 'MARK' && /^linear-gradient\((rgb\(255, 229, 0\)(, )?)+\)/.test(cs.backgroundImage)))
      out.problems.push('background image on ' + el.tagName);
    if (parseFloat(cs.opacity) < 1 || parseFloat(cs.fillOpacity) < 1) out.problems.push('opacity on ' + el.tagName);
    if (parseFloat(cs.outlineWidth) > 3 && cs.outlineStyle !== 'none') out.problems.push('outline wider than 3px on ' + el.tagName);
    if (parseInt(cs.zIndex) < 0) out.problems.push('negative z-index on ' + el.tagName);
    if (parseFloat(cs.letterSpacing) < -0.05 * parseFloat(cs.fontSize) || parseFloat(cs.wordSpacing) < 0) out.problems.push('tight spacing on ' + el.tagName);
    if (['marginTop', 'marginRight', 'marginBottom', 'marginLeft'].some(m => parseFloat(cs[m]) < 0)) out.problems.push('negative margin on ' + el.tagName);
    for (const pseudo of ['::before', '::after', '::marker']) {
      const c = getComputedStyle(el, pseudo).content;
      if (c && !['none', 'normal'].includes(c)) out.problems.push('generated content on ' + el.tagName + pseudo);
    }
    if (!text.trim()) continue;
    if (rgb(cs.color)[3] !== undefined && rgb(cs.color)[3] < 1) out.problems.push('transparent text on ' + el.tagName);  // design-lint: allow measurement parsing code
    if (cs.webkitTextFillColor && cs.webkitTextFillColor !== cs.color) out.problems.push('text fill differs from colour on ' + el.tagName);
    if (['hidden', 'clip', 'scroll', 'auto'].includes(cs.overflowY) && el.scrollHeight > el.clientHeight + 1 && el.tagName !== 'DIV')
      out.problems.push('text cut off in ' + el.tagName);
    out.glyphs.push([cs.fontFamily.split(',')[0].replace(/["']/g, '').trim(), cs.fontStyle, text]);
    // Nothing may be drawn over the words: sample each own text node's box and require the text element on top.
    let ground = null, covered = false;
    for (const node of [...el.childNodes].filter(n => n.nodeType === 3 && n.textContent.trim())) {
      const range = document.createRange(); range.selectNodeContents(node);
      for (const r of range.getClientRects()) for (const fx of [0.2, 0.5, 0.8]) {
        const x = r.left + r.width * fx, y = r.top + r.height / 2, stack = document.elementsFromPoint(x, y);
        if (stack[0] && !el.contains(stack[0])) covered = true;
        // SVG text sits on the first filled shape under it, not on its HTML ancestors.
        const shape = svgText && stack.find(s => s !== el && s instanceof SVGGeometryElement && s.tagName !== 'line' && !/none/.test(getComputedStyle(s).fill));
        if (shape && !ground) ground = getComputedStyle(shape).fill;
      }
    }
    if (covered) out.problems.push('covered text: ' + text.trim().slice(0, 20));
    const a = lum(svgText ? cs.fill : cs.color), b = lum(ground || behind(el)), ratio = (Math.max(a, b) + .05) / (Math.min(a, b) + .05);
    if (ratio < 4.5) out.problems.push(`text contrast ${ratio.toFixed(2)}:1 on ` + text.trim().slice(0, 20));
  }
  out.problems = [...new Set(out.problems)];
  return out;
}"""

GLYPH_FILES = {("Archivo", "normal"): "Archivo-VF.ttf", ("Archivo", "italic"): "Archivo-Italic-VF.ttf",
               ("Plex Mono", "normal"): "IBMPlexMono-Regular.ttf"}
ROLE_FILES = {"Archivo": {"Archivo-VF.ttf", "Archivo-Italic-VF.ttf"}, "Plex Mono": {"IBMPlexMono-Regular.ttf"}}


def guard_errors(g: dict) -> list[str]:
    """Hidden-text problems, characters the exhibit faces cannot draw, and faces that are not the bundled bytes."""
    import base64
    import hashlib
    import re
    from fontTools.ttLib import TTFont
    fonts = Path(__file__).resolve().parents[1] / "assets/fonts"
    errors = list(g["problems"])
    cmaps = {}
    for family, style, text in g["glyphs"]:
        name = GLYPH_FILES.get((family, "italic" if style == "italic" else "normal"))
        if not name:
            errors.append(f"text set in {family!r}, not an exhibit face")
            continue
        cmap = cmaps.setdefault(name, TTFont(fonts / name).getBestCmap())
        errors += [f"no glyph for {ch!r} in {family}" for ch in sorted(set(text)) if not ch.isspace() and ord(ch) not in cmap]
    for family, src in g["faces"]:
        shas = {hashlib.sha256(base64.b64decode(d)).hexdigest() for d in re.findall(r"base64,([A-Za-z0-9+/=]+)", src)}
        allowed = {hashlib.sha256((fonts / n).read_bytes()).hexdigest() for n in ROLE_FILES.get(family, ())}
        if not shas or not shas <= allowed:
            errors.append(f"@font-face {family!r} does not embed its bundled exhibit font")
    return sorted(set(errors))
