"""Stylesheet for series_manual.py: Rahil Design 4.0 chrome, filled from assets/tokens.json at build time.

design-owner: rahil-design because the manual chrome is Rahil's 4.0 system
"""
CSS = """
:root{{--canvas:{canvas};--surface:{surface};--ink:{ink};--soft:{secondary};--accent:{accent};--line:{border}}}
*{{box-sizing:border-box}}body{{margin:0;background:var(--canvas);color:var(--ink);font:16px/1.5 'Rahil Plex',sans-serif}}
section,.cover{{max-width:1500px;margin:0 auto;padding:72px 64px;border-top:1px solid var(--line)}}
.cover{{border:0;padding-top:120px}}.kicker,.meta,.status,.small,.src,figcaption{{color:var(--soft)}}
h1{{font:800 168px/.86 'Rahil Display',sans-serif;letter-spacing:-.03em;margin:24px 0}}
h1::after{{content:'';display:block;width:240px;height:16px;background:var(--accent);margin-top:36px}}
.sub{{font:500 30px/1.3 'Rahil Display',sans-serif;margin:0 0 56px}}
nav{{display:grid;grid-template-columns:repeat(6,1fr);gap:12px}}nav a{{color:var(--ink);text-decoration:none;font:600 18px 'Rahil Display'}}
nav i{{display:block;height:160px;margin-bottom:12px;border:1px solid var(--line)}}nav span{{font:14px 'Rahil Mono';color:var(--soft);margin-right:8px}}
nav em{{display:block;font:normal 14px 'Rahil Mono';color:var(--soft)}}
h2{{font:800 64px/1 'Rahil Display',sans-serif;letter-spacing:-.02em;margin:0}}
h3{{font:600 15px 'Rahil Mono',monospace;text-transform:uppercase;letter-spacing:.08em;color:var(--accent);margin:56px 0 18px;padding-top:14px;border-top:1px solid var(--line)}}
header{{display:flex;gap:32px;align-items:flex-end}}.no{{font:400 120px/.8 'Rahil Mono';color:var(--accent)}}
.meta{{font:16px 'Rahil Mono';margin:12px 0 0}}.lede{{font:500 26px/1.35 'Rahil Display';max-width:1100px;margin:40px 0 12px}}
.glance{{max-width:1100px;font-size:18px}}.glance b{{color:var(--accent)}}
.cols{{display:grid;grid-template-columns:1fr 1fr;gap:48px;max-width:1200px}}.cols3{{display:grid;grid-template-columns:repeat(3,1fr);gap:40px}}
ul{{padding-left:18px}}li{{margin-bottom:10px}}code{{font:14px 'Rahil Mono'}}
.chips{{display:flex;flex-wrap:wrap;gap:16px;margin-bottom:28px}}.chip{{width:168px;display:flex;flex-direction:column;font-size:14px}}
.chip i{{height:112px;border:1px solid var(--line);margin-bottom:10px}}.chip code{{color:var(--soft)}}
table.spec{{border-collapse:collapse;width:100%}}.spec th{{text-align:left;font:500 14px 'Rahil Mono';text-transform:uppercase;letter-spacing:.06em;color:var(--soft);padding:8px 16px 8px 0;border-bottom:1px solid var(--line)}}
.spec td{{padding:10px 16px 10px 0;border-bottom:1px solid var(--surface);vertical-align:middle;font-size:15px}}
.num{{font:15px 'Rahil Mono';font-variant-numeric:tabular-nums;white-space:nowrap}}.num.big{{font-size:22px;color:var(--accent)}}
.pair{{display:inline-block;padding:4px 10px;font:700 18px 'Rahil Display'}}
.specimen{{display:inline-block;padding:6px 14px;white-space:nowrap;line-height:1.05;max-width:1000px;overflow:hidden;vertical-align:middle}}
.redlines{{display:flex;flex-wrap:wrap;gap:24px}}figure{{margin:0}}figcaption{{font-size:14px;max-width:720px;padding-left:110px}}
.redline .ink{{mix-blend-mode:difference}} /* design-lint: allow redline overlay blend */
.box{{fill:none;stroke:var(--ink);stroke-width:1;stroke-dasharray:4 3}}.gfx{{fill:none;stroke:var(--ink);stroke-width:1;stroke-dasharray:1 3}}.guide{{stroke:var(--ink);stroke-width:1;stroke-dasharray:2 4}}.lead{{stroke:var(--soft);stroke-width:.75}}
.dim{{stroke:var(--accent);stroke-width:1.5}}.lab{{font:14px 'Rahil Mono';fill:var(--soft)}}.lab.end{{text-anchor:end;fill:var(--accent)}}.v{{fill:var(--accent)}}
.space td:first-child{{font:15px 'Rahil Mono'}}.bar{{display:block;height:12px;background:var(--accent)}}
.squares{{display:flex;gap:24px}}.mark{{width:120px;height:120px;padding:24px;box-sizing:border-box;border:1px solid var(--line)}}
.use{{display:grid;grid-template-columns:160px 1fr;gap:10px 24px;max-width:1100px}}.use dt{{font:600 14px 'Rahil Mono';text-transform:uppercase;color:var(--soft)}}.use dd{{margin:0;font-size:17px}}
.pass{{color:{success}}}.fail{{color:{error}}}.squares img{{width:360px;border:1px solid var(--line)}}.src{{font:14px 'Rahil Mono';margin-top:40px}}
"""
