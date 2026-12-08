# design-owner: client:Strategy because this audits its treasury visual packages.
"""Check post/spec/claim alignment and archived source lineage, not source truth."""
import argparse,json,hashlib,contextlib,io,importlib.util
from pathlib import Path
from build import validate,bind_values
from source_inputs import check_extractions
from copy_contract import check_post

def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def alignment(specs,posts,version):
 if {s['id'] for s in specs}!={p['id'] for p in posts}:raise ValueError('Post/spec IDs differ')
 by={s['id']:s for s in specs}
 for p in posts:
  s=by[p['id']]
  if p['alt']!=s['alt'] or p['image']!=f'rounds/{version}/charts/{s["id"]}.png':raise ValueError('Post image/alt differs from spec')
  if {x['url'] for x in p['sources']}!={x['url'] for x in s['sources']}:raise ValueError('Post/spec source set differs')
  expected=' '.join([*p['copy'],p['source_reply'],p['alt']])
  if len(p['claims'])!=1 or p['claims'][0].get('type')!='source-bound-analysis' or p['claims'][0]['text']!=expected:raise ValueError('Analysis claim is stale or misrepresented as issuer quotation')
  if not p.get('release_holds') or not all(isinstance(x,str) and x.strip() for x in p['release_holds']) or not p.get('qualifiers'):raise ValueError(p['id']+': release holds and visible qualifiers required for every infographic post')
  c=p['claims'][0]
  if c['value']!=s['data'] or c['as_of']!=s['observation_as_of'] or c['fact_ledger']!=s['fact_bindings'] or not c.get('derivation'):raise ValueError('Claim ledger/derivation differs')

def audit(package,version):
 specs=json.loads((package/'figure-specs.json').read_text());posts=json.loads((package/'posts.json').read_text());sources=json.loads((package/'sources.json').read_text());by={s['id']:s for s in sources}
 alignment(specs,posts,version);hashed={};extractions=check_extractions(package)
 for s in specs:
  validate(s);bind_values(s,package);check_post(s,next(p for p in posts if p['id']==s['id']),package)
 for p in posts:
  c=p['claims'][0];expected={x['id'] for x in sources if x['url'] in {r['url'] for r in p['sources']}}
  if set(c['input_source_ids'])!=expected or {e['source_id'] for e in c['source_evidence']}!=expected:raise ValueError('Claim missing source evidence')
  for e in c['source_evidence']:
   src=by[e['source_id']];path=(package/e['cached_path']).resolve()
   if not path.is_relative_to(package.resolve()) or e['cached_path']!=src['cached_path'] or e['sha256']!=src['sha256'] or sha(path)!=e['sha256']:raise ValueError('Claim/source archive mismatch')
   hashed[e['cached_path']]=e['sha256']
  spec=next(s for s in specs if s['id']==p['id'])
  if spec['relationship']=='cash-use':
   record=json.loads((package/'evidence/cash-use-record.json').read_text())
   if c.get('reported_evidence',{}).get('quote')!=record['source_quote'] or by[c['reported_evidence']['source_id']]['url']!=record['source_url']:raise ValueError('Cash-use post evidence differs from the typed cash-use record')
  if 'reported_evidence' in c:
   e=c['reported_evidence'];src=by[e['source_id']];text=(package/src['cached_path']).read_text()
   # Cash is a direct statement inside the saved original HTML; strip tags for quotation comparison.
   import re,html
   normalized=' '.join(html.unescape(re.sub('<[^>]+>',' ',text)).split())
   if e['quote'] not in normalized:raise ValueError('Direct reported statement not found in its named source')
 checker=Path(__file__).resolve().parents[1]/'check_posts.py';modspec=importlib.util.spec_from_file_location('treasury_post_check',checker);mod=importlib.util.module_from_spec(modspec);modspec.loader.exec_module(mod)
 with contextlib.redirect_stdout(io.StringIO()) as out:ok=mod.check(package/'posts.json')
 if not ok:raise ValueError(out.getvalue())
 dependencies={str(p.relative_to(package)):sha(p) for p in (package/'evidence').rglob('*') if p.is_file()}
 producer_paths=[Path(__file__).resolve(),Path(__file__).with_name('build.py').resolve(),Path(__file__).with_name('source_inputs.py').resolve(),Path(__file__).with_name('derive.py').resolve(),Path(__file__).with_name('copy_contract.py').resolve(),Path(__file__).resolve().parents[2]/'references/infographic-copy.json',checker]
 return {'producer_hashes':{str(p.resolve()):sha(p) for p in producer_paths},'checked_extractions':extractions,'dependencies':dependencies,'status':'pass','specs_sha256':sha(package/'figure-specs.json'),'posts_sha256':sha(package/'posts.json'),'sources_sha256':sha(package/'sources.json'),'archived_sources':len(hashed),'source_hashes':hashed,'post_check':out.getvalue().strip(),'limit':'Coverage annotations and hashes establish completeness and fidelity, not the truth of extracted source interpretations.'}
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('package',type=Path);p.add_argument('--version',required=True);a=p.parse_args();r=a.package.resolve()/'rounds'/a.version;result=audit(r,a.version);(r/'checks/source-and-post-audit.json').write_text(json.dumps(result,indent=2)+'\n');print(result['post_check'])
