#!/usr/bin/env python3
"""Read-only structural and exact-receipt check. No network, model calls or approval."""
import argparse
import json
from pathlib import Path

from post_packet import inspect


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('packets', type=Path, nargs='+')
    parser.add_argument('--require-review', action='store_true')
    args = parser.parse_args()
    failed = False
    for path in args.packets:
        try:
            report = inspect(path)
            failed |= bool(report['holds']) and (args.require_review or report['stage'] == 'review')
            print(json.dumps({'path': str(path), **report}, ensure_ascii=False))
        except (ValueError, KeyError, TypeError, OSError, AttributeError) as error:
            print(json.dumps({'path': str(path), 'status': 'invalid', 'error': str(error)}))
            failed = True
    return int(failed)


if __name__ == '__main__':
    raise SystemExit(main())
