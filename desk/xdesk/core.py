"""Shared paths, config, time, the CSV log and the take bank."""
import csv, datetime as dt, json, os, re
from pathlib import Path
from zoneinfo import ZoneInfo

HERE = Path(os.environ.get('XDESK_HOME') or Path(__file__).resolve().parents[1])
CFG = json.loads((HERE / 'config.json').read_text())
PATH_KEYS = ('hub', 'ledger', 'factory', 'factory_scripts', 'preflight', 'private_dir', 'metrics_script')
for key in PATH_KEYS:
    CFG[key] = str((HERE / CFG[key]).resolve())
SCHED = json.loads((HERE / 'schedule.json').read_text())
TZ = ZoneInfo(CFG['timezone'])
LOG, OUT = HERE / 'log', HERE / 'out'
POSTS, REPLIES = LOG / 'posts.csv', LOG / 'replies.csv'
PCOLS = ['logged_at', 'date', 'lane', 'tier', 'kind', 'url', 'status_id', 'target', 'parent_url', 'bank_id', 'via', 'note']
RCOLS = ['logged_at', 'date', 'count']
URL = re.compile(r'^https?://(?:www\.|mobile\.)?(?:x|twitter)\.com/(\w{1,15})/status/(\d{6,25})(?:[/?#].*)?$')
DAYS = ['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun']
TWITTER_EPOCH_MS = 1288834974657


def now():
    fixed = os.environ.get('XDESK_NOW')     # tests pin the clock (ISO time, desk timezone)
    return dt.datetime.fromisoformat(fixed).replace(tzinfo=TZ) if fixed else dt.datetime.now(TZ)
def day(s=None): return dt.date.fromisoformat(s) if s else now().date()


def private_dir():
    """Git-ignored hub data folder for the target lists (handles stay out of this repo)."""
    p = Path(os.environ.get('XDESK_PRIVATE') or CFG['private_dir']); p.mkdir(parents=True, exist_ok=True); return p


def parse_status(url):
    """(handle, status_id, canonical url) for an x.com/twitter.com status link, else None."""
    m = URL.match((url or '').strip())
    return (m.group(1), m.group(2), f'https://x.com/{m.group(1)}/status/{m.group(2)}') if m else None


def status_time(status_id):
    """Post time decoded from the status id (X ids carry their creation time)."""
    ms = (int(status_id) >> 22) + TWITTER_EPOCH_MS
    return dt.datetime.fromtimestamp(ms / 1000, dt.timezone.utc).astimezone(TZ)


def rows(path):
    if not path.exists(): return []
    with path.open() as f: return list(csv.DictReader(f))


def append(path, cols, row):
    path.parent.mkdir(parents=True, exist_ok=True); new = not path.exists()
    with path.open('a', newline='') as f:
        w = csv.DictWriter(f, fieldnames=cols)
        if new: w.writeheader()
        w.writerow({k: row.get(k, '') for k in cols})


# ---- take bank: bank/<lane>.md, blocks start with "## <id>"; a "used:" line retires one
META = r'^(source|used|status|checked|note): *(.*)$'


def bank(lane=None):
    out = []
    for p in sorted((HERE / 'bank').glob('*.md')):
        if lane and p.stem != lane: continue
        for blk in re.split(r'^## ', p.read_text(), flags=re.M)[1:]:
            head, _, body = blk.partition('\n')
            meta = dict(re.findall(META, body, re.M))
            text = re.sub(META + r'\n?', '', body, flags=re.M).strip()
            out.append({'id': head.strip(), 'lane': p.stem, 'text': text, **meta})
    return out


def take(bank_id): return next((b for b in bank() if b['id'] == bank_id), None)
def ready(lane=None): return [b for b in bank(lane) if not b.get('used') and b.get('status', 'ready') == 'ready']


def mark_used(bank_id, sid):
    for p in (HERE / 'bank').glob('*.md'):
        s = p.read_text()
        new = re.sub(rf'^(## {re.escape(bank_id)}\n)(?!used:)', rf'\1used: {sid}\n', s, count=1, flags=re.M)
        if new != s: p.write_text(new); return True
    return False


def write_json(path, obj):
    path.parent.mkdir(parents=True, exist_ok=True); tmp = path.with_suffix(path.suffix + '.part')
    tmp.write_text(json.dumps(obj, indent=1, ensure_ascii=False) + '\n'); tmp.replace(path)
