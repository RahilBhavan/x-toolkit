# design-owner: client:Strategy because these scripts generate treasury-account infographic drafts.
#!/usr/bin/env python3
"""Freeze infographic + generator hashes and record real two-member council scores."""
import argparse,json,hashlib,shutil,subprocess,sys
from pathlib import Path
SKILL=Path(__file__).resolve().parents[2]

def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def skill_files():
 """Every file SKILL.md tells a drafter to use, plus the generator; an unlisted link fails closed."""
 import re
 linked=[]
 for rel in re.findall(r'(?<![\w/])((?:references|scripts)/[\w./-]+?\.(?:md|py|json))',(SKILL/'SKILL.md').read_text()):
  p=SKILL/rel
  if not p.is_file():raise ValueError('SKILL.md links a missing file: '+rel)
  linked.append(p)
 fixed=[SKILL/'SKILL.md',SKILL/'references/infographics.md',SKILL/'references/contract.md',SKILL/'references/infographic-copy.json',SKILL/'scripts/check_posts.py',SKILL/'scripts/check_drift.py',*sorted(Path(__file__).resolve().parent.glob('*.py'))]
 return list(dict.fromkeys(fixed+linked))
def producer_hashes(kind):
 base=Path(__file__).resolve().parent
 paths=[base/'check.py',base/'metrics.py',base/'drawing.py',SKILL.parent/'dataviz/scripts/check_palette.py',base/'layouts.py',base/'layout_rules.py'] if kind=='geometry' else [base/'audit.py',base/'build.py',base/'source_inputs.py',base/'derive.py',base/'copy_contract.py',SKILL/'references/infographic-copy.json',SKILL/'scripts/check_posts.py']
 return {str(p.resolve()):digest(p) for p in paths}
def require_receipts(r,version):
 specs=json.loads((r/'figure-specs.json').read_text());ids={s['id'] for s in specs}
 audit=json.loads((r/'checks/source-and-post-audit.json').read_text())
 if audit.get('producer_hashes')!=producer_hashes('audit'):raise ValueError('Audit receipt predates producing code')
 geometry=json.loads((r/'checks/geometry-and-type.json').read_text())
 if any(x.get('producer_hashes')!=producer_hashes('geometry') for x in geometry):raise ValueError('Geometry receipt predates producing code')
 semantic=json.loads((r/'checks/semantic.json').read_text())
 if audit['status']!='pass' or audit['specs_sha256']!=digest(r/'figure-specs.json') or audit['posts_sha256']!=digest(r/'posts.json') or audit['sources_sha256']!=digest(r/'sources.json'):raise ValueError('Fresh source/post audit required')
 for path,h in audit['dependencies'].items():
  if digest(r/path)!=h:raise ValueError('Source/post audit dependency changed: '+path)
 if semantic['status']!='pass' or semantic['specs_sha256']!=digest(r/'figure-specs.json') or semantic['valid_specs']!=len(specs) or not semantic['passed_boundary_cases']:raise ValueError('Fresh semantic receipt required')
 if semantic['skill_hashes']!={str(p.resolve()):digest(p) for p in skill_files()}:raise ValueError('Semantic receipt predates live skill')
 briefs=sorted((r/'checks').glob('*.brief.json'))
 if {json.loads(p.read_text())['id'] for p in briefs}!=ids:raise ValueError('Exact briefs required')
 for p in briefs:
  b=json.loads(p.read_text());s=next(s for s in specs if s['id']==b['id'])
  if b['alt']!=s['alt'] or b['title']!=' '.join(s['headline']) or b['sources']!=s['sources']:raise ValueError('Brief/spec mismatch')
 sys.path.insert(0,str(Path(__file__).resolve().parent));from briefs import feed_viewed
 stale=[json.loads(p.read_text())['id'] for p in briefs if json.loads(p.read_text()).get('feed_width_viewed')!=feed_viewed(r,json.loads(p.read_text())['id'])]
 if stale:raise ValueError('Brief feed-view flag differs from the recorded viewing receipt: '+', '.join(stale))
 checker=SKILL.parent/'present-data/scripts/check_figure.py'
 result=subprocess.run(['python3',str(checker),*[str(p) for p in briefs]],capture_output=True,text=True)
 if result.returncode or 'RESULT: PASS' not in result.stdout:raise ValueError('Fresh Present Data PASS required: '+result.stdout+result.stderr)
 if unaccepted_warnings(result.stdout):raise ValueError('Unaccepted Present Data warnings: '+'; '.join(unaccepted_warnings(result.stdout)))
 (r/'checks/present-data.txt').write_text(result.stdout)

def unaccepted_warnings(text):
 import re
 return re.findall(r'^\s*WARN: (.*)$',text,re.M)

def freeze(package,version):
 r=package/'rounds'/version
 if (r/'council/frozen.json').exists():raise ValueError('Already frozen')
 require_receipts(r,version)
 report=json.loads((r/'checks/geometry-and-type.json').read_text())
 expected={s['id'] for s in json.loads((r/'figure-specs.json').read_text())}
 sys.path.insert(0,str(Path(__file__).resolve().parent));from check import binding_errors
 stale={x['id']:binding_errors(r,x) for x in report}
 if any(stale.values()):raise ValueError('Exports differ from their geometry receipt: '+json.dumps({k:v for k,v in stale.items() if v}))
 if not expected or {x['id'] for x in report}!=expected or any(not x['font_pass'] or x['overflow'] or x['collisions'] or x['mark_contacts'] or x.get('layout_misses',['missing layout receipt']) or x['min_text_contrast']<4.5 or x['min_feed_text_px']<14 or x['png_sha256']!=digest(r/'charts'/f'{x["id"]}.png') for x in report):raise ValueError('Passing exact geometry/font/contrast receipts required before freeze')
 files=[*r.glob('charts/*'),*r.glob('feed/*.png'),r/'figure-specs.json',r/'posts.json',r/'sources.json',r/'contact-sheet.png',r/'fontconfig.xml',*r.glob('evidence/**/*'),*r.glob('checks/*'),*r.glob('assets/**/*'),*r.glob('assets/*')]
 skillfiles=skill_files()
 snapshots=[]
 for f in skillfiles:
  dst=r/'council/skill'/f.relative_to(SKILL);dst.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(f,dst);snapshots.append(dst)
 files+=list(map(Path,[*producer_hashes('geometry'),*producer_hashes('audit')]))+[SKILL.parent/'present-data/scripts/check_figure.py']
 files=list(dict.fromkeys(files))
 data={'version':version,'live_skill_files':{str(p.resolve()):digest(p) for p in skillfiles},'files':{str(p.resolve()):digest(p) for p in files+snapshots if p.is_file()},'reviewers':['claude','sol'],'criteria':'All six static infographic artifacts and the generation skill independently score10, with no unresolved material findings. No human-outcome or release claim.'}
 p=r/'council';p.mkdir(exist_ok=True);out=p/'frozen.json'
 if out.exists():raise ValueError('Already frozen')
 out.write_text(json.dumps(data,indent=2)+'\n');print(out)

def record(package,version,reviewfile):
 r=package/'rounds'/version;frozen=json.loads((r/'council/frozen.json').read_text())
 for path,h in {**frozen['files'],**frozen['live_skill_files']}.items():
  if digest(Path(path))!=h:raise ValueError('Reviewed artifact or skill changed: '+path)
 review=json.loads(reviewfile.read_text());who=review['reviewer']
 if review.get('frozen_sha256')!=digest(r/'council/frozen.json'):raise ValueError('Review not bound to this exact manifest')
 if who not in frozen['reviewers']:raise ValueError('Unexpected reviewer')
 ids={s['id'] for s in json.loads((r/'figure-specs.json').read_text())}
 if set(review['cards'])!=ids:raise ValueError('Every card needs an explicit review')
 for x in [review['skill'],*review['cards'].values()]:
  if type(x.get('score')) not in [int,float] or not 1<=x['score']<=10 or not isinstance(x.get('findings'),list):raise ValueError('Explicit score and findings required')
 p=r/'council'/f'{who}.json'
 if p.exists():raise ValueError('Preserve original reviews')
 p.write_text(json.dumps(review,indent=2)+'\n');print(p)

def status(package,version):
 r=package/'rounds'/version;reviews=[];frozen=json.loads((r/'council/frozen.json').read_text());bound=digest(r/'council/frozen.json')
 ids={s['id'] for s in json.loads((r/'figure-specs.json').read_text())}
 for who in ['claude','sol']:
  p=r/'council'/f'{who}.json'
  if not p.exists():continue
  v=json.loads(p.read_text())
  # Status applies the same binding rules as record: right reviewer, this manifest, every card scored.
  if v.get('reviewer')!=who or who not in frozen.get('reviewers',[]) or v.get('frozen_sha256')!=bound or set(v.get('cards',{}))!=ids:continue
  if not all(type(x.get('score')) in [int,float] and 1<=x['score']<=10 and isinstance(x.get('findings'),list) for x in [v.get('skill',{}),*v['cards'].values()]):continue
  reviews.append(v)
 changed=[path for path,h in frozen['files'].items() if not Path(path).is_file() or digest(Path(path))!=h]
 live_changed=[path for path,h in frozen.get('live_skill_files',{}).items() if not Path(path).is_file() or digest(Path(path))!=h]
 achieved=not changed and not live_changed and len(reviews)==2 and all(not v.get('global_findings',[]) and ('overall' not in v or v['overall']==10) for v in reviews) and all(x['score']==10 and not x['findings'] for v in reviews for x in [v['skill'],*v['cards'].values()])
 result={'version':version,'target_achieved':achieved,'invalidated':changed+live_changed,'members':{v['reviewer']:{'skill':v['skill']['score'],'cards':{k:x['score'] for k,x in v['cards'].items()}} for v in reviews},'release_approval':False,'human_reader_test':False}
 (r/'council/status.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result,indent=2))
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('action',choices=['freeze','record','status']);p.add_argument('package',type=Path);p.add_argument('--version',required=True);p.add_argument('--review',type=Path);a=p.parse_args()
 if a.action=='freeze':freeze(a.package.resolve(),a.version)
 elif a.action=='record':record(a.package.resolve(),a.version,a.review)
 else:status(a.package.resolve(),a.version)
