#!/usr/bin/env python3
"""Compare the live lane renderer with up to two local candidate styles."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys

DESK = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(DESK))
from xdesk.card import render


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('ids', nargs='+')
    parser.add_argument('--candidate', action='append', required=True, metavar='DESIGN_MODULE')
    parser.add_argument('--out', type=Path, required=True, help='New evidence directory')
    args = parser.parse_args()
    if len(set(args.ids)) != len(args.ids) or any(not re.fullmatch(r'[a-z]+-\d+', card) for card in args.ids):
        parser.error('use distinct bank IDs such as rwa-008')
    if len(args.candidate) > 2 or any(not re.fullmatch(r'[a-z][a-z0-9_]*', name) for name in args.candidate):
        parser.error('use one or two local design module names')
    if len(set(args.candidate)) != len(args.candidate) or 'control' in args.candidate:
        parser.error('candidate names must be distinct and different from control')
    out = args.out.resolve()
    out.mkdir(parents=True, exist_ok=False)
    cases = [('control', None)] + [(name, f'd:{name}') for name in args.candidate]
    records, cards = [], []
    for card in args.ids:
        original_spec = DESK / 'cards' / f'{card}.json'
        spec_sha = hashlib.sha256(original_spec.read_bytes()).hexdigest()
        for name, style in cases:
            result = render(card, out / name, style)
            png = Path(result['png'])
            cards.append(png)
            records.append({
                'bank': card, 'design': name, 'spec_sha256': spec_sha,
                'png': str(png.relative_to(out)),
                'png_sha256': hashlib.sha256(png.read_bytes()).hexdigest(),
                'problems': result['problems'], 'marks': result['marks'],
            })
        if hashlib.sha256(original_spec.read_bytes()).hexdigest() != spec_sha:
            raise RuntimeError(f'{card} changed while the comparison was rendering')
    for name, background in [('dark', '#121212'), ('light', '#ffffff')]:
        subprocess.run(['magick', 'montage', *map(str, cards), '-thumbnail', '310x', '-tile',
                        f'{len(cases)}x', '-geometry', '+10+10', '-background', background,
                        str(out / f'{name}.png')], check=True)
    subprocess.run(['magick', str(out / 'light.png'), '-colorspace', 'Gray', '-depth', '8',
                    str(out / 'grayscale.png')], check=True)
    (out / 'checks.json').write_text(json.dumps(records, indent=2) + '\n')
    print(f'{len(records)} renders. Evidence: {out}')
    return any(record['problems'] for record in records)


if __name__ == '__main__':
    raise SystemExit(main())
