"""Phone card figures beyond bars and tables, drawn in plain HTML so social_bars' checks measure every mark.

Kinds (all 390x390, 22px text, tokens only; called by social_bars.py):
  range   one run against the spread of many: {"marker": {"at", "label", "text", "highlight"}, "band": {"from", "to",
          "label", "text"}, "whisker": {"from", "to"}, "scale": [lo, hi]}
  units   one square per item: {"total", "per_row"?, "rows": [{"text", "highlight"?, "units": [[class, count], ...]}]};
          classes right (solid), wrong (grey) and abstained (hollow, charcoal outline like change's "before" dot);
          rows wrap to lines of per_row squares (default: fewest lines that keep squares at 18px or more, 15 for 30)
  panels  bar groups with their own scales, for different measures: {"panels": [{"heading", "max", "rows": [{"label",
          "value", "text", "highlight"?, "hollow"?}]}]}
  fill    one share of a whole: {"share", "taken": {"label", "text"}, "left": {"label", "text"}}
  dots    one dot per run, binned: {"n", "bins": [{"count", "highlight"?}], "scale": ["low label", "high label"]};
          stacks of at most 9; the bin with "highlight" carries the one yellow dot
  bridge  waterfall: {"steps": [{"label", "total" | "delta", "text", "highlight"?}]}; each total must equal the
          running sum before it; at most 5 steps
  change  dumbbell, before → after on one scale: {"scale": [lo, hi], "rows": [{"label", "from", "to", "from_text",
          "to_text", "delta_text"?, "highlight"?}], "scale_text"?: ["0", "450 ms"]}; at most 4 rows;
          delta_text (e.g. "−240 ms") replaces "from → to" and carries the accent instead of the endpoint dot
  break_even, timeline  in social_forms.py (3.14.0); shapes documented there
Every kind also takes "title", "named" (the accented element's name, which the title must contain), "axis",
"source" and "alt".
"""
import base64
import html

from chart_theme import FONTS, T

SIZE, LABEL_PX, TITLE_PX = 390, 22, 48
esc = html.escape


def page(spec, figure, css=""):
    """The shared card: display title on charcoal, light figure, source line. `figure` is the figure's inner HTML."""
    axis = f'<div class="axis">{esc(spec["axis"])}</div>' if spec.get("axis") else ""
    font = lambda n: base64.b64encode((FONTS / n).read_bytes()).decode()
    return f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><style>
@font-face{{font-family:'Rahil Display';font-weight:100 900;font-stretch:62% 125%;src:url(data:font/ttf;base64,{font('Archivo-VF.ttf')})}}
@font-face{{font-family:'Rahil Plex';src:url(data:font/ttf;base64,{font('IBMPlexSans-Regular.ttf')})}}
@font-face{{font-family:'Rahil Plex';font-weight:600;src:url(data:font/ttf;base64,{font('IBMPlexSans-SemiBold.ttf')})}}
*{{box-sizing:border-box}}html,body{{margin:0}}
body{{width:{SIZE}px;height:{SIZE}px;background:{T['canvas']};color:{T['ink']};font-family:'Rahil Plex',sans-serif}}
article{{width:{SIZE}px;height:{SIZE}px;padding:20px;display:grid;grid-template-rows:auto minmax(0,1fr) auto;gap:14px}}
h1{{font:800 {TITLE_PX}px/1.0 'Rahil Display',sans-serif;font-stretch:62%;margin:0;text-transform:uppercase;overflow-wrap:anywhere}}
.figure{{background:{T['figure-surface']};color:{T['figure-ink']};border-radius:12px;padding:16px;display:flex;
flex-direction:column;justify-content:center;gap:8px;font-size:{LABEL_PX}px;line-height:1.15;font-variant-numeric:tabular-nums}}
.axis{{color:{T['figure-secondary']}}}
.focus{{display:inline-block;background:{T['chart-highlight']};outline:2px solid {T['chart-series-1']};outline-offset:-2px;padding:0 4px}}
.source{{font-size:{LABEL_PX}px;line-height:1.15;color:{T['secondary']};margin:0}}
{css}</style></head><body><article><h1>{esc(spec['title'])}</h1>
<div class="figure">{axis}{figure}</div>
<p class="source">{esc(spec['source'])}</p></article></body></html>"""


def focus(text, highlight):
    """Wrap the highlighted words of a text label in the accent; nothing else is accented."""
    if not highlight:
        return esc(text)
    before, _, after = text.partition(highlight)
    if not _:
        raise ValueError(f"highlight {highlight!r} is not in {text!r}")
    return f'{esc(before)}<span class="focus">{esc(highlight)}</span>{esc(after)}'


def range_figure(spec):
    lo, hi = spec["scale"]
    step, unit = spec.get("step", 0.5), spec.get("unit", "%")  # one grid column per step; end-label unit
    cols = round((hi - lo) / step)
    col = lambda x: max(1, min(cols, round((x - lo) / step) + 1))
    m, b, w = spec["marker"], spec["band"], spec.get("whisker")
    marker_cls = "dot hi" if m.get("highlight") else "dot"
    marks = (f'<span class="whisker" style="grid-column:{col(w["from"])}/{col(w["to"]) + 1}"></span>' if w else "")
    marks += (f'<span class="band" style="grid-column:{col(b["from"])}/{col(b["to"]) + 1}"></span>'
              f'<span class="{marker_cls}" style="grid-column:{max(1, col(m["at"]) - 2)}/span 5"></span>')
    figure = (f'<div class="strip" style="grid-template-columns:repeat({cols},1fr)">'
              + (f'<span class="lab right" style="grid-row:1;grid-column:1/{col(b["to"]) + 1}">{esc(b["label"])}</span>'
                 if b.get("label") else "") +
              f'<span class="lab right" style="grid-row:2;grid-column:1/{col(b["to"]) + 1}">{esc(b["text"])}</span>'
              f'<span class="track" style="grid-row:3;grid-column:1/{cols + 1}"></span>{marks}'
              f'<span class="lab end" style="grid-row:4;grid-column:1/{cols + 1}"><span class="mk">{focus(m["label"] + " " + m["text"], m["text"] if m.get("highlight") else None)}</span>'
              + (f'<span class="scale">{hi}{unit}</span>' if spec.get("scale_labels") == "end" else "") + '</span>'
              + (f'<span class="lab end" style="grid-row:5;grid-column:1/{cols + 1}"><span class="scale">{lo}{unit}</span><span class="scale">{hi}{unit}</span></span>'
                 if spec.get("scale_labels") is True else "") + '</div>')
    css = f""".strip{{display:grid;grid-template-rows:auto auto 22px auto auto;row-gap:4px}}
.end{{display:flex;justify-content:space-between}}.scale{{color:{T['figure-secondary']}}}
.strip>span{{grid-row:3;align-self:center}}.lab{{white-space:nowrap}}.right{{text-align:right}}
.track{{height:2px;background:{T['chart-grid']}}}
.whisker{{height:4px;background:{T['chart-series-2']}}}
.band{{height:18px;background:{T['chart-series-3']}}}
.dot{{height:18px;background:{T['chart-series-1']}}}
.dot.hi{{background:{T['chart-highlight']};outline:2px solid {T['chart-series-1']};outline-offset:-2px}}"""
    return figure, css


def units_figure(spec):
    total, gap, inner, floor = spec["total"], 2, 318, 18
    lines = -(-total // ((inner + gap) // (floor + gap)))  # fewest lines whose squares stay at least 18px
    per_row = spec.get("per_row") or -(-total // lines)
    size = (inner - (per_row - 1) * gap) / per_row
    if size < floor:
        raise ValueError(f"{per_row} squares per line are {size:.1f}px wide; marks must be at least {floor}px, so use {(inner + gap) // (floor + gap)} or fewer")
    rows = []
    for row in spec["rows"]:
        cells = "".join(f'<span class="u {cls}"></span>' * n for cls, n in row["units"])
        if sum(n for _, n in row["units"]) != total:
            raise ValueError(f"{row['text']}: units do not add up to {total}")
        rows.append(f'<div class="urow"><div>{focus(row["text"], row.get("highlight"))}</div>'
                    f'<div class="units">{cells}</div></div>')
    css = f""".figure{{gap:4px}}.urow{{display:flex;flex-direction:column;gap:1px}}
.units{{display:grid;grid-template-columns:repeat({per_row},1fr);gap:{gap}px}}
.u{{display:block;aspect-ratio:1/1;background:{T['chart-series-1']}}}
.u.wrong{{background:{T['chart-series-3']}}}
.u.abstained{{background:{T['figure-surface']};border:2px solid {T['chart-series-1']}}}"""
    return "".join(rows), css


def bar_rows(rows, scale_max, label_width):
    out = []
    for r in rows:
        if not 0 <= r["value"] <= scale_max:
            raise ValueError(f"{r['label']}: value outside 0..max")
        cls = "bar hi" if r.get("highlight") else "bar hollow" if r.get("hollow") else "bar"
        mark = r.get("mark")
        if mark is not None and not 0 < mark < r["value"]:
            raise ValueError(f"{r['label']}: mark must fall inside the bar")
        inner = (f'<span class="seg" style="width:{100 * mark / r["value"]:.2f}%"></span><span class="tick"></span>'
                 if mark is not None else "")
        out.append(f'<div class="row" style="grid-template-columns:{label_width}px 1fr">'
                   f'<span class="label">{esc(r["label"])}</span><span class="trk">'
                   f'<span class="{cls}" style="width:calc((100% - 64px) * {r["value"] / scale_max:.4f})">{inner}</span>'
                   f'<span class="value">{esc(r["text"])}</span></span></div>')
    return "".join(out)


BAR_CSS = f""".row{{display:grid;align-items:center;gap:10px}}
.label{{text-align:right;white-space:nowrap}}.value{{white-space:nowrap}}
.trk{{display:flex;align-items:center;gap:8px}}.bar{{display:block;height:18px;flex:none;background:{T['chart-series-3']}}}
.bar.hi{{background:{T['chart-highlight']};outline:2px solid {T['chart-series-1']};outline-offset:-2px}}
.bar{{display:flex}}.seg{{display:block}}.tick{{display:block;width:3px;background:{T['chart-series-1']}}}
.bar.hollow{{background:{T['figure-surface']};border:2px solid {T['chart-series-1']}}}"""


def panels_figure(spec):
    lw = spec.get("label_width", 96)
    body = "".join(f'<div class="ph">{esc(p["heading"])}</div>{bar_rows(p["rows"], p["max"], lw)}'
                   for p in spec["panels"])
    return f'<div class="panels">{body}</div>', BAR_CSS + f"""
.panels{{display:flex;flex-direction:column;gap:4px}}.row+.ph{{margin-top:8px}}.ph{{color:{T['figure-secondary']};line-height:1}}"""


def fill_figure(spec):
    share = spec["share"]
    if not 0 < share < 1:
        raise ValueError("share must be between 0 and 1")
    t, l = spec["taken"], spec["left"]
    figure = (f'<div class="gauge"><span class="used" style="width:{share * 100:.2f}%"></span></div>'
              f'<div class="ends"><span>{esc(t["label"])} {esc(t["text"])}</span>'
              f'<span>{esc(l["label"])} {esc(l["text"])}</span></div>')
    css = f""".gauge{{display:flex;height:18px;border:2px solid {T['chart-series-1']};background:{T['figure-surface']}}}
.used{{display:block;background:{T['chart-highlight']};border-right:2px solid {T['chart-series-1']}}}
.ends{{display:flex;justify-content:space-between;gap:12px;white-space:nowrap}}"""
    return figure, css


def dots_figure(spec):
    bins = spec["bins"]
    if not bins:
        raise ValueError("a dots card needs at least one bin")
    if sum(b["count"] for b in bins) != spec["n"]:
        raise ValueError(f"dots add up to {sum(b['count'] for b in bins)}, not n = {spec['n']}")
    if max(b["count"] for b in bins) > 9:
        raise ValueError("a stack taller than 9 dots does not fit; widen the bins")
    cols = "".join('<div class="stack">' + "".join(
        f'<span class="dot1{" hi" if b.get("highlight") and i == 0 else ""}"></span>' for i in range(b["count"]))
        + "</div>" for b in bins)
    lo, hi = spec["scale"]
    figure = (f'<div class="dp" style="grid-template-columns:repeat({len(bins)},1fr)">{cols}</div>'
              f'<div class="end"><span class="scale">{esc(lo)}</span><span class="scale">{esc(hi)}</span></div>')
    css = f""".dp{{display:grid;gap:2px;align-items:end;height:116px}}
.stack{{display:flex;flex-direction:column-reverse;gap:2px;align-items:center}}
.dot1{{display:block;width:10px;height:10px;border-radius:50%;background:{T['chart-series-3']}}}
.dot1.hi{{width:12px;height:12px;background:{T['chart-highlight']};outline:2px solid {T['chart-series-1']}}}
.end{{display:flex;justify-content:space-between}}.scale{{color:{T['figure-secondary']}}}"""
    return figure, css


def bridge_figure(spec):
    steps, run, spans, started = spec["steps"], 0.0, [], False
    if len(steps) > 5:
        raise ValueError("a bridge card holds at most 5 steps; move the rest to a reply")
    for st in steps:
        if "total" in st:
            if started and abs(st["total"] - run) > 1e-6 * max(1, abs(run)):
                raise ValueError(f"{st['label']}: total {st['total']} is not the running sum {run:g}")
            run = st["total"]
            spans.append((0, st["total"]))
        else:
            spans.append(tuple(sorted((run, run + st["delta"]))))
            run += st["delta"]
        started = True
    top = max(b for _, b in spans)
    if top <= 0:
        raise ValueError("a bridge needs a positive total to draw")
    if min(a for a, _ in spans) < 0:
        raise ValueError("a bridge cannot go below zero on a phone card")
    cols = 100
    col = lambda x: round(x / top * cols) + 1
    rows = []
    for st, (a, b) in zip(steps, spans):
        cls = "w tot" if "total" in st else "w hi" if st.get("highlight") else "w"
        rows.append(f'<div class="wr"><span class="label">{esc(st["label"])}</span><span class="wt">'
                    f'<span class="{cls}" style="grid-column:{col(a)}/{max(col(b), col(a) + 1)}"></span></span>'
                    f'<span class="value">{esc(st["text"])}</span></div>')
    css = f""".wr{{display:grid;grid-template-columns:{spec.get('label_width', 96)}px 1fr 64px;gap:8px;align-items:center}}
.label{{text-align:right;white-space:nowrap}}.value{{white-space:nowrap}}
.wt{{display:grid;grid-template-columns:repeat({cols},1fr);height:18px}}
.w{{display:block;height:18px;background:{T['chart-series-3']}}}.w.tot{{background:{T['chart-series-1']}}}
.w.hi{{background:{T['chart-highlight']};outline:2px solid {T['chart-series-1']};outline-offset:-2px}}"""
    return "".join(rows), css


def change_figure(spec):
    lo, hi = spec["scale"]
    if hi <= lo:
        raise ValueError("the scale must run from a lower to a higher value")
    if len(spec["rows"]) > 4:
        raise ValueError("a change card holds at most 4 rows")
    cols = 100
    col = lambda x: max(1, min(cols, round((x - lo) / (hi - lo) * (cols - 1)) + 1))
    rows = []
    for r in spec["rows"]:
        a, b = col(r["from"]), col(r["to"])
        left, right = min(a, b), max(a, b)
        delta = r.get("delta_text")
        # One accent per card: on a delta row the printed delta carries it and the dot stays charcoal.
        to_cls = "end1 hi" if r.get("highlight") and not delta else "end1"
        link = f'<span class="link" style="grid-column:{left}/{right + 1}"></span>' if right > left else ""
        printed = (focus(delta, delta if r.get("highlight") else None) if delta else
                   f'{esc(r["from_text"])} → {focus(r["to_text"], r["to_text"] if r.get("highlight") else None)}')
        rows.append(f'<div class="cr"><div class="ch"><span>{esc(r["label"])}</span><span>{printed}</span></div>'
                    f'<div class="ct" style="grid-template-columns:repeat({cols},1fr)"><span class="trk0" style="grid-column:1/-1"></span>{link}'
                    f'<span class="end0" style="grid-column:{a}/span 1"></span>'
                    f'<span class="{to_cls}" style="grid-column:{b}/span 1"></span></div></div>')
    one_line = len(spec["rows"]) >= 3
    from social_forms import text_px
    printed_all = [r.get("delta_text") or f'{r.get("from_text", "")} → {r.get("to_text", "")}' for r in spec["rows"]]
    # Every row is its own grid, so the label and value columns get one fixed width or the tracks would not share a scale.
    cols3 = f'{round(max(text_px(r["label"]) for r in spec["rows"])) + 1}px 1fr {round(max(text_px(t) for t in printed_all)) + 1 + 8 * any(r.get('highlight') for r in spec['rows'])}px'  # the accent adds 4px padding a side
    if spec.get("scale_text"):
        ends = "".join(f'<span>{esc(t)}</span>' for t in spec["scale_text"])
        rows.append(f'<div class="cs"><span></span><div class="ce">{ends}</div></div>' if one_line else f'<div class="ce">{ends}</div>')
    # Three or more rows do not fit as two lines each, so each row becomes one line: label, track, values.
    layout = (f".cr,.cs{{display:grid;grid-template-columns:{cols3};align-items:center;gap:12px}}.ch{{display:contents}}"
              ".ch>span{white-space:nowrap}.ch>span:last-child{grid-column:3}.ct{grid-column:2;grid-row:1}.cs>.ce{grid-column:2}"
              if one_line else
              ".cr{display:flex;flex-direction:column;gap:4px}.ch{display:flex;justify-content:space-between;gap:12px;white-space:nowrap}")
    css = layout + f"""
.ct{{display:grid;align-items:center;height:18px}}.ct>span{{grid-row:1}}
.trk0{{display:block;height:2px;background:{T['chart-grid']}}}
.link{{display:block;height:4px;background:{T['chart-series-3']}}}
.ce{{display:flex;justify-content:space-between;white-space:nowrap;color:{T['figure-secondary']}}}
.end0,.end1{{display:block;width:16px;height:16px;justify-self:center;border-radius:50%}}
.end0{{background:{T['figure-surface']};border:2px solid {T['chart-series-1']}}}
.end1{{background:{T['chart-series-1']}}}.end1.hi{{background:{T['chart-highlight']};outline:2px solid {T['chart-series-1']}}}"""
    return "".join(rows), css


from social_forms import break_even_figure, timeline_figure  # noqa: E402  (after page/focus exist)

BUILDERS = {"range": range_figure, "units": units_figure, "panels": panels_figure, "fill": fill_figure,
            "dots": dots_figure, "bridge": bridge_figure, "change": change_figure,
            "break_even": break_even_figure, "timeline": timeline_figure}


def card_html(spec):
    figure, css = BUILDERS[spec["kind"]](spec)
    return page(spec, figure, css)
