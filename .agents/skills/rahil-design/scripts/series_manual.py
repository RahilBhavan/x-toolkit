#!/usr/bin/env python3
"""Build the X series standards manual (one self-contained HTML page) from the series' own files.

design-owner: rahil-design because the manual chrome is Rahil's 4.0 system; each series plate shows its own series system

Nothing here is typed in by hand: colours come from each series' tokens.json, the shared rules from STANDARD.md, the
identity lines from PROFILE.md, and every type size, box and gap from the rendered cards (series_manual_measure.py).
Re-run both scripts after a card or token change and the manual cannot drift from the system.

  .venv/bin/python .agents/skills/rahil-design/scripts/series_manual_measure.py ROUND_DIR MEASURE_DIR
  python3 .agents/skills/rahil-design/scripts/series_audit.py MEASURE_DIR --json AUDIT.json
  python3 .agents/skills/rahil-design/scripts/series_manual.py MEASURE_DIR OUT.html [AUDIT.json]
"""
import base64
import html
import json
import re
import sys
from collections import Counter
from datetime import date
from pathlib import Path

from series_manual_style import CSS

BUNDLE = Path(__file__).resolve().parents[1]
SERIES_DIR = BUNDLE / "series"
S = 0.5  # card plates print at half size; type specimens print at actual size
HEX = re.compile(r"^#[0-9A-Fa-f]{6}$")


def e(text):
    return html.escape(str(text))


def data_uri(path, mime):
    return f"data:{mime};base64," + base64.b64encode(Path(path).read_bytes()).decode()


def chrome():
    tokens = json.loads((BUNDLE / "assets/tokens.json").read_text())
    c = {k: v["$value"] for k, v in tokens["color"].items()}
    fonts = BUNDLE / "assets/fonts"
    faces = "".join(
        f"@font-face{{font-family:'{name}';font-weight:100 900;src:url({data_uri(fonts / file, 'font/ttf')})}}"
        for name, file in (("Rahil Display", "Archivo-VF.ttf"), ("Rahil Mono", "IBMPlexMono-Regular.ttf"),
                           ("Rahil Plex", "IBMPlexSans-Regular.ttf")))
    return c, faces


def rgb_tuple(value):
    nums = [float(n) for n in re.findall(r"[\d.]+", value)[:3]]
    return tuple(int(round(n)) for n in nums)


def to_hex(value):
    return "#%02X%02X%02X" % rgb_tuple(value)


def contrast(a, b):
    def lum(c):
        ch = [x / 255 for x in c]
        ch = [x / 12.92 if x <= 0.03928 else ((x + 0.055) / 1.055) ** 2.4 for x in ch]
        return 0.2126 * ch[0] + 0.7152 * ch[1] + 0.0722 * ch[2]
    hi, lo = sorted((lum(a), lum(b)), reverse=True)
    return (hi + 0.05) / (lo + 0.05)


def colours(tokens):
    block = tokens.get("color") or {}
    return [(k, v.upper()) for k, v in block.items() if isinstance(v, str) and HEX.match(v)]


def inline_faces(rules):
    """The card's own @font-face rules, with file:// fonts inlined so the manual is one file."""
    def inline(m):
        url = m.group(1).strip("'\"")
        if url.startswith("file://"):
            return f"url({data_uri(url[7:], 'font/ttf')})"
        return m.group(0)
    return [re.sub(r"url\(([^)]+)\)", inline, rule) for rule in rules]


def standard():
    text = (SERIES_DIR / "STANDARD.md").read_text()
    rows = re.findall(r"^\| (?!Series|---)([^|]+)\| ([^|]+)\| ([^|]+)\| \[([\w-]+)/PROFILE", text, re.M)
    lineup = {slug: {"name": n.strip(), "day": d.strip(), "look": lk.strip()} for n, d, lk, slug in rows}
    sections = {}
    for title in ("Reading order (the core UX rule)", "Use: what the reader gets (the point of the series)", "Words and type"):
        body = text.split(f"## {title}", 1)[1].split("\n## ", 1)[0]
        items = re.split(r"\n(?:- |\d\. )", "\n" + body.strip())
        sections[title.split(" (")[0]] = [re.sub(r"\s+", " ", i).replace("**", "").strip() for i in items if i.strip()]
    return lineup, sections


def identity(slug):
    text = (SERIES_DIR / slug / "PROFILE.md").read_text()
    found = re.search(r"^## [^\n]*Identity[^\n]*\n(.*?)(?=^## |\Z)", text, re.M | re.S)
    body = found.group(1) if found else json.loads((SERIES_DIR / slug / "tokens.json").read_text()).get("concept", "")
    para = re.sub(r"\s+", " ", body).replace("**", "").strip()
    first = re.split(r"(?<=[.?])\s+(?=[A-Z])", para)[0]
    second = re.search(r"In (?:one|1) second[^.]*?(?:\.\.\.|…|[^.])*?\.(?=\s|$)", para)
    return first, second.group(0) if second else ""


def styles(cards):
    seen = {}
    for card in cards:
        for r in card["runs"]:
            key = (r["family"], r["size"], r["weight"], r["style"], r["stretch"], r["tracking"], r["color"], r["bg"])
            slot = seen.setdefault(key, {"run": r, "roles": [], "count": 0})
            role = r["cls"].split()[0] if r["cls"] else r["tag"]
            if role not in slot["roles"]:
                slot["roles"].append(role)
            slot["count"] += 1
    return sorted(seen.values(), key=lambda s: (-s["run"]["size"], s["run"]["weight"]))


def plate_colour(tokens, cards):
    chips = "".join(
        f'<div class="chip"><i style="background:{hx}"></i><b>{e(name)}</b><code>{hx}</code>'
        f'<code>{", ".join(str(int(hx[i:i + 2], 16)) for i in (1, 3, 5))}</code></div>' for name, hx in colours(tokens))
    pairs = {}
    for card in cards:
        for r in card["runs"]:
            if r["bg"]:
                p = pairs.setdefault((to_hex(r["color"]), to_hex(r["bg"])), {"min": r["size"], "roles": set()})
                p["min"] = min(p["min"], r["size"])
                p["roles"].add(r["cls"].split()[0] if r["cls"] else r["tag"])
    rows = ""
    for (fg, bg), p in sorted(pairs.items(), key=lambda kv: -contrast(hex_triplet(kv[0][0]), hex_triplet(kv[0][1]))):
        ratio = contrast(hex_triplet(fg), hex_triplet(bg))
        grade = "AA" if ratio >= 4.5 else ("AA large" if ratio >= 3 and p["min"] >= 24 else "below AA")
        rows += (f'<tr><td><span class="pair" style="background:{bg};color:{fg}">Aa</span></td><td><code>{fg} on {bg}'
                 f'</code></td><td class="num">{ratio:.2f}:1</td><td>{grade}</td><td class="num">{p["min"]:g}</td>'
                 f'<td>{e(", ".join(sorted(p["roles"])))}</td></tr>')
    return (f'<div class="chips">{chips}</div><table class="spec"><tr><th></th><th>Text on ground (measured)</th>'
            f'<th>WCAG</th><th>Grade</th><th>Smallest px</th><th>Used by</th></tr>{rows}</table>')


def hex_triplet(hx):
    return tuple(int(hx[i:i + 2], 16) for i in (1, 3, 5))


def plate_type(cards):
    rows = ""
    for s in styles(cards):
        r = s["run"]
        css = (f"font-family:'{r['family']}';font-size:{r['size']:g}px;font-weight:{r['weight']};"  # design-lint: allow measured series font
               f"text-transform:{r.get('transform', 'none')};font-style:{r['style']};font-stretch:{r['stretch']};letter-spacing:{r['tracking']};"
               f"color:{r['color']};background:{r['bg'] or 'transparent'}")
        px = 0 if r["tracking"] == "normal" else float(r["tracking"][:-2])
        track = f"{px / r['size']:+.3f}em".replace("+0.000em", "0").replace("-", "−")
        line = r["line"] if r["line"] == "normal" else f"{float(r['line'][:-2]) / r['size']:.2f}×"
        rows += (f'<tr><td class="num big">{round(r["size"], 1):g}</td><td class="num">{r["weight"]}</td><td class="num">{e(track)}'
                 f'</td><td class="num">{e(line)}</td><td>{e(", ".join(s["roles"]))}</td>'
                 f'<td><div class="specimen" style="{css}">{e(r["text"][:34])}</div></td></tr>')
    return (f'<table class="spec type"><tr><th>px at 1080</th><th>Weight</th><th>Tracking</th><th>Line</th>'
            f'<th>Role (class)</th><th>Specimen at actual size, on its own ground</th></tr>{rows}</table>')


def redline(card, accent):
    W, H = card["w"], card["h"]
    blocks = sorted((r for r in card["runs"] if not r["inline"]), key=lambda r: (r["y"], r["x"]))
    # a full-height device (One Lever's zip) is not vertical rhythm, so it never fills a gap
    filled = sorted(blocks + [g for g in card.get("graphics", []) if g["h"] < 0.8 * H], key=lambda r: r["y"])
    left = Counter(round(r["x"]) for r in blocks).most_common(1)[0][0]
    g = []  # card-space overlay, drawn with a difference blend so it reads on every ground
    g.append(f'<line x1="{left * S}" y1="0" x2="{left * S}" y2="{H * S}" class="guide"/>')
    for r in card.get("graphics", []):
        g.append(f'<rect x="{r["x"] * S:.1f}" y="{r["y"] * S:.1f}" width="{r["w"] * S:.1f}" height="{r["h"] * S:.1f}" class="gfx"/>')
    for r in blocks:
        g.append(f'<rect x="{r["x"] * S:.1f}" y="{r["y"] * S:.1f}" width="{r["w"] * S:.1f}" height="{r["h"] * S:.1f}" class="box"/>')
    # right gutter: one label per block, pushed apart so none collide
    labels, last = [], -99
    for r in blocks:
        y = max(r["y"] * S + r["h"] * S / 2, last + 19)
        last = y
        role = r["cls"].split()[0] if r["cls"] else r["tag"]
        labels.append(f'<line x1="{(r["x"] + r["w"]) * S:.1f}" y1="{(r["y"] + r["h"] / 2) * S:.1f}" x2="{W * S + 14}" y2="{y:.1f}" class="lead"/>'
                      f'<text x="{W * S + 18}" y="{y + 4:.1f}" class="lab">{e(role)} <tspan class="v">{round(r["size"], 1):g}/{r["weight"]}</tspan></text>')
    # left gutter: vertical rhythm, every gap between consecutive blocks
    ladder, prev, gaps, last = [], 0, [], -99
    for r in filled:
        gap = r["y"] - prev
        if gap >= 1:
            mid = max((prev + r["y"]) / 2 * S, last + 18)
            last = mid
            ladder.append(f'<line x1="-14" y1="{prev * S:.1f}" x2="-14" y2="{r["y"] * S:.1f}" class="dim"/>'
                          f'<text x="-20" y="{mid + 4:.1f}" class="lab end">{gap:.0f}</text>')
            gaps.append(gap)
        prev = max(prev, r["y"] + r["h"])
    foot = H - prev
    ladder.append(f'<line x1="-14" y1="{prev * S:.1f}" x2="-14" y2="{H * S:.1f}" class="dim"/>'
                  f'<text x="-20" y="{(prev + H) / 2 * S + 4:.1f}" class="lab end">{foot:.0f}</text>')
    worst = max(gaps + [foot])
    top = (f'<line x1="0" y1="-12" x2="{left * S}" y2="-12" class="dim"/><text x="{left * S + 6}" y="-8" class="lab">'
           f'left edge {left}</text>')
    svg = (f'<svg class="redline" viewBox="-110 -30 {W * S + 330} {H * S + 50}" width="{W * S + 330}" height="{H * S + 50}">'
           f'<image href="{card["uri"]}" x="0" y="0" width="{W * S}" height="{H * S}"/>'
           f'<g class="ink">{"".join(g)}</g>{"".join(labels)}{"".join(ladder)}{top}</svg>')
    note = (f'{W}×{H}. Dashed boxes: text line boxes. Dotted: graphics. Left gutter: every vertical gap between them, in px at 1080. Largest open band '
            f'{worst:.0f} px = {worst / H:.0%} of the card (standard: about 15% max).')
    return f'<figure>{svg}<figcaption>{e(note)}</figcaption></figure>'


def plate_space(tokens):
    block = tokens.get("space") or (tokens.get("size") or {}).get("portrait") or {}
    rows = ""
    for k, v in block.items():
        if isinstance(v, (int, float)) and not isinstance(v, bool) and 0 < v <= 1080:
            rows += f'<tr><td>{e(k)}</td><td class="num">{v:g}</td><td><i class="bar" style="width:{v * S}px"></i></td></tr>'
    return f'<table class="spec space"><tr><th>Token</th><th>px</th><th>At 50%</th></tr>{rows}</table>' if rows else ""


def plate_use(tokens):
    use = tokens.get("use") or {}
    rows = "".join(f"<dt>{e(k)}</dt><dd>{e(v if isinstance(v, str) else '; '.join(map(str, v)))}</dd>" for k, v in use.items())
    return f'<dl class="use">{rows}</dl>' if rows else '<p class="small">No Use section in tokens.json yet.</p>'


def plate_audit(rows):
    if not rows:
        return '<p class="small">Not audited in this build.</p>'
    body = "".join(f'<tr><td class="num {"pass" if r["ok"] else "fail"}">{"PASS" if r["ok"] else "FAIL"}</td>'
                   f'<td>{e(r["check"])}</td><td>{e(r["detail"][:220])}</td></tr>' for r in rows)
    return f'<table class="spec"><tr><th></th><th>Check</th><th>Measured</th></tr>{body}</table>'


def build(measure_dir, out, audit_json=None):
    measure_dir = Path(measure_dir)
    m = json.loads((measure_dir / "measure.json").read_text())
    audit = json.loads(Path(audit_json).read_text()) if audit_json else {}
    c, chrome_faces = chrome()
    lineup, rules = standard()
    faces, sections, nav = set(), [], []
    for n, slug in enumerate(lineup, 1):
        cards = [v for v in m.values() if v["slug"] == slug and v["format"] == "portrait" and v["card"] != "key"]
        keys = [v for v in m.values() if v["slug"] == slug and v["format"] == "portrait" and v["card"] == "key"]
        mark_file = SERIES_DIR / slug / "mark.svg"
        mark = (f'<img class="mark" style="background:{colours(json.loads((SERIES_DIR / slug / "tokens.json").read_text()))[0][1]}" '
                f'src="{data_uri(mark_file, "image/svg+xml")}" alt="{e(slug)} mark">') if mark_file.is_file() else ""
        for v in m.values():
            if v["slug"] == slug:
                v["uri"] = data_uri(measure_dir / "cards" / v["image"], "image/jpeg")
                faces.update(inline_faces(v["faces"]))
        tokens = json.loads((SERIES_DIR / slug / "tokens.json").read_text())
        first, glance = identity(slug)
        info = lineup[slug]
        ground = colours(tokens)[0][1]
        nav.append(f'<a href="#{slug}"><i style="background:{ground}"></i><span>{n:02d}</span>{e(info["name"])}<em>{e(info["day"])}</em></a>')
        squares = "".join(f'<img src="{v["uri"]}" alt="{e(slug)} square">' for v in m.values()
                          if v["slug"] == slug and v["format"] == "square")
        sections.append(f'''<section id="{slug}"><header><span class="no">{n:02d}</span>{mark}<div><h2>{e(info["name"])}</h2>
<p class="meta">{e(info["day"])} · {e(info["look"])}</p></div></header>
<p class="lede">{e(first)}</p><p class="glance"><b>The one-second test.</b> {e(glance)}</p>
<h3>{n}.0 Use</h3>{plate_use(tokens)}
<h3>{n}.1 Colour</h3>{plate_colour(tokens, cards)}
<h3>{n}.2 Type scale</h3><p class="small">Every distinct style on the two portrait cards, measured in the browser.</p>{plate_type(cards)}
<h3>{n}.3 Redlines</h3><div class="redlines">{"".join(redline(v, c["accent"]) for v in cards)}</div>
<h3>{n}.4 Spacing tokens</h3>{plate_space(tokens)}
<h3>{n}.5 Square format</h3><div class="squares">{squares}</div>
<h3>{n}.6 Key card</h3><div class="squares">{"".join(f'<img src="{v["uri"]}" alt="{e(slug)} key card">' for v in keys) or '<p class="small">No key card yet.</p>'}</div>
<h3>{n}.7 Audit against STANDARD v2</h3>{plate_audit(audit.get(slug))}
<p class="src">Sources: series/{slug}/tokens.json · series/{slug}/PROFILE.md · {e(" · ".join(sorted({v["source"] for v in m.values() if v["slug"] == slug})))} (rendered by series/{slug}/render.py)</p></section>''')
    shared = "".join(f'<div><h3>{e(t)}</h3><ul>{"".join(f"<li>{e(i)}</li>" for i in items)}</ul></div>' for t, items in rules.items())
    css = CSS.format(**{k.replace("-", "_"): v for k, v in c.items()})
    page = f'''<!doctype html>
<!-- design-owner: rahil-design because the manual chrome is Rahil's 4.0 system; each series plate shows its own series system -->
<html><head><meta charset="utf-8"><title>X Series Standards Manual</title>
<style>{chrome_faces}{"".join(sorted(faces))}{css}</style></head><body>
<div class="cover"><p class="kicker">Rahil Bhavan · X series</p><h1>Standards<br>Manual</h1>
<p class="sub">Six series. Six design systems. One shared standard.</p><nav>{"".join(nav)}</nav>
<p class="status">Built {date.today():%B %-d, %Y} from round 6. Status: proposed, design review pending. A model pass is never Rahil's approval.</p></div>
<section class="about"><h2>How to read this manual</h2><div class="cols">
<p>Every number in this manual is generated, not typed. Colours come from each series' <code>tokens.json</code>.
Type sizes, boxes and gaps are measured inside each series' own renderer, at the moment it photographs the round 6 example cards (Firefox, 1080 px wide). The shared rules
are quoted from <code>STANDARD.md</code>. If a token or card changes, rebuild the manual. It can't drift from the system.</p>
<p>The format follows the classic standards manuals, such as NASA's 1975 <i>Graphics Standards Manual</i> by Danne &amp;
Blackburn and the 1970 NYCTA manual by Vignelli and Noorda. Each section has numbered plates: colour, type scale,
redlines and spacing. Redlines are annotated spec drawings. Boxes show line boxes, the left gutter gives every vertical
gap and the right gutter names each role with its <b>size/weight</b> in px.</p></div></section>
<section class="shared"><h2>00 Shared standard</h2><div class="cols3">{shared}</div></section>
{"".join(sections)}</body></html>'''
    Path(out).write_text(page)
    print(f"wrote {out} ({len(page) / 1e6:.1f} MB, {len(sections)} series)")


if __name__ == "__main__":
    build(*sys.argv[1:4])
