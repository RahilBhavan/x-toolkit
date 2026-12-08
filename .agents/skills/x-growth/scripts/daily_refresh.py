"""Existing source refreshes; needs come exclusively from live plan occurrences."""
import datetime as dt
import re
import shutil
import subprocess
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[4]
DAILY = REPO / 'exports/content-weekly/daily'
DAT = Path.home() / 'projects/dat-accretion'
BMNR_REFRESH = REPO / 'exports/content-studio/outbox/2026-10-20-eth-per-share/build/monday_refresh.py'


def run(command, timeout, cwd=None):
    try:
        result = subprocess.run(command, capture_output=True, text=True, timeout=timeout, cwd=cwd)
        return result.returncode, result.stdout + result.stderr
    except subprocess.TimeoutExpired:
        return 'timeout', 'Source refresh timed out; inspect local refresh output before retrying.'


def refresh_bitmine(day):
    for weeks in (1, 2, 3):
        code, output = run([sys.executable, '-B', str(BMNR_REFRESH), '--since', day.isoformat(),
                            '--weeks', str(weeks), '--no-cards'], 900)
        if code == 3:
            return 'NO FILING YET', output
        appended = re.search(r'Row appended: (\S+) ETH ([\d,]+)', output)
        if appended:
            return f'OK week {appended.group(1)}, {appended.group(2)} ETH (catch-up weeks={weeks})', output
        counts = re.search(r'rows (\d+) -> (\d+); expected exactly', output)
        if not (counts and int(counts.group(2)) - int(counts.group(1)) > weeks):
            break
    failure = re.search(r'FAIL: (.*)', output)
    return f'BROKE: {failure.group(1)[:300] if failure else "see log"}', output


def refresh_strategy(day):
    # Source data is copied; never alter dat-accretion's tracked source tree.
    work = DAILY / day.isoformat() / '_strategy-data'
    shutil.rmtree(work, ignore_errors=True)
    shutil.copytree(DAT / 'data', work)
    code, output = run([str(DAT / '.venv/bin/python'), '-B', '-m', 'dat.refresh', str(work)], 900, cwd=DAT)
    if 'HTTP Error 429' in output:
        return 'RATE LIMITED by the price feed; rerun refresh in a few minutes', output
    last = max((r.split(',')[1] for r in (work / 'stated.csv').read_text().splitlines()[1:]
                if r.startswith('MSTR')), default='?')
    verdict = {0: 'OK', 2: 'OK, but a 10-Q/10-K needs a manual reanchor'}.get(code, f'BROKE (exit {code})')
    return f'{verdict}; latest Strategy week in data {last}', output


def refresh_live(view, day):
    from hub.x_series import current
    log_dir = DAILY / day.isoformat() / '_logs'
    log_dir.mkdir(parents=True, exist_ok=True)
    needs = {current(row['series']) for row in view['rows']}
    results = {}
    for series, name, operation in [('Wei Math', 'BitMine', refresh_bitmine),
                                    ('Sat Math', 'Strategy', refresh_strategy)]:
        if series in needs:
            verdict, output = operation(day)
            (log_dir / (name.lower() + '.log')).write_text(output)
            results[name] = verdict
            print(f'{name}: {verdict}')
    if not results:
        print('No live event-source series in this window needs a supported refresh.')
    return int(any(v.startswith('BROKE') for v in results.values()))
