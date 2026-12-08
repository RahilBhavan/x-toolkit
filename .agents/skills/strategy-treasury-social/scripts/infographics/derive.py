# design-owner: client:Strategy because this derives its six selected treasury relationships.
"""Recompute quantitative figure data from retained checked inputs, never infer prose truth."""
import csv,json,math
from datetime import date
from decimal import Decimal

def months(window):
 a,b=map(date.fromisoformat,window);y,m=a.year,a.month;out=[]
 while (y,m)<=(b.year,b.month):
  out.append(f'{y:04}-{m:02}');y,m=(y+1,1) if m==12 else (y,m+1)
 return out

def monthly_rows(rows,window):
 selected=[r for r in rows if window[0]<=r['period_start'] and r['period_end']<=window[1]]
 keys=[(r['period_start'],r['period_end'],r['security']) for r in selected]
 if len(keys)!=len(set(keys)):raise ValueError('Duplicate ATM period/security')
 securities=sorted({r['security'] for r in selected});out={m:{s:Decimal(0) for s in securities} for m in months(window)}
 for r in selected:out[r['period_end'][:7]][r['security']]+=Decimal(r['net_proceeds_m'])
 return out

def same(a,b):
 if isinstance(a,dict):return isinstance(b,dict) and set(a)==set(b) and all(same(a[k],b[k]) for k in a)
 if isinstance(a,list):return isinstance(b,list) and len(a)==len(b) and all(same(x,y) for x,y in zip(a,b))
 return math.isfinite(float(b)) and abs(float(a)-float(b))<=1e-7

def bar_cap(values,avg):
 """Scale cap for weekly bars: when one earlier week dwarfs everything else (over 2.5x the next largest, the latest week
 and the prior average), cut that bar visibly at 1.3x the next value, so the latest week stays readable. None otherwise."""
 order=sorted(range(len(values)),key=lambda i:-values[i])
 if len(values)<3 or order[0]==len(values)-1:return None
 rest=max(values[order[1]],values[-1],avg)
 return rest*1.3 if rest>0 and values[order[0]]>2.5*rest else None

def check_calendar(analysis,coverage):
 a=[(r['period_start'],r['period_end'],r['source_url']) for r in analysis['holdings']];b=[(r['start'],r['end'],r['source_url']) for r in coverage]
 if len(a)!=len(set((x,y) for x,y,u in a)) or len(b)!=len(set(b)) or set(a)!=set(b):raise ValueError('Coverage and extracted holdings periods differ')

def metric_dates(s,shown=None):
 a,b=map(date.fromisoformat,s['metric_window'])
 la,lb=map(date.fromisoformat,shown or s['metric_window'])
 if lb!=b:raise ValueError('Displayed period must end at the metric window end')
 a0,b0=a,b;a,b=la,lb
 label=f'{a.day}–{b.day} {b:%b %Y}' if (a.year,a.month)==(b.year,b.month) else f'{a.day} {a:%b}–{b.day} {b:%b %Y}' if a.year==b.year else f'{a.day} {a:%b %Y}–{b.day} {b:%b %Y}'
 if s['source_line'].split(' ·')[0]!=label or b.isoformat()!=s['observation_as_of']:raise ValueError('Metric date selector differs from visible dates')
 return a0.isoformat(),b0.isoformat()

def expected(s,package):
 a=json.loads((package/'evidence/analysis.json').read_text());kind=s['relationship'];d=s['data']
 if kind=='purposes':return None # Source-grounded paraphrases require independent semantic review.
 if kind in ['concentration','timing','observed-ranges','holdings-path','weekly-bars']:
  check_calendar(a,json.loads((package/'evidence/reporting-period-coverage.json').read_text()))
  start,end=s['source_coverage']['window'];h=[r for r in a['holdings'] if start<=r['period_start'] and r['period_end']<=end]
  # Coverage and selection must use the same intervals: a window that cuts a reporting period would drop it silently.
  cut=[r for r in a['holdings'] if r['period_start']<=end and r['period_end']>=start and r not in h]
  if cut:raise ValueError('Window cuts reporting period '+cut[0]['period_start']+'–'+cut[0]['period_end']+'; align the window to reporting-period boundaries')
 if kind=='concentration':
  buys=sorted((r['btc_purchased'] for r in h if r['btc_purchased']>0),reverse=True);k=d['k']
  if not 1<=k<=len(buys):raise ValueError('Invalid selected buying-period count')
  total=sum(buys);part=sum(buys[:k]);return {'part':part,'whole':total,'k':k,'n':len(buys),'segments':buys[:k]+[total-part]}
 if kind=='timing':
  rows=list(csv.DictReader((package/'evidence/atm-inputs.csv').open()));monthly=monthly_rows(rows,[start,end])
  if not same(monthly,a['monthly_atm_m']):raise ValueError('Monthly extraction differs in keys or values from complete ATM rows')
  labels=[date.fromisoformat(m+'-01').strftime('%b') for m in monthly]
  if s['period_labels']!=labels:raise ValueError('Period labels differ from monthly aggregation')
  values=[sum(v for key,v in series.items() if key!='MSTR') for series in monthly.values()]
  return {'part':float(sum(values[i] for i in s['highlight_indices'])),'whole':float(sum(values)),'values':list(map(float,values))}
 if kind=='observed-ranges':
  # Every reported observation, positioned by period-end day: purchase averages (buying periods) and all-holdings average cost.
  w0=date.fromisoformat(start);day=lambda r:(date.fromisoformat(r['period_end'])-w0).days
  bought=[r for r in h if r['btc_purchased']>0];buys=[r['avg_purchase_price_usd'] for r in bought];held=[r['avg_cost_usd'] for r in h]
  return {'purchase':[min(buys),max(buys)],'holding':[min(held),max(held)],'purchase_days':[day(r) for r in bought],'purchase_series':buys,'holding_days':[day(r) for r in h],'holding_series':held}
 if kind=='holdings-path':
  w0=date.fromisoformat(start)
  # The line opens at the holding before the window's first period (Dec 31 for a 1 Jan window), so the rise covers the
  # whole window: first holding minus its period's purchases plus its sales. Filings state it too (10-Q, Jan 5 8-K).
  first=h[0];held=[float(first['btc_held'])-first['btc_purchased']+first['btc_sold']]+[float(r['btc_held']) for r in h];rise=held[-1]-held[0]
  if rise<=0:raise ValueError('Holdings path form shows a net rise; use another form for a decline')
  mark=next(i for i,v in enumerate(held) if v-held[0]>=0.9*rise) # first period end with at least 90% of the window's net rise
  return {'days':[(date.fromisoformat(first['period_start'])-w0).days-1]+[(date.fromisoformat(r['period_end'])-w0).days for r in h],'held':held,'sold':float(sum(r['btc_sold'] for r in h)),'mark':mark}
 if kind=='weekly-bars':
  # One bar per weekly 8-K: periods filed together (quarter-end splits) are summed, so each bar is one filing's week.
  w0=date.fromisoformat(start);groups={}
  for r in h:groups.setdefault(r['source_url'],[]).append(r)
  g=sorted(groups.values(),key=lambda rs:max(r['period_end'] for r in rs))
  for rs in g:
   a0,b0=min(r['period_start'] for r in rs),max(r['period_end'] for r in rs)
   if not 4<=(date.fromisoformat(b0)-date.fromisoformat(a0)).days<=8:raise ValueError('Weekly bars need weekly 8-K periods (5-9 days); '+a0+'–'+b0+' is not one') # holidays move the filing day
  if not 4<=len(g)<=16:raise ValueError('Weekly bars need 4-16 weekly 8-Ks in the window')
  series=s.get('series','btc')
  if series=='btc':values=[float(sum(r['btc_purchased'] for r in rs)) for rs in g]
  else: # USD million per 8-K week, matched on the week's reporting periods
   src=list(csv.DictReader((package/'evidence/atm-inputs.csv').open())) if series=='atm' else a.get('repurchases')
   if src is None:raise ValueError('Repurchase rows missing from analysis.json')
   field='net_proceeds_m' if series=='atm' else 'usd_m'
   values=[float(sum(Decimal(str(x[field])) for x in src if (x['period_start'],x['period_end']) in {(r['period_start'],r['period_end']) for r in rs})) for rs in g]
  return {'values':values,'days':[(date.fromisoformat(max(r['period_end'] for r in rs))-w0).days for rs in g],'prior_avg':sum(values[:-1])/(len(values)-1)}
 if kind=='capacity-bars' and s.get('series')=='atm_ytd':
  # ATM net proceeds by security over the window, every weekly row summed; largest first.
  start,end=s['metric_window'];rows=[r for r in csv.DictReader((package/'evidence/atm-inputs.csv').open()) if start<=r['period_start'] and r['period_end']<=end];tot={}
  for r in rows:tot[r['security']]=tot.get(r['security'],Decimal(0))+Decimal(r['net_proceeds_m'])
  order=sorted(tot,key=lambda k:(-tot[k],k));return {'available':[float(tot[k]) for k in order]}
 if kind=='capacity-bars':
  # 'Available for Issuance and Sale' per ATM program from the one cited 8-K whose period ends on the observation date.
  rows=[r for r in csv.DictReader((package/'evidence/atm-inputs.csv').open()) if r['period_end']==s['observation_as_of']]
  if not rows or len({r['source_url'] for r in rows})!=1 or rows[0]['source_url'] not in {x['url'] for x in s['sources']}:raise ValueError('Capacity needs one cited 8-K ATM table ending on the observation date')
  rows.sort(key=lambda r:(-float(r['available_m']),r['security']))
  return {'available':[float(r['available_m']) for r in rows]}
 if kind=='series-path':
  # USD Reserve balance at each weekly 8-K report in the window, in USD billion as stated (million rows converted exactly).
  start,end=s['metric_window'];rows=sorted([r for r in a['cash'] if start<=r['as_of']<=end],key=lambda r:r['as_of']);w0=date.fromisoformat(start)
  if len(rows)<4:raise ValueError('Series path needs at least four reported balances')
  val=lambda r:float(Decimal(str(r['usd_reserve']))*(Decimal('.001') if r['usd_reserve_unit']=='million' else 1))
  return {'days':[(date.fromisoformat(r['as_of'])-w0).days for r in rows],'values':[val(r) for r in rows]}
 if kind=='hero-stat':
  # BTC held at the week end, this week's net change and the year's net change (holdings minus the prior year-end).
  hs=[r for r in a['holdings'] if r['period_end']<=s['observation_as_of']];last=hs[-1];week=[r for r in hs if r['source_url']==last['source_url']]
  year=[r for r in hs if r['period_start']>=s['observation_as_of'][:4]+'-01-01'];base=float(year[0]['btc_held'])-year[0]['btc_purchased']+year[0]['btc_sold']
  return {'value':float(last['btc_held']),'ytd':float(last['btc_held'])-base} # a change in reported holdings, not a sum of purchases
 if kind=='rate-path':
  # Monthly STRC stated-rate announcements inside the window, each with an archived 8-K; the prior rate opens the path.
  start,end=s['metric_window'];rows=[r for r in a['rate'] if start<=r['announced']<=end]
  if not rows or any(not r['source_url'] in {x['url'] for x in s['sources']} for r in rows):raise ValueError('Every plotted rate needs its announcing 8-K among the cited sources')
  labels=[date.fromisoformat(r['effective_from']).strftime('%b') for r in rows]
  if s['period_labels']!=labels:raise ValueError('Rate period labels differ from effective months')
  first=rows[0]
  if not first['prior_rate_pct']:raise ValueError('The first plotted announcement must state the prior rate')
  return {'prior':float(first['prior_rate_pct']),'rates':[float(r['rate_pct']) for r in rows]}
 if kind=='ratio':
  start,end=metric_dates(s);rows={r['as_of']:r for r in a['bps']};first,last=rows[start],rows[end]
  return {key:last[field]/first[field] for key,field in [('numerator_factor','btc_held'),('denominator_factor','assumed_diluted_shares_k'),('reported_factor','bps_sats')]}
 if kind=='cash-use':
  record=json.loads((package/'evidence/cash-use-record.json').read_text());start,end=metric_dates(s,record['observed_period']);rows={r['as_of']:r for r in a['cash']};first,last=rows[start],rows[end]
  if (date.fromisoformat(record['observed_period'][0])-date.fromisoformat(start)).days!=1:raise ValueError('Opening balance must be the day before the stated use period')
  def unit(r,field,target):return float(Decimal(r[field])*(Decimal(1000) if r[field+'_unit']=='billion' and target=='million' else Decimal('.001') if r[field+'_unit']=='million' and target=='billion' else 1))
  if record['observed_period'][1]!=end or record['unit']!='USD million':raise ValueError('Cash use observation/unit differs')
  return {'opening':unit(first,'usd_cash','million'),'closing':unit(last,'usd_cash','million'),'used':record['amount'],'reserve_open_b':unit(first,'usd_reserve','billion'),'reserve_close_b':unit(last,'usd_reserve','billion')}
 raise ValueError('Unsupported quantitative derivation')

def assert_derived(s,package):
 result=expected(s,package)
 if result is not None and not same(result,s['data']):raise ValueError('Figure/ledger values differ from recomputed source inputs: '+s['id'])
 return result
