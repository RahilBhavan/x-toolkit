# design-owner: rahil-design because each series is a distinct QSL 5.0.0 composition declared in design/series.json
"""One composition per series. Each arranges the same parts (kicker, hook, hero, headline, figure,
footer) into its own structure, so the series are recognisable from the shape alone."""
from collections import Counter
from html import escape as esc


import re as _re


def keep(text):
    """Escape and keep a number with the word after it (no '3 / days' line breaks)."""
    out = _re.sub(r'(\d[\d.,%]*)\s+of\s+(?=[$\d])', '\\1\u00a0of\u00a0', esc(text))
    out = _re.sub(r'\s([÷=×→])\s', '\u00a0\\1\u00a0', out)
    return _re.sub(r'(\d[\d.,%]*)\s+(?=[A-Za-z$(])', '\\1\u00a0', out)


def _hero(ep, cls, join=''):
    hero = ep.get('hero') or []
    if not hero:
        return ''
    cells = []
    for i, h in enumerate(hero):
        if i and join:
            cells.append(f'<span class="join" aria-hidden="true">{esc(join)}</span>')
        role = ' data-role="support"' if cls == 'stack' else ''
        long_ = ' long' if len(str(h['value'])) > 3 else ''
        cells.append(f'<div class="hv"><span class="v{long_}">{esc(h["value"])}</span>'
                     f'<span class="l"{role}>{keep(h["label"])}</span></div>')
    return f'<div class="{cls} n{len(hero)}">{"".join(cells)}</div>'


def _hook(ep, cls='hook'):
    role = '' if 'q' in cls.split() else ' data-role="support"'
    return f'<p class="{cls}"{role}>{esc(ep["hook"])}</p>' if ep.get('hook') else ''


def _dek(ep):
    return f'<p class="dek">{esc(ep["dek"])}</p>' if ep.get('dek') else ''


def _footer(ep):
    src = ep['source']
    line = 'Layout sample · not real data' if ep['is_fixture'] else f"{src['label']} · {src['date']}"
    return (f'<footer data-role="support"><p class="src">{esc(line)}</p>'
            f'<p>{keep(ep.get("caveat", "").strip())}</p></footer>')


def _kicker(sd, num, prefix='No. '):
    return (f'<p class="kicker" data-role="support"><span data-noverlap>{esc(sd["name"])}</span>'
            f'<span>{prefix}{num}</span></p>')


def clocks(ep, sd, num, fig, ctx):
    """Behind the Asset: a navy board of contrasting clocks over the mechanism."""
    join = 'vs' if sd.get('variant', 'base') == 'base' else ''
    if sd.get('variant') == 'r':
        fig = fig.replace('<main class="figure" id="figure">', '<main class="figure ruled" id="figure">')
    return (f'<header class="board">{_kicker(sd, num)}{_hero(ep, "duo", join)}'
            f'<h1 data-noverlap>{keep(ep["headline"])}</h1></header>{fig}{_footer(ep)}')


def sheet(ep, sd, num, fig, ctx):
    """Built for the Job: the evidence is a document sheet; the header is a record slip."""
    tally = ''
    form, block = ctx or (None, None)
    if sd.get('variant', 'base') != 'base':
        chips = ''
        if sd.get('variant') == 'r' and form == 'record_diff':
            counts = Counter(r['action'] for r in block['rows'])
            chips = '<div class="tally">' + ''.join(
                f'<span class="t {a}"><b>{counts[a]}</b> {a}</span>' for a in ('write', 'hold', 'flag') if counts[a]) + '</div>'
        return (f'<header><p class="slip-no">{num}</p><div class="lead">'
                f'<p class="kicker" data-role="support"><span data-noverlap>{esc(sd["name"])}</span></p>'
                f'<h1 data-noverlap>{keep(ep["headline"])}</h1>{chips}</div></header>{fig}{_footer(ep)}')
    if form == 'record_diff':
        counts = Counter(r['action'] for r in block['rows'])
        tally = '<div class="tally">' + ''.join(
            f'<span class="t {a}"><b>{counts[a]}</b> {a}</span>' for a in ('write', 'hold', 'flag') if counts[a]) + '</div>'
    elif ep.get('hero'):
        tally = _hero(ep, 'tally-hero')
    return (f'<header><div class="slip"><p class="slip-name" data-role="support">{esc(sd["name"])}</p>'
            f'<p class="slip-no">{num}</p></div><div class="lead"><h1 data-noverlap>{keep(ep["headline"])}</h1>'
            f'{tally}</div></header>{fig}{_footer(ep)}')


def scoreboard(ep, sd, num, fig, ctx):
    """Break the Model: the question, then the score, then the evidence table."""
    score = ''
    if ep.get('hero'):
        h = ep['hero'][0]
        score = (f'<div class="score"><span class="v{" long" if len(h["value"]) > 4 else ""}">{keep(h["value"])}</span>'
                 f'<div class="sl"><span class="l" data-role="support">{keep(h["label"])}</span><h1 data-noverlap>{keep(ep["headline"])}</h1></div></div>')
    else:
        score = f'<h1 data-noverlap>{keep(ep["headline"])}</h1>'
    return (f'<header>{_kicker(sd, num, "Test ")}{_hook(ep, "hook q")}{score}</header>{fig}{_footer(ep)}')


def spine(ep, sd, num, fig, ctx):
    """Paper to Playground: a red spine holds identity and the paper-vs-mine numbers."""
    return (f'<aside class="spine"><span class="ident" data-noverlap>{num}</span>'
            f'<p class="spine-name" data-role="support">{esc(sd["name"])}</p>'
            f'{_hero(ep, "stack") if sd.get("variant", "base") in ("base", "r") else ""}</aside>'
            f'<div class="col"><header><h1 data-noverlap>{keep(ep["headline"])}</h1></header>'
            f'{fig}{_footer(ep)}</div>')


def verdict(ep, sd, num, fig, ctx):
    """Can You Run It?: the reader's question, a full-width answer band, then the model."""
    h = (ep.get('hero') or [None])[0]
    v = sd.get('variant', 'base')
    if v == 'b':
        square = (f'<div class="vsq"><span class="v">{esc(h["value"])}</span><span class="l">{keep(h["label"])}</span></div>'
                  if h else '')
        return (f'<header>{_kicker(sd, num)}<div class="qa{"" if square else " solo"}">{square}<div>{_hook(ep, "hook q")}'
                f'<h1 data-noverlap>{keep(ep["headline"])}</h1></div></div></header><div></div><div></div>{fig}{_footer(ep)}')
    if v == 'r':
        v = 'base'
    if v == 'a' and h:
        return (f'<header>{_kicker(sd, num)}{_hook(ep, "hook q")}</header>'
                f'<section class="band"><div class="answer"><span class="v">{esc(h["value"])}</span>'
                f'<h1 data-noverlap>{keep(ep["headline"])}</h1></div></section><div></div>{fig}{_footer(ep)}')
    answer = (f'<div class="answer"><span class="v">{esc(h["value"])}</span><span class="l">{keep(h["label"])}</span></div>'
              if h else '')
    return (f'<header>{_kicker(sd, num)}{_hook(ep, "hook q")}</header>'
            f'<section class="band">{answer}<h1 data-noverlap>{keep(ep["headline"])}</h1></section>'
            f'<div></div>{fig}{_footer(ep)}')


BUILD = {'clocks': clocks, 'sheet': sheet, 'scoreboard': scoreboard, 'spine': spine, 'verdict': verdict}

ROWS = {'clocks': 'auto 1fr auto', 'sheet': 'auto 1fr auto', 'scoreboard': 'auto 1fr auto',
        'spine': '1fr', 'verdict': 'auto auto auto 1fr auto'}

CSS = """
.hook{margin:0 0 18px;font:400 40px/1.25 var(--mono);color:var(--muted)} /* design-lint: allow QSL font roles */
/* clocks — Behind the Asset */
.layout-clocks .board{background:var(--band);color:var(--on-band);padding:52px 72px 40px}
.layout-clocks .kicker{color:var(--on-band)}
.duo{display:grid;grid-template-columns:1fr auto 1fr;align-items:end;gap:24px;margin:8px 0 30px}
.duo.n1{grid-template-columns:1fr}
.duo .hv{display:flex;flex-direction:column;gap:6px}
.duo .v{font:800 196px/.86 var(--body);letter-spacing:-.045em;font-variant-numeric:tabular-nums} /* design-lint: allow QSL font roles */
.duo .hv+.join+.hv .v{color:var(--on-band)}
.duo .l{font:500 46px/1.15 var(--body)} /* design-lint: allow QSL font roles */
.duo .join{font:400 46px/1 var(--mono);padding-bottom:70px;opacity:1} /* design-lint: allow QSL font roles */
.layout-clocks h1{font-size:60px;line-height:1.1;border-top:4px solid var(--on-band);padding-top:24px}
/* sheet — Built for the Job */
.layout-sheet header{display:grid;grid-template-columns:150px 1fr;gap:30px;padding:52px 72px 30px}
.layout-sheet h1{font-size:58px;line-height:1.02}
.slip{border-right:4px solid var(--ink);padding-right:24px}
.slip-name{margin:0;font:400 38px/1.15 var(--mono);text-transform:uppercase;letter-spacing:.04em;color:var(--muted)} /* design-lint: allow QSL font roles */
.slip-no{margin:18px 0 0;font:400 96px/1 var(--display)} /* design-lint: allow QSL font roles */
.layout-sheet .hook{margin-bottom:12px}
.layout-sheet #figure{margin:20px 72px 28px 72px;border:4px solid var(--ink);background:var(--paper);padding:14px 28px;overflow:visible}
.layout-sheet #figure .rec-name{position:absolute;top:-24px;left:22px;margin:0;padding:0 12px;background:var(--paper);white-space:nowrap}
.layout-sheet #figure ol.recs{border-top:0}
.layout-sheet #figure .form-diff,.layout-sheet #figure .form-excerpt{overflow:hidden}
.layout-sheet.f-excerpt #figure{border:0;padding:0 0 0 0;margin-top:8px}
.layout-sheet.f-excerpt blockquote{font-size:64px;line-height:1.22}
.layout-sheet.f-excerpt .form-excerpt{justify-content:center}
.f-record_diff.layout-sheet #figure{border:0;padding:0;display:flex;flex-direction:column;justify-content:center}
.f-record_diff.layout-sheet .form-diff{height:auto;position:relative;border:4px solid var(--ink);padding:14px 28px}
.layout-sheet #figure .f-x,.f-record_diff.layout-sheet #figure .form-diff{overflow:visible}
.layout-sheet h1{word-spacing:.04em}
.tally{display:flex;gap:14px;margin:22px 0 0;flex-wrap:wrap}
.tally .t{font:500 46px/1 var(--body);padding:12px 18px 10px;border:4px solid var(--ink)} /* design-lint: allow QSL font roles */
.tally .t.write{border-color:transparent;padding-left:0}
.tally .t.hold{background:var(--accent);color:var(--on-accent);border-color:var(--accent)}
.tally .t.flag{border-width:6px}
.tally .t b{font-weight:800}
.tally-hero{margin:20px 0 0;font:600 46px/1.2 var(--body)} /* design-lint: allow QSL font roles */
.tally-hero .hv{display:flex;gap:18px;align-items:baseline}.tally-hero .v{font-weight:800}
/* scoreboard — Break the Model */
.layout-scoreboard header{padding:52px 72px 16px}
.layout-scoreboard .kicker{border-top:3px solid var(--ink);padding-top:24px;position:relative}
.layout-scoreboard .kicker::before{content:"";position:absolute;left:0;right:0;top:-19px;height:10px;background:var(--ink)}
.hook.q{font:750 64px/1.06 var(--body);color:var(--ink);letter-spacing:-.02em;margin:0 0 14px} /* design-lint: allow QSL font roles */
.score{display:grid;grid-template-columns:auto 1fr;gap:30px;align-items:center;border-top:4px solid var(--ink);border-bottom:4px solid var(--ink);padding:12px 0}
.score .v{font:800 210px/.86 var(--body);letter-spacing:-.05em;color:var(--accent)} /* design-lint: allow QSL font roles */
.score .l{display:block;font:400 38px/1.2 var(--mono);color:var(--muted);margin-bottom:8px} /* design-lint: allow QSL font roles */
.layout-scoreboard h1{font-size:46px;line-height:1.18;font-weight:650}
/* spine — Paper to Playground */
.layout-spine{grid-template-columns:300px 1fr}
.spine{background:var(--band);color:var(--on-band);padding:52px 26px 44px 30px;display:flex;flex-direction:column;min-width:0;overflow:hidden}
.spine .ident{font:400 120px/1 var(--identifier)} /* design-lint: allow QSL font roles */
.spine-name{margin:22px 0 0;font:400 38px/1.15 var(--mono);text-transform:uppercase;letter-spacing:0} /* design-lint: allow QSL font roles */
.stack{margin-top:auto;display:flex;flex-direction:column;gap:26px}
.stack .hv{display:flex;flex-direction:column;border-top:3px solid var(--on-band);padding-top:14px}
.stack .v{font:800 112px/.92 var(--body);letter-spacing:-.04em} /* design-lint: allow QSL font roles */
.stack .v.long{font-size:84px}
.stack .l{font:500 38px/1.15 var(--body);margin-top:6px} /* design-lint: allow QSL font roles */
.col{display:grid;grid-template-rows:auto 1fr auto;min-height:0;min-width:0}
.layout-spine header{padding:52px 52px 16px 44px}
.layout-spine h1{font-size:64px}
.layout-spine .figure{padding:16px 52px 22px 44px}
.layout-spine footer{margin:0 52px 0 44px}
/* verdict — Can You Run It? */
.layout-verdict{border-top:22px solid var(--ink)}
.layout-verdict header{padding:48px 72px 30px}
.layout-verdict .hook.q{font-size:74px;margin:0}
.band{background:var(--accent);color:var(--on-accent);padding:30px 72px 34px}
.answer{display:flex;align-items:baseline;gap:26px;flex-wrap:wrap;margin-bottom:12px}
.answer .v{font:800 150px/.88 var(--body);letter-spacing:-.04em} /* design-lint: allow QSL font roles */
.answer .l{font:600 46px/1.15 var(--body)} /* design-lint: allow QSL font roles */
.layout-verdict h1{font:500 46px/1.22 var(--body);letter-spacing:0} /* design-lint: allow QSL font roles */
.dek.under{margin:22px 72px 0;color:var(--muted)}
"""
