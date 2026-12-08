# design-owner: client:Strategy because this checks the machine that builds its treasury drafts.
"""Check that this computer can run the Strategy factory: Python, renderers, Pango text metrics, bundled fonts,
writable data folders and (with --online) SEC EDGAR access with an identifying User-Agent. Prints JSON; exit 0 only if
every required check passes. Changes nothing.

Usage: doctor.py [--factory DIR] [--online]
"""
import argparse, json, os, shutil, subprocess, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent; SKILLS = HERE.parents[1]
INSTALL = 'Debian/Ubuntu: sudo apt-get install -y python3 librsvg2-bin poppler-utils imagemagick libpango-1.0-0 libpangocairo-1.0-0 libcairo2'

def run(args):
    try: return subprocess.run(args, capture_output=True, text=True, timeout=60).returncode == 0
    except Exception: return False

def main(factory, online):
    c = {}
    f = Path(factory); c['python>=3.10'] = sys.version_info >= (3, 10)
    c['factory folder writable'] = f.exists() and os.access(f, os.W_OK)
    c['rsvg-convert'] = bool(shutil.which('rsvg-convert')) and run(['rsvg-convert', '--version'])
    c['pdffonts (poppler)'] = bool(shutil.which('pdffonts'))
    c['imagemagick (magick or montage)'] = bool(shutil.which('magick') or shutil.which('montage'))
    try:
        sys.path.insert(0, str(SKILLS / 'strategy-treasury-social/scripts/infographics')); from metrics import measure
        c['pango text metrics'] = measure('Strategy 850,364 BTC', 54, 600)['advance'] > 100
    except Exception as e:
        c['pango text metrics'] = False; c['pango error'] = str(e)[:200]
    fonts = list((SKILLS.parent / 'data/template/assets/native').glob('*.ttf')) + list((SKILLS.parent / 'data/template/assets/native').glob('*.otf'))
    c['bundled Inter fonts'] = bool(fonts) or (SKILLS.parent / 'data/template').exists() is False
    for k in ('strategy-treasury-social/scripts/infographics/build.py', 'dataviz/scripts/check_palette.py', 'strategy-treasury-factory/scripts/factory.py'):
        c[f'file {k}'] = (SKILLS / k).exists()
    cfg = f / 'config.json'
    ua = os.environ.get('SEC_USER_AGENT') or (json.loads(cfg.read_text()).get('sec_user_agent', '') if cfg.exists() else '')
    package = (SKILLS.parent / 'data/template').exists()  # the portable install publishes, so its setup must be complete
    roster = [l.strip() for l in (f / 'APPROVERS.txt').read_text().splitlines() if l.strip() and not l.strip().startswith('#')] if (f / 'APPROVERS.txt').exists() else []
    if package:
        import re
        c['SEC contact configured (factory.py configure)'] = '@' in ua and '_' not in ua and 'example.com' not in ua
        c['approvers listed in APPROVERS.txt'] = bool(roster) and all(re.fullmatch(r"[^\W\d_][\w.'-]*( [^\W\d_][\w.'-]*)+", n) and '_' not in n and 'REPLACE' not in n.upper() for n in roster)
    warn = [] if ('@' in ua) else ['Set the SEC contact: factory.py configure --sec-contact "<Organisation> <contact email>" (SEC fair-access policy).']
    if online:
        import urllib.request
        try:
            req = urllib.request.Request('https://data.sec.gov/submissions/CIK0001050446.json', headers={'User-Agent': ua or 'OperationsHub research bot/1.0'})
            c['SEC EDGAR reachable'] = urllib.request.urlopen(req, timeout=30).status == 200
        except Exception as e:
            c['SEC EDGAR reachable'] = False; c['edgar error'] = str(e)[:200]
    ok = all(v for k, v in c.items() if isinstance(v, bool))
    print(json.dumps({'ok': ok, 'checks': c, 'warnings': warn, 'install_hint': None if ok else INSTALL}, indent=1))
    return ok

if __name__ == '__main__':
    p = argparse.ArgumentParser(); p.add_argument('--factory', default=str(SKILLS.parent / 'data/factory')); p.add_argument('--online', action='store_true'); a = p.parse_args()
    sys.exit(0 if main(a.factory, a.online) else 1)
