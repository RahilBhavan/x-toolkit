"""The six @Bhavanzim X series, shared by the hub and the content skills.

docs/specs/x-series-by-target.md is the editorial authority; tests/test_x_series.py keeps the two in step.
Renamed series stay readable in history: old schedule titles, packages and outcomes keep their label."""

ACTIVE = ('Sat Math', 'Wei Math', 'Receipts', 'Requested', 'Held Out', 'One Lever')

# Oct 28, 2026: Rahil chose these names for the series that ran under the old ones.
RENAMED = {'Sats per Share': 'Sat Math', 'ETH per Share': 'Wei Math', 'Onchain Receipts': 'Receipts',
           'Eval Log': 'Held Out', 'Spec It': 'One Lever', 'Drag the Number': 'One Lever'}

# Morning anchor series, Monday first.
RHYTHM = ('Sat Math', 'Wei Math', 'Receipts', 'Requested', 'Held Out', 'One Lever', 'Receipts')


def current(name):
    return RENAMED.get(name, name) if isinstance(name, str) else name
