# design-owner: client:Strategy because these checks verify treasury-account infographic drafts.
"""Check actual native fonts, Pango glyph bounds, text/mark clearance and contrast."""
import argparse,json,subprocess,os,sys,xml.etree.ElementTree as E,hashlib,tempfile
from pathlib import Path
SKILLS=Path(__file__).resolve().parents[3];sys.path.insert(0,str(SKILLS/'dataviz/scripts')) # sibling skills, wherever the skills folder lives
from check_palette import contrast
NS='{http://www.w3.org/2000/svg}'
def intersects(a,b,pad=0):return min(a[2],b[2])-max(a[0],b[0])>-pad and min(a[3],b[3])-max(a[1],b[1])>-pad

def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def export_mismatch(r,f,spec,env):
 """Regenerate the vector from its spec and every raster from that vector; any byte difference is a stale export."""
 from drawing import standalone,render
 from layouts import LAYOUTS
 out=[]
 if spec is None:return ['no figure spec for this export']
 svg=render(spec,r/'assets')
 if svg!=f.read_text():out.append('svg differs from spec+layout regeneration')
 if standalone(svg,r/'assets',spec.get('theme','whiteout'))!=f.with_suffix('.html').read_text():out.append('html differs from regenerated svg')
 with tempfile.TemporaryDirectory() as tmp:
  for name,args,target in [('png',[],f.with_suffix('.png')),('feed-282',['-w','282'],r/'feed'/f'{f.stem}-282.png'),('feed-312',['-w','312'],r/'feed'/f'{f.stem}-312.png')]:
   dst=Path(tmp)/'render.png';subprocess.run(['rsvg-convert',*args,'-o',str(dst),str(f)],env=env,check=True)
   if not target.exists() or dst.read_bytes()!=target.read_bytes():out.append(name+' differs from svg render')
 return out
def binding(r,f):
 return {'pdf_sha256':sha(r/'checks'/f'{f.stem}.pdf'),'asset_sha256':{str(p.relative_to(r)):sha(p) for p in sorted((r/'assets').rglob('*')) if p.is_file()},'svg_sha256':sha(f),'html_sha256':sha(f.with_suffix('.html')),'png_sha256':sha(f.with_suffix('.png')),'feed_sha256':{w:sha(r/'feed'/f'{f.stem}-{w}.png') for w in ['282','312']},'specs_sha256':sha(r/'figure-specs.json'),'fontconfig_sha256':sha(r/'fontconfig.xml')}
def binding_errors(r,report):
 """Freeze-time: the receipt must describe the exact current exports and spec."""
 f=r/'charts'/f'{report["id"]}.svg';errors=list(report.get('export_mismatch',['receipt lacks export regeneration']))
 if not f.exists():return errors+['svg missing']
 current=binding(r,f)
 return errors+[k+' changed after check' for k,v in current.items() if report.get(k)!=v]
def inspect(f,checks,env):
 """Fonts in the PDF render, glyph-ink geometry, contrast against the card's own field, text/mark contacts."""
 pdf=checks/f'{f.stem}.pdf';subprocess.run(['rsvg-convert','-f','pdf','-o',str(pdf),str(f)],env=env,check=True)
 fonts=subprocess.check_output(['pdffonts',str(pdf)],text=True);(checks/f'{f.stem}-fonts.txt').write_text(fonts)
 fontnames=[x.split()[0].split('+')[-1] for x in fonts.splitlines()[2:] if x.split()];font_ok=bool(fontnames) and all(x in ['Inter-Regular','Inter-SemiBold'] for x in fontnames)
 root=E.parse(f).getroot();rects=[];marks=[];texts=[];surface=next(e.attrib['fill'] for e in root.iter(NS+'rect') if e.attrib.get('data-role')=='surface')
 for e in root.iter():
  if e.tag==NS+'rect':
   x,y,w,h=[float(e.attrib[k]) for k in ['x','y','width','height']];b=[x,y,x+w,y+h];rects.append((b,e.attrib['fill']));
   if e.attrib.get('data-role')!='surface':marks.append(('rect',b))
  elif e.tag==NS+'line':
   x,y,x2,y2=[float(e.attrib[k]) for k in ['x1','y1','x2','y2']];marks.append(('line',[min(x,x2),min(y,y2),max(x,x2),max(y,y2)]))
  elif e.tag==NS+'text':
   x,y,w,h=json.loads(e.attrib['data-ink']);texts.append({'text':e.text,'box':[x,y,x+w,y+h],'font_size':float(e.attrib['font-size']),'fill':e.attrib['fill'],'anchor':[float(e.attrib['x']),float(e.attrib['y'])]})
 collisions=[];contacts=[];outside=[];ratios=[]
 for i,t in enumerate(texts):
  b=t['box'];ax,ay=t['anchor'];bg=surface # the card's own field colour, per theme
  for rb,color in rects:
   if rb[0]<=ax<=rb[2] and rb[1]<=ay<=rb[3]:bg=color
  ratios.append(contrast(t['fill'],bg))
  if b[0]<48 or b[2]>1018 or b[1]<20 or b[3]>1060:outside.append(t['text']) # content area ends at x=1016
  for u in texts[i+1:]:
   if intersects(b,u['box'],pad=-1):collisions.append([t['text'],u['text']])
  for kind,mb in marks:
   if kind=='rect' and mb[0]<=b[0] and b[2]<=mb[2] and mb[1]<=b[1] and b[3]<=mb[3]:
    if min(b[0]-mb[0],mb[2]-b[2],b[1]-mb[1],mb[3]-b[3])>=8:continue
   if intersects(b,mb,pad=5):contacts.append({'text':t['text'],'mark':kind,'bounds':mb})
 return fontnames,font_ok,texts,outside,collisions,contacts,ratios
def notes_printed(sp):return sp.get('notes') or ([sp['measure'],sp['qualification']] if sp.get('relationship')=='observed-ranges' else [sp['data']['shared_limit']] if sp.get('relationship')=='purposes' else [sp.get('qualification','')])
def check(package,version):
 r=package/'rounds'/version;env=dict(os.environ,FONTCONFIG_FILE=str(r/'fontconfig.xml'),GIO_USE_VFS='local');reports=[]
 os.environ['FONTCONFIG_FILE']=str(r/'fontconfig.xml')
 specs={s['id']:s for s in json.loads((r/'figure-specs.json').read_text())}
 for f in sorted((r/'charts').glob('*.svg')):
  fontnames,font_ok,texts,outside,collisions,contacts,ratios=inspect(f,r/'checks',env)
  producer_paths=[Path(__file__).resolve(),Path(__file__).with_name('metrics.py').resolve(),Path(__file__).with_name('drawing.py').resolve(),SKILLS/'dataviz/scripts/check_palette.py']
  producer_paths+=[Path(__file__).with_name('layouts.py').resolve(),Path(__file__).with_name('layout_rules.py').resolve()]
  from layout_rules import card as layout_card
  layout,layout_misses=layout_card(texts,set(notes_printed(specs.get(f.stem,{}))))
  reports.append({'producer_hashes':{str(p.resolve()):hashlib.sha256(p.read_bytes()).hexdigest() for p in producer_paths},'id':f.stem,**binding(r,f),'export_mismatch':export_mismatch(r,f,specs.get(f.stem),env),'native_fonts':fontnames,'font_pass':font_ok,'overflow':outside,'collisions':collisions,'mark_contacts':contacts,'layout':layout,'layout_misses':layout_misses,'min_text_contrast':min(ratios),'min_feed_text_px':min(t['font_size']*282/1080 for t in texts),'measure':'Actual Pango glyph ink from native Inter at explicit pixel sizes; not PDF font em-box bounds','text':texts})
 from layout_rules import set_misses
 shared=set_misses({x['id']:x['layout'] for x in reports})
 for x in reports:x['layout_misses']+=shared # one headline size per set
 (r/'checks/geometry-and-type.json').write_text(json.dumps(reports,indent=2)+'\n')
 print(json.dumps([{k:v for k,v in x.items() if k!='text'} for x in reports],indent=2))
 expected={s['id'] for s in json.loads((r/'figure-specs.json').read_text())}
 return bool(expected) and {x['id'] for x in reports}==expected and not any(x['export_mismatch'] or not x['font_pass'] or x['overflow'] or x['collisions'] or x['mark_contacts'] or x['layout_misses'] or x['min_text_contrast']<4.5 for x in reports)
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('package',type=Path);p.add_argument('--version',required=True);a=p.parse_args();raise SystemExit(0 if check(a.package.resolve(),a.version) else 1)
