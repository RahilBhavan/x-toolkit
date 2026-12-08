#!/usr/bin/env python3
"""Check one or more figure briefs against the present-data rules.

    python check_figure.py brief.json [brief2.json ...]

A brief is JSON (fields in ../references/brief.md, example in ../examples/figure-brief.json). Exit 0 when no FAIL,
1 on any FAIL, 2 on unreadable or malformed input. Briefs that share a "set" are also checked against each other.
The script checks what a brief declares; it can't see the image. Look at the render too.
"""
import json, re, sys
from datetime import datetime
from pathlib import Path

REQUIRED = ("id", "reader", "point", "title", "form", "alt", "sources", "accent_meaning")
FORMS = {"sentence", "table", "bar", "line", "step", "dot", "scatter", "stacked-bar", "waterfall", "pie", "area",
         "histogram", "small-multiples", "before-after", "map"}
CHART_FORMS = FORMS - {"sentence", "table"}
LENGTH_MARKS = {"bar", "stacked-bar", "waterfall", "histogram", "area"}
POSITION_MARKS = {"line", "step", "dot", "scatter"}
ACCENT_MEANINGS = {"title-value"}  # the one accent marks the value the title names, on every figure in a set
EST_TREATMENTS = {"dashed", "open", "band", "lighter", "hatched", "range"}
VERDICT = re.compile(r"\b(massive|huge|tiny|staggering|shocking|insane|crushing|soaring|surging|surges?|plunging|"
                     r"plunges?|skyrocket\w*|collaps\w*|crash\w*|steal|bargain|best|worst|buy|sell|undervalued|"
                     r"overvalued|will (rise|fall|reach|hit))\b", re.I)
QUANTIFIER = re.compile(r"\b(every|all|none|no|each|only \w+|both|half|twice|same)\b", re.I)


class Malformed(ValueError):
    pass


def typed(b, key, kind, default=None):
    """Strict types: no "false" strings for booleans, no "0" strings for numbers."""
    v = b.get(key, default)
    if v is None:
        return None
    ok = {"bool": isinstance(v, bool), "num": isinstance(v, (int, float)) and not isinstance(v, bool),
          "str": isinstance(v, str), "list": isinstance(v, list), "dict": isinstance(v, dict)}[kind]
    if not ok:
        raise Malformed(f"'{key}' must be {kind}, got {type(v).__name__} {v!r}")
    return v


def iso(s):
    try:
        datetime.fromisoformat(s.replace("Z", "+00:00"))
        return True
    except (AttributeError, ValueError):
        return False


def nums(s):
    return set(re.findall(r"\d+(?:[.,]\d+)?", s or ""))


def check(b):
    if not isinstance(b, dict):
        raise Malformed("brief must be a JSON object")
    out = []
    fail = lambda m: out.append(("FAIL", m))
    warn = lambda m: out.append(("WARN", m))
    for k in REQUIRED:
        if not b.get(k):
            fail(f"missing '{k}'")
    form = typed(b, "form", "str")
    if form and form not in FORMS:
        fail(f"unknown form '{form}' (one of {', '.join(sorted(FORMS))})")
    point, title = typed(b, "point", "str") or "", typed(b, "title", "str") or ""
    meaning = typed(b, "accent_meaning", "str")
    if meaning and meaning not in ACCENT_MEANINGS:
        fail(f"accent_meaning '{meaning}' not in {sorted(ACCENT_MEANINGS)}")
    # the point and the title
    if point and not nums(point) and not QUANTIFIER.search(point):
        warn("point has neither a number nor a quantifier (every, all, none, only N)")
    if title and point and not (nums(title) & nums(point)) and not QUANTIFIER.search(title):
        warn("title shares no number or quantifier with the point; does it state the point or name a topic?")
    if not typed(b, "comparison", "str"):
        warn("no 'comparison': compared with what?")
    # sources
    for i, s in enumerate(typed(b, "sources", "list") or []):
        if not isinstance(s, dict):
            raise Malformed(f"source {i + 1} must be an object")
        if not iso(s.get("as_of")):
            fail(f"source {i + 1}: 'as_of' must be an ISO date or datetime, got {s.get('as_of')!r}")
    # encodings
    for i, e in enumerate(typed(b, "encodings", "list") or []):
        if not isinstance(e, dict):
            raise Malformed(f"encoding {i + 1} must be an object")
        mark = typed(e, "mark", "str")
        base = typed(e, "baseline", "num", 0)
        if mark in LENGTH_MARKS and base != 0:
            fail(f"encoding {i + 1}: {mark} must start at zero (baseline {base})")
        amin = typed(e, "axis_min", "num")
        if mark in POSITION_MARKS and amin not in (None, 0) and typed(e, "axis_min_labeled", "bool") is not True:
            fail(f"encoding {i + 1}: truncated {mark} axis must be labeled")
        if typed(e, "scale", "str") == "log" and typed(e, "scale_labeled", "bool") is not True:
            fail(f"encoding {i + 1}: log scale must be labeled")
        series = typed(e, "series", "num", 1)
        if mark == "line" and series > 4:
            warn(f"encoding {i + 1}: {series} lines; use small multiples or highlight one")
    if typed(b, "dual_axis", "bool"):
        fail("dual axis: use one axis, or two panels")
    if typed(b, "three_d", "bool"):
        fail("3-D encoding")
    parts = typed(b, "parts", "num", 0)
    if form == "pie" and parts > 4:
        fail(f"pie with {parts} parts; use sorted bars")
    # one focal point: count distinct highlight cues (accent color, bold emphasis, size jumps), not marks
    acc = typed(b, "accents", "num")
    if acc is None or acc < 1:
        fail("'accents' must be 1 or more: the number of distinct highlight cues")
    elif acc > 2:
        fail(f"{acc} highlight cues; keep one focal point")
    elif acc == 2:
        warn("2 highlight cues; one focal point is the default")
    # small data
    n = typed(b, "values_count", "num")
    if n is not None and form in CHART_FORMS:
        if n <= 3:
            warn(f"{n} values: a sentence may do")
        elif n <= 20 and not typed(b, "shape_reason", "str"):
            warn(f"{n} values: a table may do; give 'shape_reason' if the shape is the point")
    # estimates and illustrations
    est = typed(b, "estimates", "dict") or {}
    if typed(est, "present", "bool"):
        if typed(est, "labeled", "bool") is not True:
            fail("estimates shown but not labeled on the figure")
        tr = typed(est, "treatment", "str")
        if tr not in EST_TREATMENTS:
            fail(f"estimates need a distinct treatment, one of {sorted(EST_TREATMENTS)} (got {tr!r})")
    if typed(b, "illustration", "bool") and typed(b, "illustration_labeled", "bool") is not True:
        fail("illustrative numbers must carry 'Illustration' on the figure")
    # looked at, at real size
    sizes = typed(b, "sizes_checked", "list") or []
    if not any(isinstance(s, str) and re.search(r"\d+\s*x\s*\d+", s) for s in sizes):
        fail("'sizes_checked' must list each viewed export as WIDTHxHEIGHT")
    if typed(b, "feed_width_viewed", "bool") is not True:
        fail("not viewed at feed width (about 400 px wide)")
    # Heuristics, not research. Sizes are rendered canvas px (font size x rendered width / viewBox width) on the
    # smallest export. X shows a 1080-px image at about 360 to 430 CSS px in the phone feed.
    px = typed(b, "min_label_px", "num")
    if px is None:
        warn("'min_label_px' not measured")
    elif px < 14:
        fail(f"smallest label renders at {px}px; unreadable even when opened")
    elif px < 18:
        warn(f"smallest label renders at {px}px; check it opened on a phone")
    key = typed(b, "point_px", "num")
    if key is None:
        warn("'point_px' not measured (rendered size of the text carrying the point)")
    elif key > 200:
        fail(f"point_px {key} is not a plausible rendered size")
    elif key < 40:
        warn(f"the point renders at {key}px; it may not read in the feed unopened")
    c = typed(b, "contrast_min", "num")
    if c is None:
        warn("contrast not measured ('contrast_min', lowest text contrast ratio)")
    elif c < 4.5:
        fail(f"lowest text contrast {c}:1 is under 4.5:1")
    # five-second test
    fst = typed(b, "five_second_test", "dict")
    if not fst:
        warn("no five-second test recorded")
    elif fst.get("result") == "fail":
        fail(f"five-second test failed: reader said {fst.get('said')!r}; fix the title or the accent")
    elif fst.get("by") == "agent":
        warn("five-second test was an agent self-test; a real reader is better")
    # alt text and the container
    alt = typed(b, "alt", "str") or ""
    if alt and not nums(alt):
        warn("alt text has no numbers; give the point and the values")
    att = typed(b, "attached_in", "dict")
    if att:
        post, image = Path(att.get("post", "")), att.get("image", "")
        if not post.is_file():
            fail(f"attached_in.post not found: {post}")
        elif image and image not in post.read_text():
            fail(f"{post.name} doesn't name the image {image}; is this the figure the post uses?")
    # words
    allow = {a.get("word", "").lower(): a.get("reason") for a in (typed(b, "verdict_allow", "list") or [])
             if isinstance(a, dict)}
    for t in (title, typed(b, "subtitle", "str") or "", typed(b, "caption", "str") or "", point, alt):
        if "—" in t:
            fail(f"em dash in text: {t[:50]!r}")
        for m in VERDICT.finditer(t):
            if not allow.get(m.group(0).lower()):
                fail(f"verdict or forecast word '{m.group(0)}' in: {t[:50]!r} (allow it per word with a reason)")
    # accepted warnings
    reasons = typed(b, "warn_reasons", "dict") or {}
    marked = []
    for level, msg in out:
        r = next((v for k, v in reasons.items() if k in msg), None) if level == "WARN" else None
        marked.append(("WARN*" if r else level, msg + (f"  [accepted: {r}]" if r else "")))
    return marked


def check_set(briefs):
    out, sets = [], {}
    for b in briefs:
        if isinstance(b, dict) and b.get("set"):
            sets.setdefault(b["set"], []).append(b)
    for name, group in sets.items():
        if len(group) < 2:
            continue
        for key in ("template", "accent_meaning"):
            vals = {str(b.get(key)) for b in group}
            if len(vals) > 1:
                out.append(("FAIL", f"set '{name}': figures differ on {key}: {sorted(vals)}"))
        ids = {b.get("id"): b for b in group}
        for b in group:
            for other in b.get("compare_with") or []:
                o = ids.get(other)
                if o is None:
                    out.append(("FAIL", f"set '{name}': {b.get('id')} compares with unknown id '{other}'"))
                elif not b.get("scale_id") or not o.get("scale_id"):
                    out.append(("FAIL", f"set '{name}': {b.get('id')} and {other} are compared; both need 'scale_id'"))
                elif o["scale_id"] != b["scale_id"]:
                    out.append(("FAIL", f"set '{name}': {b.get('id')} and {other} are compared but use different scales"))
    return out


def main(paths):
    briefs = []
    for p in paths:
        try:
            briefs.append((p, json.loads(Path(p).read_text())))
        except (OSError, json.JSONDecodeError) as e:
            print(f"cannot read {p}: {e}")
            return 2
    worst = 0
    for p, b in briefs:
        try:
            res = check(b)
        except Malformed as e:
            print(f"{p}: MALFORMED: {e}")
            return 2
        print(f"{b.get('id', '?')}: " + ("FAIL" if any(l == "FAIL" for l, _ in res) else "PASS"))
        for level, msg in res:
            print(f"  {level}: {msg}")
        worst = max(worst, 1 if any(l == "FAIL" for l, _ in res) else 0)
    s = check_set([b for _, b in briefs])
    for level, msg in s:
        print(f"{level}: {msg}")
    worst = max(worst, 1 if any(l == "FAIL" for l, _ in s) else 0)
    print("RESULT: " + ("FAIL" if worst else "PASS"))
    return worst


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print(__doc__)
        sys.exit(2)
    sys.exit(main(sys.argv[1:]))
