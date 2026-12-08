# design-owner: rahil-design because these are hill-climb candidates for Rahil's Poster series cards (2026-11-12)
"""CSS for hill-climb candidates. Applies only when the variant is not 'base'."""

CSS = """
h1,.dek,.hook,footer p{text-wrap:pretty}
footer{padding:16px 0 34px}
footer .src{margin-bottom:4px}
.grid thead th,.grid .exp,.rec-vals .lab,.rule-line .k,.rec-name,.score .l{font-family:var(--body);font-weight:600;letter-spacing:.07em;text-transform:uppercase} /* design-lint: allow QSL font roles */
/* results grid: FAIL is the only loud cell */
.grid td.pass b{font-weight:400;color:var(--muted)}
.grid td.fail b{display:inline-flex;flex-direction:column;gap:2px;padding:10px 14px 10px}
.grid td.fail .said{color:var(--on-accent);margin:0;font-weight:500}
.grid tfoot th,.grid tfoot td{font-size:46px;font-weight:600;color:var(--muted)}
/* record list: weight carries source vs model, no underline */
.rec-vals .val.changed{text-decoration:none;font-weight:800}
.rec-vals{grid-template-columns:auto minmax(330px,auto) auto 1fr}
.rec-vals .val{white-space:nowrap}
/* stat: bigger number and a unit row */
.form-stat{gap:30px}.stat .big{font-size:240px}
.units{display:flex;gap:16px;margin:18px 0 8px}.units .u{flex:1;height:110px;background:var(--mid)}.units .u.on{background:var(--accent)}
/* clocks a/b */
.layout-clocks .board{padding:44px 72px 30px}
.duo{grid-template-columns:1fr 1fr;gap:0;margin:4px 0 22px}
.duo .hv+.hv{border-left:2px solid currentColor;padding-left:36px}
.duo .v{font-size:156px}
.layout-clocks h1{font-size:54px;padding-top:20px}
.v-b.layout-clocks .board{background:transparent;color:var(--ink)}
.v-b.layout-clocks .kicker{color:var(--ink)}
.v-b .duo .hv+.hv .v{color:var(--accent)}
.v-b.layout-clocks h1{border-top-color:var(--ink)}
.v-b.layout-clocks footer{margin:0;padding:16px 72px 34px;background:var(--band);border-top:0;color:var(--on-band)}
/* sheet a: numeral left, one-line kicker, unboxed quote */
.layout-sheet header{grid-template-columns:auto 1fr;gap:34px;align-items:start}
.layout-sheet .slip-no{margin:0;font-size:150px;line-height:.82}
.layout-sheet .lead .kicker{margin:0 0 14px}
.layout-sheet #figure{margin:4px 72px 26px;box-shadow:none;padding:12px 28px}
.f-excerpt.layout-sheet #figure{border:0;padding:0 0 0 0}
.f-excerpt blockquote{font-size:56px;line-height:1.26}
/* scoreboard a: close the gaps */
.layout-scoreboard header{padding-bottom:4px}
.layout-scoreboard .figure{padding-top:14px}
.score .v{font-size:200px}
/* spine a: identity only, wider chart */
.layout-spine{grid-template-columns:190px 1fr}
.spine{padding:44px 18px 40px 24px}
.spine .ident{font-size:92px}
.spine-name{writing-mode:vertical-rl;transform:rotate(180deg);margin:auto 0 0 4px;font-size:40px;letter-spacing:.12em}
.layout-spine header{padding:48px 52px 10px 44px}
/* verdict a: one fact in the band */
.layout-verdict .answer{align-items:center;flex-wrap:nowrap;margin:0}
.layout-verdict .answer h1{font:600 48px/1.16 var(--body)} /* design-lint: allow QSL font roles */
/* verdict b: verdict square beside the question */
.qa{display:grid;grid-template-columns:330px 1fr;gap:34px;align-items:stretch}.qa.solo{grid-template-columns:1fr}
.vsq{background:var(--accent);color:var(--on-accent);padding:26px 26px 24px;display:flex;flex-direction:column;justify-content:flex-end}
.vsq .v{font:800 150px/.86 var(--body);letter-spacing:-.04em} /* design-lint: allow QSL font roles */
.vsq .l{font:600 46px/1.12 var(--body);margin-top:14px} /* design-lint: allow QSL font roles */
.v-b.layout-verdict .hook.q{font-size:64px;margin:0 0 16px}
.v-b.layout-verdict h1{font:500 46px/1.2 var(--body)} /* design-lint: allow QSL font roles */
/* ---- round-1 refinement (variant r) ---- */
.v-r.layout-clocks .board{background:transparent;color:var(--ink)}
.v-r.layout-clocks .kicker{color:var(--ink)}
.v-r .duo .hv+.hv .v{color:var(--accent)}
.v-r.layout-clocks h1{border-top-color:var(--ink)}
.v-r.layout-clocks footer{margin:0;padding:16px 72px 34px;background:var(--band);border-top:0;color:var(--on-band)}
.v-r .figure.ruled{padding-top:18px}
.v-r.layout-clocks .board{padding-bottom:14px}
.v-r.layout-sheet .tally{margin:18px 0 0}
.v-r .chip{padding:6px 12px 4px;border-width:2px}
.v-r .rec-top .chip{align-self:center}
.v-r .form-diff{justify-content:space-evenly}
.v-r .score .l{text-wrap:balance}
.v-r.layout-spine{grid-template-columns:220px 1fr}
.v-r .stack .v{font-size:88px}.v-r .stack .v.long{font-size:60px}
.v-r .spine-name{margin:22px 0 0 2px}
.v-r .stack{margin-top:28px}
.v-r.layout-verdict .answer{flex-wrap:wrap;align-items:baseline}
.v-r.layout-verdict .answer .l{font:600 46px/1.15 var(--body)} /* design-lint: allow QSL font roles */
.v-r.layout-verdict h1{font:500 46px/1.2 var(--body)} /* design-lint: allow QSL font roles */
.v-r .form-stat{justify-content:flex-start;padding-top:10px}
.v-r .stat{border-top:0;padding-top:0}
.v-r .units .u{height:130px}
/* ---- expert loop r1 ---- */
h1{text-wrap:balance}
footer .src,.rec-name,.cite{letter-spacing:0}
.grid tfoot td.tot{font-size:46px;font-weight:500;color:var(--muted);text-transform:none}
.grid tfoot td.tot.ok{font-weight:800;color:var(--ink)}
.stat .big.long{font-size:168px}
.units.grid{display:grid;grid-template-columns:repeat(20,1fr);gap:8px;margin:26px 0 18px}
.score .v.long{font-size:150px}
.units.grid .u{height:auto;aspect-ratio:1;background:transparent;border:3px solid var(--muted)}
.units.grid .u.on{background:var(--accent);border-color:var(--accent)}
.v-r.layout-spine{grid-template-columns:262px 1fr}
.v-r .spine .ident{font-size:72px}
.v-r .stack .v{font-size:96px}.v-r .stack .v.long{font-size:76px;letter-spacing:-.05em}
.v-b.layout-clocks h1{font-size:60px}
/* ---- expert loop run 2 ---- */
.grid tfoot td.tot{text-transform:uppercase;font-weight:400}
.grid tfoot td.tot.ok{font-weight:800}
.grid td.v,.grid thead th.subj,.grid tfoot td{text-align:center}
.grid td.fail b{display:flex;align-items:center;width:100%}
.grid td.v{padding-right:6px}.grid td.v:last-child{padding-right:0}
.score .l{white-space:nowrap}
.v-a .stat{border-top:0;padding-top:0}
"""
