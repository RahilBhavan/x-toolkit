# design-owner: client:Strategy because this supports its treasury visual checks.
"""Exercise real admission and stale-review behavior on isolated synthetic fixtures."""
import copy,json,tempfile,hashlib,contextlib,io,os,xml.etree.ElementTree as E
from pathlib import Path
from build import validate,bind_values
from council_state import status,skill_files,require_receipts

def run(package,scratch,version,fixtures=None,fixture_version=None):
 # Admit every card of the target package; run the boundary suite on the reviewed reference packet's six cards.
 target_specs=json.loads((package/'figure-specs.json').read_text());target_sha=hashlib.sha256((package/'figure-specs.json').read_bytes()).hexdigest()
 for s in target_specs:validate(s);bind_values(s,package)
 tpkg,tver=package,version # receipt-freshness and export cases need this run's fresh outputs
 tc01=next((s for s in json.loads((package/'figure-specs.json').read_text()) if s['id']=='C01'),None)
 if fixtures:package,version=fixtures,fixture_version
 specs=json.loads((package/'figure-specs.json').read_text());by={s['id']:s for s in specs};passed=[]
 for s in specs:validate(s);bind_values(s,package)
 def refuses(name,pid,mutate,bind=False):
  s=copy.deepcopy(by[pid]);mutate(s)
  try:
   if bind:bind_values(s,package)
   else:validate(s)
  except (ValueError,KeyError):passed.append(name);return
  raise AssertionError('Bad input accepted: '+name)
 refuses('uncited zero-activity interval','C02',lambda s:s.update(sources=[r for r in s['sources'] if r['as_of']!='2026-09-13']),True)
 refuses('visible window inconsistent with coverage','C02',lambda s:s.update(source_line='1 Jan–18 Oct 2026 · SEC 8-Ks'),True)
 refuses('inconsistent per-share factor','C03',lambda s:s['data'].update(reported_factor=1.9))
 refuses('negative timing observation','C02',lambda s:(s['data']['values'].__setitem__(0,-50),s['data']['values'].__setitem__(1,s['data']['values'][1]+473.8)))
 refuses('negative concentration segment','C01',lambda s:(s['data']['segments'].__setitem__(0,-1),s['data']['segments'].__setitem__(1,s['data']['segments'][1]+34165)))
 refuses('third purpose line in first lane','WEB06',lambda s:s['data']['lanes'][0]['purpose'].append('extra'))
 refuses('part beyond whole','C01',lambda s:s['data'].update(part=s['data']['whole']+1))
 refuses('unbalanced cash','C04',lambda s:s['data'].update(closing=0))
 refuses('nonfinite cash','C04',lambda s:s['data'].update(used=float('nan')))
 refuses('unsupported contraction','C03',lambda s:s['data'].update(numerator_factor=.9))
 refuses('reversed interval','C06',lambda s:s['data'].update(purchase=[95000,63000]))
 refuses('wrong highlighted total','C02',lambda s:s.update(highlight_indices=[0]))
 refuses('misleading primary hostname','C01',lambda s:s['sources'][0].update(url='https://sec.gov.evil.example/filing'))
 refuses('unbound changed value','C01',lambda s:s['data'].update(part=s['data']['part']-1),True)
 refuses('unbound changed wording','C04',lambda s:s.update(use_label='Other security repurchases'),True)
 refuses('unchanged reserve claim with changed reserve','C04',lambda s:s['data'].update(reserve_close_b=3))
 refuses('missing relied-on document','C04',lambda s:s.update(source_line='2026 SEC 8-K'),False)
 refuses('missing wording binding','C04',lambda s:(s.update(use_label='STRF repurchases'),s['text_bindings'].pop('use_label')),True)
 refuses('third purpose lane','WEB06',lambda s:s['data']['lanes'].append(copy.deepcopy(s['data']['lanes'][0])))
 refuses('unrenderable purpose overflow','WEB06',lambda s:s['data']['lanes'][0]['purpose'].extend(['extra','more']))
 refuses('invalid timing index','C02',lambda s:s.update(tick_indices=[99]))
 refuses('result basis omits printed precision','C03',lambda s:s['text_bindings']['result_label'].update(basis='Reported BPS factor minus one, signed one-place formatting'))
 refuses('axis omits a highlighted headline month','C02',lambda s:s.update(tick_indices=[0,3,6,9]))
 refuses('printed factors cannot reproduce printed result','C03',lambda s:s.update(result_label='BTC per share: {growth:+.1f}%'))
 refuses('unsafe output id','C01',lambda s:s.update(id='../outside'))
 # Positive layout controls: values beyond the old fixed slots/scale remain visible.
 from layouts import timing,ratio
 from metrics import measure
 os.environ['FONTCONFIG_FILE']=str(package/'rounds'/version/'fontconfig.xml')
 s=copy.deepcopy(by['C02']);svg=E.fromstring('<svg>'+timing(s)+'</svg>')
 zero_runs=sum(1 for i,v in enumerate(s['data']['values']) if v==0 and (i==0 or s['data']['values'][i-1]!=0) and i+1<len(s['data']['values']) and s['data']['values'][i+1]==0)
 assert sum(e.tag=='rect' for e in svg)+sum(e.tag=='line' for e in svg)==len(s['data']['values'])+3+3*zero_runs;passed.append('every timing slot rendered, plus one three-stroke total bracket and one bracket per labelled empty run')
 s=copy.deepcopy(by['C03']);s['data']['numerator_factor']=3.2;s['data']['denominator_factor']=2.6;s['data']['reported_factor']=3.2/2.6;s['headline']=['BTC per share rose ~23%','as BTC outgrew shares.'];s['text_bindings']['headline']['value']=['BTC per share rose ~23%','as BTC outgrew shares.'];validate(s)
 svg=E.fromstring('<svg>'+ratio(s)+'</svg>')
 for e in svg.iter('text'):
  x,y,w,h=json.loads(e.attrib['data-ink']);assert x>=48 and x+w<=1032
 passed.append('growth above two factors fits measured domain')
 s=copy.deepcopy(by['C03']);s['data'].update(numerator_factor=1.3,denominator_factor=1.4,reported_factor=1.3/1.4);s['headline']=['BTC per share fell ~7%','as shares outgrew BTC.'];s['text_bindings']['headline']['value']=['BTC per share fell ~7%','as shares outgrew BTC.'];validate(s)
 assert '+-' not in ratio(s) and '+−' not in ratio(s) and 'BTC per share:' not in ratio(s);passed.append('negative per-share result stated once, in the headline, with no doubled sign')
 s['headline']=['BTC per share fell ~4%','as shares outgrew BTC.'];s['text_bindings']['headline']['value']=['BTC per share fell ~4%','as shares outgrew BTC.']
 try:validate(s);raise AssertionError('headline with the wrong per-share result accepted')
 except ValueError as e:assert 'headline must state' in str(e)
 passed.append('ratio headline must carry the per-share result at printed precision')
 from audit import alignment
 posts=json.loads((package/'posts.json').read_text())
 bad=copy.deepcopy(posts);bad[0]['alt']='stale alt'
 try:alignment(specs,bad,version)
 except ValueError:passed.append('stale post alt refused')
 else:raise AssertionError('Stale alt accepted')
 s=copy.deepcopy(by['C02']);s['data']['values'][0]=3.4;s['data']['whole']=sum(s['data']['values']);validate(s)
 tiny=E.fromstring('<svg>'+timing(s)+'</svg>');assert any(e.text=='>0' for e in tiny.iter('text'));passed.append('tiny positive period explicitly distinguished from zero')
 for name,mutate in [('stale claim wording',lambda p:p['claims'][0].update(text='Old claim wording')),('stale claim value',lambda p:p['claims'][0].update(value={'wrong':1}))]:
  bad=copy.deepcopy(posts);mutate(bad[0])
  try:alignment(specs,bad,version)
  except ValueError:passed.append(name+' refused')
  else:raise AssertionError(name+' accepted')
 from briefs import check_reason_reuse,rationale
 s=copy.deepcopy(by['C02']);s['period_labels']=['P'+str(i) for i in range(len(s['data']['values']))];s['highlight_indices']=[0]
 reason=rationale(s);assert 'P0' in reason and 'P3' in reason and 'April' not in reason and 'March' not in reason;passed.append('brief finding follows incoming periods and actual peak')
 try:check_reason_reuse([{'relationship':k,'warn_reasons':{'point':'same inappropriate waiver'}} for k in ['purposes','ratio']])
 except ValueError:passed.append('cross-relationship waiver copying refused')
 else:raise AssertionError('Copied cross-relationship waiver accepted')
 from copy_contract import check_spec,check_post,render
 from derive import expected,assert_derived
 for pid,mutate in [('C01',lambda s:s['data'].update(k=4)),('C02',lambda s:s.update(highlight_indices=[3,4],tick_indices=[0,3,4,9]))]:
  s=copy.deepcopy(by[pid]);mutate(s);s['data']=expected(s,package);validate(s);assert_derived(s,package)
  try:check_spec(s,package)
  except ValueError as e:assert 'wording is stale' in str(e);passed.append(pid+' stale count/period headline refused despite correct changed data')
  else:raise AssertionError('Stale semantic headline accepted')
  proposal=render(s,package);s.update(proposal['spec']);check_spec(s,package);passed.append(pid+' refreshed semantic profile matches changed data')
 bad=copy.deepcopy(next(p for p in posts if p['id']=='C02'));bad['copy'][0]=bad['copy'][0].replace('93%','90%')
 try:check_post(by['C02'],bad,package)
 except ValueError as e:assert 'post wording is stale' in str(e);passed.append('stale tweet percentage refused')
 else:raise AssertionError('Stale tweet percentage accepted')
 from source_inputs import check_extractions
 changed=json.loads((package/'evidence/analysis.json').read_text());next(r for r in changed['holdings'] if r['avg_purchase_price_usd']==95284)['avg_purchase_price_usd']=95248
 try:check_extractions(package,changed)
 except ValueError:passed.append('single transcribed price digit refused by named archive')
 else:raise AssertionError('Transcribed digit accepted')
 changed=json.loads((package/'evidence/analysis.json').read_text());changed['holdings'][0]['btc_purchased']=0;changed['holdings'][0]['purchase_usd']='0';changed['holdings'][0]['avg_purchase_price_usd']=0
 try:check_extractions(package,changed)
 except ValueError:passed.append('false zero-purchase row refused by named period table')
 else:raise AssertionError('False zero extraction accepted')
 # v21: period scope, filing labels, period length and rounding are derived, never assumed.
 import copy_contract as cc
 from datetime import date
 s=copy.deepcopy(by['C01']);s['source_coverage']['window']=['2026-03-02','2026-10-25'];s['data']=expected(s,package);r=render(s,package)
 assert 'from Mar 2 through Oct 25, 2026' in r['post']['copy'][0] and 'in 2026 through' not in r['post']['copy'][0];passed.append('non-January window renders its own scope, not a year-to-date claim')
 s=copy.deepcopy(by['C06']);s['source_coverage']['window']=['2025-12-29','2026-10-25'];c=cc.context(s,package)
 assert c['scope_year_adj']=='' and c['scope_through']=='from Dec 29, 2025 through Oct 25, 2026';passed.append('cross-year window names both years')
 for name,window in [('start',['2026-01-02','2026-10-25']),('end',['2026-01-01','2026-10-24'])]:
  for pid in ['C01','C06']:
   s=copy.deepcopy(by[pid]);s['source_coverage']['window']=window
   try:expected(s,package)
   except ValueError as e:assert 'cuts reporting period' in str(e)
   else:raise AssertionError('Window cutting a reporting period accepted')
  passed.append('window cutting a reporting period at the '+name+' refused')
 assert render(by['C02'],package)['spec']['period_labels']==by['C02']['period_labels'];passed.append('timing period labels derive from monthly aggregation keys')
 for name,mutate in [('10-K label for a June window',lambda s:s.update(source_tokens=['10-K'])),('10-Q label without a cited 10-Q archive for the window end',lambda s:s.update(sources=[x for x in s['sources'] if x['as_of']!=s['observation_as_of']]))]:
  s=copy.deepcopy(by['C03']);mutate(s)
  try:cc.filing_labels(s,date.fromisoformat(s['metric_window'][1]),package)
  except ValueError:passed.append(name+' refused')
  else:raise AssertionError(name+' accepted')
 assert cc.filing_labels(by['C03'],date(2026,6,30),package)['quarter_label']=='Q2 2026 Form 10-Q';passed.append('quarter label comes from the cited archive document type')
 alt=render(by['C03'],package)['post']['alt'];d3=by['C03']['data']
 assert f"about {100*(round(d3['numerator_factor'],2)/round(d3['denominator_factor'],2)-1):.0f}%" in alt and f"{d3['numerator_factor']:.2f}" in alt;passed.append('ratio alt result reproduces from its printed factors')
 spec4=render(by['C04'],package)['spec']
 assert spec4['reserve_label'].endswith('at both dates') and 'unchanged' not in spec4['reserve_label'] and spec4['closing_label'].startswith('USD Cash');passed.append('equal rounded reserves say at both dates; remainder keeps the USD Cash term')
 s=copy.deepcopy(by['C06']);s['data']['holding']=[75990,76400];saved=cc.expected;cc.expected=lambda s,p:None
 try:c=cc.context(s,package)
 finally:cc.expected=saved
 assert (c['holding_lo_1'],c['holding_hi_1'])==('76.0','76.4') and 'Reported period ends' in render(by['C06'],package)['post']['source_reply'];passed.append('all-holdings wording states printed endpoints at reported period ends, never a rounded centre')
 s=copy.deepcopy(by['C02']);s['highlight_indices']=[2,4]
 try:timing(s)
 except ValueError:passed.append('noncontiguous highlighted bracket refused')
 else:raise AssertionError('Noncontiguous bracket accepted')
 bad=copy.deepcopy(posts);bad[-1].pop('release_holds',None)
 try:alignment(specs,bad,version)
 except ValueError:passed.append('infographic post without release holds refused')
 else:raise AssertionError('Unheld post accepted')
 # Stale-export refusal: a vector edited after rendering cannot enter a checked bundle (unchanged control passes).
 import shutil,check as geometry
 scratch.mkdir(parents=True,exist_ok=True)
 with tempfile.TemporaryDirectory(dir=scratch,prefix='stale-export-') as temp:
  src=tpkg/'rounds'/tver;f=Path(temp)/'rounds'/'stale'
  for d in ['charts','feed','checks']:(f/d).mkdir(parents=True)
  shutil.copytree(src/'assets',f/'assets');shutil.copyfile(src/'fontconfig.xml',f/'fontconfig.xml');(f/'figure-specs.json').write_text(json.dumps([tc01 or by['C01']]))
  for ext in ['svg','png','html']:shutil.copyfile(src/'charts'/f'C01.{ext}',f/'charts'/f'C01.{ext}')
  for w in [282,312]:shutil.copyfile(src/'feed'/f'C01-{w}.png',f/'feed'/f'C01-{w}.png')
  with contextlib.redirect_stdout(io.StringIO()):assert geometry.check(Path(temp),'stale')
  report=json.loads((f/'checks/geometry-and-type.json').read_text())[0];assert not geometry.binding_errors(f,report);passed.append('unchanged export bundle regenerates byte-identically')
  import re
  svgpath=f/'charts/C01.svg';svgpath.write_text(re.sub(r'\d+\.\d%','99.5%',svgpath.read_text(),count=1))
  svgpath.write_text((src/'charts/C01.svg').read_text())
  for name,target,source in [('check PDF replaced after receipt',f/'checks/C01.pdf',src/'checks/C02.pdf'),('native font changed after receipt',f/'assets/native/Inter-Regular.ttf',None)]:
   saved=target.read_bytes();target.write_bytes(source.read_bytes() if source else saved+b'\0')
   assert geometry.binding_errors(f,report);passed.append(name+' refused at freeze');target.write_bytes(saved)
  import re
  svgpath.write_text(re.sub(r'\d+\.\d%','99.5%',svgpath.read_text(),count=1))
  assert geometry.binding_errors(f,report);passed.append('svg edited after its geometry receipt refused at freeze')
  with contextlib.redirect_stdout(io.StringIO()):assert not geometry.check(Path(temp),'stale')
  assert any('svg' in m for m in json.loads((f/'checks/geometry-and-type.json').read_text())[0]['export_mismatch']);passed.append('fresh check refuses svg that no longer matches its spec and png')
 # v24: later evidence, footer period, axis initials, PDF/asset binding, feed-view receipt, unaccepted warnings.
 s=copy.deepcopy(by['C03']);r3=render(s,package)
 assert r3['spec']['notes'][1].startswith('Before later share sales') and 'not current data' in r3['post']['source_reply'];passed.append('ratio with later share sales in the package discloses them on card and reply')
 s['notes']=['Debt and preferred not deducted','Not a return']
 try:check_spec(s,package)
 except ValueError:passed.append('ratio card omitting later share sales refused')
 else:raise AssertionError('Non-current ratio without disclosure accepted')
 assert render(by['C04'],package)['spec']['source_line'].startswith('19–25 Oct 2026');passed.append('cash footer shows the filed use period')
 from collections import Counter
 axis_texts=[e for e in E.fromstring('<svg>'+timing(copy.deepcopy(by['C02']))+'</svg>').iter('text')]
 axis_y=Counter(e.attrib['y'] for e in axis_texts).most_common(1)[0][0] # the tick row is the most populated text row, wherever the layout puts it
 ticks=[e.text for e in axis_texts if e.attrib['y']==axis_y]
 assert len(ticks)==len(by['C02']['data']['values']) and all(len(x)==1 for x in ticks);passed.append('crowded month axis labels every period with initials')
 from layout_rules import card as layout_card,set_misses
 T=lambda text,y0,y1,x0=64,x1=600,size=54,fill='#555550':{'text':text,'box':[x0,y0,x1,y1],'font_size':size,'fill':fill}
 good=[T('Headline one',130,190,size=78,fill='#111111'),T('Chart label',600,650,fill='#111111'),T('A note',700,740),T('1 Jan 2026 · SEC 8-Ks',975,1014)]
 assert layout_card(good,{'A note'})[1]==[];passed.append('layout rules accept a well-spaced card')
 for name,cards in [('footer near the bottom edge',good[:3]+[T('1 Jan 2026 · SEC 8-Ks',990,1040)]),('note crowding the footer',good[:2]+[T('A note',700,955),good[3]]),('notes merged with chart labels',[good[0],T('Chart label',600,690,fill='#111111')]+good[2:]),('side-by-side text running together',good+[T('Right column text',600,650,x0=620,x1=900,fill='#111111')])]:
  assert layout_card(cards,{'A note'})[1],name;passed.append('layout rules refuse '+name)
 assert set_misses({'A':{'headline_px':78},'B':{'headline_px':72}});passed.append('layout rules refuse a set whose headline sizes differ')
 from drawing import render as render_svg,THEMES # copy_contract's render is used below
 for theme in THEMES:
  v=copy.deepcopy(by['C01']);v['theme']=theme;svg=render_svg(v,tpkg/'rounds'/tver/'assets') # this run's assets carry every theme's wordmark
  assert f'fill="{THEMES[theme]["BG"]}"' in svg and THEMES[theme]['LOGO'] and 'stroke="'+THEMES[theme]['ACC_STROKE']+'"' in svg and (THEMES[theme]['ACC_STROKE']!=THEMES[theme]['ACC'])
 passed.append('every theme renders its own field, wordmark and a visible separator between same-colour segments')
 try:
  v=copy.deepcopy(by['C01']);v['theme']='neon';validate(v);raise AssertionError('unknown theme accepted')
 except ValueError as e:assert 'theme' in str(e)
 passed.append('unknown theme refused')
 from briefs import feed_viewed
 from council_state import unaccepted_warnings
 assert unaccepted_warnings('C01: PASS\n  WARN: x\n  WARN*: y') == ['x'] and not unaccepted_warnings('  WARN*: y');passed.append('unaccepted Present Data warning detected for freeze refusal')
 with tempfile.TemporaryDirectory(dir=scratch,prefix='feedview-') as temp:
  fr=Path(temp);(fr/'feed').mkdir();(fr/'checks').mkdir();shutil.copyfile(package/'rounds'/version/'feed/C01-282.png',fr/'feed/C01-282.png')
  assert not feed_viewed(fr,'C01')
  (fr/'checks/feed-view.json').write_text(json.dumps({'viewed':{'C01':hashlib.sha256((fr/'feed/C01-282.png').read_bytes()).hexdigest()}}));assert feed_viewed(fr,'C01')
  (fr/'feed/C01-282.png').write_bytes(b'changed');assert not feed_viewed(fr,'C01');passed.append('feed viewing is bound to the exact recorded feed bytes')
 bad=copy.deepcopy(next(p for p in posts if p['id']=='C01'));bad['source_reply']='x'*281
 import importlib.util
 spec_=importlib.util.spec_from_file_location('tpc',Path(__file__).resolve().parents[1]/'check_posts.py');tpc=importlib.util.module_from_spec(spec_);spec_.loader.exec_module(tpc)
 with tempfile.TemporaryDirectory(dir=scratch,prefix='reply-') as temp:
  (Path(temp)/'posts.json').write_text(json.dumps([bad]))
  with contextlib.redirect_stdout(io.StringIO()):assert not tpc.check(Path(temp)/'posts.json')
 passed.append('source reply over 280 characters refused')
 from council_state import producer_hashes
 assert producer_hashes('geometry') and producer_hashes('audit');passed.append('geometry and audit enumerate producing-code dependencies')
 scratch.mkdir(parents=True,exist_ok=True)
 with tempfile.TemporaryDirectory(dir=scratch,prefix='fixture-') as temp:
  p=Path(temp);missing=p/'missing';(missing/'checks').mkdir(parents=True)
  import shutil
  shutil.copyfile(tpkg/'rounds'/tver/'figure-specs.json',missing/'figure-specs.json');shutil.copyfile(tpkg/'rounds'/tver/'checks/source-and-post-audit.json',missing/'checks/source-and-post-audit.json');shutil.copyfile(tpkg/'rounds'/tver/'checks/geometry-and-type.json',missing/'checks/geometry-and-type.json')
  try:require_receipts(missing,'fixture')
  except FileNotFoundError as e:
   assert Path(e.filename).name=='semantic.json';passed.append('freeze without semantic receipt refused')
  else:raise AssertionError('Missing semantic receipt accepted')
  gpath=missing/'checks/geometry-and-type.json';original=gpath.read_text();g=json.loads(original);g[0]['producer_hashes'][next(iter(g[0]['producer_hashes']))]='0'*64;gpath.write_text(json.dumps(g))
  try:require_receipts(missing,'fixture')
  except ValueError as e:assert 'Geometry receipt predates' in str(e);passed.append('geometry receipt for different code refused')
  else:raise AssertionError('Stale geometry producer accepted')
  gpath.write_text(original);apath=missing/'checks/source-and-post-audit.json';a=json.loads(apath.read_text());a['producer_hashes'][next(iter(a['producer_hashes']))]='0'*64;apath.write_text(json.dumps(a))
  try:require_receipts(missing,'fixture')
  except ValueError as e:assert 'Audit receipt predates' in str(e);passed.append('audit receipt for different code refused')
  else:raise AssertionError('Stale audit producer accepted')
  # Exercise the real mutual-edit and dropped-row admission gaps on isolated source copies.
  sourcecopy=p/'source-copy';sourcecopy.mkdir();shutil.copytree(package/'evidence',sourcecopy/'evidence');shutil.copyfile(package/'sources.json',sourcecopy/'sources.json')
  s=copy.deepcopy(by['C02']);s['data']['values'][3]+=540;s['data']['whole']+=540;s['data']['part']+=540
  ledgerpath=sourcecopy/'evidence/facts.json';ledger=json.loads(ledgerpath.read_text())
  for field in s['data']:ledger['C02'][field]['value']=s['data'][field]
  ledgerpath.write_text(json.dumps(ledger));s['fact_bindings']['sha256']=hashlib.sha256(ledgerpath.read_bytes()).hexdigest();validate(s)
  try:bind_values(s,sourcecopy)
  except ValueError as e:assert 'recomputed source inputs' in str(e);passed.append('mutually edited ledger and spec refused by source derivation')
  else:raise AssertionError('Mutual ledger/spec edit accepted')
  import csv
  csvpath=sourcecopy/'evidence/atm-inputs.csv';rows=list(csv.DictReader(csvpath.open()));removed=next(r for r in rows if r['security']=='STRC' and r['period_end']=='2026-04-05');rows.remove(removed)
  with csvpath.open('w') as out:
   writer=csv.DictWriter(out,fieldnames=list(rows[0]));writer.writeheader();writer.writerows(rows)
  changed=json.loads((sourcecopy/'evidence/analysis.json').read_text());changed['monthly_atm_m']['2026-04']['STRC']-=float(removed['net_proceeds_m'])
  try:check_extractions(sourcecopy,changed)
  except ValueError as e:assert 'ATM CSV omits' in str(e);passed.append('dropped ATM week and matching monthly edit refused')
  else:raise AssertionError('Dropped source row accepted')
  # Cash-use record: archived sentence, amount and security; the reviewed STRF swap and a period-length change.
  shutil.copyfile(package/'evidence/atm-inputs.csv',csvpath) # undo the dropped-row fixture so only the cash record differs
  recpath=sourcecopy/'evidence/cash-use-record.json';original=recpath.read_text()
  for name,mutate in [('cash-use security swap with matching quote',lambda r:r.update(security='STRF',source_quote=r['source_quote'].replace('STRC','STRF'))),('cash-use amount drift',lambda r:r.update(amount=204.8))]:
   rec=json.loads(original);mutate(rec);recpath.write_text(json.dumps(rec))
   try:check_extractions(sourcecopy)
   except ValueError as e:assert 'Cash-use' in str(e);passed.append(name+' refused by archived 8-K sentence')
   else:raise AssertionError(name+' accepted')
  rec=json.loads(original);rec['observed_period'][0]='2026-10-12';recpath.write_text(json.dumps(rec))
  try:render(by['C04'],sourcecopy)
  except ValueError:passed.append('cash use period not starting the day after its opening balance refused')
  else:raise AssertionError('Misaligned cash use period accepted')
  recpath.write_text(original)
  qpath=sourcecopy/'evidence/definition-quotes.json';qoriginal=qpath.read_text();q=json.loads(qoriginal);q[0]['quote']=q[0]['quote'].replace('acquiring bitcoin','acquiring gold');qpath.write_text(json.dumps(q))
  try:check_extractions(sourcecopy)
  except ValueError as e:assert 'Definition quote' in str(e);passed.append('altered 8-K definition quote refused by archive')
  else:raise AssertionError('Altered definition quote accepted')
  qpath.write_text(qoriginal)
  for name,mutate in [('missing monthly key',lambda a:a['monthly_atm_m'].pop('2026-04')),('missing holdings row',lambda a:a['holdings'].pop(10))]:
   changed=json.loads((package/'evidence/analysis.json').read_text());mutate(changed)
   try:check_extractions(package,changed)
   except ValueError:passed.append(name+' refused')
   else:raise AssertionError(name+' accepted')
  r=p/'rounds'/'fixture';(r/'council').mkdir(parents=True);target=r/'synthetic.txt';target.write_text('synthetic artifact only')
  (r/'figure-specs.json').write_text(json.dumps([{'id':'C01'},{'id':'C02'}]))
  frozen={'files':{str(target):hashlib.sha256(target.read_bytes()).hexdigest()},'live_skill_files':{},'reviewers':['claude','sol']}
  (r/'council/frozen.json').write_text(json.dumps(frozen));bound=hashlib.sha256((r/'council/frozen.json').read_bytes()).hexdigest()
  def review(who,**over):
   v={'reviewer':who,'frozen_sha256':bound,'synthetic_test_fixture':True,'cards':{c:{'score':10,'findings':[]} for c in ['C01','C02']},'skill':{'score':10,'findings':[]}};v.update(over);(r/'council'/f'{who}.json').write_text(json.dumps(v))
  def achieved():
   with contextlib.redirect_stdout(io.StringIO()):status(p,'fixture')
   return json.loads((r/'council/status.json').read_text())['target_achieved']
  for name,over in [('wrong reviewer name',{'reviewer':'gemini'}),('review bound to another manifest',{'frozen_sha256':'0'*64}),('review missing a card',{'cards':{'C01':{'score':10,'findings':[]}}})]:
   review('claude');review('sol',**over)
   assert not achieved();passed.append('status ignores '+name)
  review('claude');review('sol')
  assert achieved()
  target.write_text('changed synthetic artifact')
  with contextlib.redirect_stdout(io.StringIO()):status(p,'fixture')
  assert not json.loads((r/'council/status.json').read_text())['target_achieved'];passed.append('post-review edits invalidate target')
 return {'status':'pass','fixture_package':str(package),'fixture_version':version,'specs_sha256':target_sha,'skill_hashes':{str(p.resolve()):hashlib.sha256(p.read_bytes()).hexdigest() for p in skill_files()},'valid_specs':len(target_specs),'passed_boundary_cases':passed,'synthetic_status_fixture':'Deleted isolated fixture; not an actual review or score'}
if __name__=='__main__':
 import argparse
 p=argparse.ArgumentParser();p.add_argument('package',type=Path);p.add_argument('scratch',type=Path);p.add_argument('--version',required=True);p.add_argument('--fixtures',type=Path);p.add_argument('--fixture-version');a=p.parse_args();print(json.dumps(run(a.package.resolve(),a.scratch.resolve(),a.version,a.fixtures.resolve() if a.fixtures else None,a.fixture_version),indent=2))
