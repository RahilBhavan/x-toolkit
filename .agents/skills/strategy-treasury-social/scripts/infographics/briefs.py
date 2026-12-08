# design-owner: client:Strategy because this builds review briefs for client treasury figures.
"""Build Present Data briefs from exact rendered checks; never claim human testing."""
import argparse,json,hashlib
from pathlib import Path
FORMS={'series-path':'line','hero-stat':'sentence','weekly-bars':'bar','capacity-bars':'bar','holdings-path':'line','rate-path':'line','concentration':'stacked-bar','timing':'bar','ratio':'bar','cash-use':'stacked-bar','observed-ranges':'line','purposes':'sentence'}
REASONS={
 'concentration':'The proportional whole and selected segments show concentration; a single sentence would omit that distribution.',
 'timing':'Common-zero period columns show the selected concentration and each zero observation.',
 'ratio':'Growth bars start from a shared, labelled 1× line, so lengths encode growth beyond the start; the per-share result is a ratio of the printed factors, not the bar gap.',
 'cash-use':'The named opening whole partitions into documented use and closing balance; the separate reserve is outside the partition.',
 'observed-ranges':'Direct endpoint labels on one dollar scale preserve the observed width of each acquisition-cost series.',
 'holdings-path':'A line of every weekly period-end holding shows when the rise happened; a start and end number alone would hide the mid-year pause.',
 'weekly-bars':'Common-zero bars for each weekly 8-K put the latest week beside the weeks before it, with the prior average marked, so the headline multiple can be checked by eye.',
 'capacity-bars':'Common-zero bars per ATM program compare the amounts available for issuance; the two largest carry the headline share.',
 'series-path':'A line of every reported balance shows when the level was built and drawn down; a single current balance would hide the path.',
 'hero-stat':'One level with its week and year changes; the number is the point, and the changes give it scale.',
 'rate-path':'Monthly steps show each stated-rate change and how long the final rate has held; a single current rate would hide the path.',
 'purposes':'Parallel text rows compare defined uses with available/intended qualifiers and a shared limit; no magnitude or flow is encoded.'}
def rationale(s):
 reason=REASONS[s['relationship']]
 if s['relationship']=='timing':reason+=f" Highlighted observations: {', '.join(s['period_labels'][i] for i in s['highlight_indices'])}; largest: {s['period_labels'][max(range(len(s['data']['values'])),key=lambda i:s['data']['values'][i])]}."
 return reason
def feed_viewed(r,pid):
 """True only when checks/feed-view.json records viewing these exact 282px feed bytes."""
 p=r/'checks/feed-view.json'
 if not p.exists():return False
 viewed=json.loads(p.read_text()).get('viewed',{});feed=r/'feed'/f'{pid}-282.png'
 return feed.exists() and viewed.get(pid)==hashlib.sha256(feed.read_bytes()).hexdigest()
SPELLED={'one','two','three','four','five','six','seven','eight','nine','ten','half','two-thirds','one-third','three-quarters','quarter','third'}
TITLE_NUMBER={'ratio':'the printed result label carries the number','cash-use':'the hero amount carries the number','observed-ranges':'direct endpoint labels carry the numbers','purposes':'the figure is a nonquantitative definition comparison'}
def check_reason_reuse(briefs):
 seen={}
 for b in briefs:
  for flag,reason in b['warn_reasons'].items():
   key=(flag,reason)
   if key in seen and seen[key]!=b['relationship']:raise ValueError('Identical cross-relationship waiver: '+flag)
   seen[key]=b['relationship']
def build(package,version):
 r=package/'rounds'/version;reports={x['id']:x for x in json.loads((r/'checks/geometry-and-type.json').read_text())};posts={x['id']:x for x in json.loads((r/'posts.json').read_text())};briefs=[]
 for s in json.loads((r/'figure-specs.json').read_text()):
  pid=s['id'];m=reports[pid];kind=s['relationship'];form=FORMS[kind];reason=rationale(s)
  title=' '.join(s['headline'])
  point_size=(max(x['font_size'] for x in m['text']) if kind=='concentration' else min(x['font_size'] for x in m['text'][:len(s['headline'])]))*282/1080
  waivers={'2 highlight cues':f'{kind}: semibold names the finding; orange marks its supporting data. {reason}',
   'no five-second test':f'No human five-second test observed for "{title}"; model read-takeaways cannot establish audience comprehension.'}
  # Each acceptance needs its measured floor or a relationship-specific reason; otherwise the warning stays open and freeze refuses it.
  if kind in TITLE_NUMBER:waivers['title shares no number']=f'Title states "{title}"; {TITLE_NUMBER[kind]}. {reason}'
  else:
   import re
   spelled=[w for w in re.findall(r"[a-z]+(?:-[a-z]+)?",title.lower()) if w in SPELLED and re.search(r'\b'+re.escape(w)+r'\b',posts[pid]['copy'][0].lower())]
   if spelled:waivers['title shares no number']=f'Title and post share the spelled quantities {", ".join(spelled)}; the checker matches digits only.'
  if m['min_feed_text_px']>=14:waivers['smallest label renders']=f'{kind}: actual support text is {m["min_feed_text_px"]:.1f}px at 282px, at or above the 14px floor. Human phone legibility remains unobserved.'
  if point_size>=16:waivers['the point renders']=f'{kind}: actual heading is {point_size:.1f}px at 282px, at or above the 16px floor. This is not a timed-reader claim.'
  if kind in ['concentration','ratio','cash-use']:waivers['3 values: a sentence']=f'{kind}: {reason}'
  if kind=='purposes':waivers.update({'point has neither':f'{kind}: definitions carry no quantity. {reason}','alt text has no numbers':f'{kind}: definitions carry no quantity. {reason}'})
  b={'id':pid,'set':'strategy-infographics-'+version,'template':'strategy-light-relational','design_owner':'client:Strategy','relationship':kind,'reader':'Treasury followers scanning @Strategy on a phone','decision':'Understand the named relationship or cash definition without opening a filing','point':posts[pid]['copy'][0],'title':title,'form':form,'sources':s['sources'],'alt':s['alt'],'comparison':s['alt'],'caption':s['source_line'],'accent_meaning':'title-value','accents':1 if kind=='purposes' else 2,'values_count':len(s['data']['values']) if kind in ('timing','weekly-bars') else len(s['data']['available']) if kind=='capacity-bars' else len(s['data']['values']) if kind=='series-path' else 1 if kind=='hero-stat' else len(s['data']['held']) if kind=='holdings-path' else len(s['data']['rates'])+1 if kind=='rate-path' else len(s['data'].get('purchase_series',[0]*4)) if kind=='observed-ranges' else 0 if kind=='purposes' else 3,'shape_reason':reason,'encodings':[{'mark':form,'baseline':0}] if form in ['bar','stacked-bar'] else [{'mark':'line','axis_min':s['scale']['domain'][0],'axis_min_labeled':True,'series':2}] if kind=='observed-ranges' else [{'mark':'line','axis_min':s['scale']['domain'][0],'axis_min_labeled':True,'series':1}] if kind in ('holdings-path','rate-path') else [],'sizes_checked':['1080x1080','282x282','312x312'],'feed_width_viewed':feed_viewed(r,pid),'min_label_px':m['min_feed_text_px'],'point_px':point_size,'contrast_min':m['min_text_contrast'],'measured_by':'Actual native Inter/Pango glyph report and source font pixel sizes; containing-surface contrast','attached_in':{'post':str((r/'posts.json').resolve()),'image':posts[pid]['image']},'warn_reasons':waivers}
  briefs.append(b)
 check_reason_reuse(briefs)
 for b in briefs:(r/'checks'/f'{b["id"]}.brief.json').write_text(json.dumps(b,indent=2)+'\n')
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('package',type=Path);p.add_argument('--version',required=True);a=p.parse_args();build(a.package.resolve(),a.version)
