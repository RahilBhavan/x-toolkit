#!/usr/bin/env python3
"""Measure a rendered figure page: text sizes, collisions, clipping and contrast.

    uv run --with playwright==1.63.0 python inspect_render.py page.html --size 1080x1080 [--brief brief.json]

Opens the HTML (an SVG or HTML card) in Chromium or Firefox at the given size and reports, from the rendered layout:
- every text element's rendered font size (font-size x on-screen scale), smallest and largest;
- text overlapping other text;
- SVG text drawn over a line, path or filled rect/circle (FAIL, or WARN when the text has a halo). A table band and a
  data bar are both plain filled shapes, so both count; the message names the topmost shape, its colour and whether
  the text sits inside it or its edge crosses the text;
- text clipped by the page or its SVG viewport;
- WCAG contrast of each text against what is painted behind it. The inspector samples points across the text box and
  walks the elements under each in paint order (elementsFromPoint: z-index, then DOM order), compositing fills and
  backgrounds, including CSS and SVG gradients, down to the first opaque layer. A gradient counts every colour stop
  and a partial background layer counts what shows around it too; the lowest ratio is reported. Images under text
  get a WARN because their pixels are not measured.
--brief writes min_label_px, point_px and contrast_min into the brief (smallest across every size you inspect if
run once per size; values only go down). Exit 1 on any FAIL, 2 on bad input.
--browser chromium (default) uses /usr/bin/chromium when present, else Playwright's Chromium; --browser firefox uses
Playwright's Firefox, which Proof Desk renders with (system Chromium aborts in some sandboxes).
"""
import argparse, json, shutil, sys
from pathlib import Path

JS = r"""
() => {
  const W = innerWidth, H = innerHeight;
  // hit-test every painted element, including ones the page marks pointer-events:none (SVG stays visiblePainted)
  const pe = document.createElement('style');
  pe.textContent = '*{pointer-events:auto!important}';
  document.documentElement.appendChild(pe);
  const parse = c => { const m = c.match(/[\d.]+/g); return m ? m.slice(0, 4).map(Number) : null; };
  const lum = ([r, g, b]) => { const f = v => (v /= 255) <= 0.03928 ? v / 12.92 : ((v + 0.055) / 1.055) ** 2.4;
    return 0.2126 * f(r) + 0.7152 * f(g) + 0.0722 * f(b); };
  const ratio = (a, b) => { const [x, y] = [lum(a), lum(b)].sort((p, q) => q - p); return (x + 0.05) / (y + 0.05); };
  // What is painted behind a text: walk the elements under each sample point in paint order (topmost first, as
  // elementsFromPoint returns them, so z-index and DOM order both count) and composite their fills and backgrounds
  // down to the first opaque layer. A gradient adds one candidate per colour stop; contrast takes the worst.
  const hex = c => '#' + c.slice(0, 3).map(v => Math.round(v).toString(16).padStart(2, '0')).join('').toUpperCase();
  const cv = document.createElement('canvas').getContext('2d', {willReadFrequently: true});
  const rgba = s => {
    const m = s.trim().match(/^rgba?\(\s*([\d.]+)[,\s]+([\d.]+)[,\s]+([\d.]+)(?:\s*[,/]\s*([\d.]+)(%?))?\s*\)$/);
    if (m) return [+m[1], +m[2], +m[3], m[4] === undefined ? 1 : m[5] ? m[4] / 100 : +m[4]];
    if (!CSS.supports('color', s)) return null;
    cv.clearRect(0, 0, 1, 1); cv.fillStyle = s; cv.fillRect(0, 0, 1, 1);
    const d = cv.getImageData(0, 0, 1, 1).data; return [d[0], d[1], d[2], d[3] / 255];
  };
  const splitTop = s => { const out = []; let depth = 0, cur = '';
    for (const ch of s) { if (ch === '(') depth++; if (ch === ')') depth--;
      if (ch === ',' && depth === 0) { out.push(cur); cur = ''; } else cur += ch; }
    if (cur.trim()) out.push(cur); return out.map(x => x.trim()); };
  // colour stops of one CSS gradient layer, or null when the layer is not a gradient (url(), image-set() ...)
  const cssStops = layer => {
    const m = layer.match(/^(?:repeating-)?(?:linear|radial|conic)-gradient\(([\s\S]*)\)$/);
    if (!m) return null;
    const stops = [];
    for (const arg of splitTop(m[1])) {
      const fn = arg.match(/^[a-z-]+\([^()]*(?:\([^()]*\)[^()]*)*\)/i), word = arg.split(/\s+/)[0];
      const c = fn ? rgba(fn[0]) : CSS.supports('color', word) ? rgba(word) : null;
      if (c) stops.push(c);
    }
    return stops.length ? stops : null;
  };
  const svgStops = (id, seen = new Set()) => {
    const g = document.getElementById(id);
    if (!g || seen.has(id) || !/gradient$/i.test(g.tagName)) return null;
    seen.add(id);
    const stops = [...g.querySelectorAll('stop')].map(st => { const cs = getComputedStyle(st), c = rgba(cs.stopColor);
      return c && [c[0], c[1], c[2], c[3] * parseFloat(cs.stopOpacity)]; }).filter(Boolean);
    if (stops.length) return stops;
    const href = (g.getAttribute('href') || g.getAttribute('xlink:href') || '').replace(/^#/, '');
    return href ? svgStops(href, seen) : null;
  };
  const opacityOf = e => { let o = 1; for (; e && e.nodeType === 1; e = e.parentElement) o *= parseFloat(getComputedStyle(e).opacity); return o; };
  const fade = (cs, k) => cs.map(c => [c[0], c[1], c[2], c[3] * k]);
  // the paint layers one element contributes at a screen point, topmost first: {cs: candidate colours, partial}
  const GEOM = new Set(['rect', 'circle', 'ellipse', 'path', 'polygon', 'polyline', 'line']);
  const layersOf = (e, x, y, note) => {
    const cs = getComputedStyle(e), tag = e.tagName.toLowerCase(), k = opacityOf(e);
    if (e instanceof SVGElement && tag !== 'svg') {
      if (!GEOM.has(tag) || cs.fill === 'none') { if (tag === 'image' || tag === 'use') note(`an SVG <${tag}>`); return []; }
      const pt = new DOMPoint(x, y).matrixTransform(e.getScreenCTM().inverse());
      if (!e.isPointInFill(pt)) return [];  // a stroke through the text is a text-on-mark issue, not a backdrop
      const ref = cs.fill.match(/url\(\s*["']?#([^"')]+)/);
      const stops = ref ? svgStops(ref[1]) : [rgba(cs.fill)];
      if (!stops || !stops[0]) { note(`a ${tag} with fill ${cs.fill.slice(0, 30)}`); return []; }
      return [{cs: fade(stops, k * parseFloat(cs.fillOpacity))}];
    }
    if (['img', 'canvas', 'video', 'iframe', 'object', 'embed'].includes(tag)) { note(`an <${tag}>`); return []; }
    const out = [], sizes = splitTop(cs.backgroundSize), reps = splitTop(cs.backgroundRepeat);
    if (cs.backgroundImage && cs.backgroundImage !== 'none') splitTop(cs.backgroundImage).forEach((img, i) => {
      const stops = cssStops(img);
      if (!stops) { note(`a background image on <${tag}>`); return; }
      const size = sizes[i % sizes.length] || 'auto', rep = reps[i % reps.length] || 'repeat';
      const full = /^(auto|auto auto|100% 100%|100%|cover)$/.test(size) || /^(repeat|repeat repeat|round|space)$/.test(rep);
      out.push({cs: fade(stops, k), partial: !full});
    });
    const bc = rgba(cs.backgroundColor);
    if (bc && bc[3] > 0) out.push({cs: [[bc[0], bc[1], bc[2], bc[3] * k]]});
    return out;
  };
  const over = (a, b) => { const al = a[3] + b[3] * (1 - a[3]);
    return al ? [0, 1, 2].map(i => (a[i] * a[3] + b[i] * b[3] * (1 - a[3])) / al).concat(al) : [0, 0, 0, 0]; };
  // candidate backdrop colours (opaque RGB) for a stack of elements at one point
  const backdrop = (stack, x, y, note) => {
    const layers = [];
    walk: for (const e of stack) for (const L of layersOf(e, x, y, note)) {
      layers.push(L);
      if (!L.partial && L.cs.every(c => c[3] >= 0.999)) break walk;
    }
    let res = [[255, 255, 255, 1]];  // the browser's default canvas
    for (const L of layers.reverse()) {
      const next = L.cs.flatMap(c => res.map(r => over(c, r)));
      res = L.partial ? res.concat(next) : next;
    }
    const seen = new Set();
    return res.map(c => c.slice(0, 3)).filter(c => { const k = hex(c); return !seen.has(k) && seen.add(k); });
  };
  const ancestors = el => { const out = []; for (let e = el; e; e = e.parentElement) out.push(e); return out; };
  const isText = e => e instanceof SVGElement && !!e.closest('text');
  // lowest-contrast backdrop under a text's box; returns [bg, ratio] or null when nothing is measured
  const worstBg = (t, note) => {
    if (!t.color) return null;
    const ink = t.color.slice(0, 3), b = shrink(t, Math.min(3, t.h / 5));
    const nx = Math.max(3, Math.min(40, Math.ceil(b.w / Math.max(b.h / 2, 1)))), pts = [];
    for (let i = 0; i < nx; i++) for (const fy of [0.25, 0.5, 0.75])
      pts.push([b.x + b.w * (i + 0.5) / nx, b.y + b.h * fy]);
    let worst = null;
    const consider = (stack, x, y) => { for (const bg of backdrop(stack, x, y, note)) {
      const r = ratio(ink, bg); if (!worst || r < worst[1]) worst = [bg, r]; } };
    for (const [x, y] of pts) {
      if (x < 0 || y < 0 || x >= W || y >= H) continue;
      let stack = document.elementsFromPoint(x, y);
      const i = stack.indexOf(t.el);
      // only what paints under the text: an SVG text's own fill is its ink, an HTML element's background is a backdrop
      if (i >= 0) stack = stack.slice(t.el instanceof SVGElement ? i + 1 : i);
      consider(stack.filter(e => !isText(e)), x, y);
    }
    if (!worst) consider(ancestors(t.el instanceof SVGElement ? t.el.ownerSVGElement : t.el), -1, -1);
    return worst;
  };
  const texts = [];
  const add = (el, rect, px, color, halo, label) => {
    if (rect.width < 1 || rect.height < 1) return;
    texts.push({el, label: label.trim().slice(0, 40), x: rect.left, y: rect.top, w: rect.width, h: rect.height, px, color, halo});
  };
  for (const t of document.querySelectorAll('svg text')) {
    const cs = getComputedStyle(t), m = t.getScreenCTM();
    const px = parseFloat(cs.fontSize) * Math.hypot(m.a, m.b);
    const halo = cs.paintOrder.startsWith('stroke') && parseFloat(cs.strokeWidth) > 0 && cs.stroke !== 'none';
    add(t, t.getBoundingClientRect(), px, parse(cs.fill), halo, t.textContent);
  }
  const walker = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
  for (let n; (n = walker.nextNode());) {
    if (!n.textContent.trim() || n.parentElement.closest('svg')) continue;
    const r = document.createRange(); r.selectNodeContents(n);
    const cs = getComputedStyle(n.parentElement);
    for (const rect of r.getClientRects()) add(n.parentElement, rect, parseFloat(cs.fontSize), parse(cs.color), false, n.textContent);
  }
  const issues = [];
  const shrink = (t, k) => ({x: t.x + k, y: t.y + k, w: t.w - 2 * k, h: t.h - 2 * k});
  const hit = (a, b) => a.x < b.x + b.w && b.x < a.x + a.w && a.y < b.y + b.h && b.y < a.y + a.h;
  // text vs text (glyph boxes include line gap, so shrink slightly)
  for (let i = 0; i < texts.length; i++) for (let j = i + 1; j < texts.length; j++) {
    const a = texts[i], b = texts[j];
    if (a.el === b.el) continue;
    if (hit(shrink(a, 2), shrink(b, 2))) issues.push({level: 'FAIL', kind: 'text-overlap', what: `"${a.label}" overlaps "${b.label}"`});
  }
  // text vs marks: walk each stroke in 1px steps and test the points against text boxes; fills by bounding box
  const marks = [];
  for (const s of document.querySelectorAll('svg path, svg line, svg polyline, svg rect, svg circle')) {
    const cs = getComputedStyle(s), m = s.getScreenCTM();
    if (cs.stroke !== 'none' && parseFloat(cs.strokeWidth) > 0 && s.getTotalLength) {
      const L = s.getTotalLength(), step = 1 / Math.max(Math.hypot(m.a, m.b), 0.01);
      const pts = [];
      for (let d = 0; d <= L; d += step) { const q = s.getPointAtLength(d); pts.push(new DOMPoint(q.x, q.y).matrixTransform(m)); }
      marks.push({s, pts, stroke: parse(cs.stroke)});
    }
    if (cs.fill !== 'none' && (s.tagName === 'rect' || s.tagName === 'circle')) marks.push({s, box: s.getBoundingClientRect(), fill: cs.fill.startsWith('url') ? null : parse(cs.fill)});
  }
  // a fill (rect, circle) or stroke under an SVG text; report the topmost one, since it is the one the text is read on
  for (const t of texts) {
    const svg = t.el.closest && t.el.closest('svg');
    if (!svg) continue;
    const box = shrink(t, Math.min(3, t.h / 5));
    const under = marks.filter(mk => mk.pts ? mk.pts.some(q => q.x > box.x && q.x < box.x + box.w && q.y > box.y && q.y < box.y + box.h)
                                            : hit(box, {x: mk.box.left, y: mk.box.top, w: mk.box.width, h: mk.box.height}));
    if (!under.length) continue;
    const top = under[under.length - 1], more = under.length > 1 ? `, over ${under.length - 1} more mark${under.length > 2 ? 's' : ''}` : '';
    let how;
    if (top.pts) how = `its ${top.stroke ? hex(top.stroke) + ' ' : ''}stroke crosses the text`;
    else { const r = top.box, inside = box.x >= r.left && box.y >= r.top && box.x + box.w <= r.right && box.y + box.h <= r.bottom;
      how = `${top.fill ? 'fill ' + hex(top.fill) : 'gradient or pattern fill'}, ${inside ? 'text inside it' : 'its edge crosses the text'}`; }
    issues.push({level: t.halo ? 'WARN' : 'FAIL', kind: 'text-on-mark',
      what: `"${t.label}" sits on a ${top.s.tagName} (${how}${more})${t.halo ? ' (has a halo)' : ''}`});
  }
  // clipping and contrast
  for (const t of texts) {
    if (t.x < -0.5 || t.y < -0.5 || t.x + t.w > W + 0.5 || t.y + t.h > H + 0.5)
      issues.push({level: 'FAIL', kind: 'clipped', what: `"${t.label}" runs past the page`});
    const svg = t.el.ownerSVGElement;
    if (svg) { const r = svg.getBoundingClientRect();
      if (t.x < r.left - 1 || t.x + t.w > r.right + 1 || t.y < r.top - 1 || t.y + t.h > r.bottom + 1)
        issues.push({level: 'FAIL', kind: 'clipped', what: `"${t.label}" runs past its SVG viewport`}); }
    const unmeasured = new Set(), w = worstBg(t, what => unmeasured.add(what));
    t.contrast = w ? w[1] : 21;
    for (const what of unmeasured) issues.push({level: 'WARN', kind: 'contrast',
      what: `"${t.label}" is over ${what}; its pixels are not measured, only the colours under it`});
    const need = t.px >= 24 ? 3 : 4.5;
    if (t.contrast < need) issues.push({level: 'FAIL', kind: 'contrast',
      what: `"${t.label}" ${t.contrast.toFixed(2)}:1 < ${need}:1 (${hex(t.color)} on ${hex(w[0])})`});
  }
  // the main overflow check: anything scrolling past the page
  if (document.documentElement.scrollWidth > W + 1 || document.documentElement.scrollHeight > H + 1)
    issues.push({level: 'FAIL', kind: 'clipped', what: `page content is ${document.documentElement.scrollWidth}x${document.documentElement.scrollHeight}, larger than ${W}x${H}`});
  pe.remove();
  const sizes = texts.map(t => t.px);
  const h1 = [...document.querySelectorAll('h1')].map(e => parseFloat(getComputedStyle(e).fontSize));
  return {count: texts.length, min_label_px: Math.min(...sizes), max_px: Math.max(...sizes),
          point_px: h1.length ? Math.max(...h1) : Math.max(...sizes),
          contrast_min: Math.min(...texts.map(t => t.contrast)),
          smallest: texts.filter(t => t.px === Math.min(...sizes)).slice(0, 3).map(t => t.label), issues};
}
"""


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("page")
    ap.add_argument("--size", default="1080x1080")
    ap.add_argument("--brief")
    ap.add_argument("--min-px", type=float, default=18)
    ap.add_argument("--browser", choices=("chromium", "firefox"), default="chromium")
    a = ap.parse_args()
    try:
        w, h = (int(v) for v in a.size.lower().split("x"))
        page = Path(a.page).resolve(strict=True)
    except (ValueError, OSError) as e:
        print(f"bad input: {e}")
        return 2
    from playwright.sync_api import sync_playwright
    exe = shutil.which("chromium")
    with sync_playwright() as p:
        if a.browser == "firefox":
            b = p.firefox.launch()
        else:
            b = p.chromium.launch(executable_path=exe, args=["--allow-file-access-from-files"]) if exe else p.chromium.launch()
        pg = b.new_page(viewport={"width": w, "height": h})
        pg.goto(page.as_uri())
        pg.evaluate("document.fonts.ready")
        r = pg.evaluate(JS)
        b.close()
    if r["min_label_px"] < 14:
        r["issues"].append({"level": "FAIL", "kind": "size", "what": f"smallest text {r['min_label_px']:.1f}px: {r['smallest']}"})
    elif r["min_label_px"] < a.min_px:
        r["issues"].append({"level": "WARN", "kind": "size", "what": f"smallest text {r['min_label_px']:.1f}px: {r['smallest']}"})
    print(f"{page.name} at {w}x{h}: {r['count']} text runs, {r['min_label_px']:.1f} to {r['max_px']:.1f}px, "
          f"point {r['point_px']:.0f}px, lowest contrast {r['contrast_min']:.2f}:1")
    for i in r["issues"]:
        print(f"  {i['level']}: {i['kind']}: {i['what']}")
    if a.brief:
        bp = Path(a.brief)
        brief = json.loads(bp.read_text())
        for k, v in (("min_label_px", r["min_label_px"]), ("point_px", r["point_px"]), ("contrast_min", r["contrast_min"])):
            v = round(v, 1) if k != "contrast_min" else round(v, 2)
            brief[k] = min(brief.get(k, v), v) if brief.get("measured_by") == "inspect_render" else v
        brief["measured_by"] = "inspect_render"
        sizes = set(brief.get("sizes_checked") or [])
        sizes.add(f"{w}x{h}")
        brief["sizes_checked"] = sorted(sizes)
        bp.write_text(json.dumps(brief, indent=2) + "\n")
        print(f"  wrote measurements into {bp.name}")
    fails = [i for i in r["issues"] if i["level"] == "FAIL"]
    print("RESULT: " + ("FAIL" if fails else "PASS"))
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
