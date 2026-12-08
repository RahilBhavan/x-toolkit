"""Extra exact-render checks for social_table.py; run after fonts have loaded.

Includes background clearance and padded-container checks missing from a glyph-only audit.
"""

CHECK_JS = r'''()=>{
 const box=e=>{const r=e.getBoundingClientRect();return{x:r.x,y:r.y,right:r.right,bottom:r.bottom,w:r.width,h:r.height}};
 const text=e=>{const r=document.createRange();r.selectNodeContents(e);return box(r)};
 const issues=[],fig=document.querySelector('.figure'),fb=box(fig),header=box(document.querySelector('h1')),source=box(document.querySelector('.source'));
 for(const f of document.querySelectorAll('.focus')){
   if(f.tagName!=='SPAN')issues.push({kind:'whole-cell-highlight',element:f.tagName});
 }
 const c=Array.from(document.querySelectorAll('tr')).map(tr=>{const th=tr.querySelector('th'),td=tr.querySelector('td'),a=text(th),b=text(td),focus=td.querySelector('.focus'),v=focus?box(focus):b;const gap=v.x-a.right;
 if(gap<16)issues.push({kind:'column-clearance',gap,label:th.textContent});
 if(b.right>fb.right-12||a.x<fb.x+12)issues.push({kind:'cell-outside-figure',label:th.textContent});
 return{label:th.textContent,value:td.textContent,gap}});
 for(const e of fig.children){const b=box(e);if(b.y<fb.y+12||b.bottom>fb.bottom-12)issues.push({kind:'figure-padding',element:e.tagName,box:b,figure:fb})}
 if(header.bottom>fb.y-16)issues.push({kind:'header-clearance'});
 if(source.y<fb.bottom+16)issues.push({kind:'source-clearance'});
 if(header.h>105)issues.push({kind:'title-more-than-two-lines',height:header.h});
 return{issues,cells:c,header_gap:fb.y-header.bottom,source_gap:source.y-fb.bottom,figure:fb,
 font_loaded:document.fonts.check('800 48px "Rahil Display"')&&document.fonts.check('22px Plex')};}'''
