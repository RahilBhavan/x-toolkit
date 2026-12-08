"""Form and title rules for a phone card spec, checked before anything renders.

    from card_rules import rule_errors      # social_bars.py and `design_check.py card spec.json` both call it

A card's title states the finding; the figure shows the numbers behind it. Two numbers in a table hide the
comparison, so a table needs three or more rows (or a written `table_reason`). Exactly one element carries the
accent and the title names it, unless the spec sets `"accent": "none"` with an `accent_reason`. A phone card is
read in about two seconds: the title stays within TITLE_WORDS and everything else within BODY_WORDS.
"""

FIGURE_KINDS = ("range", "units", "panels", "fill", "dots", "bridge", "change", "break_even", "timeline")
RISE = {"rose", "rise", "rises", "rising", "up", "grew", "grow", "grows", "gained", "gain", "gains", "higher",
        "increased", "increase", "increases", "more", "beat", "doubled", "tripled", "climbed", "jumped", "surged",
        "soared", "rallied", "recovered"}
FALL = {"fell", "fall", "falls", "falling", "down", "dropped", "drop", "drops", "lost", "lose", "loses", "lower",
        "decreased", "decrease", "decreases", "less", "cut", "cuts", "shrank", "shrink", "trailed", "slid", "declined",
        "plunged", "sank", "halved", "slumped"}
TITLE_WORDS, BODY_WORDS = 6, 22


def shown_values(spec):
    """Every value the figure prints, so the title can be compared with them."""
    kind = spec.get("kind", "bars")
    if kind == "table":
        return [r["value"] for r in spec.get("rows", [])]
    if kind == "panels":
        return [r["text"] for p in spec.get("panels", []) for r in p["rows"]]
    if kind == "range":
        return [spec["marker"]["text"], spec["band"]["text"]]
    if kind == "fill":
        return [spec["taken"]["text"], spec["left"]["text"]]
    if kind == "bridge":
        return [s["text"] for s in spec.get("steps", [])]
    if kind == "change":
        return [t for r in spec.get("rows", []) for t in (r.get("delta_text"), r.get("from_text"), r.get("to_text")) if t]
    if kind == "dots":
        return []
    if kind == "break_even":
        return [spec["cross"]["text"]]
    if kind == "timeline":
        return [e["text"] for e in spec.get("events", [])]
    return [r["text"] for r in spec.get("rows", [])]


def body_text(spec):
    """Every word printed outside the title: axis, labels, values, headings and source."""
    kind = spec.get("kind", "bars")
    parts = [spec.get("axis", ""), spec.get("context", ""), spec.get("source", "")]
    if kind == "panels":
        parts += [p["heading"] for p in spec["panels"]] + [f'{r["label"]} {r["text"]}' for p in spec["panels"] for r in p["rows"]]
    elif kind == "range":
        parts += [spec["marker"]["label"], spec["marker"]["text"], spec["band"].get("label", ""), spec["band"]["text"]]
        parts += ([f'{spec["scale"][1]}'] if spec.get("scale_labels") == "end" else
                  [f'{spec["scale"][0]} {spec["scale"][1]}'] if spec.get("scale_labels") else [])
    elif kind == "fill":
        parts += [f'{x["label"]} {x["text"]}' for x in (spec["taken"], spec["left"])]
    elif kind == "units":
        parts += [r["text"] for r in spec["rows"]]
    elif kind == "dots":
        parts += list(spec.get("scale", []))
    elif kind == "bridge":
        parts += [f'{s["label"]} {s["text"]}' for s in spec["steps"]]
    elif kind == "break_even":
        x = spec["x"]
        parts += [ln.get("end", ln["label"]) for ln in spec["lines"]] + [spec["cross"]["text"], spec.get("origin", f'{x["from"]:g}'), f'{x["to"]:g} {x["unit"]}']
    elif kind == "timeline":
        parts += [f'{e["text"]} {e["label"]}' for e in spec["events"]] + [(spec.get("span") or {}).get("text", "")]
    elif kind == "change":
        parts += [f'{r["label"]} {r.get("delta_text") or (r.get("from_text", "") + " " + r.get("to_text", ""))}' for r in spec["rows"]]
        parts += list(spec.get("scale_text", []))
    else:
        parts += [f'{r["label"]} {r.get("text", r.get("value", ""))}' for r in spec.get("rows", [])]
    return " ".join(parts)


def direction_errors(spec):
    """A change card's title direction word must agree with its highlighted row's sign."""
    if spec.get("kind") != "change":
        return []
    words = set(spec["title"].lower().replace(".", " ").replace(",", " ").split())
    says = "up" if words & RISE and not words & FALL else "down" if words & FALL and not words & RISE else None
    rows = [r for r in spec["rows"] if r.get("highlight")] or spec["rows"]
    moved = "up" if rows[0]["to"] > rows[0]["from"] else "down" if rows[0]["to"] < rows[0]["from"] else "flat"
    return [f"the title says {says} but {rows[0]['label']} moved {moved}"] if says and says != moved else []


def printed_errors(spec):
    """Text printed beside a mark must state the value the mark is drawn from (sign included)."""
    import re
    def number(text):
        m = re.search(r"([-−+]?)(\d[\d,]*(?:\.\d+)?)", text or "")
        if not m:
            return None
        v = float(m[2].replace(",", ""))
        return (-v if m[1] in "-−" and m[1] else v), (len(m[2].split(".")[1]) if "." in m[2] else 0)
    def agrees(text, value):
        got = number(text)
        return got is None or round(value, got[1]) == got[0]
    kind, errors = spec.get("kind", "bars"), []
    pairs = []
    if kind == "bridge":
        pairs = [(s["text"], s.get("total", s.get("delta"))) for s in spec.get("steps", [])]
    elif kind == "change":
        pairs = [p for r in spec.get("rows", []) for p in (
            (((r["delta_text"], r["to"] - r["from"]),) if r.get("delta_text") else ()) + tuple(
                (r[t], r[v]) for t, v in (("from_text", "from"), ("to_text", "to")) if t in r))]
    elif kind == "panels":
        pairs = [(r["text"], r["value"]) for p in spec.get("panels", []) for r in p["rows"]]
    elif kind == "range":
        pairs = [(spec["marker"]["text"], spec["marker"]["at"])]
    elif kind == "break_even":
        try:
            from social_forms import crossing
            pairs = [(spec["cross"]["text"], crossing(spec)[0])]
        except (ValueError, KeyError) as error:
            errors.append(f"break_even crossing: {error}")
    elif kind == "bars":
        pairs = [(r["text"], r["value"]) for r in spec.get("rows", [])]
    for text, value in pairs:
        if value is not None and not agrees(text, value):
            errors.append(f"printed {text!r} does not state the drawn value {value:g}")
    lo_hi = spec.get("scale") if kind in ("change", "range") else None
    if lo_hi:
        lo, hi = lo_hi
        drawn = ([v for r in spec.get("rows", []) for v in (r["from"], r["to"])] if kind == "change" else
                 [spec["marker"]["at"], spec["band"]["from"], spec["band"]["to"]] + (
                     [spec["whisker"]["from"], spec["whisker"]["to"]] if spec.get("whisker") else []))
        errors += [f"{v:g} is outside the scale {lo:g}–{hi:g}" for v in drawn if not lo <= v <= hi]
    return errors


def form_errors(spec):
    """break_even: axis starts stated, line-end labels clear. timeline: 3-6 sorted events, short labels, no collisions."""
    kind, errors = spec.get("kind"), []
    if kind == "break_even":
        from social_forms import break_even_layout
        x, y = spec["x"], spec["y"]
        stated = f'{spec.get("origin", "")} {spec.get("axis", "")}'  # the origin label printed under the plot, or an axis note
        for need in (f'{y.get("prefix", "")}{y["from"]:g}', f'{x["from"]:g} {x["unit"]}'):
            if need not in stated:
                errors.append(f"the origin (or axis note) must state where each axis starts: missing {need!r}")
        try:
            break_even_layout(spec)
        except ValueError as error:
            errors.append(str(error))
    elif kind == "timeline":
        from social_forms import LABEL_CHARS, timeline_layout
        ev = spec.get("events", [])
        if not 3 <= len(ev) <= 6:
            errors.append(f"a timeline holds 3 to 6 events, not {len(ev)}")
        if [e["iso"] for e in ev] != sorted(e["iso"] for e in ev) or len({e["iso"] for e in ev}) != len(ev):
            errors.append("timeline events must be sorted, oldest first, with no repeated date")
        errors += [f"label {e['label']!r} is over {LABEL_CHARS} characters and would wrap" for e in ev if len(e["label"]) > LABEL_CHARS]
        if not errors:
            try:
                timeline_layout(spec)
            except ValueError as error:
                errors.append(str(error))
    return errors


def highlights(spec):
    """(count, named text) for the accented element."""
    kind = spec.get("kind", "bars")
    if kind == "exhibit":
        import exhibit_card
        return exhibit_card.highlights(spec)
    if kind == "fill":
        return 1, spec.get("named")
    if kind == "range":
        return int(bool(spec["marker"].get("highlight"))), spec.get("named")
    if kind == "break_even":
        return 1, spec.get("named")
    if kind == "timeline" and spec.get("span"):
        return 1 + sum(bool(e.get("highlight")) for e in spec.get("events", [])), spec.get("named")
    rows = ([r for p in spec.get("panels", []) for r in p["rows"]] if kind == "panels" else spec.get("bins", [])
            if kind == "dots" else spec.get("steps", []) if kind == "bridge" else spec.get("events", []) if kind == "timeline" else spec.get("rows", []))
    hi = [r for r in rows if r.get("highlight")]
    if kind in FIGURE_KINDS:
        return len(hi), spec.get("named")
    if not hi:
        return 0, None
    named = hi[0]["highlight"] if kind == "table" else hi[0].get("named") or hi[0]["text"].split()[0]
    return len(hi), named


def rule_warnings(spec):
    """Notes that do not block release: rules from practice that are not yet tested on Rahil's cards."""
    notes = []
    if spec.get("kind") == "break_even" and spec["y"]["from"] != 0:
        y0, y1 = spec["y"]["from"], spec["y"]["to"]
        low = min(v for ln in spec["lines"] for v in (ln["from"], ln["to"]))
        if (low - y0) / (y1 - y0) < 1 / 3:
            notes.append("headroom: the y axis does not start at zero, so leave a third of the plot below the lowest "
                         "point (tufte-graphics integrity.md)")
    return notes


ALT_CHARS = 1000  # X's limit per image (help.x.com, read via Wayback 2024-12-28; craft-loop round 3)


def rule_errors(spec):
    if spec.get("kind") == "exhibit":  # rahil-design 4.0: the exhibit rules (R1 to R13) replace the 3.x word counts
        import exhibit_card
        return exhibit_card.rule_errors(spec, ALT_CHARS)
    errors, title = [], spec["title"].lower()
    kind = spec.get("kind", "bars")
    if kind == "table" and len(spec.get("rows", [])) < 3 and not spec.get("table_reason"):
        errors.append("a two-number table card hides the comparison: show the units, distribution or parts behind "
                      "the numbers, or post text only (or record a table_reason)")
    values = [v for v in shown_values(spec) if v and v.strip()]
    if len(values) >= 2 and all(v.lower() in title for v in values):
        errors.append("the title restates every value in the figure: state the finding and let the figure show "
                      "the numbers")
    if len(spec.get("alt", "")) > ALT_CHARS:
        errors.append(f"alt text has {len(spec['alt'])} characters; X allows {ALT_CHARS} per image")
    title_words, body_words = len(spec["title"].split()), len(body_text(spec).split())
    if title_words > TITLE_WORDS:
        errors.append(f"title has {title_words} words; keep it to {TITLE_WORDS} or fewer")
    if body_words > BODY_WORDS:
        errors.append(f"{body_words} words outside the title; cut to {BODY_WORDS} or fewer (move detail to a reply)")
    errors += direction_errors(spec) + printed_errors(spec) + form_errors(spec)
    count, named = highlights(spec)
    if spec.get("accent") == "none":
        if count:
            errors.append('"accent": "none" but an element is highlighted')
        if not spec.get("accent_reason"):
            errors.append('"accent": "none" needs an accent_reason')
    elif count != 1 or not named or named.lower() not in title:
        errors.append("exactly one highlighted element, and the title must contain its name or value")
    return errors
