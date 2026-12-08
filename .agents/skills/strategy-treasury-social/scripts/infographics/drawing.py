# design-owner: client:Strategy because these scripts generate treasury-account infographic drafts.
"""Small deterministic SVG vocabulary for client Strategy infographic drafts."""
import base64,html,json
from metrics import measure
from pathlib import Path
# Three client-identity themes. Orange marks the finding on paper and on black; on an orange field the finding is ink.
# Whiteout outlines its marks in ink. On black, marks are separated by field-coloured gaps (outlines read as wireframes).
# On orange, the ink finding is separated by orange gaps and peach context gets a brown outline, so pure black means the
# finding only (blind theme review, Nov 10 2026). Context marks clear 3:1 against the field; text pairs clear 4.5:1.
THEMES={
 # ACC_STROKE/NEU_STROKE outline the finding and context marks; ZERO draws empty-period strokes; FOOT is the footer tone;
 # DOT fills context dots (brighter than NEUTRAL on black, where unoutlined grey dots sink into the field). Context lines use
 # MUT at 3px: a darker, luminance-correct context colour faded on dimmed screens and in CVD views and lost two blind feed
 # reviews. Blackout sits on #161616 so the card keeps an edge against X's black mode (feed simulation, Nov 10 2026).
 'whiteout':{'BG':'#EFEFEB','INK':'#111111','ACC':'#FA660F','MUT':'#555550','CONTEXT':'#555550','NEUTRAL':'#D8D6D0','ACC_STROKE':'#111111','NEU_STROKE':'#111111','RULE':'#B8B8B0','GRID':'#C5C5BD','ZERO':'#111111','FOOT':'#555550','DOT':'#C4C2BA','GRIDLINE':'#DCDAD4','LOGO':'strategy-wordmark.svg','SHEET':'#DDDDD8'},
 'blackout':{'BG':'#161616','INK':'#F4F4F1','ACC':'#FA660F','MUT':'#BDBDB5','CONTEXT':'#BDBDB5','NEUTRAL':'#66665F','ACC_STROKE':'#161616','NEU_STROKE':'#161616','RULE':'#3A3A37','GRID':'#4A4A46','ZERO':'#6A6A64','FOOT':'#A8A8A0','DOT':'#A8A8A0','GRIDLINE':'#333331','LOGO':'strategy-wordmark-reversed.svg','SHEET':'#1E1E1C'},
 'orangeout':{'BG':'#FA660F','INK':'#000000','ACC':'#000000','MUT':'#431A06','CONTEXT':'#FDC4A0','NEUTRAL':'#FDC4A0','ACC_STROKE':'#FA660F','NEU_STROKE':'#3A1606','RULE':'#8D3E10','GRID':'#8D3E10','ZERO':'#6E2E0A','FOOT':'#431A06','DOT':'#FDC4A0','GRIDLINE':'#CC530D','LOGO':'strategy-wordmark.svg','SHEET':'#E85A08'},
}
# CONTEXT: non-finding lines/markers; equals MUT except orangeout (MUT is too close to the black accent there).
class Palette:pass
P=Palette();P.__dict__.update(THEMES['whiteout'],name='whiteout')
def use(name):
 if name not in THEMES:raise ValueError('Unknown theme: '+str(name)+'; use '+', '.join(THEMES))
 P.__dict__.update(THEMES[name],name=name)
def text(x,y,value,size=54,fill=None,weight=400,anchor='start'):
 fill=fill or P.INK
 m=measure(str(value),size,weight);offset={'start':0,'middle':m['advance']/2,'end':m['advance']}[anchor];ix,iy,iw,ih=m['ink'];bounds=[x-offset+ix,y-m['baseline']+iy,iw,ih]
 return f'<text data-ink="{html.escape(json.dumps(bounds))}" x="{x}" y="{y}" fill="{fill}" font-size="{size}" font-weight="{weight}" text-anchor="{anchor}">{html.escape(str(value))}</text>'
def line(x,y,x2,y2,color=None,width=2,cap=None):
 color=color or P.RULE
 return f'<line x1="{x}" y1="{y}" x2="{x2}" y2="{y2}" stroke="{color}" stroke-width="{width}"'+(f' stroke-linecap="{cap}"' if cap else '')+'/>'
def rect(x,y,w,h,fill):
 return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" data-role="{"surface" if fill==P.BG else "data"}" fill="{fill}"'+(f' stroke="{P.ACC_STROKE if fill==P.ACC else P.NEU_STROKE}" stroke-width="2"' if fill in [P.ACC,P.NEUTRAL,P.DOT] else '')+'/>'
def frame(spec,body,assets):
 logo='data:image/svg+xml;base64,'+base64.b64encode((assets/P.LOGO).read_bytes()).decode()
 s='<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="1080" height="1080" viewBox="0 0 1080 1080"><!-- design-owner: client:Strategy because these are treasury-account infographic drafts. -->'+rect(0,0,1080,1080,P.BG)+'<g font-family="Inter">'
 size=78 # one headline size across the set (~1.45x the 54px floor); rewrite copy that does not fit
 while size>=64 and max(measure(v,size,600)['advance'] for v in spec['headline'])>952:size-=1
 if size<64:raise ValueError('Rewrite the headline: it cannot fit at a legible display size')
 lead=round(size*1.2);n=len(spec['headline'])
 for i,v in enumerate(spec['headline']):s+=text(64,292-(n-1-i)*lead,v,size,weight=600) # last line anchored, so the body starts at one height
 s+=body
 # Complete logo canvas retains its original clear space, away from the data.
 s+=f'<image x="803" y="18" width="244" height="109.58" xlink:href="{logo}"/>' # wordmark ink ~48px from the top, right edge on the 1016 text column
 s+=text(64,1014,spec['source_line'],54,P.FOOT) # bottom clearance matches the side margins
 return s+'</g></svg>'
def standalone(svg,assets,theme='whiteout'):
 css=''
 for weight,name in [(400,'Regular'),(600,'SemiBold')]:
  font=base64.b64encode((assets/'native'/f'Inter-{name}.ttf').read_bytes()).decode()
  css+='@font-face{font-family:Inter;src:url(data:font/ttf;base64,'+font+');font-weight:'+str(weight)+'}'
 return '<!doctype html><!-- design-owner: client:Strategy because these are treasury-account infographic drafts. --><meta charset="utf-8"><style>'+css+'html,body{margin:0;width:1080px;height:1080px;background:'+THEMES[theme]['BG']+'}</style>'+svg

def render(spec,assets):
 """Spec to SVG in the spec's theme (default whiteout). The palette is reset afterwards so direct layout calls stay predictable."""
 from layouts import LAYOUTS
 use(spec.get('theme','whiteout'))
 try:return frame(spec,LAYOUTS[spec['relationship']](spec),assets)
 finally:use('whiteout')
