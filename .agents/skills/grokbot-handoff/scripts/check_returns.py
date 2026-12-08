"""Receive Taildropped results from the Mac and list Grok review receipts for the selected packages.

    python3 .agents/skills/grokbot-handoff/scripts/check_returns.py
"""
import json, subprocess
from pathlib import Path

REPO = Path(__file__).resolve().parents[4]
RETURNS = REPO / 'exports/grokbot-handoff/returns'
CONFIG = json.loads((REPO / 'data/content-connector/config.json').read_text())


def main():
    RETURNS.mkdir(parents=True, exist_ok=True)
    pulled = subprocess.run(['python3', str(REPO / 'scripts/cross_host/link.py'), 'pull'],
                            capture_output=True, text=True, timeout=180)
    print('handoff pull:', (pulled.stdout + pulled.stderr).strip() or 'nothing')
    for result in sorted((Path.home() / 'handoff/from-mac/grokbot').glob('*.json')):
        (RETURNS / result.name).write_bytes(result.read_bytes())
    got = subprocess.run(['tailscale', 'file', 'get', '--conflict=rename', str(RETURNS)],
                         capture_output=True, text=True, timeout=60)
    print('taildrop inbox:', (got.stdout + got.stderr).strip() or 'nothing new')
    for path in sorted(RETURNS.glob('*.json')):
        try:
            data = json.loads(path.read_text())
        except ValueError:
            print(f'  {path.name}: not JSON')
            continue
        steps = data.get('steps', {})
        print(f"  {path.name}: {data.get('finished_at', '?')} mac_user={data.get('mac_user', '?')} "
              + ', '.join(f'{k}={v}' for k, v in steps.items()))
        for note in data.get('blocked', []):
            print(f'    blocked: {note}')
    index = json.loads(Path(CONFIG['index']).read_text())
    packages = Path(CONFIG['packages'])
    receipts = 0
    for episode, revision in sorted(index.items()):
        for receipt in sorted((packages / revision / 'reviews').glob('*.json')):
            r = json.loads(receipt.read_text())
            receipts += 1
            print(f"  review {episode} {revision[:12]}: {r['decision']} ref={r.get('external_run_ref')} "
                  f"checks={sum(r['checks'].values())}/{len(r['checks'])}")
    print(f'review receipts on current packages: {receipts}')


if __name__ == '__main__':
    main()
