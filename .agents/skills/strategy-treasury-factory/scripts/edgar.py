# design-owner: client:Strategy because this archives its public filings for draft posts.
"""Read-only SEC EDGAR intake for Strategy Inc. (CIK 1050446): list filings, archive primary documents with hashes.

Usage:
  edgar.py list --since 2026-11-01 [--forms 8-K,10-Q,10-K]
  edgar.py fetch --root FACTORY --since 2026-11-01      # archives new filings, updates FACTORY/sources.json
Nothing is posted or sent. Requests are throttled well under SEC's fair-access limit and use a generic client name
(no personal contact details).
"""
import argparse, hashlib, json, time, urllib.request
from datetime import date
from pathlib import Path

CIK = '1050446'
import os
# SEC asks automated clients to identify themselves; set SEC_USER_AGENT to your organisation and contact address.
UA = os.environ.get('SEC_USER_AGENT', 'OperationsHub research bot/1.0')
SUBMISSIONS = f'https://data.sec.gov/submissions/CIK{int(CIK):010d}.json'

def get(url):
    req = urllib.request.Request(url, headers={'User-Agent': UA, 'Accept-Encoding': 'identity'})
    with urllib.request.urlopen(req, timeout=60) as r:
        body = r.read()
    time.sleep(0.25)
    return body

FORMS = ('8-K', '8-K/A', '10-Q', '10-Q/A', '10-K', '10-K/A')  # amendments too: they can change a stated number

def filings(since, forms=FORMS):
    recent = json.loads(get(SUBMISSIONS))['filings']['recent']
    out = []
    for i, form in enumerate(recent['form']):
        if form in forms and recent['filingDate'][i] >= since:
            acc = recent['accessionNumber'][i]
            out.append({'form': form, 'filed': recent['filingDate'][i], 'report_date': recent['reportDate'][i] or recent['filingDate'][i], 'accession': acc,
                        'url': f"https://www.sec.gov/Archives/edgar/data/{CIK}/{acc.replace('-', '')}/{recent['primaryDocument'][i]}"})
    return sorted(out, key=lambda f: (f['filed'], f['accession']))

def contact(root):
    """SEC contact: SEC_USER_AGENT, else FACTORY/config.json sec_user_agent (written once by `factory.py configure`)."""
    global UA
    cfg = Path(root) / 'config.json'
    if not os.environ.get('SEC_USER_AGENT') and cfg.exists(): UA = json.loads(cfg.read_text()).get('sec_user_agent') or UA

def fetch(root, since, forms=FORMS):
    contact(root); root = Path(root); arch = root / 'archive'; arch.mkdir(parents=True, exist_ok=True)
    reg_path = root / 'sources.json'
    reg = json.loads(reg_path.read_text()) if reg_path.exists() else []
    have = {s['id'] for s in reg}; added = []
    for f in filings(since, forms):
        sid = 'SEC-' + f['accession'].replace('-', '')
        if sid in have:
            continue
        body = get(f['url']); path = arch / f'{sid}.txt'; path.write_bytes(body)
        reg.append({'id': sid, 'title': f"Strategy SEC {f['form']}", 'form': f['form'], 'url': f['url'], 'filed': f['filed'], 'as_of': f['report_date'],
                    'retrieved': date.today().isoformat(), 'publisher': 'Strategy Inc / SEC EDGAR', 'cached_path': str(path.relative_to(root)),
                    'sha256': hashlib.sha256(body).hexdigest()})
        added.append(sid)
        # Press releases and decks ride as EX-99 exhibits; archive them beside the filing.
        base = f['url'].rsplit('/', 1)[0]
        # A failed index read must not register the filing without its exhibits (the weekly data often lives in EX-99):
        # raise, so nothing is recorded and the next run fetches the whole filing again.
        items = json.loads(get(base + '/index.json'))['directory']['item']
        for it in items:
            name = it['name']
            if 'ex99' in name.lower().replace('-', '').replace('_', '') and name.lower().endswith(('.htm', '.html', '.txt')):
                eb = get(base + '/' + name); eid = f'{sid}-{Path(name).stem}'; ep = arch / f'{eid}.txt'; ep.write_bytes(eb)
                reg.append({'id': eid, 'title': f"Strategy SEC {f['form']} exhibit {name}", 'form': f['form'] + ' EX-99', 'url': base + '/' + name, 'filed': f['filed'],
                            'as_of': f['report_date'], 'retrieved': date.today().isoformat(), 'publisher': 'Strategy Inc / SEC EDGAR',
                            'cached_path': str(ep.relative_to(root)), 'sha256': hashlib.sha256(eb).hexdigest(), 'exhibit_of': sid})
                added.append(eid)
    reg_path.write_text(json.dumps(sorted(reg, key=lambda s: (s.get('filed', ''), s['id'])), indent=1) + '\n')
    return added

if __name__ == '__main__':
    p = argparse.ArgumentParser(); p.add_argument('cmd', choices=['list', 'fetch']); p.add_argument('--since', required=True)
    p.add_argument('--root'); p.add_argument('--forms', default=','.join(FORMS)); a = p.parse_args()
    forms = tuple(a.forms.split(','))
    if a.root: contact(a.root)
    if a.cmd == 'list':
        for f in filings(a.since, forms): print(f['filed'], f['form'], f['accession'], f['url'])
    else:
        print(json.dumps({'added': fetch(a.root, a.since, forms)}))
