# design-owner: client:Strategy because this checks its extracted public financial inputs.
"""Detect transcription drift by matching extracted tokens in their named archives.

This is a presence check, not proof of column meaning, units, completeness or source truth.
"""
import csv,json,re,html,hashlib
from decimal import Decimal
from datetime import date
from html.parser import HTMLParser

class TableRows(HTMLParser):
 def __init__(self):super().__init__();self.stack=[];self.rows=[]
 def handle_starttag(self,tag,attrs):
  if tag=='tr':self.stack.append([])
 def handle_data(self,data):
  if self.stack:self.stack[-1].append(data)
 def handle_endtag(self,tag):
  if tag=='tr' and self.stack:self.rows.append(' '.join(' '.join(self.stack.pop()).split()))
def atm_row_present(row,rows):
 expected=[Decimal(row[k]) for k in ['shares_sold','notional_m','net_proceeds_m','available_m']]
 for text in rows:
  marker=row['security']+' Stock'
  if marker not in text:continue
  text=re.sub(r'\(\d+\)','',text.split(marker,1)[1])
  tokens=re.findall(r'(?<![\w.])(?:\d[\d,]*(?:\.\d+)?|[—–-])(?![\w.])',text)
  values=[Decimal(0) if v in ['—','–','-'] else Decimal(v.replace(',','')) for v in tokens]
  if len(values)>=4 and values[-4:]==expected:return True
 return False

def numeric_row(text):
 text=re.sub(r'\(\d+\)','',text)
 tokens=re.findall(r'(?<![\w.])(?:\d[\d,]*(?:\.\d+)?|[—–-])(?![\w.])',text)
 return [Decimal(0) if v in ['—','–','-'] else Decimal(v.replace(',','')) for v in tokens]
def holdings_row_present(row,rows,text):
 marker=f"During Period {date_text(row['period_start'])} to {date_text(row['period_end'])}";scoped=[]
 for i,v in enumerate(rows):
  if marker not in v:continue
  end=next((j for j in range(i+1,len(rows)) if 'During Period ' in rows[j]),len(rows));block=rows[i:end]
  if any('BTC Acquired' in v or 'BTC Purchased' in v or 'BTC Sold' in v for v in block):scoped.extend(block)
 rows=scoped
 sold=bool(row['btc_sold']);prefix=[row['btc_sold'],row['sale_usd'],row['avg_sale_price_usd']] if sold else [row['btc_purchased'],row['purchase_usd'],row['avg_purchase_price_usd']]
 expected=list(map(lambda v:Decimal(str(v)),prefix+[row['btc_held'],row['cost_usd_b'],row['avg_cost_usd']]))
 for source_row in rows:
  values=numeric_row(source_row)
  if len(values)>=6 and values[-6:]==expected:return True
 if any(len(numeric_row(v))>=3 and numeric_row(v)[-3:]==expected[:3] for v in rows) and any(len(numeric_row(v))>=3 and numeric_row(v)[-3:]==expected[-3:] for v in rows):return True
 if not row['btc_purchased'] and not sold:
  phrase=r'during the period (?:between '+re.escape(date_text(row['period_start']))+r' and '+re.escape(date_text(row['period_end']))+r'|from '+re.escape(date_text(row['period_start']))+r' to '+re.escape(date_text(row['period_end']))+r'), Strategy'
  if re.search(phrase+r'[^.]*did not purchase(?: or sell)? any bitcoin',text):return True
 return False

def plain(raw):return ' '.join(html.unescape(re.sub('<[^>]+>',' ',raw)).split())
def date_text(value):
 d=date.fromisoformat(value);return f'{d:%B} {d.day}, {d.year}'
def number_in(value,text):
 n=Decimal(str(value));v=format(n.normalize(),'f');pattern=re.escape(v)+(r'(?:\.0+)?' if '.' not in v else '0*')
 return re.search(r'(?<![\d.])'+pattern+r'(?![\d.])',text.replace(',','')) is not None

def check_extractions(package,analysis=None):
 analysis=analysis or json.loads((package/'evidence/analysis.json').read_text());sources={s['url']:s for s in json.loads((package/'sources.json').read_text())};cache={};table_rows={}
 def document(url):
  if url not in cache:
   s=sources[url];p=package/s['cached_path']
   if hashlib.sha256(p.read_bytes()).hexdigest()!=s['sha256']:raise ValueError('Source archive changed')
   raw=p.read_text();cache[url]=plain(raw);parser=TableRows();parser.feed(raw);table_rows[url]=parser.rows
  return cache[url]
 def period(row,text):
  a,b=date_text(row['period_start']),date_text(row['period_end'])
  if f'During Period {a} to {b}' not in text and f'during the period between {a} and {b}' not in text:raise ValueError('Extracted period absent from named source: '+row['period_end'])
 def values(row,keys,text):
  for k in keys:
   if Decimal(str(row[k])) and not number_in(row[k],text):raise ValueError('Extracted '+k+' absent from named source: '+str(row[k]))
 for row in analysis['holdings']:
  text=document(row['source_url']);period(row,text)
  if not holdings_row_present(row,table_rows[row['source_url']],text):raise ValueError('Extracted BTC/price table row absent from source: '+row['period_end'])
  values(row,['btc_purchased','btc_sold','avg_purchase_price_usd','avg_cost_usd','btc_held','purchase_usd','cost_usd_b'],text)
  if row['btc_purchased'] and not row['avg_purchase_price_usd']:raise ValueError('Positive purchases require an observed average price')
 for row in analysis['bps']:
  text=document(row['source_url'])
  if date_text(row['as_of']) not in text:raise ValueError('BPS observation date absent from source')
  values(row,['bps_sats','btc_held','assumed_diluted_shares_k'],text)
 for row in analysis['cash']:
  text=document(row['source_url'])
  if date_text(row['as_of']) not in text:raise ValueError('Cash observation date absent from source')
  values(row,['usd_reserve','usd_cash'],text)
 monthly={}
 rows=list(csv.DictReader((package/'evidence/atm-inputs.csv').open()));checked=0
 window_start=min(r['period_start'] for r in analysis['holdings']);window_end=max(r['period_end'] for r in analysis['holdings'])
 for row in rows:
  if row['period_start']<window_start or row['period_end']>window_end:continue
  text=document(row['source_url']);period(row,text)
  if row['security']+' Stock' not in text:raise ValueError('ATM security absent from source')
  if not atm_row_present(row,table_rows[row['source_url']]):raise ValueError('Extracted ATM table row absent from named source: '+row['period_end']+' '+row['security'])
  checked+=1
  values(row,['net_proceeds_m'],text)
  key=row['period_end'][:7];monthly.setdefault(key,{});monthly[key][row['security']]=monthly[key].get(row['security'],Decimal(0))+Decimal(row['net_proceeds_m'])
 from derive import monthly_rows,same,check_calendar
 coverage=json.loads((package/'evidence/reporting-period-coverage.json').read_text());check_calendar(analysis,coverage)
 window=[window_start,window_end];complete=[];window_rows=[r for r in rows if window_start<=r['period_start'] and r['period_end']<=window_end]
 urls={r['source_url'] for r in analysis['holdings']}
 for url in urls:
  raw=(package/sources[url]['cached_path']).read_text();found=parsed_atm_rows(raw,url,window);complete+=found
  if not found and not re.search(r'did not sell any shares under its at-the-market offering program',document(url)):raise ValueError('Filing has neither ATM rows nor explicit no-sales statement')
 expected_rows=[atm_tuple(r) for r in window_rows]
 if len(expected_rows)!=len(set(expected_rows)) or len(complete)!=len(set(complete)) or set(complete)!=set(expected_rows):raise ValueError('ATM CSV omits or changes a named filing row')
 if not same(monthly_rows(window_rows,window),analysis['monthly_atm_m']):raise ValueError('Monthly proceeds keys/values differ from complete source rows')
 record_path=package/'evidence/cash-use-record.json'
 if record_path.exists():check_cash_record(json.loads(record_path.read_text()),document)
 quotes=package/'evidence/definition-quotes.json'
 if quotes.exists():
  for q in json.loads(quotes.read_text()):
   if plain(q['quote']) not in document(q['source_url']):raise ValueError('Definition quote absent from its named archived filing')
 notes=json.loads((package/'evidence/notes-source-extract.json').read_text());text=document(notes['url'])
 for passage in notes['passages'].values():
  if plain(passage) not in text:raise ValueError('Definition extract absent from archived website response')
 return {'holdings_rows':len(analysis['holdings']),'atm_rows':checked,'definition_passages':len(notes['passages']),'scope':'Named-source date and numeric-token presence; semantic source interpretation remains independent review.'}

def check_cash_record(record,document):
 """The typed cash-use record must be the archived 8-K sentence, and its amount/security parsed from that sentence."""
 quote=plain(record['source_quote']);text=document(record['source_url'])
 if quote not in text:raise ValueError('Cash-use quote absent from its named archived filing')
 a,b=map(date_text,record['observed_period'])
 if not re.search(r'during the period (?:from|between) '+re.escape(a)+r' (?:to|and) '+re.escape(b)+r', '+re.escape(quote),text,re.I):raise ValueError('Cash-use observed period differs from the period its filing sentence states')
 amounts=[Decimal(v.replace(',','')) for v in re.findall(r'\$([\d,]+(?:\.\d+)?) million',quote)]
 securities=set(re.findall(r'\b(MSTR|STR[A-Z]) Stock\b',quote))
 if record['unit']!='USD million' or amounts!=[Decimal(str(record['amount']))]:raise ValueError('Cash-use amount differs from its quoted filing sentence')
 if securities!={record['security']}:raise ValueError('Cash-use security differs from its quoted filing sentence')
 if date_text(record['filed']) not in text and record['filed'].replace('-','') not in record['source_url']:raise ValueError('Cash-use filing date not evidenced by its named filing')

def parsed_atm_rows(raw,source_url,window):
 from datetime import datetime
 parser=TableRows();parser.feed(raw);period=None;active=False;out=[]
 pattern=r'During Period ([A-Za-z]+ \d{1,2}, \d{4}) to ([A-Za-z]+ \d{1,2}, \d{4})'
 for text in parser.rows:
  m=re.search(pattern,text)
  if m:period=[datetime.strptime(v,'%B %d, %Y').date().isoformat() for v in m.groups()];active=False
  if 'Net Proceeds' in text and 'Available for Issuance' in text:active=True;continue
  if text.startswith('Total'):active=False
  match=re.match(r'(MSTR|STR[FCKDE]) Stock',text)
  if not active or not period or not match or period[0]<window[0] or period[1]>window[1]:continue
  values=numeric_row(text.split(' Stock',1)[1])
  if len(values)<4:raise ValueError('Incomplete ATM source row')
  out.append((period[0],period[1],match.group(1),*values[-4:],source_url))
 return out

def atm_tuple(r):return (r['period_start'],r['period_end'],r['security'],*[Decimal(r[k]) for k in ['shares_sold','notional_m','net_proceeds_m','available_m']],r['source_url'])
