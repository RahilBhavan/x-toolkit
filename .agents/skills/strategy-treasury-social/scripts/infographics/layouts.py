# design-owner: client:Strategy because these are treasury-account infographic drafts.
"""Relationship layouts consume labels and financial claims from the bound spec."""
from drawing import *
from metrics import measure
import math
def approx(exact,shown):
 """Rounded labels say so: prefix ~ when (bundled Inter has no ≈ glyph) the printed figure differs from the exact value."""
 return ('~' if abs(float(shown)-exact)>1e-9 else '')
NOTE_LAST=920;NOTE_PITCH=66 # qualifications end ~45px above the footer on every card
CHART_FLOOR=lambda n:NOTE_LAST-(n-1)*NOTE_PITCH-39-45 # last chart label ends 45px above the first note's cap height
def note_lines(lines):return ''.join(text(64,NOTE_LAST-(len(lines)-1-i)*NOTE_PITCH,n,54,P.MUT) for i,n in enumerate(lines))
def notes(s):return note_lines(s.get('notes',[]))
def flush(x,value,size,weight=600):return x-measure(value,size,weight)['ink'][0] # optical left edge, e.g. a leading ~
def concentration(s):
 d=s['data'];f=d['part']/d['whole'];hero=approx(f*100,f'{f*100:.1f}')+f'{f*100:.1f}%';a=text(flush(64,hero,160),467,hero,160,weight=600) # the hero supports the headline; the strip carries the shape
 a+=text(68,536,s['measure'],54,P.MUT) # the label belongs to the hero, not the bar
 x=64
 for v in d.get('segments',[d['part'],d['whole']-d['part']]):
  width=952*v/d['whole'];a+=rect(x,588,width,164,P.ACC if x<64+952*f-1 else P.NEUTRAL);x+=width
 a+=text(64,814,s['part_label'],56,weight=600)+text(1016,814,s['rest_label'],56,P.MUT,anchor='end') # only the selected group's label is ink
 return a+notes(s)

def timing(s):
 d=s['data'];a=text(64,373,f"{s['total_label']} · {s['measure']}",54,P.MUT)
 n=len(d['values']);step=952/n;base=CHART_FLOOR(len(s['notes']))-66;scale=max(d['values']);height=base-466;bar=min(96,step*.7)
 # One bracket labels the highlighted total, so the headline share can be checked against the stated total.
 marked=sorted(s['highlight_indices'])
 if marked!=list(range(marked[0],marked[-1]+1)):raise ValueError('A highlighted-total bracket requires contiguous periods')
 top=base-max(d['values'][i] for i in marked)/scale*height-24
 left,right=64+(marked[0]+.5)*step-bar/2,64+(marked[-1]+.5)*step+bar/2
 a+=line(left,top,right,top,P.INK,3)+line(left,top,left,top+14,P.INK,3)+line(right,top,right,top+14,P.INK,3)
 # The total sits beside its bracket (the run after it is lower), which leaves the deck its own space.
 total=approx(d['part']/1000,f'{d["part"]/1000:.2f}')+f'${d["part"]/1000:.2f}B'
 a+=text(right+16,top+20,total,54,P.INK,600) if right+16+measure(total,54,600)['advance']<=1016 else text((left+right)/2,top-18,total,54,P.INK,600,'middle')
 # One labelling style per axis: initials for every tick if any full label would crowd its slot.
 initials=any(measure(s['period_labels'][i],54)['advance']>step-16 for i in s['tick_indices'])
 for i,(label,v) in enumerate(zip(s['period_labels'],d['values'])):
  x=64+(i+.5)*step;y=base-v/scale*height
  if v:
   a+=rect(x-bar/2,y,bar,base-y,P.ACC if i in s['highlight_indices'] else P.NEUTRAL)
   if (base-y)*282/1080<1:a+=text(x,base-32,'>0',54,anchor='middle')
  else:a+=line(x-bar/2,base,x+bar/2,base,P.ZERO,3) # every empty slot keeps its baseline stroke
  if i in s['tick_indices']:a+=text(x,base+66,label[0] if initials else label,54,anchor='middle')
 # A run of empty periods is labelled once instead of repeating a zero over every slot.
 runs=[];i=0
 while i<n:
  if d['values'][i]==0:
   j=i
   while j+1<n and d['values'][j+1]==0:j+=1
   runs.append((i,j));i=j+1
  else:i+=1
 for i,j in runs:
  wide=j>i and measure(s['zero_label'],54)['advance']<=(j-i+1)*step-16
  if wide: # a muted bracket spans the run, so the label cannot be read as one month's value
   l0,r0=64+(i+.5)*step-bar/2,64+(j+.5)*step+bar/2;yb=base-30 # short legs, so it does not compete with the zero strokes
   a+=line(l0,yb,r0,yb,P.MUT,2)+line(l0,yb,l0,yb+8,P.MUT,2)+line(r0,yb,r0,yb+8,P.MUT,2)
  a+=text(64+((i+j)/2+.5)*step,base-44 if wide else base-32,s['zero_label'] if wide else '0',54,P.MUT,anchor='middle') # context, grey
 return a+notes(s)

def ratio(s):
 # The headline states the per-share result; the bars show why. result_label stays bound as its precision basis.
 # Bars start at a shared, labelled 1x line and their lengths encode growth beyond it. Both are context grey up to the
 # shorter bar; only the longer bar's excess is orange, because that excess is the finding.
 d=s['data'];origin=64
 factor_label=lambda k:approx(d[k],f'{d[k]:.2f}')+f'{d[k]:.2f}×'
 label_width=max(measure(factor_label(k),66,600)['advance'] for k in ['numerator_factor','denominator_factor'])
 width=952-label_width-24;top=max(d['numerator_factor'],d['denominator_factor'])-1;a=''
 floor=CHART_FLOOR(len(s['notes']));H=72;y2=floor-6-39-27-H;y1=y2-26-39-70-H # 70px from a bar to the next label, 16px from a label to its bar; thicker bars crowd the headline (blind round 5)
 length=lambda k:width*(d[k]-1)/top if top>0 else 0;common=min(length('numerator_factor'),length('denominator_factor'))
 for y,label,key in [(y1,s['numerator_label'],'numerator_factor'),(y2,s['denominator_label'],'denominator_factor')]:
  a+=text(64,y-26,label,54)+rect(origin,y,common,H,P.NEUTRAL) # row labels regular: one bold item per card
  if length(key)>common+.5:a+=rect(origin+common,y,length(key)-common,H,P.ACC)
  value=factor_label(key);longer=length(key)>common+.5;a+=text(flush(origin+length(key)+24,value,66,600 if longer else 400),y+H/2+24,value,66,weight=600 if longer else 400) # only the finding value is bold
  a+=line(origin,y-10,origin,y+H+4,P.INK,4)
 a+=text(origin,floor-6,s['reference_label'],54,P.MUT)
 return a+notes(s)

def cash(s):
 d=s['data'];f=d['used']/d['opening'];x=64;w=952;cut=x+w*f
 a=text(64,407,f'${d["used"]:.1f}M',116,weight=600)+text(68,477,s['use_label'],54,weight=600)
 a+=text(64,550,s['opening_label'].format(opening=d['opening']),54,P.MUT)
 a+=rect(x,590,w*f,154,P.ACC)+rect(cut,590,w*(1-f),154,P.NEUTRAL)
 a+=text(cut+w*(1-f)/2,680,f'${d["closing"]:.1f}M',61,P.INK,600,'middle') # the hero already labels the used segment
 a+=text(1016,815,s['closing_label'],54,anchor='end')
 a+=text(64,884,s['reserve_label'].format(value=d['reserve_close_b']),54,P.MUT)
 a+=text(64,950,s['qualification'],54,P.MUT)
 return a

def _months(days,start):
 """Quarter-start ticks inside the plotted day range, labelled with three-letter months (computed, not copy)."""
 from datetime import date,timedelta
 d0=date.fromisoformat(start);out=[]
 for y in range(d0.year,d0.year+2):
  for m in range(1,13):
   d=date(y,m,1);k=(d-d0).days
   if min(days)<=k<=max(days) and (m-1)%3==0:out.append((k,d.strftime('%b'))) # quarterly: bimonthly labels crowd at 54px
 return out

def _box(x,y,v,size=54,weight=400,anchor='start'):
 m=measure(str(v),size,weight);off={'start':0,'middle':m['advance']/2,'end':m['advance']}[anchor];ix,iy,iw,ih=m['ink']
 return [x-off+ix,y-m['baseline']+iy,x-off+ix+iw,y-m['baseline']+iy+ih]

def _hits(b,obstacles,pad=10):return any(min(b[2],o[2])-max(b[0],o[0])>-pad and min(b[3],o[3])-max(b[1],o[1])>-pad for o in obstacles)

def _grid(ys_list,x0,x1,boxes,pad=12):
 """Faint full-width gridlines, broken around labels so text never touches a line."""
 out=''
 for y in ys_list:
  x=x0
  for c0,c1 in sorted((b[0]-pad,b[2]+pad) for b in boxes if b[1]-pad<=y<=b[3]+pad):
   if c0>x:out+=line(x,y,min(c0,x1),y,P.GRIDLINE,2)
   x=max(x,c1)
  if x<x1:out+=line(x,y,x1,y,P.GRIDLINE,2)
 return out

def _texts(labels):return ''.join(text(x,y,v,size,fill,weight,anchor) for x,y,v,size,weight,anchor,fill in labels)

def _yaxis(ticks,ys,x0,fmt):
 """Right-aligned axis labels beside the plot; no tick dashes (they read as stray hyphens in the feed)."""
 return [(x0-24,ys(t)+19,fmt(t),54,400,'end',P.MUT) for t in ticks]

def _place(parts,candidates,obstacles):
 """First candidate (x_start, baseline) where the label parts clear every obstacle and the canvas edges."""
 for x,y in candidates:
  boxes=[];cx=x
  for v,size,weight,fill,gap in parts:
   b=_box(cx,y,v,size,weight);boxes.append(b);cx=b[2]+gap
  whole=[min(b[0] for b in boxes),min(b[1] for b in boxes),max(b[2] for b in boxes),max(b[3] for b in boxes)]
  if whole[0]>=64 and whole[2]<=1016 and not _hits(whole,obstacles):
   out=[];cx=x
   for (v,size,weight,fill,gap),b in zip(parts,boxes):out.append((cx,y,v,size,weight,'start',fill));cx=b[2]+gap
   return out,whole
 raise ValueError('No free position for a direct label: '+' '.join(p[0] for p in parts))

def ranges(s):
 # Time series: each buying period's average purchase cost as a context dot, the all-holdings average cost as the finding
 # line drawn over them (rings broke it into dashes). Direct labels replace the legend, so the plot is ~50% taller.
 d=s['data'];lo,hi=s['scale']['domain'];floor=CHART_FLOOR(2);x0,x1=248,950;top,bot=452,floor-70
 days=d['holding_days']+d['purchase_days'];xs=lambda k:x0+(k-min(days))/(max(days)-min(days))*(x1-x0)
 ys=lambda v:bot-(v-lo)/(hi-lo)*(bot-top)
 dots=[[xs(k)-12,ys(v)-12,xs(k)+12,ys(v)+12] for k,v in zip(d['purchase_days'],d['purchase_series'])] # 24px: the spread must land at feed size
 pts=list(zip(d['holding_days'],d['holding_series']));segs=[[min(xs(a),xs(b))-6,min(ys(u),ys(v))-6,max(xs(a),xs(b))+6,max(ys(u),ys(v))+6] for (a,u),(b,v) in zip(pts,pts[1:])]
 labels=_yaxis(s['scale']['ticks'],ys,x0,lambda n:f'${n/1000:g}k')+[(xs(k),floor-6,lab,54,400,'middle',P.MUT) for k,lab in _months(d['holding_days'],s['source_coverage']['window'][0])]
 fixed=[_box(x,y,v,size,w,an) for x,y,v,size,w,an,f in labels]
 pr=approx(d['purchase'][0]/1000,f"{d['purchase'][0]/1000:.0f}")+f"${d['purchase'][0]/1000:.0f}k–${d['purchase'][1]/1000:.0f}k"
 hr=('~' if approx(d['holding'][0]/1000,f"{d['holding'][0]/1000:.1f}") or approx(d['holding'][1]/1000,f"{d['holding'][1]/1000:.1f}") else '')+f"${d['holding'][0]/1000:.1f}k–${d['holding'][1]/1000:.1f}k"
 ly=ys(sum(d['holding_series'])/len(d['holding_series']))
 # The finding line keeps one keyed row above the plot (the dot cloud leaves no room on the line); the context dots get a
 # direct label in the plot's clear space, found by search so it never touches a dot or the line.
 hold=[(112,392,s['holding_label']+' '+hr,54,600,'start',P.INK)];hb=_box(112,392,hold[0][2],54,600) # one phrase, clear of the swatch
 obst=dots+segs+fixed+[hb];cands=[(x,y) for y in (top+30,top+42,top+54,bot-6,bot-18) for x in range(1016-200,x0-1,-8)]
 try:purch,pb=_place([(s['purchase_label']+' '+pr,54,400,P.MUT,0)],cands,obst);pbs=[pb]
 except ValueError: # too wide for one line in the clear space: stack the label over its range
  for pad in (22,16,10): # prefer generous clearance from the dots
   for x,y in cands+[(x,y) for y in (top+20,top+30) for x in range(1016-200,x0-1,-8)]:
    b1=_box(x,y,s['purchase_label']);b2=_box(x,y+58,pr)
    if min(b1[0],b2[0])>=64 and max(b1[2],b2[2])<=1016 and not _hits(b1,obst,pad) and not _hits(b2,obst,pad):break
   else:continue
   break
  else:raise ValueError('No free position for the stacked purchase label')
  purch=[(x,y,s['purchase_label'],54,400,'start',P.MUT),(x,y+58,pr,54,400,'start',P.MUT)];pbs=[b1,b2]
 labels+=hold+purch;boxes=fixed+[hb]+pbs
 a=line(64,374,96,374,P.ACC,10,'round')+_grid([ys(t) for t in s['scale']['ticks']],x0,x1,boxes)
 a+=''.join(rect(b[0],b[1],24,24,P.DOT) for b in dots)
 for (k0,v0),(k1,v1) in zip(pts,pts[1:]):a+=line(xs(k0),ys(v0),xs(k1),ys(v1),P.ACC,10,'round')
 return a+_texts(labels)+note_lines([s['measure'],s['qualification']])

def holdings_path(s):
 # BTC held at each period end. The stretch up to the marked observation is the finding; the rest is context (4px, so
 # it survives a dimmed phone). The unit line stays above the chart: removing it lost a blind feed review on clarity.
 d=s['data'];lo,hi=s['scale']['domain'];floor=CHART_FLOOR(len(s['notes']));x0,x1=248,950;top,bot=432,floor-70
 xs=lambda k:x0+(k-d['days'][0])/(d['days'][-1]-d['days'][0])*(x1-x0);ys=lambda v:bot-(v-lo)/(hi-lo)*(bot-top);m=d['mark']
 pts=list(zip(d['days'],d['held']))
 labels=[(64,373,s['measure'],54,400,'start',P.MUT)]+_yaxis(s['scale']['ticks'],ys,x0,lambda n:f'{n/1000:g}k')
 labels+=[(xs(k),floor-6,lab,54,400,'middle',P.MUT) for k,lab in _months(d['days'],s['source_coverage']['window'][0])]
 labels+=[(xs(pts[0][0])+24,ys(pts[0][1])+48,s['start_label'],54,400,'start',P.MUT),
          (1016,ys(pts[m][1])+86,s['mark_label'],54,600,'end',P.INK),
          (1016,ys(pts[-1][1])-30,s['end_label'],54,400,'end',P.MUT)] # the total sits at the right edge, clear of the May marker
 a=_grid([ys(t) for t in s['scale']['ticks']],x0,x1,[_box(x,y,v,size,w,an) for x,y,v,size,w,an,f in labels])
 for i,((k0,v0),(k1,v1)) in enumerate(zip(pts,pts[1:])):a+=line(xs(k0),ys(v0),xs(k1),ys(v1),P.ACC if i<m else P.CONTEXT,10 if i<m else 4,'round')
 for i in [0,m,len(pts)-1]:a+=rect(xs(pts[i][0])-10,ys(pts[i][1])-10,20,20,P.ACC if i<=m else P.CONTEXT)
 return a+_texts(labels)+notes(s)

def rate_path(s):
 # Monthly stated rate as steps. The final unchanged run is the finding; earlier steps are context (4px). Value labels sit
 # under run starts (a rising staircase leaves that space empty), the first one dated, and are dropped rather than overlapped.
 d=s['data'];lo,hi=s['scale']['domain'];floor=CHART_FLOOR(len(s['notes']));x0,x1=248,950;top,bot=420,floor-70
 rates=[d['prior']]+d['rates'];months=[s['prior_label']]+s['period_labels'];n=len(rates);step=(x1-x0)/n
 ys=lambda v:bot-(v-lo)/(hi-lo)*(bot-top)
 last=n-1
 while last>0 and rates[last-1]==rates[-1]:last-=1
 labels=[(64,373,s['measure'],54,400,'start',P.MUT)]+_yaxis(s['scale']['ticks'],ys,x0,lambda t:f'{t:g}%')
 # Quarter months only (Jan, Apr, Jul, Oct), matching the other time axes.
 labels+=[(x0+(i+.5)*step,floor-6,l,54,400,'middle',P.MUT) for i,l in enumerate(months) if l in ('Jan','Apr','Jul','Oct')]
 placed=[]
 for i in [i for i in range(n) if i==0 or rates[i]!=rates[i-1]]:
  lab=(f'{months[0]} ' if i==0 else '')+f'{rates[i]:.2f}%';x=max(64,x0+i*step+(28 if i==last else 14));b=_box(x,ys(rates[i])+(68 if i==last else 60),lab,56,600 if i>=last else 400)
  if any(not(b[2]+24<=p[0] or p[2]+24<=b[0]) for p in placed) and i not in (0,last):continue
  placed.append(b);labels.append((x,ys(rates[i])+(68 if i==last else 60),lab,56,600 if i>=last else 400,'start',P.INK if i>=last else P.MUT))
 a=_grid([ys(t) for t in s['scale']['ticks']],x0,x1,[_box(x,y,v,size,w,an) for x,y,v,size,w,an,f in labels])
 for i,r in enumerate(rates):
  fin=i>=last;a+=line(x0+i*step,ys(r),x0+(i+1)*step,ys(r),P.ACC if fin else P.CONTEXT,10 if fin else 4,'round')
  if i and rates[i-1]!=r:a+=line(x0+i*step,ys(rates[i-1]),x0+i*step,ys(r),P.ACC if fin else P.CONTEXT,10 if fin else 4,'round')
 return a+_texts(labels)+notes(s)

def weekly_bars(s):
 # One bar per weekly 8-K. The latest week is the finding: accent bar, and its value under it ("Nov 8: 1,036 BTC") in ink,
 # where the eye lands after the bar (blind feed review, Nov 10 2026: a floating value read as the neighbour's). Earlier
 # weeks are context. A muted rule marks the prior average; a worded legend under the measure line names it.
 d=s['data'];v=d['values'];n=len(v);floor=CHART_FLOOR(len(s['notes']));base=floor-76;top=496
 from derive import bar_cap
 step=952/n;bar=min(52,step*.62);cap=bar_cap(v,d['prior_avg']);scale=cap or max(v+[d['prior_avg']]) or 1;ys=lambda x:base-min(x,scale)/scale*(base-top);cx=lambda i:64+(i+.5)*step
 a='';cut=[]
 for i,x in enumerate(v):
  if x>0:a+=rect(cx(i)-bar/2,ys(x),bar,max(3,base-ys(x)),P.ACC if i==n-1 else P.NEUTRAL) # 3px floor: a small week is not a zero
  if cap and x>cap: # a cut bar is drawn as cut: a background-coloured slash near its top, and its value beside it
   cut.append(i);a+=line(cx(i)-bar/2-4,top+30,cx(i)+bar/2+4,top+14,P.BG,6)+line(cx(i)-bar/2-4,top+48,cx(i)+bar/2+4,top+32,P.BG,6) # double cut: visible in light themes too
  else:a+=line(cx(i)-bar/2,base,cx(i)+bar/2,base,P.ZERO,3) # an empty week keeps its baseline stroke
 labels=[(64,373,s['measure'],54,400,'start',P.MUT),(64,447,s['avg_label'],54,400,'start',P.MUT),
         (cx(0)-bar/2,floor-10,s['start_label'],54,400,'start',P.MUT),(min(1016,cx(n-1)+bar/2),floor-10,s['end_label'],54,600,'end',P.INK)]
 for i in cut:
  val=f"{v[i]:,.0f}" if s.get('series','btc')=='btc' else f"${v[i]:,.1f}M";w=measure(val,54,400)['advance']
  got=_place([(val,54,400,P.MUT,0)],[(cx(i)+bar/2+12,top+44),(cx(i)-bar/2-12-w,top+44)],[[cx(j)-bar/2,ys(v[j]),cx(j)+bar/2,base] for j in range(n) if v[j]>0]+[_box(x,y,t,sz,wt,an) for x,y,t,sz,wt,an,f in labels])
  if not got:raise ValueError('No free position for the cut bar value')
  labels+=got[0]
 a+=line(64,ys(d['prior_avg']),1016,ys(d['prior_avg']),P.MUT,3)
 return a+_texts(labels)+notes(s)

def capacity_bars(s):
 # One amount per ATM program, largest first, on one zero-based scale; the highlighted rows carry the headline share.
 # Programs under 1% of the largest share one muted line instead of near-empty bars (blind feed review, Nov 10 2026).
 d=s['data'];v0=d['available'];names=s['security_labels'];small=[i for i,x in enumerate(v0) if i>=s.get('highlight',2) and x<.01*max(v0)]
 fmt=lambda x:f'${x/1000:.1f}B' if x>=50 else f'${x:,.1f}M' if x>0 else '$0'
 tail=' · '.join([f'{names[i]} {fmt(v0[i])}' for i in small if v0[i]>0]+([', '.join(names[i] for i in small if not v0[i])+' $0'] if any(not v0[i] for i in small) else []))
 keep=[i for i in range(len(v0)) if i not in small];v=[v0[i] for i in keep];s=dict(s,security_labels=[names[i] for i in keep],notes=s['notes']);n=len(v)+(1 if tail else 0);floor=CHART_FLOOR(len(s['notes']));top=430;pitch=min(104,(floor-top)/max(1,n));hi=max(v) or 1
 x0=64+max(measure(t,54,600)['advance'] for t in s['security_labels'])+40;wmax=1016-x0-measure('$00.0B',54,600)['advance']-24
 labels=[(64,373,s['measure'],54,400,'start',P.MUT)];a=''
 for i,(name,x) in enumerate(zip(s['security_labels'],v)):
  key=i<s.get('highlight',2);y=top+i*pitch;h=min(56,pitch*.55);w=wmax*x/hi;fill=P.INK if key else P.MUT;wt=600 if key else 400
  a+=rect(x0,y,w,h,P.ACC if key else P.NEUTRAL) if w>=2 else line(x0,y,x0,y+h,P.ZERO,3)
  labels+=[(64,y+h/2+19,name,54,wt,'start',fill),(x0+w+20,y+h/2+19,fmt(x),54,wt,'start',fill)]
 if tail:labels.append((64,top+len(v)*pitch+min(56,pitch*.55)/2+19,tail,54,400,'start',P.MUT))
 return a+_texts(labels)+notes(s)

def series_path(s):
 # A reported balance at each weekly 8-K. The whole line is the finding (one series); the peak and latest points are
 # labelled, the start muted. Gaps between reports stay visible because points are placed by date.
 d=s['data'];lo,hi=s['scale']['domain'];floor=CHART_FLOOR(len(s['notes']));x0,x1=248,950;top,bot=452,floor-90 # room under the start point for its label
 xs=lambda k:x0+(k-d['days'][0])/(d['days'][-1]-d['days'][0])*(x1-x0);ys=lambda v:bot-(v-lo)/(hi-lo)*(bot-top)
 pts=list(zip(d['days'],d['values']));pk=max(range(len(pts)),key=lambda i:(pts[i][1],-i));n=len(pts)-1
 labels=[(64,373,s['measure'],54,400,'start',P.MUT)]+_yaxis(s['scale']['ticks'],ys,x0,lambda t:'$0' if t==0 else f'${t:g}B')
 labels+=[(xs(k),floor-6,lab,54,400,'middle',P.MUT) for k,lab in _months(d['days'],s['metric_window'][0])]
 if pk not in (0,n):labels.append((xs(pts[pk][0]),ys(pts[pk][1])-34,s['peak_label'],54,400,'middle',P.MUT))
 labels.append((1016,ys(pts[n][1])+74,s['end_label'],54,600,'end',P.INK))
 a=_grid([ys(t) for t in s['scale']['ticks']],x0,x1,[_box(x,y,v,size,w,an) for x,y,v,size,w,an,f in labels])
 lp=max(i for i in range(len(pts)) if pts[i][1]==pts[pk][1]) # last week at the peak: the decline starts there
 f0=0 if pk==n else lp # the headline's stretch: the decline from the peak, or the whole rise when the latest is the high
 for i,((k0,v0),(k1,v1)) in enumerate(zip(pts,pts[1:])):a+=line(xs(k0),ys(v0),xs(k1),ys(v1),P.ACC if i>=f0 else P.CONTEXT,8 if i>=f0 else 4,'round')
 for i in sorted({pk,n}):a+=rect(xs(pts[i][0])-10,ys(pts[i][1])-10,20,20,P.ACC if i==n else P.DOT) # peak and latest only: every marker is labelled
 return a+_texts(labels)+notes(s)

def hero_stat(s):
 # The headline's number large (as on C01), then one proportional bar of BTC held: the prior year-end holding in grey and
 # what was added since in accent, so the number has scale. The end labels name the two holdings.
 d=s['data'];hero=s['hero_label'];a=text(flush(64,hero,160),467,hero,160,weight=600)
 a+=text(68,556,s['measure'],54,P.MUT) # 20px lower than C01's: the hero's comma descends
 base=d['value']-d['ytd'];wb=952*base/d['value']
 a+=rect(64,604,wb,150,P.NEUTRAL)+rect(64+wb,604,952-wb,150,P.ACC)
 a+=text(64,816,s['base_label'],54,P.MUT)+text(1016,816,s['held_label'],54,weight=600,anchor='end') # labels name the segments
 return a+notes(s)

def purposes(s):
 # One bold level: the defined terms. Uses are regular ink, bases and qualifiers grey. A closing rule ties the shared limit to both rows.
 a=''
 for rule,lane in zip([338,577],s['data']['lanes']):
  a+=line(64,rule,1016,rule)
  a+=text(64,rule+79,lane['name'],68,weight=600)
  for i,v in enumerate(lane['basis']):a+=text(64,rule+139+i*58,v,54,P.MUT)
  a+=text(575,rule+79,lane['qualifier'],54) # same colour as the purpose it introduces
  for i,v in enumerate(lane['purpose']):a+=text(575,rule+139+i*58,v,54)
 return a+line(64,858,1016,858)+note_lines([s['data']['shared_limit']])
LAYOUTS={'series-path':series_path,'hero-stat':hero_stat,'weekly-bars':weekly_bars,'capacity-bars':capacity_bars,'holdings-path':holdings_path,'rate-path':rate_path,'concentration':concentration,'timing':timing,'ratio':ratio,'cash-use':cash,'observed-ranges':ranges,'purposes':purposes}
