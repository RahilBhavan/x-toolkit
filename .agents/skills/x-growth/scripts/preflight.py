"""Pre-post check for an X post or thread draft. Read-only; posts nothing.

Accepts a hub content package (package.json with a "posts" list), a JSON list of
strings, or a text file with posts separated by a line containing only "---".

    python .agents/skills/x-growth/scripts/preflight.py draft.txt
    python .agents/skills/x-growth/scripts/preflight.py exports/.../package.json --premium
    python .agents/skills/x-growth/scripts/preflight.py --text "One post"

FAIL items block the package. WARN items need a reason recorded in the review.
Exit code 1 when anything fails. The checks cover rules a script can see; the
evidence, freshness and media checks stay with the reviewer.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from dataclasses import dataclass, field
from pathlib import Path

URL = re.compile(r"https?://\S+")
URL_WEIGHT = 23  # X counts every link as 23 characters
FREE_LIMIT = 280

# Same list as dat-accretion tests/test_social.py (framing.md rules).
BANNED = re.compile(r"\b(buy|sell|undervalued|overvalued|opportunity|cheap|expensive|smart|costly)\b", re.I)
# Forecast and hype language that framing.md also excludes.
FORECAST = re.compile(
    r"\b(bullish|bearish|price target|will (hit|reach|go|trade)|to the moon|moon(ing)?|"
    r"undervalue\w*|mispriced|no.?brainer|guaranteed|can'?t lose|nfa|wagmi|lfg)\b",
    re.I,
)
# Engagement bait. These invite mutes and "not interested", the heaviest negative weights.
BAIT = re.compile(
    r"(\b(rt|repost|retweet|like) (this )?if\b|\bcomment \"?\w+\"? (for|to get|and i'?ll)\b|"
    r"\btag (a|someone|a friend|3)\b|\bfollow (me )?for (more|part)\b|\byou won'?t believe\b|"
    r"\bdrop an? (emoji|🔥|👇)\b|\bwho else\b|\bsmash\b|\bbookmark this\b|\bdon'?t miss\b|"
    r"\bmost people (don'?t|won'?t)\b|\bnobody is talking about\b)",
    re.I,
)
# Generic model phrasing (after Tobia Donadon, Viral Machine, fetched 2026-10-19). X scores
# llm_slop_post and llm_slop_user; the model is unpublished, so these only WARN. "unlock" is left
# out: token unlocks are a real event in these series.
SLOP = re.compile(
    r"(\b(delve|game.?changer|unleash|supercharge|revolutioni[sz]e|buckle up|secret sauce|"
    r"a testament to|let that sink in|here'?s the thing|in today'?s fast.?paced|navigat\w* the landscape)\b|"
    r"\bit'?s not just\b[^.\n]{1,40}\bit'?s\b|\bthe lesson\?|\bthoughts\?\s*$|[🚀🔥👇🧵])",
    re.I,
)
PLACEHOLDER = re.compile(r"(\[[A-Z][A-Z ]{2,}\]|\bTODO\b|\bTBD\b|\bXX+\b|\$X\b|<[a-z_ ]+>)")
HASHTAG = re.compile(r"(?<!\w)#\w+")
CASHTAG = re.compile(r"(?<!\w)\$[A-Za-z]{1,6}\b")
MENTION = re.compile(r"(?<![\w@])@[A-Za-z0-9_]+\b")
NUMBER = re.compile(r"\d")


@dataclass
class Finding:
    level: str  # FAIL or WARN
    post: int  # 1-based; 0 means the whole thread
    message: str


@dataclass
class Report:
    posts: list[str]
    findings: list[Finding] = field(default_factory=list)

    @property
    def failed(self) -> bool:
        return any(f.level == "FAIL" for f in self.findings)


def weighted_length(text: str) -> int:
    """Approximate X's count: links count 23; characters above U+10FF count 2."""
    stripped = URL.sub("", text)
    links = len(URL.findall(text))
    return sum(2 if ord(ch) > 0x10FF else 1 for ch in stripped) + links * URL_WEIGHT


def load_posts(path: str | None, text: str | None) -> list[str]:
    if text is not None:
        return [text.strip()]
    raw = Path(path).read_text(encoding="utf-8")
    if path.endswith(".json"):
        data = json.loads(raw)
        posts = data.get("posts") if isinstance(data, dict) else data
        if not isinstance(posts, list) or not all(isinstance(p, str) for p in posts):
            raise ValueError("JSON input needs a list of strings or an object with a 'posts' list")
        return [p.strip() for p in posts if p.strip()]
    return [p.strip() for p in re.split(r"(?m)^---\s*$", raw) if p.strip()]


def check(posts: list[str], premium: bool = False, allow_root_link: bool = False,
          *, draft_review: bool = False) -> Report:
    report = Report(posts)
    add = report.findings.append
    if not posts:
        add(Finding("FAIL", 0, "no posts found"))
        return report

    for i, post in enumerate(posts, 1):
        n = weighted_length(post)
        if n > FREE_LIMIT:
            level = "WARN" if premium else "FAIL"
            add(Finding(level, i, f"{n} weighted characters (limit {FREE_LIMIT} without Premium)"))
        if "—" in post:
            add(Finding("FAIL", i, "em dash (framing.md: no em dashes)"))
        for m in BANNED.finditer(post):
            add(Finding("FAIL", i, f"investment or verdict word '{m.group(0)}' (framing.md)"))
        for m in FORECAST.finditer(post):
            add(Finding("FAIL", i, f"forecast or hype language '{m.group(0)}' (framing.md)"))
        for m in BAIT.finditer(post):
            add(Finding("FAIL", i, f"engagement bait '{m.group(0)}'"))
        for m in SLOP.finditer(post):
            add(Finding("WARN", i, f"generic model phrasing '{m.group(0).strip()}'; say it in Rahil's words"))
        for m in PLACEHOLDER.finditer(post):
            add(Finding("FAIL", i, f"placeholder '{m.group(0)}': fill with a sourced figure or cut"))
        tags = HASHTAG.findall(post)
        if len(tags) > 1:
            add(Finding("WARN", i, f"{len(tags)} hashtags; use at most one"))
        cash = set(t.upper() for t in CASHTAG.findall(post))
        if len(cash) > 1:
            add(Finding("WARN", i, f"{len(cash)} cashtags {sorted(cash)}; use one, only for the subject"))
        if draft_review:
            body = URL.sub("", post)
            for pattern, name in ((HASHTAG, "hashtags"), (CASHTAG, "cashtags"), (MENTION, "mentions")):
                if len(pattern.findall(body)) > 1:
                    add(Finding("FAIL", i, f"more than one {name} in draft review"))
        elif post.count("@") > 2:
            add(Finding("WARN", i, "more than two @mentions; mass mentions read as spam"))

    root = posts[0]
    if URL.search(root) and not allow_root_link:
        add(Finding("WARN", 1, "link in the first post; move it to the first reply unless this is a link test"))
    if not NUMBER.search(root):
        add(Finding("WARN", 1, "first post has no number; lead with the measured figure"))
    if len(posts) > 4:
        add(Finding("WARN", 0, f"{len(posts)} posts; keep threads to 2 to 4 and make post 1 complete"))
    if len(posts) > 1 and not any(URL.search(p) for p in posts[1:]):
        add(Finding("WARN", 0, "no source link in the replies; add the filing, page or repo"))
    return report


def render(report: Report) -> str:
    lines = []
    for i, post in enumerate(report.posts, 1):
        lines.append(f"post {i}: {weighted_length(post)} chars | {post[:70]!r}")
    if not report.findings:
        lines.append("PASS: no findings")
    for f in sorted(report.findings, key=lambda f: (f.level != "FAIL", f.post)):
        where = "thread" if f.post == 0 else f"post {f.post}"
        lines.append(f"{f.level} {where}: {f.message}")
    lines.append("RESULT: " + ("FAIL" if report.failed else "PASS (review WARN items)" if report.findings else "PASS"))
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("path", nargs="?", help="package.json, JSON list, or text with --- separators")
    ap.add_argument("--text", help="check a single post given inline")
    ap.add_argument("--premium", action="store_true", help="account has Premium (long posts allowed)")
    ap.add_argument("--allow-root-link", action="store_true", help="link in post 1 is intended (a link test)")
    ap.add_argument("--json", action="store_true", help="print findings as JSON")
    ap.add_argument("--draft-review", action="store_true", help="enforce draft-review tag and mention limits")
    args = ap.parse_args(argv)
    if not args.path and args.text is None:
        ap.error("give a path or --text")

    report = check(load_posts(args.path, args.text), args.premium, args.allow_root_link,
                   draft_review=args.draft_review)
    if args.json:
        print(json.dumps({"result": "FAIL" if report.failed else "PASS",
                          "findings": [f.__dict__ for f in report.findings]}, indent=2))
    else:
        print(render(report))
    return 1 if report.failed else 0


if __name__ == "__main__":
    sys.exit(main())
