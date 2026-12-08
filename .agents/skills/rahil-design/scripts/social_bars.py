#!/usr/bin/env python3
"""Phone-first horizontal bar card: 390x390 authored, 22px labels and a 48px title, tokens only.

    uv run --with playwright==1.63.0 --with fonttools python social_bars.py spec.json OUT_DIR

spec: {"id", "title", "axis", "rows": [{"label", "value", "text", "highlight"?}], "max", "source", "alt"}.
A spec with "kind": "table" is passed to social_table.card_html ({"title", "context", "rows": [{"label", "value",
"highlight"?}], "source"}) and gets the same render, measurement and checks. Kinds "range", "units", "panels" and
"fill" are drawn by social_figures.py. Bars take an optional "label_width" (px, default 96).
Bars start at zero on one shared scale (`max`). card_rules.py checks form and title first: exactly one highlighted
element named by the title (or "accent": "none" with a reason), no two-number tables, no title that restates them all.
Writes card.html, card.png (1080px square; "export_px" to change), brief.json (canvas measurements, overflow) and alt.txt. Exit 1 if any text is
below 22px, anything overflows its box, or the spec breaks the one-accent rule.
"""
import base64
import hashlib
import html
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from chart_theme import FONTS, T, VERSION  # noqa: E402

FIREFOX = Path.home() / ".cache/ms-playwright/firefox-1555/firefox/firefox"
LABEL_PX, TITLE_PX, SIZE = 22, 48, 390


def card_html(spec):
    font = lambda n: base64.b64encode((FONTS / n).read_bytes()).decode()
    rows = []
    for row in spec["rows"]:
        width = 100 * row["value"] / spec["max"]
        cls = "bar hi" if row.get("highlight") else "bar"
        rows.append(f'<div class="row"><span class="label">{html.escape(row["label"])}</span>'
                    f'<span class="track"><span class="{cls}" style="width:calc((100% - 64px) * {width / 100:.4f})">'
                    f'</span><span class="value">{html.escape(row["text"])}</span></span></div>')
    return f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><style>
@font-face{{font-family:'Rahil Display';font-weight:100 900;font-stretch:62% 125%;src:url(data:font/ttf;base64,{font('Archivo-VF.ttf')})}}
@font-face{{font-family:'Rahil Plex';src:url(data:font/ttf;base64,{font('IBMPlexSans-Regular.ttf')})}}
@font-face{{font-family:'Rahil Plex';font-weight:600;src:url(data:font/ttf;base64,{font('IBMPlexSans-SemiBold.ttf')})}}
*{{box-sizing:border-box}}html,body{{margin:0}}
body{{width:{SIZE}px;height:{SIZE}px;background:{T['canvas']};color:{T['ink']};font-family:'Rahil Plex',sans-serif}}
article{{width:{SIZE}px;height:{SIZE}px;padding:20px;display:grid;grid-template-rows:auto minmax(0,1fr) auto;gap:14px}}
h1{{font:800 {TITLE_PX}px/1.0 'Rahil Display',sans-serif;font-stretch:62%;margin:0;text-transform:uppercase;overflow-wrap:anywhere}}
.figure{{background:{T['figure-surface']};color:{T['figure-ink']};border-radius:12px;padding:12px 14px;display:flex;
flex-direction:column;justify-content:center;gap:8px;font-size:{LABEL_PX}px;line-height:1.15;font-variant-numeric:tabular-nums}}
.axis{{color:{T['figure-secondary']}}}
.row{{display:grid;grid-template-columns:{spec.get('label_width', 96)}px 1fr;align-items:center;gap:10px}}
.label{{text-align:right;white-space:nowrap}}.value{{white-space:nowrap}}
.track{{display:flex;align-items:center;gap:8px}}.bar{{display:block;height:18px;flex:none;background:{T['chart-series-3']}}}
.bar.hi{{background:{T['chart-highlight']};outline:2px solid {T['chart-series-1']};outline-offset:-2px}}
.source{{font-size:{LABEL_PX}px;line-height:1.15;color:{T['secondary']};margin:0}}
</style></head><body><article><h1>{html.escape(spec['title'])}</h1>
<div class="figure"><div class="axis">{html.escape(spec['axis'])}</div>{''.join(rows)}</div>
<p class="source">{html.escape(spec['source'])}</p></article></body></html>"""


MEASURE = r"""() => {
  const out = {sizes: [], overflow: [], fonts: []};
  for (const el of document.querySelectorAll('body *')) {
    const t = getComputedStyle(el).transform, z = getComputedStyle(el).zoom;
    if ((t && t !== 'none') || (z && z !== '1' && z !== 'normal')) out.overflow.push('transform or zoom on ' + el.tagName);
  }
  const box = document.querySelector('article').getBoundingClientRect();
  for (const el of document.querySelectorAll('body *')) {
    if (![...el.childNodes].some(n => n.nodeType === 3 && n.textContent.trim())) continue;  // elements that hold text
    const r = el.getBoundingClientRect();
    const ratio = el.offsetWidth ? r.width / el.offsetWidth : 1;  // transforms and zoom shrink what is seen
    const px = parseFloat(getComputedStyle(el).fontSize) * (el.offsetWidth - r.width < 1 ? 1 : ratio);  // offsetWidth is rounded to a whole px
    const face = getComputedStyle(el).fontFamily.split(',')[0].replace(/["']/g, '').trim();
    if (!['Rahil Display', 'Rahil Plex'].includes(face)) out.fonts.push(face);
    out.sizes.push([el.className || el.tagName, px]);
    if (el.scrollWidth > el.clientWidth + 1 || r.right > box.right - 19 || r.bottom > box.bottom - 19 || r.left < box.left + 19)
      out.overflow.push(el.textContent.slice(0, 40));
  }
  const fig = document.querySelector('.figure'), fr = fig.getBoundingClientRect();
  if (fig.scrollHeight > fig.clientHeight + 1) out.overflow.push('figure content taller than its box');
  for (const el of fig.querySelectorAll('*')) { const r = el.getBoundingClientRect();
    if (r.height && (r.top < fr.top - 0.5 || r.bottom > fr.bottom + 0.5)) out.overflow.push('figure child outside the figure: ' + el.textContent.slice(0, 30)); }
  out.title_lines = Math.round(document.querySelector('h1').getBoundingClientRect().height / 48);
  // A label that wraps inside the figure means the words are too long for the panel.
  out.wrapped = [];
  for (const el of document.querySelectorAll('.figure *')) {
    if (![...el.childNodes].some(n => n.nodeType === 3 && n.textContent.trim())) continue;
    const lh = parseFloat(getComputedStyle(el).fontSize) * 1.15;
    const range = document.createRange(); range.selectNodeContents(el);
    if (range.getBoundingClientRect().height > lh * 1.5) out.wrapped.push(el.textContent.trim().slice(0, 40));
  }
  const src = document.querySelector('.source');
  out.source_lines = src ? Math.round(src.getBoundingClientRect().height / (parseFloat(getComputedStyle(src).fontSize) * 1.15)) : 0;
  // The font actually drawn: a family only counts if a loaded face exists and it measures unlike the fallbacks.
  const ctx = document.createElement('canvas').getContext('2d'), sample = 'Hamburgefonstiv 0123456789';
  const width = f => { ctx.font = f; return ctx.measureText(sample).width; };
  for (const fam of ['Rahil Display', 'Rahil Plex']) {
    const loaded = [...document.fonts].some(f => f.family.replace(/["']/g, '') === fam && f.status === 'loaded');
    const w = width(`40px "${fam}", serif`), alt = [width('40px serif'), width('40px sans-serif'), width('40px monospace')];
    if (!loaded || alt.some(a => Math.abs(a - w) < 0.5)) out.fonts.push(fam + ' (not loaded; a fallback is drawn)');
  }
  // Every element: nothing may blur, clip, mask, fade or hide text, and text must contrast with what is behind it.
  const rgb = c => (c.match(/[\d.]+/g) || []).map(Number);
  const lum = c => { const v = rgb(c).slice(0, 3).map(x => { x /= 255; return x <= .04045 ? x / 12.92 : ((x + .055) / 1.055) ** 2.4; });  // design-lint: allow measurement parsing code
                     return .2126 * v[0] + .7152 * v[1] + .0722 * v[2]; };
  const behind = el => { for (let e = el; e; e = e.parentElement) { const b = getComputedStyle(e).backgroundColor;
                         if (rgb(b).length === 3 || (rgb(b)[3] ?? 0) > 0) return b; } return 'rgb(17, 18, 20)'; };  // design-lint: allow measurement parsing code
  out.glyphs = []; out.faces = [];
  // Text properties a card never needs; anything but these values draws glyphs the checks cannot measure.
  const DEFAULTS = {fontStyle: ['normal'], writingMode: ['horizontal-tb'], textOrientation: ['mixed'],
    fontVariantPosition: ['normal'], fontVariantNumeric: ['normal', 'tabular-nums'], fontVariantEastAsian: ['normal'],
    fontVariantAlternates: ['normal'], fontVariantLigatures: ['normal'], fontFeatureSettings: ['normal'],
    fontVariationSettings: ['normal'], fontStretch: ['100%', 'normal', '62%'], fontSynthesis: ['weight style', 'weight style small-caps', 'none', 'weight style small-caps position'],
    textEmphasisStyle: ['none'], textDecorationLine: ['none'], webkitTextStrokeWidth: ['0px'],
    textShadow: ['none'], hyphens: ['manual', 'none'], textRendering: ['auto']};
  // Read the CSS the browser actually parsed, so comments, escapes and quoting cannot hide a rule.
  const allowedFace = ['font-family', 'font-weight', 'font-stretch', 'font-width', 'font-style', 'font-display', 'src'];  // Firefox names the font-stretch descriptor font-width
  for (const sheet of document.styleSheets) for (const rule of sheet.cssRules) {
    if (rule instanceof CSSFontFaceRule) {
      const props = [...rule.style].filter(p => !allowedFace.includes(p));
      if (props.length) out.overflow.push('@font-face uses ' + props.join(', '));
      const src = rule.style.getPropertyValue('src');
      if (!/^url\("?data:font\/[\w-]+;base64,/.test(src.trim()) || /local\(/.test(src)) out.overflow.push('@font-face src is not an embedded bundled font');
      out.faces.push([rule.style.getPropertyValue('font-family').replace(/["']/g, '').trim(), src]);
    } else if (rule.selectorText && /::?(first-letter|first-line|marker|selection|placeholder|backdrop)/.test(rule.selectorText)) {
      out.overflow.push('pseudo-element styling ' + rule.selectorText);
    } else if (!(rule instanceof CSSStyleRule)) {
      out.overflow.push('unsupported CSS rule ' + rule.constructor.name);
    }
  }
  for (const el of document.querySelectorAll('input, textarea, select, button, option, li, summary, details, marquee'))
    out.overflow.push('interactive or list element ' + el.tagName);
  for (const el of document.querySelectorAll('body, body *')) {
    const cs = getComputedStyle(el);
    const hidden = [
      [rgb(cs.color)[3] !== undefined && rgb(cs.color)[3] < 1, 'transparent text colour'],  // design-lint: allow measurement parsing code
      [cs.webkitTextFillColor && cs.webkitTextFillColor !== cs.color, 'text fill differs from colour'],
      [cs.boxShadow !== 'none' || cs.textShadow !== 'none' || (cs.backgroundImage !== 'none' && !(el.dataset.stroke !== undefined
        && !el.textContent && !el.children.length && /^linear-gradient\(/.test(cs.backgroundImage))), 'shadow or background image'],  // only an empty data-stroke mark may draw a gradient line
      [cs.position === 'absolute' || cs.position === 'fixed' || parseInt(cs.zIndex) < 0, 'positioned or layered box'],
      [cs.textIndent !== '0px' || cs.direction === 'rtl' || !['normal', 'isolate'].includes(cs.unicodeBidi), 'moved or reordered text'],
      [parseFloat(cs.letterSpacing) < 0 || parseFloat(cs.wordSpacing) < 0, 'negative letter or word spacing'],
      [['marginTop', 'marginRight', 'marginBottom', 'marginLeft'].some(m => parseFloat(cs[m]) < 0), 'negative margin'],
      [parseFloat(cs.outlineWidth) > 3 && cs.outlineStyle !== 'none', 'outline wider than 3px'],
      [!['none', 'uppercase'].includes(cs.textTransform), 'text-transform ' + cs.textTransform],
      [cs.fontVariantCaps !== 'normal' || (cs.fontSizeAdjust && cs.fontSizeAdjust !== 'none'), 'synthetic caps or size adjust'],
      ...Object.entries(DEFAULTS).map(([prop, ok]) => [cs[prop] !== undefined && !ok.includes(cs[prop]), `${prop} ${cs[prop]}`]),
      [cs.display === 'list-item', 'list marker'],
    ];
    for (const [bad, why] of hidden) if (bad) out.overflow.push(why + ' on ' + el.tagName);
    if (['hidden', 'clip', 'scroll', 'auto'].includes(cs.overflowY) && el.scrollHeight > el.clientHeight + 1)
      out.overflow.push('text cut off vertically in ' + el.tagName);
    const text = [...el.childNodes].filter(n => n.nodeType === 3).map(n => n.textContent).join('');
    if (text.trim()) out.glyphs.push([cs.fontFamily.split(',')[0].replace(/["']/g, '').trim(), parseInt(cs.fontWeight), text]);
    if (cs.filter !== 'none' || cs.clipPath !== 'none' || (cs.mask && cs.mask !== 'none') || parseFloat(cs.opacity) < 1 ||
        cs.visibility === 'hidden' || cs.mixBlendMode !== 'normal')
      out.overflow.push('filter, clip, mask, opacity or blend on ' + el.tagName);
    for (const pseudo of ['::before', '::after']) {
      const c = getComputedStyle(el, pseudo).content;
      if (c && c !== 'none' && c !== 'normal') out.overflow.push('generated content on ' + el.tagName + pseudo);
    }
    if ([...el.childNodes].some(n => n.nodeType === 3 && n.textContent.trim())) {
      const a = lum(cs.color), b = lum(behind(el)), ratio = (Math.max(a, b) + .05) / (Math.min(a, b) + .05);
      if (ratio < 4.5) out.overflow.push(`text contrast ${ratio.toFixed(2)}:1 on ` + el.textContent.trim().slice(0, 20));
    }
  }
  return out;
}"""


FACES = {"Rahil Display": {400: "Archivo-VF.ttf"},
         "Rahil Plex": {400: "IBMPlexSans-Regular.ttf", 600: "IBMPlexSans-SemiBold.ttf"}}


def missing_glyphs(glyphs):
    """Characters a token face has no glyph for: the browser would draw them in a system font."""
    from fontTools.ttLib import TTFont
    cmaps, missing = {}, set()
    for family, weight, text in glyphs:
        faces = FACES.get(family)
        if not faces:
            continue
        name = faces[min(faces, key=lambda w: abs(w - weight))]
        if name not in cmaps:
            cmaps[name] = TTFont(FONTS / name).getBestCmap()
        missing |= {f"{ch!r} in {family}" for ch in text if not ch.isspace() and ord(ch) not in cmaps[name]}
    return sorted(missing)


LEGACY_FACES = {"Rahil Display": {"Anton-Regular.ttf"}}  # 3.x cards released before 4.0 still pass their review


def face_errors(faces):
    """Each parsed @font-face must embed exactly its role's bundled font bytes."""
    import base64
    import hashlib
    import re
    errors = []
    for family, src in faces:
        roles = FACES.get(family)
        data = re.findall(r"base64,([A-Za-z0-9+/=]+)", src)
        shas = {hashlib.sha256(base64.b64decode(d)).hexdigest() for d in data}
        names = set((roles or {}).values()) | (LEGACY_FACES.get(family, set()) if roles else set())
        allowed = {hashlib.sha256((FONTS / n).read_bytes()).hexdigest() for n in names}
        if not roles or not data or not shas <= allowed:
            errors.append(f"@font-face {family!r} does not embed its bundled role font")
    return errors


def png_width(path):
    """Pixel width from the PNG header, so a re-render can match an existing export's scale."""
    import struct
    return struct.unpack(">I", Path(path).read_bytes()[16:20])[0]


def render(html_path, png_path, export_px=1080):
    """Render a 390px card in Firefox at export_px wide (X's 1080 square by default), write the PNG and measure."""
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        browser = p.firefox.launch(headless=True, executable_path=str(FIREFOX), timeout=180_000)  # box is often loaded
        page = browser.new_page(viewport={"width": SIZE, "height": SIZE}, device_scale_factor=export_px / SIZE)
        page.goto(Path(html_path).resolve().as_uri())
        page.evaluate("document.fonts.ready")
        page.wait_for_timeout(300)
        measured = page.evaluate(MEASURE)
        page.screenshot(path=str(png_path))
        browser.close()
    return measured


def exhibit_main(spec, out):
    """kind "exhibit": rahil-design 4.0's research exhibit, drawn by Proof Desk, measured on its 1080 canvas."""
    import exhibit_card
    from card_rules import rule_errors
    errors = rule_errors(spec)
    out.mkdir(parents=True, exist_ok=True)
    (out / "card.html").write_text(exhibit_card.card_html(spec))
    m = exhibit_card.render(out / "card.html", out / "card.png", spec.get("export_px", 1080))
    errors += exhibit_card.render_errors(m)
    sizes = [px for _, px in m["sizes"]]
    brief = {"id": spec["id"], "title": spec["title"], "system_version": VERSION, "accents": 1, "accent_meaning": "title-value",
             "encodings": [{"mark": "exhibit", "form": spec["exhibit"]["form"], "baseline": 0}],
             "sizes_checked": [f"{exhibit_card.CANVAS}x{exhibit_card.CANVAS}"], "measurement_basis": "canvas",
             "measured_by": "exhibit_card/firefox", "min_label_px": min(sizes), "point_px": max(sizes), "title_lines": m["title_lines"],
             "overflow": m["overflow"], "source": spec["source"], "alt": spec["alt"],
             "artifacts": {n: hashlib.sha256((out / n).read_bytes()).hexdigest() for n in ("card.html", "card.png")}}
    (out / "brief.json").write_text(json.dumps(brief, indent=2) + "\n")
    (out / "alt.txt").write_text(spec["alt"] + "\n")
    print(f"{out}/card.png: exhibit, labels {min(sizes)}px, point {max(sizes)}px, {m['title_lines']} title lines; "
          + ("; ".join(errors) or "ok"))
    return 1 if errors else 0


def main():
    spec, out = json.loads(Path(sys.argv[1]).read_text()), Path(sys.argv[2])
    if spec.get("kind") == "exhibit":
        return exhibit_main(spec, out)
    from card_rules import FIGURE_KINDS, rule_errors
    kind = spec.get("kind", "bars")
    table = kind == "table"
    errors = rule_errors(spec)
    if kind == "bars":
        errors += [f"{r['label']}: value outside 0..max" for r in spec["rows"] if not 0 <= r["value"] <= spec["max"]]
    out.mkdir(parents=True, exist_ok=True)
    if kind in FIGURE_KINDS:
        from social_figures import card_html as figure_html
        markup = figure_html(spec)
    elif table:
        from social_table import card_html as table_html
        markup = table_html(spec, json.loads((FONTS.parent / "tokens.json").read_text()), FONTS)
    else:
        markup = card_html(spec)
    (out / "card.html").write_text(markup)
    m = render(out / "card.html", out / "card.png", spec.get("export_px", 1080))
    sizes = [px for _, px in m["sizes"]]
    errors += [f"overflow: {o}" for o in m["overflow"]] + [f"font {f!r} is not a token font" for f in set(m["fonts"])]
    errors += [f"no glyph for {g}; spell it out" for g in missing_glyphs(m["glyphs"])] + face_errors(m["faces"])
    errors += [f"text below {LABEL_PX}px"] * (min(sizes) < LABEL_PX)
    errors += [f"title wraps to {m['title_lines']} lines; keep it to 2"] * (m["title_lines"] > 2)
    errors += [f"label wraps inside the figure: {w!r}; shorten it" for w in m.get("wrapped", [])]
    errors += [f"source note wraps to {m['source_lines']} lines; keep it to 1"] * (m.get("source_lines", 1) > 1)
    brief = {"id": spec["id"], "title": spec["title"], "system_version": VERSION, "accents": 0 if spec.get("accent") == "none" else 1,
             "accent_meaning": spec.get("accent_reason") if spec.get("accent") == "none" else "title-value", "encodings": [{"mark": "table"}] if table else [{"mark": kind}] if kind in FIGURE_KINDS else [{"mark": "bar", "baseline": 0, "scale_max": spec["max"]}],
             "sizes_checked": [f"{SIZE}x{SIZE}"], "measurement_basis": "canvas", "measured_by": "social_bars/firefox",
             "min_label_px": min(sizes), "point_px": max(sizes), "title_lines": m["title_lines"],
             "overflow": m["overflow"], "source": spec["source"], "alt": spec["alt"],
             "artifacts": {n: hashlib.sha256((out / n).read_bytes()).hexdigest() for n in ("card.html", "card.png")}}
    (out / "brief.json").write_text(json.dumps(brief, indent=2) + "\n")
    (out / "alt.txt").write_text(spec["alt"] + "\n")
    print(f"{out}/card.png: labels {min(sizes)}px, title {max(sizes)}px, {m['title_lines']} title lines; "
          + ("; ".join(errors) or "ok"))
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
