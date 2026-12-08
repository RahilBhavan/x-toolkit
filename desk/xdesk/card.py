"""Lane cards for made posts: one checked bank take -> one 1200x1500 PNG in Proofline.

A card spec lives in cards/<bank-id>.json. Every number read off the rendered card (HTML and any SVG text) or in its post must appear in the take's
text or source line, or be a declared derived number: a formula that uses at least one of the take's numbers (plus
100 and 1000) and recomputes to what is printed, a round scale unit ("unit": true), or a rank among the card's rows
("rank": true). The post must not repeat the headline: the post sets up, the card answers.
Rendering uses the hub's Playwright Firefox (Chromium on this box never fires animation frames) and measures the
page: nothing may cross the margin or overflow, and no text may be smaller than MIN_PX so it reads at feed width.
"""
import ast, json, operator, re, subprocess, sys
from pathlib import Path
from .core import HERE, take
from .card_page import STYLES, is_lane_style, page

VENV_PY = Path(sys.executable)
W, H, MIN_PX = 1200, 1500, 34
MAX_WORDS = 20   # Rahil, Nov 25 2026: no useless text; the card should make its point by looking
NUM = re.compile(r'\d[\d,]*(?:\.\d+)?')
CONSTS = {'100', '1000'}
OPS = {ast.Add: operator.add, ast.Sub: operator.sub, ast.Mult: operator.mul, ast.Div: operator.truediv}


def spec(bank_id):
    p = HERE / 'cards' / f'{bank_id}.json'
    if not p.exists(): raise SystemExit(f'no card spec: cards/{bank_id}.json')
    return json.loads(p.read_text())


SKIP = {'bank', 'layout', 'style', 'expr', 'post', 'digits', 'system', 'claim', 'rotation_variant', 'rotation_variants', 'rotation_palettes'}   # names, not card text


def printed(s):
    """Every string in the spec that can end up on a card (any field, any depth), except the post and formulas."""
    out = []
    def walk(x, key=None):
        if key in SKIP: return
        if isinstance(x, str): out.append(x)
        elif isinstance(x, dict): [walk(v, k) for k, v in x.items()]
        elif isinstance(x, list): [walk(v, key) for v in x]
    walk(s)
    return [x for x in out if x]


def _n(x): return x.replace(',', '')


def _eval(node):
    if isinstance(node, ast.Expression): return _eval(node.body)
    if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)): return node.value
    if isinstance(node, ast.BinOp) and type(node.op) in OPS: return OPS[type(node.op)](_eval(node.left), _eval(node.right))
    raise ValueError('only numbers and + - * / are allowed')


# A quantity is a number plus the magnitude written right after it: $2M and $2B are different claims, so is 10 vs 10%.
QTY = re.compile(r'(\d[\d,]*(?:\.\d+)?)(?:\s?(%|(?i:[bmkt]\b|bn\b|billion\b|million\b|thousand\b|trillion\b)))?')
MAG = {'b': 'B', 'bn': 'B', 'billion': 'B', 'm': 'M', 'million': 'M', 'k': 'K', 'thousand': 'K', 't': 'T', 'trillion': 'T', '%': '%'}
MULT = {'': 1, '%': 1, 'K': 1e3, 'M': 1e6, 'B': 1e9, 'T': 1e12}


def quantities(x):
    """[(number without commas, magnitude or '')] for every number in the text."""
    return [(_n(n), MAG.get(m.lower(), m) if m else '') for n, m in QTY.findall(x or '')]


def allowed_numbers(s, t, card=True):
    """Quantities the take supports, plus derived ones whose formula checks out: a set of (number, magnitude).
    Scale units and ranks are card labels, not claims, so they count only for the card (card=True), never the post.
    Returns (allowed, problems)."""
    base_q = set(quantities(t['text'] + ' ' + t.get('source', '')))
    base = {v for v, _ in base_q}
    ok, probs = set(base_q), []
    for d in s.get('derived', []):
        shown = quantities(d['show'])
        if not shown:
            probs.append(f"derived {d['show']}: no number in it"); continue
        v = float(shown[0][0])
        if d.get('unit'):           # a chosen scale unit or axis label (0, 1%, $100M, 100,000 BTC), not a claim
            if not _nice(v): probs.append(f"derived {d['show']}: a unit must be 0 or 1, 2, 2.5 or 5 x 10^k")
            elif card: ok.add(shown[0])
            continue
        if d.get('rank'):           # an ordinal position among the card's rows (the rows are the take's ranking)
            if not (v == int(v) and 1 <= v <= len(s.get('rows', []))):
                probs.append(f"derived {d['show']}: a rank must be 1..{len(s.get('rows', []))} (the card's rows)")
            elif card: ok.add(shown[0])
            continue
        used = {_n(n) for n in NUM.findall(d.get('expr', ''))}
        if used - base - CONSTS:
            probs.append(f"derived {d['show']}: uses {sorted(used - base - CONSTS)} not in the take"); continue
        if not used & base:
            probs.append(f"derived {d['show']}: the formula uses no number from the take (declare unit or rank)"); continue
        val = round(_eval(ast.parse(d['expr'], mode='eval')), d.get('digits', 0))
        if v != val:
            probs.append(f"derived {d['show']}: {d['expr']} = {val}"); continue
        ok.add(shown[0])
    return ok, probs


def _supported(q, ok):
    """A number with a magnitude needs that exact quantity; a bare number may stand for any supported quantity."""
    v, m = q
    return q in ok if m else any(v == w for w, _ in ok)


def check_values(s):
    """Each plotted value must be what its display shows, under ONE conversion for the whole card: value = display x
    10^k with the same k for every row, prior and rest share (displays in $M and $B are converted first). A value of
    1750 may show as $1.75B if 425 shows as $425M; Ondo 2.226 shown as 22.26% next to Franklin 24.01 = 24.01% fails.
    Otherwise the marks draw one number while the reader sees another."""
    items = []
    for r in list(s.get('rows', [])) + ([s['rest_share']] if s.get('rest_share') else []):
        for vk, dk in (('value', 'display'), ('prior', 'prior_display')):
            if vk not in r or not r.get(dk): continue
            q = quantities(r[dk])
            if not q: continue
            txt, mag = q[0]; dec = len(txt.split('.')[1]) if '.' in txt else 0
            base = float(txt) * MULT.get(mag, 1)
            items.append((r.get('label', '?'), vk, float(r[vk]), base, 0.5 * 10 ** -dec * MULT.get(mag, 1), r[dk], mag == '%'))
    # Percentages are drawn against 100, so they convert 1:1 (83% is 83, never 8.3, even if every row agrees).
    # Other units share one inferred power of ten.
    nz = sorted(v / b for _, _, v, b, _, _, pc in items if b and v and not pc)
    import math
    c = 10 ** round(math.log10(nz[len(nz) // 2])) if nz else 1
    return [f"{lab}: {vk} {v:g} is not what '{d}' shows" + (" (a percentage is plotted 1:1)" if pc else f" (the card's other values use x{c:g})")
            for lab, vk, v, b, tol, d, pc in items if abs(v - b * (1 if pc else c)) > tol * (1 if pc else c) + 1e-9]


def _nice(v):
    if v == 0: return True
    while v >= 10: v /= 10
    while v < 1: v *= 10
    return round(v, 9) in (1, 2, 2.5, 5)


def check_numbers(s, t, shown=None):
    """Numbers on the card or in its post that nothing supports (empty list = pass). `shown` is the text read off the
    rendered card, so numbers a form computes (a multiple, rank numerals) are checked too; without it, every string
    in the spec stands in for the card. The post is checked without the card-only unit and rank labels."""
    ok, probs = allowed_numbers(s, t)
    ok_post, _ = allowed_numbers(s, t, card=False)
    card_text = printed(s) if shown is None else shown
    bad = {f'{v}{m}' for x in card_text for v, m in quantities(x) if not _supported((v, m), ok)}
    bad |= {f'{v}{m}' for v, m in quantities(s.get('post', '')) if not _supported((v, m), ok_post)}
    return sorted(bad) + probs


def check_post(s):
    """The post must exist and must not repeat the headline."""
    post = s.get('post', '').strip()
    if not post: return ['no post text in the spec']
    words = lambda x: set(re.findall(r'[a-z0-9]+', x.lower())) - {'the', 'a', 'of', 'to', 'and', 'in', 'what', 'my'}
    hw = words(s['headline'])
    if hw and len(hw & words(post)) / len(hw) >= 0.6: return ['post repeats the headline']
    return []


MEASURE = r"""
import json, sys
from playwright.sync_api import sync_playwright
src, png = sys.argv[1], sys.argv[2]
sys.path.insert(0, sys.argv[3])
from xdesk import card_checks
with sync_playwright() as p:
    b = p.firefox.launch(); pg = b.new_page(viewport={'width': %d, 'height': %d})
    pg.goto('file://' + src); pg.evaluate('document.fonts.ready'); pg.wait_for_timeout(300)
    probs = pg.evaluate('''() => { const out = [];
      const card = document.querySelector('.card').getBoundingClientRect();
      const texts = [];
      for (const el of document.querySelectorAll('.card *')) {
        if (el.closest('svg')) continue;
        const r = el.getBoundingClientRect(), cs = getComputedStyle(el);
        const own = [...el.childNodes].some(n => n.nodeType === 3 && n.textContent.trim());
        if (own && cs.visibility !== 'hidden' && +cs.opacity > 0) {
          if (parseFloat(cs.fontSize) < %d) out.push('small text ' + cs.fontSize + ': ' + el.textContent.trim().slice(0, 40));
          const rg = document.createRange(); rg.selectNodeContents(el); const tr = rg.getBoundingClientRect();
          texts.push({el, r: tr, t: el.textContent.trim().slice(0, 30)});
          if (tr.right > card.right - 63.5 || tr.left < card.left + 63.5 || tr.bottom > card.bottom - 40 || tr.top < card.top + 32)
            out.push('text outside the safe area: ' + el.textContent.trim().slice(0, 40));
        }
        if (el.scrollWidth > el.clientWidth + 1 && cs.overflow !== 'visible') out.push('overflow: ' + el.className);
      }
      for (let i = 0; i < texts.length; i++) for (let j = i + 1; j < texts.length; j++) {
        const a = texts[i], b = texts[j];
        if (a.el.contains(b.el) || b.el.contains(a.el) || a.el.closest('[data-overlap]') || b.el.closest('[data-overlap]')) continue;
        const w = Math.min(a.r.right, b.r.right) - Math.max(a.r.left, b.r.left), h = Math.min(a.r.bottom, b.r.bottom) - Math.max(a.r.top, b.r.top);
        if (w > 4 && h > 4) out.push('text collides: "' + a.t + '" / "' + b.t + '"');
      }
      const meta = /^(source\\b|rahil bhavan$|bitcoin treasuries$|tokeni[sz]ation$|tokenized treasuries$|ai engineering$)/i;
      let words = 0; for (const t of texts) { const x = t.el.textContent.trim();
        if (!meta.test(x) && !t.el.closest('[data-meta]')) words += x.split(/\s+/).filter(w => /[\w%%$×]/.test(w)).length; }
      if (words > %d) out.push('too many words on the card: ' + words + ' (max %d, source/name/lane excluded)');
      const h = document.querySelector('h1'), max = +(document.querySelector('.card').dataset.lines || 0);
      if (h && max) { const lh = parseFloat(getComputedStyle(h).lineHeight);
        if (h.getBoundingClientRect().height > (max + 0.2) * lh) out.push('headline over ' + max + ' lines'); }
      const fonts = [...document.fonts].map(f => f.family + ' ' + f.weight + ' ' + f.status);
      for (const f of fonts) if (/error$/.test(f)) out.push('font failed: ' + f);
      const shown = [], tw = document.createTreeWalker(document.querySelector('.card'), NodeFilter.SHOW_TEXT);
      for (let n = tw.nextNode(); n; n = tw.nextNode()) { const cs = getComputedStyle(n.parentElement);
        if (n.textContent.trim() && cs.visibility !== 'hidden' && cs.display !== 'none' && n.parentElement.tagName !== 'STYLE') shown.push(n.textContent.trim()); }
      return {problems: [...new Set(out)], fonts: fonts.filter(f => /loaded$/.test(f)), shown}; }''')
    pg.screenshot(path=png)
    if pg.evaluate("() => !!document.querySelector('.card[data-measured]')"):
        m = card_checks.proportions(pg); probs['problems'] += m['problems']; probs['marks'] = m['marks']
    probs['problems'] += card_checks.text_pixels(pg)
    b.close()
print(json.dumps(probs))
""" % (W, H, MIN_PX, MAX_WORDS, MAX_WORDS)


def render(bank_id, out_dir=None, style=None):
    """Write <out>/<id>.html/.png and return {'png', 'problems'}; problems empty = checks passed."""
    t = take(bank_id)
    if not t: raise SystemExit(f'unknown bank id {bank_id}')
    if t.get('status') != 'ready': raise SystemExit(f'{bank_id} is {t.get("status")}, not ready')
    s = spec(bank_id)
    style = style or s.get('style', 'lane')
    if style not in STYLES and not is_lane_style(style) and not style.startswith('d:'): raise SystemExit(f'style must be one of {STYLES} or d:<module>')
    out = Path(out_dir or HERE / 'out' / 'cards').resolve(); out.mkdir(parents=True, exist_ok=True)
    problems = check_post(s)
    hp, png = out / f'{bank_id}.html', out / f'{bank_id}.png'
    hp.write_text(page(s, bank_id.split('-')[0], style))
    r = subprocess.run([str(VENV_PY), '-c', MEASURE, str(hp), str(png), str(Path(__file__).resolve().parents[1])], capture_output=True, text=True, timeout=120)
    if r.returncode: raise SystemExit('render failed: ' + (r.stderr.strip().splitlines() or ['?'])[-1])
    m = json.loads(r.stdout.strip().splitlines()[-1])
    problems = ([f'number not supported by the take: {n}' for n in check_numbers(s, t, m.get('shown'))]
                + [f'value does not match its display: {x}' for x in check_values(s)] + problems)
    if not m['fonts']: problems.append('no web font loaded')
    return {'png': str(png), 'problems': problems + m['problems'], 'marks': m.get('marks', [])}
