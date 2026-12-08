#!/usr/bin/env python3
"""Compatibility entry point. Legacy READY files are not operational authority."""
import argparse
import datetime as dt
import importlib
import json
import os
from pathlib import Path
import sys
from zoneinfo import ZoneInfo

REPO = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(REPO))
from hub.content_readiness import ContentReadiness


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('command', choices=('status', 'refresh', 'check', 'send', 'alarm'))
    parser.add_argument('--date', type=dt.date.fromisoformat)
    parser.add_argument('--days', type=int, default=2)
    parser.add_argument('--minutes', type=int, default=90)
    args = parser.parse_args()
    if args.command in ('send', 'alarm'):
        print('Disabled legacy action: use the live connector readiness and explicit reviewed handoff workflow. '
              'No transfer, notification or source mutation performed.', file=sys.stderr)
        return 2
    factory = os.environ.get('CONTENT_READINESS_BACKEND')
    try:
        if factory:
            module, name = factory.split(':', 1)
            backend = getattr(importlib.import_module(module), name)()
        else:
            from hub.content_readiness_backend import configured_readiness
            backend = configured_readiness()
        zone = ZoneInfo(backend.timezone)
        day = args.date or dt.datetime.now(zone).date()
        if args.days < 1:
            raise ValueError('days must be positive')
        start = dt.datetime.combine(day, dt.time(), zone)
        end = dt.datetime.combine(day + dt.timedelta(days=1 if args.command == 'refresh' else args.days), dt.time(), zone)
        reader = ContentReadiness(backend) if factory else backend
        result = reader.read({'start': start.isoformat(), 'end': end.isoformat()})
        if args.command == 'refresh':
            from daily_refresh import refresh_live
            return refresh_live(result, day)
        print(json.dumps(result, indent=2))
        return 0
    except Exception as error:
        print(f'Live readiness unavailable: {error}. Repair the authoritative adapter; do not use READY files.', file=sys.stderr)
        return 2


if __name__ == '__main__':
    sys.exit(main())
