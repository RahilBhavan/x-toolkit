"""Format/pillar mix and variety check for a treasury posts.json (system v2). Usage: check_mix.py posts.json [mix.json]"""
import json
import re
import sys
from collections import Counter
from pathlib import Path

DEFAULT_MIX = {"exhibit": 0.30, "diagram": 0.10, "text": 0.25, "qa": 0.10, "thread": 0.10, "definition": 0.10,
               "walkthrough": 0.05}
TOL = 0.08


def kind(p):
    return p.get("kind") or {"card": "definition", "thread": "thread", "image": "exhibit"}.get(p.get("format"), "text")


def tokens(p):
    return set(re.findall(r"[a-z0-9$%.]+", " ".join(p.get("copy", [])).lower())) - {"the", "a", "of", "and", "to", "in", "is", "it", "for", "on"}


def main(posts_path, mix_path=None):
    posts = json.loads(Path(posts_path).read_text())
    mix = json.loads(Path(mix_path).read_text()) if mix_path else DEFAULT_MIX
    fails, n = [], len(posts)
    kinds = [kind(p) for p in posts]
    have = Counter(kinds)
    print(f"{n} posts")
    for k, share in mix.items():
        got = have.get(k, 0) / n if n else 0
        flag = "" if abs(got - share) <= TOL else "  << off target"
        print(f"  {k:12} {have.get(k, 0):4}  {got:5.0%} (target {share:.0%}){flag}")
        if flag:
            fails.append(f"mix: {k} at {got:.0%}, target {share:.0%}")
    for k in set(have) - set(mix):
        fails.append(f"mix: unknown kind {k!r}")
    run = 1
    for i in range(1, n):
        run = run + 1 if kinds[i] == kinds[i - 1] else 1
        if run > 3:
            fails.append(f"order: {kinds[i]} appears {run} times in a row ending at {posts[i]['id']}")
    toks = [tokens(p) for p in posts]
    for i in range(n):
        for j in range(i + 1, n):
            a, b = toks[i], toks[j]
            if a and b and len(a & b) / len(a | b) >= 0.6:
                fails.append(f"near-duplicate: {posts[i]['id']} ~ {posts[j]['id']}")
    print(f"{len(fails)} failures")
    for f in fails:
        print("  FAIL", f)
    return not fails


if __name__ == "__main__":
    sys.exit(0 if main(*sys.argv[1:3]) else 1)
