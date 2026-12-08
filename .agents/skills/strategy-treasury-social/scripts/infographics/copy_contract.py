# design-owner: client:Strategy because this derives its selected treasury copy from data.
"""Render reviewed semantic copy profiles; data-bearing prose is not an editable ledger assertion."""
import json,calendar,re
from pathlib import Path
from datetime import date
from derive import expected,monthly_rows
import csv
WORDS=['zero','one','two','three','four','five','six','seven','eight','nine','ten','eleven','twelve']
def word(n):return WORDS[n] if n<len(WORDS) else str(n)
def money(v):return f'{v:,.0f}' if float(v).is_integer() else f'{v:,.1f}'
def joined(xs):return xs[0] if len(xs)==1 else ', '.join(xs[:-1])+' and '+xs[-1]
def window(a,b,style):
 if style=='card':return f'{a.day}–{b.day} {b:%b %Y}' if (a.year,a.month)==(b.year,b.month) else f'{a.day} {a:%b}–{b.day} {b:%b %Y}' if a.year==b.year else f'{a.day} {a:%b %Y}–{b.day} {b:%b %Y}'
 if style=='short':return f'{a:%b} {a.day}–{b:%b} {b.day}, {b.year}' if a.year==b.year else f'{a:%b} {a.day}, {a.year}–{b:%b} {b.day}, {b.year}'
 return f'{a:%B} {a.day}–{b:%B} {b.day}, {b.year}' if a.year==b.year else f'{a:%B} {a.day}, {a.year}–{b:%B} {b.day}, {b.year}'
def doc_type(package,url):
 """The archived filing's own XBRL dei:DocumentType, not a title or a declared token."""
 src={x['url']:x for x in json.loads((package/'sources.json').read_text())}[url]
 raw=(package/src['cached_path']).read_text()
 types={re.sub('<[^>]+>','',v).strip() for v in re.findall(r'name="dei:DocumentType"[^>]*>(.*?)</ix:nonNumeric>',raw,re.S)}
 return types.pop() if len(types)==1 else None
def filing_labels(s,last,package,cash=False):
 """Periodic-report label bound to exactly one cited archive of that type; never assume a form or quarter."""
 forms=[t for t in s['source_tokens'] if t in ('10-Q','10-K')]
 if len(forms)!=1:raise ValueError('Exactly one periodic report type must be declared in source_tokens')
 form=forms[0];cited=[x for x in s['sources'] if doc_type(package,x['url'])==form]
 if not cash:cited=[x for x in cited if x['as_of']==last.isoformat()]
 if len(cited)!=1:raise ValueError('Exactly one cited '+form+' archive '+('' if cash else 'for the window end ')+'is required')
 last=date.fromisoformat(cited[0]['as_of'])
 if form=='10-K' and (last.month,last.day)!=(12,31):raise ValueError('A 10-K label requires a fiscal year end (31 Dec)')
 if form=='10-Q':
  if last.month==12:raise ValueError('A 10-Q cannot report a December quarter end; use the 10-K')
  q=f'Q{(last.month-1)//3+1}';return {'filing_short':f'{q} 10-Q','filing_long':f'{q} {last.year} 10-Q','filing_form':'10-Q','quarter_label':f'{q} {last.year} Form 10-Q'}
 return {'filing_short':'10-K','filing_long':f'{last.year} 10-K','filing_form':'10-K','quarter_label':f'{last.year} Form 10-K'}
def definition_8k(s,package):
 """The cited 8-K whose archived definition sentence the reply paraphrases."""
 p=package/'evidence/definition-quotes.json';urls={x['url'] for x in s['sources']}
 rows=[q for q in json.loads(p.read_text()) if q['source_url'] in urls] if p.exists() else []
 if len(rows)!=1:raise ValueError('Purposes reply needs exactly one cited 8-K definition quote')
 filed=date.fromisoformat(rows[0]['filed']);return f'{filed:%b} {filed.day}, {filed.year}'
def context(s,package):
 a=json.loads((package/'evidence/analysis.json').read_text());d=expected(s,package) or s['data'];kind=s['relationship']
 dates=s.get('metric_window',s.get('source_coverage',{}).get('window',[s['observation_as_of']]*2));first,last=map(date.fromisoformat,dates)
 ytd=(first.month,first.day,first.year)==(1,1,last.year)
 c={**d,'scope_in':f'in {last.year} through {last:%b} {last.day}' if ytd else f'from {window(first,last,"short").replace("–"," through ",1)}','scope_year_adj':f'{last.year} ' if ytd else '','scope_through':f'through {last:%b} {last.day}' if ytd else f'from {window(first,last,"short").replace("–"," through ",1)}','card_window':window(first,last,'card'),'short_window':window(first,last,'short'),'long_window':window(first,last,'long'),'long_start':f'{first:%B} {first.day}, {first.year}','long_end':f'{last:%B} {last.day}, {last.year}','end_month_day':f'{last:%B} {last.day}','end_short':f'{last:%b} {last.day}','end_year':str(last.year),'start_month_year':f'{first:%B %Y}','end_month_year':f'{last:%B %Y}'}
 if kind=='concentration':
  rows=[r for r in a['holdings'] if dates[0]<=r['period_start'] and r['period_end']<=dates[1]];top=sorted(rows,key=lambda r:r['btc_purchased'],reverse=True)[:d['k']];ratio=d['part']/d['whole']
  ends=sorted(date.fromisoformat(r['period_end']) for r in top);vary=len({(date.fromisoformat(r['period_end'])-date.fromisoformat(r['period_start'])).days for r in rows})>1
  c.update(count_title=word(d['k']).capitalize(),count_lower=word(d['k']),share_phrase='two-thirds' if abs(ratio-2/3)<=.005 else 'nearly two-thirds' if 0<2/3-ratio<=.015 else f'{ratio*100:.1f}%',share_post='about two-thirds' if abs(ratio-2/3)<=.005 else 'nearly two-thirds' if 0<2/3-ratio<=.015 else f'about {ratio*100:.1f}%',share_1=f'{ratio*100:.1f}',part_btc=money(d['part']),whole_btc=money(d['whole']),sold_btc=money(sum(r['btc_sold'] for r in rows)),rest=d['n']-d['k'],top_dates=joined([f'{v:%b} {v.day}' for v in ends])+f', {last.year}',period_note='Period lengths vary' if vary else 'Periods have equal length',period_note_lower='reporting-period lengths vary' if vary else 'reporting periods have equal length',unequal='unequal ' if len(set(d['segments'][:-1]))>1 else '')
  # The selection rule (largest by purchases) is stated, not left to the alt text.
  c['largest_label']='Largest period' if d['k']==1 else f"{d['k']} largest periods" # names the selection rule on the bar
  c.update(top_title='The largest' if d['k']==1 else 'Top '+word(d['k']),top_post='The largest' if d['k']==1 else 'The top '+word(d['k']))
  near=0<2/3-ratio<=.015 and abs(ratio-2/3)>.005
  # The headline names the concentration (k of n); the hero number carries the exact share.
  # The share leads (BTC is what was bought, not the periods); "k of n periods" names the concentration.
  c['head_1']=c['share_phrase'][0].upper()+c['share_phrase'][1:]+' of BTC';c['head_2']=f"came in {d['k']} of {d['n']} {'period' if d['n']==1 else 'periods'}."
  c.update(period_noun='period' if d['k']==1 else 'periods',account_verb='accounts' if d['k']==1 else 'account',reporting_noun='reporting period' if d['k']==1 else 'reporting periods',end_noun='period end' if d['k']==1 else 'period ends',period_note_body=c['period_note'].lower())
  c['segment_sentence']=f"{c['count_title']} {c['unequal']}highlighted {'segment accounts' if d['k']==1 else 'segments account'} for {c['part_btc']} of {c['whole_btc']} BTC purchased, about {c['share_1']}%."
  c['selection_sentence']=f"{'This is' if d['k']==1 else 'These are'} the top {c['count_lower']} of {d['n']} reporting periods with purchases; the remaining segment combines the other {c['rest']} buying periods."
 if kind=='timing':
  monthly=monthly_rows(list(csv.DictReader((package/'evidence/atm-inputs.csv').open())),dates);names=[date.fromisoformat(m+'-01').strftime('%B') for m in monthly];indices=sorted(s['highlight_indices'])
  if not indices:raise ValueError('Copy profile needs named highlighted periods')
  highlight=names[indices[0]]+'–'+names[indices[-1]] if len(indices)>1 and indices==list(range(indices[0],indices[-1]+1)) else joined([names[i] for i in indices])
  totals={sec:float(sum(v.get(sec,0) for v in monthly.values())) for sec in next(iter(monthly.values())) if sec!='MSTR'};leader=max(totals,key=totals.get);dominant=totals[leader]/d['whole']>=.99;others=[(sec,v) for sec,v in totals.items() if sec!=leader and v>0];other_text=joined([f'${v:,.1f}M {sec}' for sec,v in others]) if others else ''
  mix=('Almost all '+leader) if dominant and others else ('All '+leader) if dominant else f'{totals[leader]/d["whole"]*100:.0f}% {leader}'
  mix_alt=('almost all proceeds are '+leader) if dominant and others else ('all proceeds are '+leader) if dominant else f'{totals[leader]/d["whole"]*100:.1f}% of proceeds are {leader}'
  if others:mix_alt+=', with '+other_text+' in the total'
  trailing=len(d['values'])
  while trailing and d['values'][trailing-1]==0:trailing-=1
  monthly_text=[f'{names[i]} ${v:,.1f}M' for i,v in enumerate(d['values'][:trailing])]
  if trailing<len(names):monthly_text.append((names[trailing]+'–'+names[-1] if trailing<len(names)-1 else names[-1])+f' {last.day} $0')
  extension='';p=package/'evidence/proceeds-window-extension.json'
  if p.exists():
   e=json.loads(p.read_text())
   if e['as_of']==dates[1]:
    r=next(r for r in a['holdings'] if r['period_end']==dates[1]);filed=date.fromisoformat(r['filed']);start=date.fromisoformat(r['period_start']);extension=f' The {filed:%b} {filed.day} 8-K reports no ATM sales in {start:%b} {start.day}–{last.day}; extending the window adds zero.'
  c['period_labels']=[date.fromisoformat(m+'-01').strftime('%b') for m in monthly]
  c['includes_sentence']=(' Includes '+other_text+' and sales not yet settled.') if others else ' Includes sales not yet settled.'
  c['approx_b']='~' if abs(round(d['whole']/1000,2)*1000-d['whole'])>1e-6 else ''
  import calendar
  short=highlight
  for full,abbr in zip(calendar.month_name[1:],calendar.month_abbr[1:]):short=short.replace(full,abbr)
  c.update(highlight=highlight,highlight_short=short,highlight_ascii=highlight.replace('–','-'),share_0=f'{d["part"]/d["whole"]*100:.0f}',share_1=f'{d["part"]/d["whole"]*100:.1f}',total_m=f'{d["whole"]:,.1f}',part_m=f'{d["part"]:,.1f}',total_b=f'{d["whole"]/1000:.2f}',mix_label=mix,mix_alt=mix_alt,other_sentence=(' Includes '+other_text+'.') if others else '',monthly_alt=', '.join(monthly_text),extension=extension)
 if kind=='ratio':
  rows={r['as_of']:r for r in a['bps']};bps=100*(d['reported_factor']-1);holding=100*(d['numerator_factor']-1)
  # Later share sales already in the package make the ratio non-current; say so on the card, reply and alt.
  later=[r for r in csv.DictReader((package/'evidence/atm-inputs.csv').open()) if r['security']=='MSTR' and r['period_start']>dates[1]]
  latest=max(a['holdings'],key=lambda r:r['period_end']);later_shares=sum(float(r['shares_sold']) for r in later)
  if later_shares>0:
   missing=sorted({r['source_url'] for r in later if float(r['shares_sold'])>0}-{x['url'] for x in s['sources']})
   if missing:raise ValueError('Later-sales disclosure must cite each 8-K it relies on: '+', '.join(missing))
   end_btc=float(rows[dates[1]]['btc_held']);now_btc=float(latest['btc_held']);lt=date.fromisoformat(latest['period_end'])
   c.update(later_note='Before later share sales · ',later_reply=f' Excludes later share sales in weekly 8-Ks through {lt:%b} {lt.day}; not current data.',later_alt=' Later share sales reported in 8-Ks are excluded; this is not a current figure.')
  else:c.update(later_note='',later_reply='',later_alt='')
  mag=round(abs(bps));tilde='~' if abs(abs(bps)-mag)>1e-9 else ''
  # The headline carries the per-share result at result_label precision; the bars show the cause.
  c.update(ratio_head_1=(f"BTC per share {'rose' if bps>0 else 'fell'} {tilde}{mag}%" if mag else 'BTC per share was flat'),ratio_head_2='as BTC outgrew shares.' if d['numerator_factor']>d['denominator_factor'] else 'as shares outgrew BTC.' if d['numerator_factor']<d['denominator_factor'] else 'as BTC and shares kept pace.')
  c.update(holdings_growth=f'{holding:.0f}',bps_move=('rose' if bps>=0 else 'fell')+f' about {abs(bps):.0f}%',dilution_sentence='The difference: more assumed-diluted shares.' if d['denominator_factor']>1 else 'Assumed-diluted shares were unchanged.',bps_start=money(rows[dates[0]]['bps_sats']),bps_end=money(rows[dates[1]]['bps_sats']),holdings_factor=f'{d["numerator_factor"]:.2f}',shares_factor=f'{d["denominator_factor"]:.2f}',bps_change=('increased' if bps>=0 else 'decreased')+f' {abs(bps):.1f}%',growth_slot='{growth:+.0f}',shown_growth=f'{100*(round(d["numerator_factor"],2)/round(d["denominator_factor"],2)-1):.0f}',**filing_labels(s,last,package))
 if kind=='cash-use':
  rec=json.loads((package/'evidence/cash-use-record.json').read_text());security=rec['security']
  named=set(re.findall(r'\b(MSTR|STR[A-Z]) Stock\b',rec['source_quote']))
  if named!={security}:raise ValueError('Repurchased security differs from source quote')
  legal=filing_labels(s,None,package,cash=True);filed=date.fromisoformat(rec['filed']);flat=d['reserve_open_b']==d['reserve_close_b']
  o0,o1=map(date.fromisoformat,rec['observed_period']);days=(o1-o0).days+1
  if o1!=last:raise ValueError('Cash-use observation end differs from metric window')
  c['card_window']=window(o0,o1,'card')
  period_phrase=f'in the week ended {last:%b} {last.day}, {last.year}' if days==7 else f'from {window(o0,o1,"short").replace("–"," through ",1)}'
  c.update(security=security,opening_m=f'{d["opening"]:.1f}',used_m=f'{d["used"]:.1f}',closing_m=f'{d["closing"]:.1f}',reserve=f'{d["reserve_close_b"]:.2f}',reserve_clause=f'was ${d["reserve_close_b"]:.2f}B at both dates' if flat else f'moved from ${d["reserve_open_b"]:.2f}B to ${d["reserve_close_b"]:.2f}B',reserve_reply=f'${d["reserve_close_b"]:.2f}B at both dates' if flat else f'${d["reserve_open_b"]:.2f}B to ${d["reserve_close_b"]:.2f}B',reserve_alt=f'was ${d["reserve_close_b"]:.2f}B at both dates' if flat else f'moved from ${d["reserve_open_b"]:.2f}B to ${d["reserve_close_b"]:.2f}B',reserve_prefix='' if flat else f'${d["reserve_open_b"]:.2f}B to ',reserve_suffix=' at both dates' if flat else '',opening_slot='{opening:.1f}',value_slot='{value:.2f}',period_phrase=period_phrase,legal_short=legal['filing_short'],legal_long=legal['filing_long'],end_date=f'{last:%b} {last.day}, {last.year}',cash_short=f'{first:%b} {first.day}→{last.day}, {last.year}',filed_short=f'{filed:%b} {filed.day}',start_day=str(first.day),end_day=str(last.day))
 if kind=='observed-ranges':
  lo,hi=d['purchase'];a0,b0=d['holding'];stable=(b0-a0)/max(1,a0)<=.02
  obs=sorted(r['period_end'] for r in a['holdings'] if dates[0]<=r['period_start'] and r['period_end']<=dates[1]);o0,o1=map(date.fromisoformat,[obs[0],obs[-1]])
  c.update(obs_short=window(o0,o1,'short'),obs_long=window(o0,o1,'long'),holding_lo_1=f'{a0/1000:.1f}',holding_hi_1=f'{b0/1000:.1f}')
  c.update(purchase_head='Purchase costs varied.' if (hi-lo)/max(1,lo)>.02 else 'Purchase costs held steady.',holding_head='Overall cost held steady.' if stable else 'Overall cost varied too.',purchase_lo=money(lo),purchase_hi=money(hi),holding_lo=money(a0),holding_hi=money(b0),purchase_lo_k=f'{lo/1000:.0f}',purchase_hi_k=f'{hi/1000:.0f}',axis_lo=money(s['scale']['domain'][0]),axis_hi=money(s['scale']['domain'][1]))
 if kind=='holdings-path':
  w0=date.fromisoformat(dates[0]);at=lambda i:w0+__import__('datetime').timedelta(days=d['days'][i]);held=d['held'];m=d['mark']
  s0,sm,se=at(0),at(m),at(len(held)-1);rise=held[-1]-held[0];share=100*(held[m]-held[0])/rise;g=100*(held[-1]/held[0]-1);after=held[m:]
  full_year=s0.year<se.year and (s0.month,s0.day)==(12,31) # the line opens at the prior year-end holding
  # One number in the headline (the share reached by the mark); "net" because holdings are net of BTC sold.
  c.update(hp_head_1=f"~{share:.0f}% of {se.year}'s net rise" if full_year else f"~{share:.0f}% of the net rise",hp_head_2=f"in BTC came by {sm:%b} {sm.day}.",growth=f'{g:.0f}',share=f'{share:.0f}',share_1=f'{share:.1f}',
   start_held=money(held[0]),mark_held=money(held[m]),end_held=money(held[-1]),start_short=f'{s0:%b} {s0.day}',mark_short=f'{sm:%b} {sm.day}',end_short=f'{se:%b} {se.day}',
   start_long=f'{s0:%B} {s0.day}, {s0.year}',mark_long=f'{sm:%B} {sm.day}, {sm.year}',end_long=f'{se:%B} {se.day}, {se.year}',rise_mark=money(held[m]-held[0]),rise_total=money(rise),
   sold_btc=money(d['sold']),flat_lo=money(min(after)),flat_hi=money(max(after)),axis_lo=money(s['scale']['domain'][0]),axis_hi=money(s['scale']['domain'][1]),tick_list=joined([money(t) for t in s['scale']['ticks']]),card_window=window(s0,se,'card'))
  # Alt names the axis labels actually printed (the ticks), never the domain ends
 if kind=='weekly-bars':
  from datetime import timedelta
  w0=date.fromisoformat(dates[0]);v=d['values'];n1=len(v)-1;avg=d['prior_avg'];latest=v[-1];e0,e1=w0+timedelta(days=d['days'][0]),w0+timedelta(days=d['days'][-1])
  # Period lengths and quarter-end splits come from the plotted 8-Ks, so the card states this window's range, not a generic one.
  groups={}
  for r in a['holdings']:
   if dates[0]<=r['period_start'] and r['period_end']<=dates[1]:groups.setdefault(r['source_url'],[]).append(r)
  spans=[(date.fromisoformat(max(r['period_end'] for r in g))-date.fromisoformat(min(r['period_start'] for r in g))).days+1 for g in groups.values()]
  split=any(len(g)>1 for g in groups.values());lo,hi=min(spans),max(spans);span=f'{lo}' if lo==hi else f'{lo}–{hi}'
  last=max(groups.values(),key=lambda g:max(r['period_end'] for r in g));l0=date.fromisoformat(min(r['period_start'] for r in last))
  last_period=f'{l0:%b} {l0.day}–{e1.day}, {e1.year}' if l0.month==e1.month else f'{l0:%b} {l0.day}–{e1:%b} {e1.day}, {e1.year}'
  series=s.get('series','btc');usd=series!='btc'
  amt=(lambda x:f'${x:,.1f}M') if usd else (lambda x:f'{money(x)} BTC')
  avg_s=(f'${avg:,.1f}M' if usd else ('~' if abs(avg-round(avg))>1e-9 else '')+money(round(avg)));r=latest/avg if avg else None;k=sum(1 for x in v[:-1] if x>0)
  subject={'btc':'BTC buys','atm':'ATM raise','repurchase':'Buybacks'}[series];thing={'btc':'BTC bought','atm':'net ATM proceeds','repurchase':'stock repurchases'}[series]
  none_head={'btc':'No BTC bought in the','atm':'No ATM sales in the','repurchase':'No buybacks in the'}[series]
  mult=(f'{r:.1f}' if r>=.05 else f'{r:.2f}') if r is not None else None
  tilde='~' if mult and abs(float(mult)-r)>1e-9 else ''
  if latest and mult:
   c.update(wb_head_1=f"{subject}, {e1:%b} {e1.day} week:",wb_head_2=f"{tilde}{mult}× the prior average.",
            wb_post_1=f"Strategy reported {amt(latest)} of {thing} for {last_period}, {tilde}{mult}× the {avg_s}{'' if usd else ' BTC'} average of its prior {n1} weekly 8-K periods." if usd else
                      f"Strategy reported {money(latest)} BTC bought for {last_period}, {tilde}{mult}× the {avg_s} BTC average of its prior {n1} weekly 8-K periods.")
  elif latest:raise ValueError('Weekly bars need a buying week among the prior weeks to state a multiple')
  else:c.update(wb_head_1=none_head,wb_head_2=f"week to {e1:%b} {e1.day}.",
            wb_post_1=f"Strategy reported no {thing} for {last_period}. Its prior {n1} weekly 8-K periods had {thing} in {k} of them, an average of {avg_s}{'' if usd else ' BTC'}.")
  z=sum(1 for x in v if not x)
  from derive import bar_cap
  cap=bar_cap(v,avg);clipped=[i for i,x in enumerate(v) if cap and x>cap]
  c['clip_sentence']=''.join(f"The {amt(v[i])} bar for the period ended {w0+timedelta(days=d['days'][i]):%B} {(w0+timedelta(days=d['days'][i])).day} is cut short to keep the others readable; its value is printed beside it. " for i in clipped)
  c.update(latest_amt=amt(latest),thing=thing,avg_amt=avg_s+('' if usd else ' BTC'),latest_btc=money(latest),avg_btc=avg_s,avg_1=f'{avg:,.1f}',n=str(len(v)),n1=str(n1),start_short=f'{e0:%b} {e0.day}',end_short=f'{e1:%b} {e1.day}',start_long=f'{e0:%B} {e0.day}, {e0.year}',end_long=f'{e1:%B} {e1.day}, {e1.year}',
           span=span,span_words=f'{lo} to {hi} days' if lo!=hi else f'{lo} days',split_clause='; quarter-end splits are combined' if split else '',
           value_list=', '.join((f'{x:,.1f}' if usd else money(x)) for x in v),unit_word='$ millions' if usd else 'BTC',zero_sentence=(f"{thing[0].upper()+thing[1:]} were zero in {word(z)} of the periods. " if usd else f"No BTC was bought in {word(z)} of the periods. ") if z else '',card_window=window(w0,e1,'card'))
 if kind=='capacity-bars' and s.get('series')=='atm_ytd':
  rows=[r for r in csv.DictReader((package/'evidence/atm-inputs.csv').open()) if dates[0]<=r['period_start'] and r['period_end']<=dates[1]];tot={}
  for r in rows:tot[r['security']]=tot.get(r['security'],0)+float(r['net_proceeds_m'])
  names=sorted(tot,key=lambda k:(-tot[k],k));v=d['available'];T=sum(v);share=100*v[0]/T if T else 0;n8=len({r['source_url'] for r in rows});ntab=len({(r['period_start'],r['period_end'],r['source_url']) for r in rows})
  pair=lambda i:f"{names[i]} ${v[i]/1000:.1f}B" if v[i]>=50 else f"{names[i]} ${v[i]:,.1f}M"
  c.update(security_labels=names,ay_head_1=f"~${T/1000:.1f}B raised via ATMs,",ay_head_2=f"~{share:.0f}% of it from {names[0]}.",total_1=f'{T/1000:.1f}',total_m=f'{T:,.1f}',share=f'{share:.0f}',top_a=names[0],n_8k=str(n8),n_tables=str(ntab),
           cap_list=joined([pair(i) for i in range(len(v))]),cap_list_m=', '.join(f'{names[i]} {v[i]:,.1f}' for i in range(len(v))))
 elif kind=='capacity-bars':
  rows=sorted([r for r in csv.DictReader((package/'evidence/atm-inputs.csv').open()) if r['period_end']==s['observation_as_of']],key=lambda r:(-float(r['available_m']),r['security']))
  v=d['available'];tot=sum(v);share=100*(v[0]+v[1])/tot if tot else 0;names=[r['security'] for r in rows];filed=date.fromisoformat(rows[0]['filed'])
  pair=lambda i:f"{names[i]} ${v[i]/1000:.1f}B"
  c.update(security_labels=names,cb_head_1=f"~${tot/1000:.1f}B left to issue,",cb_head_2=f"~{share:.0f}% in two programs.",total_1=f'{tot/1000:.1f}',total_m=f'{tot:,.1f}',share=f'{share:.0f}',top_a=names[0],top_b=names[1],
           cap_list=joined([pair(i) for i in range(len(v))]),cap_list_m=', '.join(f"{names[i]} {v[i]:,.1f}" for i in range(len(v))),filed_short=f'{filed:%b} {filed.day}, {filed.year}',card_window=f'{last.day} {last:%b %Y}')
 if kind=='series-path':
  from datetime import timedelta
  w0=date.fromisoformat(dates[0]);v=d['values'];at=lambda i:w0+timedelta(days=d['days'][i]);pk=max(range(len(v)),key=lambda i:(v[i],-i));e=at(len(v)-1);p=at(pk);b=at(0)
  below=100*(v[pk]-v[-1])/v[pk] if v[pk] else 0
  c.update(axis_phrase='a vertical axis starting at zero' if s['scale']['domain'][0]==0 else 'a non-zero vertical axis',below_2=f'{below:.2f}',sp_head_1=f'USD Reserve: ${v[-1]:.2f}B,',sp_head_2='at its high for the period.' if pk==len(v)-1 else f'~{below:.0f}% below its {p:%b} peak.',start_b=f'{v[0]:.2f}',peak_b=f'{v[pk]:.2f}',end_b=f'{v[-1]:.2f}',
           start_short=f'{b:%b} {b.day}',peak_short=f'{p:%b} {p.day}',end_short=f'{e:%b} {e.day}',start_long=f'{b:%B} {b.day}, {b.year}',peak_long=f'{p:%B} {p.day}, {p.year}',end_long=f'{e:%B} {e.day}, {e.year}',n=str(len(v)),below=f'{below:.0f}',
           tick_list=joined(['$0' if t==0 else f'${t:g}B' for t in s['scale']['ticks']]),card_window=window(b,e,'card'))
 if kind=='hero-stat':
  from datetime import timedelta
  e=date.fromisoformat(s['observation_as_of']);y0=date(e.year-1,12,31);base=d['value']-d['ytd']
  sign=lambda x:('+' if x>0 else '−' if x<0 else '')+money(abs(x))
  c.update(hs_head_1=f"{money(d['ytd'])} BTC added",hs_head_2=f'in {e.year}, net of sales.',held=money(d['value']),base=money(base),base_md=f'{y0:%b} {y0.day}',end_short=f'{e:%b} {e.day}',end_long=f'{e:%B} {e.day}, {e.year}',base_short=f'{y0:%b} {y0.day}, {y0.year}',ytd=money(d['ytd']),card_window=f'{e.day} {e:%b %Y}')
 if kind=='rate-path':
  rows=[r for r in a['rate'] if dates[0]<=r['announced']<=dates[1]];eff=[date.fromisoformat(r['effective_from']) for r in rows]
  rates=d['rates'];final=rates[-1];k=len(rates)-1
  while k>0 and rates[k-1]==final:k-=1
  pm=date.fromisoformat(rows[0]['announced']);fa,la=date.fromisoformat(rows[0]['announced']),date.fromisoformat(rows[-1]['announced'])
  runs=[];i=0
  while i<len(rates):
   j=i
   while j+1<len(rates) and rates[j+1]==rates[i]:j+=1
   runs.append(f"{eff[i]:%b}{'–'+format(eff[j],'%b') if j>i else ''} {rates[i]:.2f}");i=j+1
  c.update(rp_head_1="STRC's stated rate rose," if final>d['prior'] else "STRC's stated rate fell," if final<d['prior'] else "STRC's stated rate",rp_head_2=f"then held at {final:.2f}%." if k<len(rates)-1 else f"to {final:.2f}%.",prior=f"{d['prior']:.2f}",final=f'{final:.2f}',prior_month=f'{pm:%b}',prior_month_long=f'{pm:%B} {pm.year}',
   final_from_long=f'{eff[k]:%B} {eff[k].year}',last_month_long=f'{eff[-1]:%B} {eff[-1].year}',first_ann_short=f'{fa:%b} {fa.day}, {fa.year}',last_ann_short=f'{la:%b} {la.day}, {la.year}',
   month_rate_list=', '.join(runs)+' (%)',axis_lo=f"{s['scale']['domain'][0]:g}",axis_hi=f"{s['scale']['domain'][1]:g}",tick_list=joined([f'{t:g}%' for t in s['scale']['ticks']]),card_window=window(fa,la,'card'))
  c['period_labels']=[f'{e:%b}' for e in eff]
 if kind=='purposes':
  n=json.loads((package/'evidence/notes-source-extract.json').read_text());r=date.fromisoformat(n['retrieved_on']);c.update(retrieved=f'{r:%B} {r.day}, {r.year}',retrieved_card=f'{r.day} {r:%b %Y}',shared_limit=s['data']['shared_limit'],definition_8k_filed=definition_8k(s,package),shared_limit_lower=s['data']['shared_limit'][0].lower()+s['data']['shared_limit'][1:])
 return c

def render(s,package):
 profiles=json.loads((Path(__file__).resolve().parents[2]/'references/infographic-copy.json').read_text())['profiles'];profile=profiles.get(s['relationship']+':'+s['series'],profiles[s['relationship']]) if s.get('series') else profiles[s['relationship']];c=context(s,package)
 def walk(v):return c[v[1:]] if isinstance(v,str) and v.startswith('@') else v.format_map(c) if isinstance(v,str) else [walk(x) for x in v] if isinstance(v,list) else {k:walk(x) for k,x in v.items()}
 return walk(profile)
def check_spec(s,package):
 for key,value in render(s,package)['spec'].items():
  if s[key]!=value:raise ValueError('Data-bearing figure wording is stale: '+key)
def check_post(s,p,package):
 for key,value in render(s,package)['post'].items():
  if p[key]!=value:raise ValueError('Data-bearing post wording is stale: '+key)
if __name__=='__main__':
 import argparse
 p=argparse.ArgumentParser();p.add_argument('package',type=Path);a=p.parse_args();root=a.package.resolve();print(json.dumps({s['id']:render(s,root) for s in json.loads((root/'figure-specs.json').read_text())},indent=2))
