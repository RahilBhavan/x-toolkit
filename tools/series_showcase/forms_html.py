# design-owner: rahil-design because these series use QSL 5.0.0 variations (Relay, Correspondence, Route) declared in design/series.json
"""HTML forms: results grid, record diff, excerpt, stat. Text wraps; nothing shrinks to fit."""
from html import escape as e


def results_grid(b, w, h, refined=False):
    subjects = b['subjects']
    head = ''.join(f'<th class="subj" data-role="support">{e(s)}</th>' for s in subjects)
    rows = []
    for r in b['rows']:
        cells = []
        for s in subjects:
            res = r['results'][s]
            said = (f'<span class="said" data-role="support">“{e(res["said"])}”</span>'
                    if res.get('said') and res['verdict'] == 'fail' else '')
            if refined:
                cells.append(f'<td class="v {res["verdict"]}"><b>{res["verdict"].upper()}{said}</b></td>')
            else:
                cells.append(f'<td class="v {res["verdict"]}"><b>{res["verdict"].upper()}</b>{said}</td>')
        exp = f'<span class="exp" data-role="support">{e(r["expected"])}</span>' if r.get('expected') else ''
        rows.append(f'<tr><th class="case"><span>{e(r["case"])}</span>{exp}</th>{"".join(cells)}</tr>')
    if refined:
        totals = ''.join(
            '<td class="tot ok">PASS</td>' if all(r['results'][s]['verdict'] == 'pass' for r in b['rows'])
            else '<td class="tot">fail</td>' for s in subjects)
    else:
        totals = ''.join(
            f'<td class="tot">{sum(r["results"][s]["verdict"] == "pass" for r in b["rows"])}/{len(b["rows"])}</td>'
            for s in subjects)
    return (f'<div class="form-grid" data-fit><table class="grid"><thead><tr><th class="case"></th>{head}</tr></thead>'
            f'<tbody>{"".join(rows)}</tbody><tfoot><tr><th class="case">{"Model verdict" if refined else "Passed"}</th>{totals}</tr></tfoot></table>'
            f'<p class="rule-line" data-role="support"><span class="k">RULE</span> {e(b["rule"])}</p></div>')


ACTION_WORD = {'write': 'WRITE', 'hold': 'HOLD', 'flag': 'FLAG', 'keep': 'KEEP'}


def record_diff(b, w, h):
    rows = []
    shown = [r for r in b['rows'] if not (r['action'] == 'keep' and r['source'] == r['current'])]
    omitted = len(b['rows']) - len(shown)
    for r in shown:
        changed = r['source'] != r['current'] and r['action'] in ('hold', 'flag')
        reason = f'<p class="why" data-role="support">{e(r["reason"])}</p>' if r.get('reason') else ''
        rows.append(
            f'<li class="rec {r["action"]}"><div class="rec-top"><span class="field">{e(r["field"])}</span>'
            f'<span class="chip {r["action"]}">{ACTION_WORD[r["action"]]}</span></div>'
            f'<div class="rec-vals"><span class="lab" data-role="support">source</span><span class="val{" changed" if changed else ""}">{e(r["source"])}</span>'
            f'<span class="lab" data-role="support">model</span><span class="val">{e(r["current"])}</span></div>{reason}</li>')
    note = ''
    return (f'<div class="form-diff" data-fit><p class="rec-name" data-role="support">{e(b["record"])}{note}</p>'
            f'<ol class="recs">{"".join(rows)}</ol></div>')


def excerpt(b, w, h):
    text = e(b['text'])
    for hl in b['highlights']:
        text = text.replace(e(hl), f'<mark>{e(hl)}</mark>', 1)
    note = f'<p class="note">{e(b["note"])}</p>' if b.get('note') else ''
    return (f'<div class="form-excerpt" data-fit><blockquote>{text}</blockquote>'
            f'<p class="cite" data-role="support">{e(b["source"])}</p>{note}</div>')


def stat(b, w, h, fmt, refined=False):
    if b['kind'] == 'stat':
        items = b['items']
    else:
        items = [{'value': fmt(i['value'], b), 'label': i['label']} for i in b['items']]
    def units(i):
        if not (refined and i.get('fraction')):
            return ''
        k, n = i['fraction']
        cls = 'units grid' if n > 12 else 'units'
        return f'<div class="{cls}" aria-hidden="true">' + ''.join(
            f'<span class="u{" on" if j < k else ""}"></span>' for j in range(n)) + '</div>'
    cells = ''.join(f'<div class="stat"><span class="big{" long" if len(i["value"]) > 6 else ""}">{e(i["value"])}</span>{units(i)}<span class="lab">{e(i["label"])}</span></div>'
                    for i in items)
    return f'<div class="form-stat n{len(items)}" data-fit>{cells}</div>'


CSS = """
.form-grid{display:flex;flex-direction:column;height:100%;justify-content:safe center}
table.grid{width:100%;border-collapse:collapse;table-layout:fixed}
.grid th,.grid td{padding:8px 8px 8px 0;text-align:left;vertical-align:top;border-bottom:3px solid var(--rule)}
.grid thead th.subj{padding-right:0;white-space:nowrap}
.grid thead th{border-bottom:5px solid var(--ink);font:400 38px/1.1 var(--mono);color:var(--muted);padding-bottom:10px} /* design-lint: allow QSL font roles */
.grid th.case{width:47%;font:650 46px/1.12 var(--body)} /* design-lint: allow QSL font roles */
.grid th.case span{display:block}
.grid .exp{display:block;font:400 38px/1.2 var(--mono);color:var(--muted);margin-top:4px} /* design-lint: allow QSL font roles */
.grid td.v b{display:inline-block;font:750 46px/1 var(--body);letter-spacing:.02em;padding:8px 10px 6px;border:4px solid var(--ink)} /* design-lint: allow QSL font roles */
.grid td.fail b{background:var(--accent);color:var(--on-accent);border-color:var(--accent)}
.grid td.pass b{color:var(--ink);background:transparent;border-color:transparent;padding-left:0}
.grid .said{display:block;font:400 38px/1.18 var(--body);color:var(--ink);margin-top:8px} /* design-lint: allow QSL font roles */
.grid tfoot th,.grid tfoot td{border-bottom:0;border-top:5px solid var(--ink);font:750 46px/1 var(--body)} /* design-lint: allow QSL font roles */
.rule-line{margin:14px 0 0;font:400 38px/1.25 var(--body);color:var(--muted)} /* design-lint: allow QSL font roles */
.rule-line .k,.rec-name{font:400 38px/1 var(--mono);letter-spacing:0;color:var(--muted)} /* design-lint: allow QSL font roles */
.form-diff{height:100%;display:flex;flex-direction:column;justify-content:safe center}
.rec-name{margin:0 0 14px}
ol.recs{list-style:none;margin:0;padding:0;border-top:5px solid var(--ink)}
.rec{padding:12px 0;border-bottom:3px solid var(--rule)}
.rec-top{display:flex;justify-content:space-between;align-items:baseline;gap:20px}
.field{font:700 46px/1.1 var(--body)} /* design-lint: allow QSL font roles */
.chip{font:750 46px/1 var(--body);letter-spacing:.03em;padding:10px 16px 8px;border:4px solid var(--ink)} /* design-lint: allow QSL font roles */
.chip.write{background:transparent;color:var(--ink);border-color:transparent;padding-right:0}
.chip.hold{background:var(--accent);color:var(--on-accent);border-color:var(--accent)}
.chip.flag{border-width:6px}
.chip.flag{background:transparent;color:var(--ink)}
.chip.keep{border-style:dashed}
.rec-vals{display:grid;grid-template-columns:auto 1fr auto 1fr;gap:12px 18px;align-items:baseline;margin-top:6px}
.rec-vals .lab{font:400 38px/1 var(--mono);color:var(--muted)} /* design-lint: allow QSL font roles */
.rec-vals .val{font:500 46px/1.1 var(--body)} /* design-lint: allow QSL font roles */
.rec-vals .val.changed{text-decoration:underline;text-decoration-thickness:6px;text-decoration-color:var(--accent);text-underline-offset:10px}
.why{margin:4px 0 0;font:400 38px/1.25 var(--body);color:var(--muted)} /* design-lint: allow QSL font roles */
.form-excerpt{height:100%;display:flex;flex-direction:column;justify-content:center}
blockquote{margin:0;padding:0 0 0 36px;border-left:10px solid var(--ink);font:400 50px/1.3 var(--body)} /* design-lint: allow QSL font roles */
mark{background:var(--accent);color:var(--on-accent);padding:0 8px;-webkit-box-decoration-break:clone;box-decoration-break:clone}
.cite{margin:28px 0 0 46px;font:400 38px/1.3 var(--mono);color:var(--muted)} /* design-lint: allow QSL font roles */
.note{margin:36px 0 0;font:650 46px/1.2 var(--body);text-wrap:balance} /* design-lint: allow QSL font roles */
.form-stat{height:100%;display:flex;flex-direction:column;justify-content:center;gap:56px}
.stat{display:flex;flex-direction:column;gap:12px;border-top:5px solid var(--ink);padding-top:22px}
.stat .big{font:800 220px/.92 var(--display-num);letter-spacing:-.03em} /* design-lint: allow QSL font roles */
.form-stat.n2 .stat .big{font-size:170px}
.stat .lab{font:500 46px/1.2 var(--body);text-wrap:balance} /* design-lint: allow QSL font roles */
"""
