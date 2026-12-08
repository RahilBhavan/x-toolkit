# design-owner: rahil-design because these series use QSL 5.0.0 variations declared in design/series.json
"""Compose a card: series frame (fixed per series) + chosen form (chosen per episode)."""
import base64
import json
from html import escape as esc
from pathlib import Path

from . import forms_html, forms_svg, forms_v2, layouts, variants
from .evidence import fmt

HERE = Path(__file__).resolve().parent
MAIN = HERE.parents[1]
FONT_DIR = MAIN / '.agents/skills/rahil-design/assets/fonts'
FONTS = [('Archivo', 'Archivo-VF.ttf', '100 900'), ('Gloock', 'Gloock-Regular.ttf', '400'),
         ('IBM Plex Mono', 'IBMPlexMono-Regular.ttf', '400'), ('Dela Gothic One', 'DelaGothicOne-Regular.ttf', '400')]


def design():
    return json.loads((HERE / 'design/series.json').read_text())


def font_css():
    return ''.join(
        f"@font-face{{font-family:'{n}';src:url(data:font/ttf;base64,{base64.b64encode((FONT_DIR / f).read_bytes()).decode()});"
        f"font-weight:{w};font-style:normal}}" for n, f, w in FONTS)


LAYOUT_CSS = """
*{box-sizing:border-box}html,body{margin:0;padding:0}
body{width:1080px;height:1350px;background:var(--paper);color:var(--ink);font-synthesis:none;overflow:hidden;
 display:grid;grid-template-rows:var(--rows)}
header{padding:56px 72px 32px}
.kicker{display:flex;justify-content:space-between;font:400 38px/1 var(--mono);letter-spacing:.08em;text-transform:uppercase;color:var(--muted);margin:0 0 24px} /* design-lint: allow QSL font roles */
h1{margin:0;font-family:var(--display);font-weight:var(--display-weight);font-size:var(--headline);line-height:1.04;letter-spacing:-.02em;text-wrap:balance} /* design-lint: allow QSL font roles */
.dek{margin:18px 0 0;font:450 46px/1.24 var(--body);max-width:920px} /* design-lint: allow QSL font roles */
.figure{padding:24px 72px 28px;min-height:0;position:relative;overflow:hidden}
.figure>*{width:100%;height:100%}.figure svg{display:block}
footer{margin:0 72px;padding:20px 0 44px;border-top:4px solid var(--ink);font:400 38px/1.3 var(--body);color:var(--muted)} /* design-lint: allow QSL font roles */
footer p{margin:0}footer .src{font-family:var(--mono);margin-bottom:8px} /* design-lint: allow QSL font roles */
"""


# Lighter frame for the new colour themes: hairlines instead of 4-5 px rules, no drop shadows.
LIGHT_CHROME = """
footer{border-top-width:2px}.kicker{letter-spacing:.03em}
.grid th,.grid td{border-bottom-width:1.5px}.grid thead th,.grid tfoot th,.grid tfoot td{border-width:2px}
.grid td.v b,.chip,.tally .t{border-width:2px}
ol.recs{border-top-width:2px}.rec{border-bottom-width:1.5px}
.layout-sheet #figure{border-width:2px;box-shadow:none}.slip{border-right-width:2px}
.layout-clocks h1,.stack .hv,.stat{border-top-width:2px}.score{border-width:2px 0}
blockquote{border-left-width:6px}.layout-verdict{border-top-width:12px}
.layout-scoreboard .kicker{border-top-width:2px}.layout-scoreboard .kicker::before{height:6px;top:-14px}
"""


def page(ep, sd, form_markup, ctx=None):
    c, f = sd['colors'], sd['fonts']
    vars_ = ';'.join(f'--{k.replace("_", "-")}:{v}' for k, v in c.items())
    vars_ += (f";--display:'{f['display']}';--display-weight:{f['display_weight']};--body:'{f['body']}';"
              f"--mono:'{f['mono']}';--identifier:'{f.get('identifier', f['display'])}';"
              f"--display-num:'{f['body']}';--headline:{sd['headline_px']}px;--rows:{layouts.ROWS[sd['layout']]}")
    num = f"{ep['number']:02d}"
    fig = f'<main class="figure" id="figure">{form_markup}</main>'
    body = layouts.BUILD[sd['layout']](ep, sd, num, fig, ctx)
    return (f'<!doctype html><html lang="en"><meta charset="utf-8"><title>{esc(ep["headline"])}</title>'
            f'<style>{font_css()}:root{{{vars_}}}{LAYOUT_CSS}{layouts.CSS}{forms_html.CSS}'
            f'{"" if sd.get("theme", "qsl") == "qsl" else LIGHT_CHROME}'
            f'{"" if sd.get("variant", "base") == "base" else variants.CSS}</style>'
            f'<body class="layout-{sd["layout"]} v-{sd.get("variant", "base")} f-{(ctx or ("none",))[0]}" data-theme="{sd.get("theme", "qsl")}" data-series="{ep["series"]}" '
            f'data-qsl="{sd["qsl"]}">{body}</body></html>')


def form_markup(form, block, W, H, variant='base'):
    refined = variant != 'base'
    if form == 'results_grid':
        return forms_html.results_grid(block, W, H, refined)
    if form in ('record_diff', 'excerpt'):
        return getattr(forms_html, form)(block, W, H)
    if form == 'stat':
        return forms_html.stat(block, W, H, fmt, refined)
    if refined:
        return forms_svg.wrap(getattr(forms_v2, form)(block, W, H, fmt, variant), W, H)
    return forms_svg.wrap(getattr(forms_svg, form)(block, W, H, fmt), W, H)


CHECK_JS = r"""() => {
 const out={fit:[],sizes:[],overlap:[],outside:[],page:null,headline_lines:0};
 const de=document.documentElement; out.page={h:de.scrollHeight,w:de.scrollWidth};
 document.querySelectorAll('[data-fit],header,footer,#figure,aside,.hv').forEach(el=>{
  if(el.scrollHeight>el.clientHeight+1||el.scrollWidth>el.clientWidth+1)
   out.fit.push({el:el.tagName+'.'+el.className,sh:el.scrollHeight,ch:el.clientHeight,sw:el.scrollWidth,cw:el.clientWidth});});
 document.querySelectorAll('.band,.answer,h1').forEach(el=>{
  if(el.scrollWidth>el.clientWidth+1)out.fit.push({el:el.tagName+'.'+el.className,sh:0,ch:0,sw:el.scrollWidth,cw:el.clientWidth});});
 const walker=document.createTreeWalker(document.body,NodeFilter.SHOW_TEXT);let n;
 while((n=walker.nextNode())){ if(!n.textContent.trim())continue; const el=n.parentElement;
  if(el.closest('[aria-hidden="true"]:not(svg)'))continue;
  const support=!!el.closest('[data-role="support"]'); const size=parseFloat(getComputedStyle(el).fontSize);
  out.sizes.push({text:n.textContent.trim().slice(0,40),size,support}); }
 const svg=document.querySelector('svg[data-chart]');
 if(svg){const sb=svg.getBoundingClientRect();const rs=[...svg.querySelectorAll('text')].map(t=>({t:t.textContent,r:t.getBoundingClientRect()}));
  rs.forEach(a=>{if(a.r.left<sb.left-1||a.r.right>sb.right+1||a.r.top<sb.top-1||a.r.bottom>sb.bottom+1)out.outside.push(a.t);});
  for(let i=0;i<rs.length;i++)for(let j=i+1;j<rs.length;j++){const a=rs[i].r,b=rs[j].r;
   if(a.left<b.right-2&&b.left<a.right-2&&a.top<b.bottom-4&&b.top<a.bottom-4)out.overlap.push([rs[i].t,rs[j].t]);}}
 const no=[...document.querySelectorAll('[data-noverlap]')].map(e=>({t:e.textContent.slice(0,20),r:e.getBoundingClientRect()}));
 for(let i=0;i<no.length;i++)for(let j=i+1;j<no.length;j++){const a=no[i].r,b=no[j].r;
  if(a.left<b.right-2&&b.left<a.right-2&&a.top<b.bottom-4&&b.top<a.bottom-4)out.overlap.push([no[i].t,no[j].t]);}
 out.crossed=[]; if(svg){const marks=[...svg.querySelectorAll('.data,.guide')];const p=svg.createSVGPoint();
  svg.querySelectorAll('text').forEach(tx=>{const b=tx.getBBox();let hit=false;
   for(let x=b.x+1;x<b.x+b.width-1&&!hit;x+=2)for(let y=b.y+b.height*0.18;y<b.y+b.height*0.92&&!hit;y+=2){p.x=x;p.y=y;
    for(const d of marks){if((d.tagName!=='rect'&&d.isPointInStroke(p))||(d.tagName==='rect'&&d.isPointInFill(p))){hit=true;break;}}}
   if(hit)out.crossed.push(tx.textContent);});}
 out.off_page=[];const pw=document.documentElement.clientWidth;
 document.querySelectorAll('body *').forEach(el=>{if(!el.childElementCount&&el.textContent.trim()){const r=el.getBoundingClientRect();
  if(r.right>pw+1||r.left<-1)out.off_page.push(el.textContent.trim().slice(0,30));}});
 const h=document.querySelector('h1');out.headline_lines=Math.round(h.getBoundingClientRect().height/parseFloat(getComputedStyle(h).lineHeight));out.headline_px=parseFloat(getComputedStyle(h).fontSize);
 return out;}"""
