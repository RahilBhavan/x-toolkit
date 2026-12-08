#!/usr/bin/env python3
"""Audit the six X series against series/STANDARD.md v2, on what the renderers actually draw.

Reads the measurement from series_manual_measure.py (each series' own render.py, hooked at the screenshot), the
series' tokens.json and the alt text the renderer wrote. Prints one row per check per series and exits 1 if any
check fails. `--json FILE` also writes the results for the manual.

  .venv/bin/python .agents/skills/rahil-design/scripts/series_manual_measure.py OUT
  python3 .agents/skills/rahil-design/scripts/series_audit.py OUT [--only SLUG] [--json FILE]
"""
import argparse
import json
import re
import sys
from pathlib import Path

SERIES_DIR = Path(__file__).resolve().parents[1] / "series"
SERIES = ["sat-math", "wei-math", "receipts", "requested", "held-out", "one-lever"]
HANDLE = "@Bhavanzim"
STAMPS = ("CHECKED", "SINGLE SOURCE", "MODEL", "ILLUSTRATION")
REQUIRED = ("schema", "system", "status", "design_owner", "concept", "use", "color", "device_pairs", "type", "space",
            "receipt", "masthead", "formats", "showcase")
MIN_PX, MAX_WEIGHTS, MAX_TRACKING, MAX_BAND, CVD_MIN = 30, 3, 4, 0.15, 3.0
# Machado et al. 2009, severity 1.0, applied in linear RGB
CVD = {"protan": [[0.152286, 1.052583, -0.204868], [0.114503, 0.786281, 0.099216], [-0.003882, -0.048116, 1.051998]],
       "deutan": [[0.367322, 0.860646, -0.227968], [0.280085, 0.672501, 0.047413], [-0.011820, 0.042940, 0.968881]],
       "tritan": [[1.255528, -0.076749, -0.178779], [-0.078411, 0.930809, 0.147602], [0.004733, 0.691367, 0.303900]]}


def linear(colour):
    if colour.startswith("#"):
        c = [int(colour[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    else:
        c = [float(n) / 255 for n in re.findall(r"[\d.]+", colour)[:3]]
    return [x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c]


def ratio(a, b):
    lum = sorted((0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2] for c in (a, b)), reverse=True)
    return (lum[0] + 0.05) / (lum[1] + 0.05)


def simulate(c, m):
    return [max(0.0, min(1.0, sum(m[i][j] * c[j] for j in range(3)))) for i in range(3)]


def shown(run):
    return run["text"].upper() if run.get("transform") == "uppercase" else run["text"]


def norm(text):
    return re.sub(r"\s+", " ", text.replace("−", "-").replace("–", "-")).strip().lower()


def em(run):
    return 0.0 if run["tracking"] in ("normal", "0px") else round(float(run["tracking"][:-2]) / run["size"], 3)


def top_band(card):
    return sorted((r for r in card["runs"] if r["y"] + r["h"] / 2 < 0.11 * card["h"]), key=lambda r: r["x"])


def largest_band(card):
    H, prev, worst = card["h"], 0, 0
    filled = [r for r in card["runs"] if not r["inline"]] + [g for g in card["graphics"] if g["h"] < 0.8 * H]
    for r in sorted(filled, key=lambda r: r["y"]):
        worst = max(worst, r["y"] - prev)
        prev = max(prev, r["y"] + r["h"])
    return max(worst, H - prev) / H


def check_schema(tokens, cards, ctx):
    missing = [k for k in REQUIRED if k not in tokens]
    if tokens.get("schema") != 2:
        missing.insert(0, "schema != 2")
    weights = (tokens.get("type") or {}).get("weights") or []
    tracking = (tokens.get("type") or {}).get("tracking") or {}
    space = tokens.get("space") or {}
    unit = space.get("unit")
    off_grid = [k for k, v in space.items() if unit and k != "unit" and isinstance(v, (int, float))
                and not isinstance(v, bool) and v >= 1 and v % unit]
    problems = missing + ([f"{len(weights)} weights"] if len(weights) > MAX_WEIGHTS else []) \
        + ([f"{len(set(map(str, tracking.values())))} tracking values"] if len(set(map(str, tracking.values()))) > MAX_TRACKING else []) \
        + ([f"space off the {unit} px unit: {', '.join(off_grid)}"] if off_grid else [])
    return not problems, "; ".join(problems) or "schema v2 keys present"


def check_masthead(tokens, cards, ctx):
    name = norm((tokens.get("masthead") or {}).get("name") or tokens.get("system", "").replace("-", " "))
    problems = []
    for key, card in cards.items():
        band = top_band(card)
        text = norm(" ".join(shown(r) for r in band if not r["inline"]))
        handle = [r for r in band if shown(r) == HANDLE]
        series = next((r for r in band if name in norm(shown(r))), None)
        marks = [g for g in card["graphics"] if g.get("tag") in ("svg", "img") and g["y"] + g["h"] / 2 < 0.11 * card["h"]]
        if not re.search(re.escape(name) + r"\s*no\. \d+", text):
            problems.append(f"{key}: no '{name} No. N' ({text[:60]!r})")
        if not handle:
            problems.append(f"{key}: handle not shown as {HANDLE}")
        elif series and handle[0]["x"] < series["x"]:
            problems.append(f"{key}: handle before the series name")
        if "#" in text or any(s.lower() in text for s in STAMPS):
            problems.append(f"{key}: '#' or a stamp word in the masthead")
        if not marks or (series and marks[0]["x"] > series["x"]):
            problems.append(f"{key}: no mark left of the series name")
    return not problems, "; ".join(problems) or "mark · name No. N · @Bhavanzim on every card"


def check_min_size(tokens, cards, ctx):
    small = sorted({(round(r["size"], 1), r["cls"] or r["tag"]) for c in cards.values() for r in c["runs"] if r["size"] < MIN_PX})
    return not small, ", ".join(f"{s}px {role}" for s, role in small) or f"all text ≥ {MIN_PX} px"


def check_type(tokens, cards, ctx):
    weights = sorted({r["weight"] for c in cards.values() for r in c["runs"]})
    tracks = sorted({em(r) for c in cards.values() for r in c["runs"]})
    ok = len(weights) <= MAX_WEIGHTS and len(tracks) <= MAX_TRACKING
    return ok, f"weights {weights}, tracking {len(tracks)} values {tracks}"


def check_band(tokens, cards, ctx):
    bands = {k: largest_band(c) for k, c in cards.items()}
    worst = max(bands, key=bands.get)
    return bands[worst] <= MAX_BAND, f"largest open band {bands[worst]:.0%} ({worst})"


def check_contrast(tokens, cards, ctx):
    bad = set()
    for card in cards.values():
        for r in card["runs"]:
            if not r["bg"]:
                continue
            large = r["size"] >= 32 or (r["size"] >= 24 and int(r["weight"]) >= 700)
            value = ratio(linear(r["color"]), linear(r["bg"]))
            if value < (3 if large else 4.5):
                bad.add(f"{r['cls'] or r['tag']} {value:.2f}:1 at {r['size']:g}px")
    return not bad, "; ".join(sorted(bad)) or "all text pairs AA"


def check_cvd(tokens, cards, ctx):
    pairs = tokens.get("device_pairs")
    if not pairs:
        return False, "no device_pairs declared"
    problems = []
    for p in pairs:
        fg, bg = (tokens["color"].get(p[k], p[k]) for k in ("fg", "bg"))
        worst = min(ratio(simulate(linear(fg), m), simulate(linear(bg), m)) for m in CVD.values())
        if worst < CVD_MIN and p.get("keyline"):
            kl = tokens["color"].get(p["keyline"], p["keyline"])
            worst = max(worst, min(min(ratio(simulate(linear(kl), m), simulate(linear(x), m)) for x in (fg, bg))
                                   for m in CVD.values()))
        if worst < CVD_MIN:
            problems.append(f"{p.get('what', p['fg'])} {worst:.2f}:1")
    return not problems, "; ".join(problems) or f"{len(pairs)} device pairs ≥ {CVD_MIN}:1 under protan/deutan/tritan"


def check_alt(tokens, cards, ctx):
    problems = []
    for key, card in cards.items():
        if card["format"] != "portrait":
            continue
        files = list((ctx["render"] / card["slug"]).glob(f"{card.get('name') or '?'}.alt.txt"))
        if not files:
            problems.append(f"{key}: no alt text")
            continue
        alt = files[0].read_text()
        blocks = [r for r in card["runs"] if not r["inline"]]
        if not blocks:
            problems.append(f"{key}: nothing measured (the render failed); not verified")
            continue
        hero = max(blocks, key=lambda r: r["size"])
        digits = re.sub(r"[^\d.]", "", hero["text"])
        if len(alt) > 1000 or (digits and digits not in re.sub(r"[^\d.]", "", alt)) \
                or not any(s.lower() in alt.lower() for s in STAMPS):
            problems.append(f"{key}: alt text over 1,000 chars, missing the hero {hero['text']!r} or the stamp")
    return not problems, "; ".join(problems) or "alt text on every card, with hero and stamp"


def check_kit(tokens, cards, ctx):
    slug = tokens.get("system", "")
    missing = [n for n in ("mark.svg",) if not (SERIES_DIR / slug / n).is_file()]
    key = [c for c in cards.values() if c["card"] == "key"]
    if not key:
        missing.append("key card (showcase label 'key')")
    elif not any("ILLUSTRATION" in shown(r).upper() for r in key[0]["runs"]):
        missing.append("key card not stamped ILLUSTRATION")
    return not missing, ", ".join(missing) or "mark.svg and an ILLUSTRATION key card"


CHECKS = [("tokens v2", check_schema), ("masthead", check_masthead), ("min 30 px", check_min_size),
          ("type", check_type), ("open band", check_band), ("text contrast", check_contrast),
          ("colour-blind", check_cvd), ("alt text", check_alt), ("mark + key", check_kit)]


def audit(measure_dir, only=None):
    measure_dir = Path(measure_dir)
    m = json.loads((measure_dir / "measure.json").read_text())
    ctx = {"render": measure_dir / "render"}
    results = {}
    for slug in [only] if only else SERIES:
        tokens = json.loads((SERIES_DIR / slug / "tokens.json").read_text())
        tokens.setdefault("system", slug)
        cards = {k: v for k, v in m.items() if v["slug"] == slug}
        results[slug] = [{"check": name, "ok": ok, "detail": detail}
                         for name, fn in CHECKS for ok, detail in [fn(tokens, cards, ctx)]]
    return results


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("measure_dir")
    ap.add_argument("--only")
    ap.add_argument("--json")
    a = ap.parse_args()
    results = audit(a.measure_dir, a.only)
    for slug, rows in results.items():
        print(f"== {slug}: {sum(r['ok'] for r in rows)}/{len(rows)}")
        for r in rows:
            print(f"  {'PASS' if r['ok'] else 'FAIL'}  {r['check']:<13} {r['detail']}")
    if a.json:
        Path(a.json).write_text(json.dumps(results, indent=1))
    return 0 if all(r["ok"] for rows in results.values() for r in rows) else 1


if __name__ == "__main__":
    sys.exit(main())
