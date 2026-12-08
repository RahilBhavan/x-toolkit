# design-owner: client:Strategy because these scripts generate treasury-account infographic drafts.
#!/usr/bin/env python3
"""Render schema-checked, source-bound Strategy infographic specs, never publish."""
import argparse,json,os,subprocess,hashlib,math,shutil,re
from urllib.parse import urlparse
from pathlib import Path
from drawing import frame,standalone,render,THEMES
from layouts import LAYOUTS

# Each rendered wording field must be bound; omission is not an escape hatch.
TEXT_FIELDS={
 'concentration':{'measure','part_label','rest_label','notes'},
 'timing':{'measure','total_label','period_labels','zero_label','notes'},
 'ratio':{'numerator_label','denominator_label','reference_label','result_label','notes'},
 'cash-use':{'opening_label','use_label','closing_label','reserve_label','qualification'},
 'observed-ranges':{'measure','purchase_label','holding_label','qualification'},
 'purposes':set(),
 'holdings-path':{'measure','start_label','mark_label','end_label','notes'},
 'rate-path':{'measure','period_labels','prior_label','notes'},
 'weekly-bars':{'measure','avg_label','start_label','end_label','notes'},
 'capacity-bars':{'measure','security_labels','notes'},
 'series-path':{'measure','peak_label','end_label','notes'}, # the start value is in the post and alt: a label there crowds the axis
 'hero-stat':{'hero_label','measure','held_label','base_label','notes'},
}
def text_coverage(s):
 required={'headline','source_line'}|TEXT_FIELDS[s['relationship']]
 if not required<=set(s.get('text_bindings',{})):raise ValueError('Every rendered text field requires a binding: '+str(required-set(s.get('text_bindings',{}))))
 return required

def validate(s):
 for k in ['id','relationship','headline','source_line','data','sources','alt','fact_bindings']:
  if not s.get(k):raise ValueError(f'{s.get("id")}: missing {k}')
 if not isinstance(s['id'],str) or not re.fullmatch(r'[A-Za-z0-9_-]+',s['id']):raise ValueError('Safe unique figure id required')
 if s['relationship'] not in LAYOUTS:raise ValueError('Unsupported relationship')
 if s.get('theme','whiteout') not in THEMES:raise ValueError('Unknown theme: use '+', '.join(THEMES))
 if not 1<=len(s['headline'])<=2:raise ValueError('Use one complete finding, at most two lines')
 d=s['data'];kind=s['relationship'];text_coverage(s)
 from datetime import date
 observed=date.fromisoformat(s['observation_as_of'])
 if f'{observed.day} {observed:%b %Y}' not in s['source_line']:raise ValueError('Visible as-of differs from typed observation date')
 if kind=='purposes':
  if set(d)!={'lanes','shared_limit'} or len(d['lanes'])!=2:raise ValueError('Exactly two purpose lanes required')
  for j,lane in enumerate(d['lanes']):
   if set(lane)!={'name','basis','qualifier','purpose'} or not 1<=len(lane['basis'])<=2 or not 1<=len(lane['purpose'])<=(2 if j==0 else 3):raise ValueError('Purpose lane content exceeds supported composition')
 if kind=='ratio' and len(s['notes'])!=2:raise ValueError('Ratio form requires two compact qualification notes')
 if kind=='holdings-path':
  if len(d['days'])!=len(d['held']) or len(d['held'])<3 or d['days']!=sorted(set(d['days'])):raise ValueError('Holdings path needs at least three dated, increasing observations')
  if type(d['mark']) is not int or not 0<d['mark']<len(d['held'])-1:raise ValueError('Marked observation must lie inside the path')
  lo,hi=s['scale']['domain']
  if not lo<=min(d['held']) or not max(d['held'])<=hi:raise ValueError('Holdings outside the labelled scale')
 if kind=='weekly-bars':
  if not 4<=len(d['values'])<=16 or len(d['days'])!=len(d['values']) or d['days']!=sorted(set(d['days'])):raise ValueError('Weekly bars need 4-16 dated, increasing 8-K weeks')
  if min(d['values'])<0 or abs(d['prior_avg']-sum(d['values'][:-1])/(len(d['values'])-1))>1e-6:raise ValueError('Prior average differs from the plotted bars')
 if kind=='capacity-bars':
  v=d['available']
  if not 2<=len(v)<=6 or len(s['security_labels'])!=len(v) or v!=sorted(v,reverse=True) or min(v)<0:raise ValueError('Capacity bars need 2-6 nonnegative amounts, largest first, one per labelled security')
 if kind=='series-path':
  if len(d['days'])!=len(d['values']) or len(d['values'])<4 or d['days']!=sorted(set(d['days'])) or min(d['values'])<0:raise ValueError('Series path needs at least four dated, increasing, nonnegative observations')
  lo,hi=s['scale']['domain']
  if not lo<=min(d['values']) or not max(d['values'])<=hi:raise ValueError('Series outside the labelled scale')
 if kind=='hero-stat' and (d['value']<=0 or abs(d['ytd'])>d['value']):raise ValueError('Hero stat changes must be smaller than the level')
 if kind=='rate-path':
  if len(d['rates'])!=len(s['period_labels']) or len(d['rates'])<2:raise ValueError('One stated rate per labelled month required')
  lo,hi=s['scale']['domain']
  if not lo<=min(d['rates']+[d['prior']]) or not max(d['rates']+[d['prior']])<=hi:raise ValueError('Rates outside the labelled scale')
 if kind=='observed-ranges' and 'purchase_series' in d:
  if len(d['purchase_days'])!=len(d['purchase_series']) or len(d['holding_days'])!=len(d['holding_series']):raise ValueError('Each observation needs its period-end day')
  if [min(d['purchase_series']),max(d['purchase_series'])]!=d['purchase'] or [min(d['holding_series']),max(d['holding_series'])]!=d['holding']:raise ValueError('Printed range endpoints differ from the plotted observations')
 def numeric(v):
  if isinstance(v,list):return all(numeric(x) for x in v)
  return type(v) in [int,float] and math.isfinite(v)
 if kind!='purposes' and not all(numeric(v) for v in d.values()):raise ValueError('Finite numeric data required')
 if set(s['fact_bindings']['fields'])!=set(d):raise ValueError('Every data field needs a lineage binding')
 if kind in ['concentration','timing'] and not 0<d['part']<=d['whole']:raise ValueError('Part must be within whole')
 if kind=='cash-use' and (min(d.values())<0 or abs(d['opening']-d['used']-d['closing'])>.00001):raise ValueError('Cash does not reconcile')
 if kind=='ratio' and min(d['numerator_factor'],d['denominator_factor'])<1:raise ValueError('Growth comparison requires factors at least1; contraction needs a different form')
 if kind=='ratio' and not all(d[k]>0 for k in ['numerator_factor','denominator_factor','reported_factor']):raise ValueError('Positive growth factors required')
 if kind=='ratio' and abs(d['reported_factor']-d['numerator_factor']/d['denominator_factor'])>.0005:raise ValueError('Reported per-share factor inconsistent with source-rounded growth factors; tolerance0.0005')
 if kind=='ratio':
  m=re.search(r'\{growth:\+\.(\d)f\}',s['result_label'])
  if not m:raise ValueError('Signed growth formatter required')
  k=int(m.group(1));shown=round(d['numerator_factor'],2)/round(d['denominator_factor'],2)
  # A reader dividing the printed factors must reach the printed result.
  if f"{100*(shown-1):+.{k}f}"!=f"{100*(d['reported_factor']-1):+.{k}f}":raise ValueError('Printed factors do not reproduce the printed per-share result; reduce result precision')
  growth=100*(d['reported_factor']-1)
  if f"{abs(growth):.{k}f}%" not in ' '.join(s['headline']) and f"{abs(growth):.{k}f}"!=f"{0:.{k}f}":raise ValueError('Ratio headline must state the per-share result at the printed precision')
  precision='whole percent' if k==0 else f'{k} decimal'
  if precision not in s.get('text_bindings',{}).get('result_label',{}).get('basis',''):raise ValueError('Result-label basis must state the printed precision: '+precision)
 if kind in ['concentration','timing'] and any(v<0 for v in d['segments' if kind=='concentration' else 'values']):raise ValueError('This nonnegative composition cannot show negative observations')
 if kind=='cash-use' and d['opening']<=0:raise ValueError('Cash partition requires a positive opening balance')
 if kind=='observed-ranges':
  axis_lo,axis_hi=s['scale']['domain']
  if not axis_lo<axis_hi or not all(axis_lo<=v<=axis_hi for v in s['scale']['ticks']):raise ValueError('Invalid shared scale')
  for k in ['purchase','holding']:
   lo,hi=d[k]
   if not axis_lo<=lo<=hi<=axis_hi:raise ValueError('Observed interval outside declared common scale')
 if kind=='concentration' and (not 1<=d['k']<=d['n'] or abs(sum(d['segments'])-d['whole'])>1e-6):raise ValueError('Invalid top-k counts/segments')
 if kind=='concentration' and (type(d['k']) is not int or type(d['n']) is not int or len(d['segments'])!=d['k']+1 or abs(sum(d['segments'][:d['k']])-d['part'])>1e-6):raise ValueError('Invalid top-k composition')
 if kind=='timing' and (abs(sum(d['values'])-d['whole'])>1e-6 or len(d['values'])!=len(s['period_labels'])):raise ValueError('Period totals mismatch')
 if kind=='timing' and (not 2<=len(d['values'])<=12 or len(set(s['highlight_indices']))!=len(s['highlight_indices']) or not all(type(i) is int and 0<=i<len(d['values']) for i in s['highlight_indices']+s['tick_indices'])):raise ValueError('Invalid period count or indices')
 if kind=='timing' and abs(sum(d['values'][i] for i in s['highlight_indices'])-d['part'])>1e-6:raise ValueError('Highlighted periods do not sum to part')
 if kind=='timing' and not {min(s['highlight_indices']),max(s['highlight_indices'])}<=set(s['tick_indices']):raise ValueError('Axis must label the first and last highlighted period named in the headline')
 for token in s['source_tokens']:
  if token not in s['source_line']:raise ValueError('Source line omits a relied-on document type')
 if kind=='cash-use' and d['reserve_open_b']!=d['reserve_close_b'] and any(w in s['reserve_label'].lower() for w in ['stayed','unchanged','both dates']):raise ValueError('Reserve changed; unchanged claim refused')
 for key,b in s['text_bindings'].items():
  if not isinstance(b.get('basis'),str) or len(b['basis'])<20 or b['basis'].startswith('Source-based paraphrase'):raise ValueError('Specific field basis required: '+key)
  if b['value']!=s[key]:raise ValueError('Visible text changed without a new binding: '+key)
 for source in s['sources']:
  u=urlparse(source.get('url',''));host=u.hostname or ''
  if u.scheme!='https' or not (host=='sec.gov' or host.endswith('.sec.gov') or host=='strategy.com' or host.endswith('.strategy.com')) or not source.get('as_of'):raise ValueError('Dated primary source required')

def check_coverage(s,package):
 if s['relationship'] not in ['timing','concentration','observed-ranges','weekly-bars']:return
 from datetime import date,timedelta
 c=s['source_coverage'];path=(package/c['file']).resolve()
 if not path.is_relative_to(package) or hashlib.sha256(path.read_bytes()).hexdigest()!=c['sha256']:raise ValueError('Coverage archive mismatch')
 rows=json.loads(path.read_text());start,end=map(date.fromisoformat,c['window']);cursor=start
 label=f"{start.day} {start:%b}–{end.day} {end:%b %Y}" if start.year==end.year else f"{start.day} {start:%b %Y}–{end.day} {end:%b %Y}"
 if label not in s['source_line']:raise ValueError('Visible date window differs from checked coverage')
 urls={x['url'] for x in s['sources']}
 for row in sorted(rows,key=lambda r:r['start']):
  if row['source_url'] not in urls:continue
  lo,hi=date.fromisoformat(row['start']),date.fromisoformat(row['end'])
  if hi<lo:raise ValueError('Reversed source period')
  if hi<cursor:continue
  if lo>cursor:raise ValueError('Uncited reporting interval starts '+str(cursor))
  cursor=hi+timedelta(days=1)
  if cursor>end:return
 raise ValueError('Sources do not cover displayed window through '+str(end))

def bind_values(s,package):
 text_coverage(s);check_coverage(s,package)
 from derive import assert_derived
 assert_derived(s,package)
 from copy_contract import check_spec
 check_spec(s,package)
 binding=s['fact_bindings'];path=(package/binding['file']).resolve()
 if not path.is_relative_to(package) or hashlib.sha256(path.read_bytes()).hexdigest()!=binding['sha256']:raise ValueError('Fact ledger hash mismatch')
 ledger=json.loads(path.read_text())
 for name,h in ledger['__inputs__'].items():
  source=(package/name).resolve()
  if not source.is_relative_to(package) or hashlib.sha256(source.read_bytes()).hexdigest()!=h:raise ValueError('Evidence input changed: '+name)
 for field,b in binding['fields'].items():
  node=ledger
  for part in b['path']:node=node[part]
  if node['unit']!=b['unit'] or node['value']!=s['data'][field]:raise ValueError('Value/unit differs from fact ledger: '+field)
  kind=s['relationship'];expected='USD billion' if kind=='cash-use' and field.startswith('reserve_') else 'USD million' if kind=='cash-use' else 'growth factor' if kind=='ratio' else 'days from window start' if field.endswith('days') else 'USD per BTC' if kind=='observed-ranges' else 'observation index' if field=='mark' else 'BTC' if kind=='hero-stat' or kind=='holdings-path' or (kind=='weekly-bars' and s.get('series','btc')=='btc') else 'USD million' if kind=='weekly-bars' else 'USD billion' if kind=='series-path' else 'USD million' if kind=='capacity-bars' else 'percent per year' if kind=='rate-path' else None
  if expected and node['unit']!=expected:raise ValueError('Unit incompatible with displayed format: '+field)
 for field,b in s['text_bindings'].items():
  node=ledger[s['id']]['copy'][field]
  if node['value']!=s[field] or node.get('basis')!=b.get('basis') or not node['source_urls']:raise ValueError('Visible wording differs from source-bound copy ledger: '+field)

def build(package,version):
 specs=json.loads((package/'figure-specs.json').read_text())
 if not specs or len({s['id'] for s in specs})!=len(specs):raise ValueError('Nonempty unique figures required')
 for s in specs:validate(s);bind_values(s,package)
 out=package/'rounds'/version
 if out.exists():raise ValueError('Version exists; preserve immutable rounds')
 for d in ['charts','feed','checks']:(out/d).mkdir(parents=True,exist_ok=True)
 shutil.copytree(package/'assets',out/'assets')
 shutil.copytree(package/'evidence',out/'evidence')
 for name in ['posts.json','sources.json']:
  shutil.copyfile(package/name,out/name)
 (out/'figure-specs.json').write_text(json.dumps(specs,indent=2)+'\n')
 fontconf=out/'fontconfig.xml';fontconf.write_text(f'<?xml version="1.0"?><!DOCTYPE fontconfig SYSTEM "fonts.dtd"><fontconfig><include>/etc/fonts/fonts.conf</include><dir>{out}/assets/native</dir><cachedir>{package}/font-cache</cachedir></fontconfig>')
 os.environ['FONTCONFIG_FILE']=str(fontconf);env=dict(os.environ,GIO_USE_VFS='local');manifest={}
 for s in specs:
  validate(s);bind_values(s,package);svg=render(s,out/'assets');f=out/'charts'/f'{s["id"]}.svg';f.write_text(svg)
  f.with_suffix('.html').write_text(standalone(svg,out/'assets',s.get('theme','whiteout')))
  subprocess.run(['rsvg-convert','-o',str(f.with_suffix('.png')),str(f)],env=env,check=True)
  for w in [282,312]:subprocess.run(['rsvg-convert','-w',str(w),'-o',str(out/'feed'/f'{s["id"]}-{w}.png'),str(f)],env=env,check=True)
  for path in [f,f.with_suffix('.png'),f.with_suffix('.html')]:manifest[str(path.relative_to(out))]=hashlib.sha256(path.read_bytes()).hexdigest()
 subprocess.run([*(['magick','montage'] if shutil.which('magick') else ['montage']),*[str(out/'feed'/f'{s["id"]}-312.png') for s in specs],'+repage','-tile','3x','-geometry','+12+12','-background','#DDDDD8',str(out/'contact-sheet.png')],check=True)
 (out/'checks/renderer-version.txt').write_text(subprocess.check_output(['rsvg-convert','--version'],text=True))
 (out/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
 print(out)
if __name__=='__main__':
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('package',type=Path);p.add_argument('--version',required=True);a=p.parse_args();build(a.package.resolve(),a.version)
