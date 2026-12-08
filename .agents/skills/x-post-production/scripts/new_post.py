#!/usr/bin/env python3
"""Create an incomplete managed draft; never creates approval/check receipts."""
import argparse
import json
import shutil
from pathlib import Path

from post_packet import sha


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('directory', type=Path)
    ap.add_argument('--copy', type=Path, required=True)
    ap.add_argument('--account', choices=('personal', 'strategy'), required=True)
    ap.add_argument('--producer', required=True)
    ap.add_argument('--reader', required=True)
    ap.add_argument('--takeaway', required=True)
    ap.add_argument('--identity-version')
    a = ap.parse_args()
    if not a.copy.is_file():
        ap.error('Copy input is missing')
    bundle = Path(__file__).resolve().parents[2] / 'rahil-design'
    if a.account == 'personal':
        identity = {'owner': 'rahil-design', 'version': (bundle / 'VERSION').read_text().strip(),
                    'tokens_sha256': sha(bundle / 'assets/tokens.json')}
    else:
        if not a.identity_version or not a.identity_version.strip():
            ap.error('Strategy needs --identity-version from verified dated brand evidence')
        identity = {'owner': 'strategy-software-social', 'version': a.identity_version}
    try:
        a.directory.mkdir(parents=True, exist_ok=False)
    except FileExistsError:
        ap.error('Directory exists; revise its existing packet instead')
    shutil.copyfile(a.copy, a.directory / 'copy.txt')
    packet = {'schema_version': 1, 'id': a.directory.name, 'stage': 'draft', 'producer': a.producer,
              'account': a.account, 'identity': identity, 'reader': a.reader, 'takeaway': a.takeaway,
              'format': 'text', 'visual_kind': 'none', 'claims': [],
              'artifacts': [{'role': 'copy', 'path': 'copy.txt', 'sha256': sha(a.directory / 'copy.txt')}],
              'checks': [], 'reviews': []}
    path = a.directory / 'post-review.json'
    path.write_text(json.dumps(packet, ensure_ascii=False, indent=2) + '\n')
    print(f'Draft created: {path}. Claims unassessed; checks/reviews pending. Run check_post.py.')


if __name__ == '__main__':
    main()
