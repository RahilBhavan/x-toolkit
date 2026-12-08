#!/usr/bin/env python3
"""Install (or --remove) the X desk systemd user timers. Each runs one deterministic desk command, no model call.

Until notify.json exists (desk.py notify-setup), messages are saved to out/outbox/ and sent to the Mac as notifications.
Every --send run also runs the health check, so a broken link raises an xdesk.alert.
"""
import subprocess, sys
from pathlib import Path

DESK = Path(__file__).resolve().parents[1]
UNIT = Path.home() / '.config/systemd/user'
JOBS = {  # name: (OnCalendar, desk args)
    'morning': ('*-*-* 07:45:00', 'coach morning --send'),
    'model-drafts': ('*-*-* 07:45:00', 'models --current-affairs --refresh --send'),
    'check-1300': ('*-*-* 13:00:00', 'coach check 13:00 --send'),
    'check-1830': ('*-*-* 18:30:00', 'coach check 18:30 --send'),
    'check-2100': ('*-*-* 21:00:00', 'coach check 21:00 --send'),
    'log': ('*-*-* 23:30:00', 'coach log --send'),
    'sunday': ('Sun *-*-* 17:00:00', 'coach sunday --send'),
    # every :15 and :45, 07:15-20:45: hand over any batch slot starting in the next 30 min (works for any slot times)
    'slot': ('*-*-* 07..20:15,45:00', 'coach slot --send'),
    # Grok reads what the lanes are talking about; the angle writer answers with checked quotes and originals
    'trends-1030': ('*-*-* 10:30:00', 'coach trends 10:30 --send'),
    'trends-1530': ('*-*-* 15:30:00', 'coach trends 15:30 --send'),
    # new T3 projects would send every finished thread to the phone; skip their finishes (questions/failures still come)
    'tots-filter': ('*-*-* 06:50:00', 'tots-filter'),
    'digest': ('Sun *-*-* 16:30:00', 'digest'),
}
OLD = ['slot-0815', 'slot-1145', 'slot-1545', 'slot-1945']   # replaced by 'slot' (Nov 28)


def sh(*a): subprocess.run(['systemctl', '--user', *a], check=True)


def drop(names):
    for n in names:
        subprocess.run(['systemctl', '--user', 'disable', '--now', f'x-desk-{n}.timer'], capture_output=True)
        for k in ('service', 'timer'): (UNIT / f'x-desk-{n}.{k}').unlink(missing_ok=True)


def install(names=None):
    UNIT.mkdir(parents=True, exist_ok=True)
    if names is None:
        drop(OLD)
        names = JOBS
    for name in names:
        cal, args = JOBS[name]
        (UNIT / f'x-desk-{name}.service').write_text(
            f'[Unit]\nDescription=X desk {name}\n\n[Service]\nType=oneshot\nWorkingDirectory={DESK}\n'
            f'Environment=TZ=America/Detroit\nExecStart=/usr/bin/python3 {DESK}/desk.py {args}\n')
        (UNIT / f'x-desk-{name}.timer').write_text(
            f'[Unit]\nDescription=X desk {name}\n\n[Timer]\nOnCalendar={cal} America/Detroit\nPersistent=false\n\n'
            f'[Install]\nWantedBy=timers.target\n')
    sh('daemon-reload'); sh('enable', '--now', *[f'x-desk-{n}.timer' for n in names])


def remove():
    sh('disable', '--now', *[f'x-desk-{n}.timer' for n in JOBS])
    for n in JOBS:
        for k in ('service', 'timer'): (UNIT / f'x-desk-{n}.{k}').unlink(missing_ok=True)
    sh('daemon-reload')


if __name__ == '__main__':
    if '--remove' in sys.argv:
        remove()
    else:
        names = sys.argv[1:] or None
        if names and any(name not in JOBS for name in names):
            raise SystemExit('Unknown job. Available jobs: ' + ', '.join(JOBS))
        install(names)
