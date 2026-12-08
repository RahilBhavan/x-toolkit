"""Browser checks on a rendered card that need geometry or pixels (run inside the Playwright Firefox page).

proportions(pg)  Every data mark carries data-m (its id), data-q (the scale it shares), data-v (its value) and
                 data-enc (how the value is drawn: w, h, len, area). The check measures the drawn geometry in the
                 browser (getBBox, getTotalLength, polygon area), sums parts of one id, fits one scale per group and
                 fails any mark more than 1.5% (or 2 px) off it: Tufte's Lie factor 1, measured, not trusted.
                 A card must have at least one group with two or more marks.
text_pixels(pg)  Renders the card three ways (as is, the text alone on magenta with everything else hidden, and with
                 text made transparent) and compares the pixels inside each text box:
                   - covered: where the text-alone render has ink of this text (any colour or opacity), the real
                     render is the same as the render without text, so the text does not show (any stacking context);
                   - low contrast: under the glyph pixels, the ground has less than 3:1 contrast with the text colour.
                 The old collision check compared text boxes with each other only, so a key swatch over a label
                 passed (isotype2 ai-037, Nov 25, 2026).
Both return a list of problems; empty means the card passed.
"""
import base64

TOL, TOL_PX, MIN_CONTRAST, LOW_SHARE = 0.015, 2.0, 3.0, 0.08

PROPORTIONS = r"""() => {
  const out = [], marks = {};
  const area = el => {
    const t = el.tagName.toLowerCase();
    if (t === 'rect') { const b = el.getBBox(); return b.width * b.height; }
    if (t === 'circle') { const r = el.r.baseVal.value; return Math.PI * r * r; }
    let pts = [];
    if (t === 'polygon') pts = [...el.points].map(p => [p.x, p.y]);
    else if (el.getTotalLength) { const L = el.getTotalLength(); for (let i = 0; i < 720; i++) { const p = el.getPointAtLength(L * i / 720); pts.push([p.x, p.y]); } }
    else { const r = el.getBoundingClientRect(); return r.width * r.height; }
    let a = 0; for (let i = 0; i < pts.length; i++) { const [x0, y0] = pts[i], [x1, y1] = pts[(i + 1) % pts.length]; a += x0 * y1 - x1 * y0; }
    return Math.abs(a) / 2;
  };
  // getBBox and getTotalLength are in the element's own units: scale them by its transform (and its ancestors')
  // so a mark shrunk with transform="scale(.5 1)" is measured as drawn. Rotation does not change a length.
  const ctm = el => { const m = el.getCTM && el.getCTM(); if (!m) return {sx: 1, sy: 1, det: 1, skew: false};
    const sx = Math.hypot(m.a, m.b), sy = Math.hypot(m.c, m.d);
    return {sx, sy, det: Math.abs(m.a * m.d - m.b * m.c), skew: Math.abs(m.a * m.c + m.b * m.d) > 1e-3 * sx * sy}; };
  const noSkew = (el, enc) => { if (svgEl(el) && enc !== 'area' && ctm(el).skew)
    out.push('data mark ' + el.dataset.m + ': a skewed (sheared) transform cannot be measured'); };
  const svgEl = el => el instanceof SVGGraphicsElement;
  const box = el => svgEl(el) ? el.getBBox() : el.getBoundingClientRect();
  const len = el => {
    const L = el.getTotalLength(), da = (el.getAttribute('stroke-dasharray') || '').trim(), t = ctm(el);
    if (Math.abs(t.sx - t.sy) > 1e-3 * t.sx) out.push('data mark ' + el.dataset.m + ': a stroked mark under a non-uniform scale cannot be measured');
    if (!da || da === 'none') return L * t.sx;
    const dash = parseFloat(da.split(/[ ,]+/)[0]), pl = parseFloat(el.getAttribute('pathLength') || '0');
    return (pl ? L * dash / pl : Math.min(dash, L)) * t.sx;
  };
  // HTML marks: getBoundingClientRect is exact only for an axis-aligned box, so a rotated or skewed HTML mark (or one
  // inside a rotated or skewed ancestor) is reported instead of mismeasured.
  const htmlBent = el => { for (let e = el; e && e !== document.body; e = e.parentElement) {
      const cs = getComputedStyle(e);
      if (cs.rotate && cs.rotate !== 'none' && parseFloat(cs.rotate.split(' ').pop()) % 360 !== 0) return true;   // the CSS rotate property
      const t = cs.transform; if (!t || t === 'none') continue;
      const m = new DOMMatrix(t); if (Math.abs(m.b) > 1e-6 || Math.abs(m.c) > 1e-6) return true; } return false; };
  const how = {w: el => box(el).width * (svgEl(el) ? ctm(el).sx : 1), h: el => box(el).height * (svgEl(el) ? ctm(el).sy : 1), len,
               area: el => area(el) * (svgEl(el) ? ctm(el).det : 1)};
  for (const el of document.querySelectorAll('[data-m]')) {
    const enc = el.dataset.enc, q = el.dataset.q || 'main', id = el.dataset.m;
    if (!how[enc]) { out.push('data mark ' + id + ': unknown data-enc ' + enc); continue; }
    const k = q + '\u0000' + id, m = marks[k] || (marks[k] = {q, id, enc, v: null, d: 0});
    if (el.dataset.v !== undefined) {
      const v = parseFloat(el.dataset.v);
      if (m.v !== null && Math.abs(m.v - v) > 1e-9) out.push('data mark ' + id + ' has two values');
      m.v = v;
    }
    if (m.enc !== enc) out.push('data mark ' + id + ' mixes encodings');
    noSkew(el, enc);
    if (!svgEl(el) && htmlBent(el)) out.push('data mark ' + id + ': a rotated or skewed HTML mark cannot be measured (draw it in SVG)');
    m.d += how[enc](el);
  }
  const groups = {};
  for (const m of Object.values(marks)) {
    if (m.v === null) { out.push('data mark ' + m.id + ' has no data-v'); continue; }
    (groups[m.q] = groups[m.q] || []).push(m);
  }
  let compared = 0;
  for (const [q, ms] of Object.entries(groups)) {
    if (ms.length < 2) continue;
    compared++;
    const k = ms.reduce((a, m) => a + m.d * m.v, 0) / ms.reduce((a, m) => a + m.v * m.v, 0);
    for (const m of ms) {
      const want = m.v * k, off = Math.abs(m.d - want);
      if (off > Math.max(TOL_ * want, TOLPX_ * (m.enc === 'area' ? Math.sqrt(want) * 2 : 1)))
        out.push('proportion off on scale "' + q + '": ' + m.id + ' (' + m.v + ') drawn ' + m.d.toFixed(1) + ', expected ' + want.toFixed(1));
    }
  }
  if (!compared) out.push('no measured data marks: tag the marks with data-m, data-q, data-v and data-enc');
  return {problems: out, marks: Object.values(marks).map(m => [m.q, m.id, m.v, +m.d.toFixed(2)])};
}""".replace('TOLPX_', str(TOL_PX)).replace('TOL_', str(TOL))

TEXT_BOXES = r"""() => {
  const out = [];
  for (const el of document.querySelectorAll('.card *')) {
    if (el.closest('svg')) continue;
    const cs = getComputedStyle(el);
    if (cs.visibility === 'hidden' || +cs.opacity === 0) continue;
    for (const n of el.childNodes) {
      if (n.nodeType !== 3 || !n.textContent.trim()) continue;
      const rg = document.createRange(); rg.selectNodeContents(n);
      for (const r of rg.getClientRects()) if (r.width > 2 && r.height > 2)
        out.push({x: r.left, y: r.top, w: r.width, h: r.height, color: cs.color, t: n.textContent.trim().slice(0, 30)});
    }
  }
  return out;
}"""

ONLY = r"""() => { const st = document.createElement('style');
  st.textContent = 'html,body,.card{background:#FF00FF !important} .card *{visibility:hidden !important;opacity:1 !important;' +
    'color:#000 !important;-webkit-text-fill-color:#000 !important;text-shadow:none !important;filter:none !important;' +
    'mix-blend-mode:normal !important;backdrop-filter:none !important;mask:none !important;clip-path:none !important;' +
    'background:transparent !important;box-shadow:none !important;border-color:transparent !important;outline:none !important}';   // glyph mask: solid black, any opacity
  document.head.appendChild(st);
  for (const el of document.querySelectorAll('.card *')) {
    if (el.closest('svg') || ![...el.childNodes].some(n => n.nodeType === 3 && n.textContent.trim())) continue;
    el.style.setProperty('visibility', 'visible', 'important'); } }"""
BARE = '.card *:not(svg):not(svg *){color:transparent !important;-webkit-text-stroke:0 !important;text-shadow:none !important}'

COMPARE = r"""async ([imgs, boxes, minC, lowShare]) => {
  const load = src => new Promise(ok => { const i = new Image(); i.onload = () => ok(i); i.src = 'data:image/png;base64,' + src; });
  const [a, top, bare] = await Promise.all(imgs.map(load));
  const W = a.width, H = a.height, px = i => { const c = document.createElement('canvas'); c.width = W; c.height = H;
    const g = c.getContext('2d'); g.drawImage(i, 0, 0); return g.getImageData(0, 0, W, H).data; };
  const A = px(a), T = px(top), B = px(bare);
  const lin = v => { v /= 255; return v <= 0.03928 ? v / 12.92 : ((v + 0.055) / 1.055) ** 2.4; };
  const lum = (r, g, b) => 0.2126 * lin(r) + 0.7152 * lin(g) + 0.0722 * lin(b);
  const out = [];
  const MAG = [255, 0, 255], far = (P, i, c) => Math.abs(P[i] - c[0]) + Math.abs(P[i + 1] - c[1]) + Math.abs(P[i + 2] - c[2]);
  const diff = (P, Q, i) => Math.abs(P[i] - Q[i]) + Math.abs(P[i + 1] - Q[i + 1]) + Math.abs(P[i + 2] - Q[i + 2]);
  for (const b of boxes) {
    let n = 0, core = 0, solid = 0, cov = 0, low = 0, worst = 99;
    const x0 = Math.max(0, Math.floor(b.x)), x1 = Math.min(W, Math.ceil(b.x + b.w)), y0 = Math.max(0, Math.floor(b.y)), y1 = Math.min(H, Math.ceil(b.y + b.h));
    for (let y = y0; y < y1; y++) for (let x = x0; x < x1; x++) {
      const i = (y * W + x) * 4; n++;
      // T: this text alone in solid black at full opacity on magenta, above everything, whatever the page's colours,
      // opacity or stacking. Its glyph cores are where the text is. There the real render (A) must differ from the
      // text-free render (B), and the composited pixels must reach the contrast floor.
      const ink = far(T, i, MAG);
      if (ink < 300) continue;
      core++;
      if (diff(A, B, i) < 24) cov++;
      if (ink < 480) continue;   // contrast from fully inked pixels only: anti-aliased edges blend with the ground
      const La = lum(A[i], A[i + 1], A[i + 2]), Lb = lum(B[i], B[i + 1], B[i + 2]), c = (Math.max(La, Lb) + 0.05) / (Math.min(La, Lb) + 0.05);
      solid++;
      if (c < minC) low++;
      worst = Math.min(worst, c);
    }
    if (!core) { out.push('text cannot be checked (no glyph pixels found): "' + b.t + '"'); continue; }
    if (cov > Math.max(20, core * 0.15)) out.push('text does not show (covered, or the same as its ground): "' + b.t + '" (' + cov + ' of ' + core + ' glyph px)');
    else if (solid && low / solid > lowShare) out.push('low contrast behind text: "' + b.t + '" (' + Math.round(100 * low / solid) + '% of glyph pixels under ' + minC + ':1, worst ' + worst.toFixed(2) + ':1)');
  }
  return out;
}"""


def proportions(pg):
    return pg.evaluate(PROPORTIONS)


def text_pixels(pg):
    boxes = pg.evaluate(TEXT_BOXES)
    full = pg.screenshot()
    h = pg.add_style_tag(content=BARE); pg.wait_for_timeout(50)
    bare = pg.screenshot()
    h.evaluate('e => e.remove()')
    pg.evaluate(ONLY); pg.wait_for_timeout(50)   # last: it changes the page and is not undone
    top = pg.screenshot()
    imgs = [base64.b64encode(x).decode() for x in (full, top, bare)]
    return pg.evaluate(COMPARE, [imgs, boxes, MIN_CONTRAST, LOW_SHARE])
