"""Two more phone-card forms (3.14.0), ported from Proof Desk's diagram forms into the hub idiom.

  break_even  two straight lines (or a line and a threshold) over one driver, the crossing in the one accent:
              {"x": {"from", "to", "unit"}, "y": {"from", "to", "prefix"?},
               "lines": [{"label", "from", "to", "end"?}, {...}],   # y at x.from and at x.to; `end` is printed at the
                                                                  # line's right end (default: label); no legend
               "origin": "$0 · 0 runs",   # printed under the plot's left end; states where both axes start
               "cross": {"text": "142 runs"}}   # printed crossing; card_rules checks it against the computed one
              The plot is narrowed to leave a label column; labels that would overlap are refused.
  timeline    3-6 dated events, oldest first, on one horizontal axis spaced by real time (one grid column per day, or per
              week, month or year when there are more than 120 days); labels alternate above and below the axis and
              the card is refused if two on one side would collide at the panel width:
              {"events": [{"iso": "2026-03-02", "text": "Mar 2", "label": "Launch", "highlight"?}],
               "span"?: {"from": iso, "to": iso, "text"?}}   # an outlined yellow bar between two events; it is the
              one accent, so no event may also be highlighted.

A diagonal is one empty in-flow box with a corner gradient along its diagonal (no SVG, canvas or transforms).
"""
import html
from datetime import date

from chart_theme import T

esc = html.escape
PANEL_W, PLOT_H, LABEL_CHARS, LABEL_H, COL_GAP = 318, 120, 16, 26, 8


def text_px(text):
    """Conservative width of `text` at 22px Plex, in px (no font library is needed to check a spec)."""
    narrow, wide = set(" .,:;'|!ijlftr·"), set("$%−+-→=<>#&@")
    return sum(7 if c in narrow else 14.5 if c.isupper() else 13.5 if c.isdigit() or c in wide else 12 for c in text)


def crossing(spec):
    """(x, y) where the two lines meet, or ValueError if they never cross inside the x range."""
    x0, x1 = spec["x"]["from"], spec["x"]["to"]
    (a0, a1), (b0, b1) = ((ln["from"], ln["to"]) for ln in spec["lines"])
    slope = (a1 - a0) - (b1 - b0)
    if slope == 0:
        raise ValueError("the two lines are parallel, so there is no crossing")
    t = (b0 - a0) / slope
    if not 0 < t < 1:
        raise ValueError("the lines do not cross inside the x range")
    return x0 + (x1 - x0) * t, a0 + (a1 - a0) * t


def break_even_layout(spec):
    """Plot width, label column and each line's label rows; ValueError when labels would collide or not fit."""
    x, y, lines = spec["x"], spec["y"], spec["lines"]
    if len(lines) != 2 or x["to"] <= x["from"] or y["to"] <= y["from"]:
        raise ValueError("break_even needs two lines and increasing x and y ranges")
    for ln in lines:
        if not all(y["from"] <= ln[k] <= y["to"] for k in ("from", "to")):
            raise ValueError(f"{ln['label']}: line leaves the y range {y['from']}..{y['to']}")
    ends = [ln.get("end", ln["label"]) for ln in lines]
    label_w = round(max(text_px(t) for t in ends)) + 2
    plot_w = (PANEL_W - COL_GAP - label_w) // 2 * 2
    if plot_w < 160:
        raise ValueError(f"line-end labels are {label_w}px wide and leave a {plot_w}px plot; shorten them")
    py = lambda v: round(PLOT_H - (v - y["from"]) / (y["to"] - y["from"]) * (PLOT_H - 4)) - 2
    at = lambda i, ln: py(ln["from"] + (ln["to"] - ln["from"]) * i / (plot_w - 1))
    rows = [min(max(at(plot_w - 1, ln) + 1 - LABEL_H // 2, 1), PLOT_H - LABEL_H + 1) for ln in lines]
    if abs(rows[0] - rows[1]) < LABEL_H:
        raise ValueError(f"line-end labels {ends[0]!r} and {ends[1]!r} would overlap ({abs(rows[0] - rows[1])}px apart, "
                         f"need {LABEL_H}); change the ranges")
    return {"plot_w": plot_w, "label_w": label_w, "ends": ends, "rows": rows, "py": py, "at": at}


def break_even_figure(spec):
    x, lines = spec["x"], spec["lines"]
    L = break_even_layout(spec)
    plot_w, label_w, py, at = L["plot_w"], L["label_w"], L["py"], L["at"]
    n = plot_w // 2
    cx, cy = crossing(spec)
    marks = []
    for k, ln in enumerate(lines):
        a, b = at(0, ln), at(plot_w - 1, ln)
        if a == b:
            marks.append(f'<span class="s{k}" style="grid-column:1/{n + 1};grid-row:{a + 1}/span 3"></span>')
            continue
        # One empty box whose diagonal is the line; a corner gradient strokes that diagonal (the measure step allows
        # a gradient only on an empty data-stroke mark).
        corner = "top left" if b < a else "top right"
        marks.append(f'<span data-stroke class="d{k}" style="grid-column:1/{n + 1};grid-row:{min(a, b) + 2}/span {abs(a - b) + 1};'
                     f'background-image:linear-gradient(to {corner},transparent calc(50% - 2.2px),var(--c) calc(50% - 1.3px),'
                     f'var(--c) calc(50% + 1.3px),transparent calc(50% + 2.2px))"></span>')
    px = round((cx - x["from"]) / (x["to"] - x["from"]) * (plot_w - 1)) // 2 * 2  # column of the crossing, in px
    py_c = py(cy)
    text = spec["cross"]["text"]
    est = round(text_px(text))
    side = None
    for name, lo in (("right", px + 8), ("left", px - 8 - est)):
        if lo < 0 or lo + est > plot_w:
            continue
        if all(at(i, ln) < PLOT_H - 28 for ln in lines for i in range(max(0, lo - 2), min(plot_w, lo + est + 2))):
            side = name  # both lines clear the bottom 26px, where the printed crossing sits
            break
    if side is None:
        raise ValueError("no clear spot beside the crossing for its printed value; change the ranges")
    c = px // 2 + 1  # grid column of the crossing (2px columns)
    cell = f"grid-column:{c + 4}/{n + 1};justify-self:start" if side == "right" else f"grid-column:1/{c - 3};justify-self:end"
    label = f'<span class="cx" style="{cell};grid-row:{PLOT_H - 25}/{PLOT_H + 1}">{esc(text)}</span>'
    drop = f'<span class="drop" style="grid-column:{c};grid-row:{py_c + 1}/{PLOT_H + 1}"></span>'
    hit = f'<span class="hit" style="grid-column:{c - 3}/span 8;grid-row:{py_c - 7}/span 16"></span>'
    direct = "".join(f'<span class="el" style="grid-column:{n + 2};grid-row:{r}/span {LABEL_H}">{esc(t)}</span>'
                     for r, t in zip(L["rows"], L["ends"]))
    fmt = lambda v: f'{v:g}'
    origin = spec.get("origin") or fmt(x["from"])
    full, bare = f'{fmt(x["to"])} {x["unit"]}', fmt(x["to"])
    end_txt = next((t for t in (full, bare) if text_px(origin) + 12 + text_px(t) <= plot_w), None)
    if end_txt is None:
        raise ValueError(f"the origin {origin!r} and the x end {bare!r} do not fit under a {plot_w}px plot")
    figure = (f'<div class="plot"><span class="base"></span>{"".join(marks)}{drop}{hit}{label}{direct}</div>'
              f'<div class="ends"><span>{esc(origin)}</span><span>{esc(end_txt)}</span></div>')
    css = f""".s0{{background:{T['chart-series-1']}}}.s1{{background:{T['chart-series-3']}}}.d0{{--c:{T['chart-series-1']}}}.d1{{--c:{T['chart-series-3']}}}
.plot{{display:grid;grid-template-columns:repeat({n},2px) {COL_GAP}px {label_w}px;grid-template-rows:repeat({PLOT_H},1px);width:{plot_w + COL_GAP + label_w}px}}
.plot>span{{display:block}}.plot>.base{{grid-column:1/{n + 1};grid-row:{PLOT_H - 1}/span 2;background:{T['chart-grid']}}}
.plot>.drop{{background:{T['chart-series-1']}}}
.plot>.hit{{background:{T['chart-highlight']};outline:2px solid {T['chart-series-1']};outline-offset:-2px}}
.plot>.cx,.plot>.el{{white-space:nowrap;line-height:{LABEL_H}px}}
.ends{{display:flex;justify-content:space-between;white-space:nowrap;width:{plot_w}px}}"""
    return figure, css


def timeline_layout(spec):
    """Column, side, alignment and extent of every event on a real-time axis; ValueError when labels collide."""
    events, span = spec["events"], spec.get("span")
    days = [date.fromisoformat(e["iso"]) for e in events]
    total = (days[-1] - days[0]).days
    unit = next(u for u in (1, 7, 30, 365) if total // u + 1 <= 120)  # one grid column per day, else per week, month, year
    ncols = total // unit + 1
    col = lambda d: (d - days[0]).days // unit + 1
    out = []
    for i, (e, d) in enumerate(zip(events, days)):
        w = round(max(text_px(e["text"]), text_px(e["label"]))) + 2
        mid = (col(d) - 0.5) / ncols * PANEL_W
        align = "start" if mid - w / 2 < 0 else "end" if mid + w / 2 > PANEL_W else "center"
        lo = 0 if align == "start" else PANEL_W - w if align == "end" else mid - w / 2
        out.append({"col": col(d), "side": "above" if i % 2 == 0 else "below", "align": align, "lo": lo, "hi": lo + w})
    for side in ("above", "below"):
        mine = [o for o in out if o["side"] == side]
        for a, b in zip(mine, mine[1:]):
            if b["lo"] - a["hi"] < 10:
                raise ValueError(f"timeline labels would collide at {PANEL_W}px ({round(b['lo'] - a['hi'])}px apart "
                                 f"{side} the axis); drop an event or shorten a label")
    if span:
        isos = [e["iso"] for e in events]
        if span["from"] not in isos or span["to"] not in isos or span["from"] >= span["to"]:
            raise ValueError("span must run from one event's date to a later event's date")
        if any(e.get("highlight") for e in events):
            raise ValueError("a span is the one accent, so no event may also be highlighted")
        c0, c1 = col(date.fromisoformat(span["from"])), col(date.fromisoformat(span["to"]))
        if span.get("text") and text_px(span["text"]) > PANEL_W:
            raise ValueError(f"span text {span['text']!r} is wider than the figure")
        return out, ncols, (c0, c1)
    return out, ncols, None


def timeline_figure(spec):
    from social_figures import focus
    events = spec["events"]
    if not 3 <= len(events) <= 6:
        raise ValueError("a timeline holds 3 to 6 events")
    if [e["iso"] for e in events] != sorted(e["iso"] for e in events) or len({e["iso"] for e in events}) != len(events):
        raise ValueError("timeline events must be in strictly increasing date order")
    placed, ncols, bar = timeline_layout(spec)
    cells = []
    for e, o in zip(events, placed):
        above = o["side"] == "above"
        hi = e.get("highlight")
        cells.append(f'<span class="tlab {o["align"]}" style="grid-column:{o["col"]};grid-row:{1 if above else 5};'
                     f'justify-self:{o["align"]};align-self:{"end" if above else "start"}">'
                     f'<span>{focus(e["text"], e["text"] if hi else None)}</span><span>{esc(e["label"])}</span></span>'
                     f'<span class="stem" style="grid-column:{o["col"]};grid-row:{2 if above else 4}"></span>')
    cells.append('<span class="axisline" style="grid-column:1/-1;grid-row:3"></span>')
    if bar:
        cells.append(f'<span class="sp" style="grid-column:{bar[0]}/{bar[1] + 1};grid-row:3"></span>')
        if spec["span"].get("text"):  # its own line under the labels, centred on the bar, so it never covers a dot
            cells.append(f'<span class="spt" style="grid-column:{bar[0]}/{bar[1] + 1};grid-row:6"><span class="focus">{esc(spec["span"]["text"])}</span></span>')
    cells += [f'<span class="dot" style="grid-column:{o["col"]};grid-row:3"></span>' for o in placed]
    css = f""".tl{{display:grid;grid-template-columns:repeat({ncols},minmax(0,1fr));grid-template-rows:auto 10px auto 10px auto auto;white-space:nowrap}}
.tlab{{display:flex;flex-direction:column}}.tlab.start{{align-items:flex-start}}.tlab.end{{align-items:flex-end}}.tlab.center{{align-items:center}}.stem{{display:block;width:2px;justify-self:center;background:{T['chart-series-3']}}}
.axisline{{display:block;height:2px;align-self:center;background:{T['chart-series-3']}}}
.dot{{display:block;width:12px;height:12px;justify-self:center;align-self:center;background:{T['chart-series-1']}}}
.spt{{justify-self:center;margin-top:8px;font-weight:600}}.sp{{display:flex;align-items:center;justify-content:center;min-height:16px;background:{T['chart-highlight']};outline:2px solid {T['chart-series-1']};outline-offset:-2px}}"""
    return f'<div class="tl">{"".join(cells)}</div>', css
