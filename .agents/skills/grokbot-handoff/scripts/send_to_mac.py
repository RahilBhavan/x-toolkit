"""Send one structured command to the Mac's T3 thread over its webhook. Never prints the URL.

    python3 .agents/skills/grokbot-handoff/scripts/send_to_mac.py <action> [--note TEXT]
Actions: status, probe, fetch_kit, start_proof, check_proof. The Mac skill accepts only these.
fetch_kit tells the Mac to pick up the newest kit from its Taildrop inbox (send it first with deliver.sh).
"""
import argparse, json, urllib.request
from datetime import datetime, timezone
from pathlib import Path

REPO = Path(__file__).resolve().parents[4]
CHANNEL = REPO / 'data/grokbot-handoff/mac-channel.json'
KIT = REPO / 'exports/grokbot-handoff/general/kit/KIT.json'
ACTIONS = ('status', 'probe', 'fetch_kit', 'start_proof', 'check_proof')


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('action', choices=ACTIONS)
    ap.add_argument('--note', default='')
    args = ap.parse_args()
    if not CHANNEL.exists():
        raise SystemExit('No Mac channel yet. The Mac T3 thread sends its webhook URL in a "hello" message first.')
    url = json.loads(CHANNEL.read_text())['mac_webhook_url']
    if not url.startswith('https://relay.t3.codes/v1/hooks/'):
        raise SystemExit('Stored Mac channel URL is not a T3 relay hook; refusing to send.')
    kit = json.loads(KIT.read_text()) if KIT.exists() else {}
    body = {'kind': 'command', 'action': args.action, 'sent_at': datetime.now(timezone.utc).isoformat(),
            'kit_plan_revision': kit.get('plan_revision'), 'proof_episode': kit.get('proof_episode'),
            'proof_package': kit.get('proof_package'), 'note': args.note[:500]}
    req = urllib.request.Request(url, json.dumps(body).encode(), {'Content-Type': 'application/json'}, method='POST')
    with urllib.request.urlopen(req, timeout=30) as r:
        print(f'sent {args.action}: HTTP {r.status}')


if __name__ == '__main__':
    main()
