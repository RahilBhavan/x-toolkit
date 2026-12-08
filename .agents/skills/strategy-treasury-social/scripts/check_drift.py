"""Template drift: a post with {{fact}} placeholders must not pin changing facts to literal dates.

A post fails when its unfilled copy/card has a literal date, week or quarter beside a placeholder,
unless it sets "fixed_history": true (the dates describe a past event that a refresh must not change).
Use {{<fact>@as_of}} for the date of a changing value. Usage: check_drift.py v2/posts.json
"""
import json
import re
import sys
from pathlib import Path

DATE = re.compile(r"\b(this week|last week|tonight|today|yesterday|"
                  r"(Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]*\.? \d{1,2}|Q[1-4] 20\d\d|20\d\d)\b")
PH = re.compile(r"\{\{[^}]+\}\}")


def texts(p):
    c = p.get("card") or {}
    yield from p.get("copy", [])
    yield from c.get("title", []) + c.get("footer", []) + c.get("steps", [])
    yield from (x for pair in c.get("pairs", []) for x in pair)


def main(path):
    fails = []
    for p in json.loads(Path(path).read_text()):
        if p.get("fixed_history"):
            continue
        for t in texts(p):
            if PH.search(t):
                m = DATE.search(PH.sub("", t))
                if m:
                    fails.append(f"{p['id']}: literal {m.group(0)!r} beside a placeholder; use {{{{<fact>@as_of}}}} or set fixed_history")
                    break
    print(f"{path}: {len(fails)} drift failures")
    for f in fails:
        print("  FAIL", f)
    return not fails


if __name__ == "__main__":
    sys.exit(0 if all([main(a) for a in sys.argv[1:]]) else 1)
