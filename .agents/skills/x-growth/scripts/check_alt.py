#!/usr/bin/env python3
"""Check selected alt/image invariants; independent semantic review is still required."""
import argparse
import json
import re
from pathlib import Path


def normal(text):
    return re.sub(r'\s+', ' ', text).strip().casefold()


def check(brief):
    title, alt = normal(brief['title']), normal(brief['alt'])
    errors = []
    if not title or not alt.startswith(title):
        errors.append('alt must begin with the actual title, including its outcome')
    for value in brief.get('displayed_values', []):
        pattern = r'(?<![\w.,+\-−])' + re.escape(normal(value)) + r'(?!\w|[.,]\d)'
        if not re.search(pattern, alt):
            errors.append(f'displayed value missing from alt: {value}')
    for phrase in brief.get('required_phrases', []):
        if normal(phrase) not in alt or normal(phrase) not in normal(brief['source_text']):
            errors.append(f'time/scope phrase missing from alt or source note: {phrase}')
    return {'id': brief['id'], 'passed': not errors, 'errors': errors}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('briefs', nargs='+', type=Path)
    args = parser.parse_args()
    try:
        reports = [check(json.loads(p.read_text())) for p in args.briefs]
    except (OSError, ValueError, KeyError, TypeError) as exc:
        parser.error(str(exc))
    print(json.dumps(reports, indent=2))
    return 0 if all(r['passed'] for r in reports) else 1


if __name__ == '__main__':
    raise SystemExit(main())
