"""Compare X's published ranking defaults with the values this skill is pinned to.

Read-only. Fetches home-mixer/params/param.rs from GitHub (or reads a local copy)
and reports every pinned parameter that changed, appeared or disappeared.

    python .agents/skills/x-growth/scripts/check_weights.py
    python .agents/skills/x-growth/scripts/check_weights.py --ref <sha>
    python .agents/skills/x-growth/scripts/check_weights.py --file /path/to/param.rs

Exit code 0 when everything matches, 1 when something drifted, 2 on fetch errors.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
import urllib.request
from pathlib import Path

PINNED = Path(__file__).resolve().parent.parent / "references" / "weights-pinned.json"
PARAM = re.compile(r'param!\(\s*(\w+)\s*,\s*\w+\s*,\s*"[^"]+"\s*,\s*([^)]+?)\s*,?\s*\)', re.S)


def parse_params(source: str) -> dict[str, str]:
    return {m.group(1): m.group(2).replace("_", "").strip() for m in PARAM.finditer(source)}


def fetch(url: str) -> str:
    req = urllib.request.Request(url, headers={"User-Agent": "x-growth-skill"})
    with urllib.request.urlopen(req, timeout=20) as resp:
        return resp.read().decode("utf-8")


def latest_commit(repo: str) -> str | None:
    try:
        data = json.loads(fetch(f"https://api.github.com/repos/{repo}/commits?per_page=1"))
        return f"{data[0]['sha']} {data[0]['commit']['committer']['date']}"
    except Exception:
        return None


def compare(pinned: dict[str, str], current: dict[str, str]) -> list[tuple[str, str, str]]:
    drift = []
    for name, value in pinned.items():
        now = current.get(name)
        if now is None:
            drift.append((name, value, "missing"))
        elif _num(now) != _num(value):
            drift.append((name, value, now))
    return drift


def _num(value: str):
    try:
        return float(value)
    except ValueError:
        return value.lower()


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--ref", default="main", help="branch or commit to fetch (default: main)")
    ap.add_argument("--file", help="read a local param.rs instead of fetching")
    args = ap.parse_args(argv)

    pin = json.loads(PINNED.read_text())
    try:
        if args.file:
            source = Path(args.file).read_text()
            where = args.file
        else:
            where = f"https://raw.githubusercontent.com/{pin['repo']}/{args.ref}/{pin['file']}"
            source = fetch(where)
    except Exception as exc:  # network or file errors are reported, not hidden
        print(f"error: could not read param.rs ({exc})", file=sys.stderr)
        return 2

    current = parse_params(source)
    drift = compare(pin["params"], current)
    print(f"pinned: {pin['commit'][:7]} ({pin['commit_date']}), read: {where}")
    if not args.file:
        head = latest_commit(pin["repo"])
        if head:
            print(f"repo head: {head}")
    if not drift:
        print(f"OK: all {len(pin['params'])} pinned parameters match.")
        return 0
    print(f"DRIFT: {len(drift)} parameter(s) changed. Update references/weights-pinned.json and ranking-signals.md.")
    for name, old, new in drift:
        print(f"  {name}: {old} -> {new}")
    return 1


if __name__ == "__main__":
    sys.exit(main())
