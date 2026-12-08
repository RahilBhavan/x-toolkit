"""Weekly X metrics from the analytics CSV export or a hand-kept log. Read-only.

Input: one or more CSV files exported from x.com/i/account_analytics (content tab),
or rows copied by hand from the mobile "View analytics" screen into
templates/weekly-log.csv. Column names drift between exports, so headers are matched
through an alias map. No X API is used.

    python .agents/skills/x-growth/scripts/metrics.py export.csv
    python .agents/skills/x-growth/scripts/metrics.py export.csv --series-map map.json --as-of 2026-10-24

The series map is JSON: {"by_id": {"<post id>": "Sat Math"},
"by_keyword": {"Sat Math": ["STRC", "sats per share"]}}.

Posts younger than --min-age-hours (default 48, the For You age window) are listed
but left out of medians.

"x normal" is a post's impressions divided by the account's normal post when it went
out: the median of up to 30 earlier original posts that were already 48 hours old.
It needs 5 such posts, uses only earlier posts so it never changes later, and keeps a
growing account from making every new post look like a hit. An optional "Origin"
column (package or own) compares Grok Bot package posts with posts Rahil wrote alone.
"""

from __future__ import annotations

import argparse
import csv
import json
import re
import statistics
import sys
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from pathlib import Path

ALIASES = {
    "id": ["post id", "tweet id", "id"],
    "link": ["post link", "tweet permalink", "permalink", "link", "x url"],
    "text": ["post text", "tweet text", "text"],
    "time": ["date", "time", "created at", "create date", "posted at"],
    "impressions": ["impressions", "views", "organic impressions"],
    "engagements": ["engagements", "total engagements"],
    "likes": ["likes", "favorites"],
    "replies": ["replies"],
    "reposts": ["reposts", "retweets"],
    "quotes": ["quotes", "quote posts", "quote tweets"],
    "bookmarks": ["bookmarks"],
    "shares": ["shares"],
    "profile_visits": ["profile visits", "user profile clicks", "profile clicks"],
    "follows": ["new follows", "follows"],
    "link_clicks": ["url clicks", "link clicks"],
    "detail_expands": ["detail expands"],
    "series": ["series"],
    "origin": ["origin"],
}
BASELINE_POSTS, BASELINE_MIN = 30, 5  # Viral Machine's "normal post now" (see references/learning-loop.md)
NUMERIC = ["impressions", "engagements", "likes", "replies", "reposts", "quotes", "bookmarks",
           "shares", "profile_visits", "follows", "link_clicks", "detail_expands"]


@dataclass
class Post:
    id: str
    time: datetime | None
    text: str
    is_reply: bool
    series: str
    m: dict[str, float | None]
    origin: str = ""
    x_normal: float | None = None

    def per_k(self, key: str) -> float | None:
        imp, val = self.m.get("impressions"), self.m.get(key)
        if not imp or val is None:
            return None
        return 1000 * val / imp


def _norm(h: str) -> str:
    return re.sub(r"\s+", " ", h.strip().lower().replace("_", " "))


def map_headers(headers: list[str]) -> dict[str, str]:
    normed = {_norm(h): h for h in headers}
    found = {}
    for key, names in ALIASES.items():
        for name in names:
            if name in normed:
                found[key] = normed[name]
                break
    return found


def _num(v: str | None) -> float | None:
    if v is None or str(v).strip() in ("", "-"):
        return None
    try:
        return float(str(v).replace(",", ""))
    except ValueError:
        return None


def _time(v: str | None) -> datetime | None:
    if not v:
        return None
    v = v.strip()
    for fmt in ("%a, %b %d, %Y", "%Y-%m-%d %H:%M %z", "%Y-%m-%d %H:%M:%S %z", "%Y-%m-%dT%H:%M:%S%z",
                "%Y-%m-%d %H:%M", "%Y-%m-%d", "%m/%d/%Y"):
        try:
            t = datetime.strptime(v.replace("Z", "+0000"), fmt)
            return t if t.tzinfo else t.replace(tzinfo=timezone.utc)
        except ValueError:
            continue
    return None


def classify(post_id: str, text: str, given: str, smap: dict) -> str:
    if given:
        return given
    if post_id in smap.get("by_id", {}):
        return smap["by_id"][post_id]
    low = text.lower()
    for series, words in smap.get("by_keyword", {}).items():
        if any(w.lower() in low for w in words):
            return series
    return "unassigned"


def load(paths: list[str], smap: dict) -> tuple[list[Post], list[str]]:
    posts, notes, seen = [], [], set()
    for path in paths:
        with open(path, newline="", encoding="utf-8-sig") as fh:
            reader = csv.DictReader(fh)
            cols = map_headers(reader.fieldnames or [])
            missing = [k for k in ("impressions", "text") if k not in cols]
            if missing:
                raise ValueError(f"{path}: no column for {missing}; headers were {reader.fieldnames}")
            for k in ("follows", "profile_visits"):
                if k not in cols:
                    notes.append(f"{Path(path).name}: no '{k}' column; record it by hand from the post's analytics")
            for row in reader:
                text = row.get(cols["text"], "") or ""
                pid = (row.get(cols["id"]) if "id" in cols else "") or ""
                if not pid and "link" in cols:
                    pid = (row.get(cols["link"]) or "").rstrip("/").rsplit("/", 1)[-1]
                key = pid or text[:80]
                if key in seen:  # overlapping exports: keep the first row
                    continue
                seen.add(key)
                m = {k: _num(row.get(cols[k])) if k in cols else None for k in NUMERIC}
                posts.append(Post(
                    id=pid, time=_time(row.get(cols["time"])) if "time" in cols else None, text=text,
                    is_reply=text.lstrip().startswith("@"),
                    series=classify(pid, text, (row.get(cols["series"]) or "").strip() if "series" in cols else "", smap),
                    m=m,
                    origin=(row.get(cols["origin"]) or "").strip().lower() if "origin" in cols else "",
                ))
    return posts, notes


def set_baselines(posts: list[Post], settle: timedelta) -> None:
    """Score each original against the median impressions of earlier settled originals."""
    dated = sorted((p for p in posts if not p.is_reply and p.time and p.m["impressions"] is not None),
                   key=lambda p: p.time)
    for p in dated:
        prior = [q.m["impressions"] for q in dated if q.time <= p.time - settle][-BASELINE_POSTS:]
        base = statistics.median(prior) if len(prior) >= BASELINE_MIN else 0
        p.x_normal = p.m["impressions"] / base if base else None


def _median(vals: list[float | None], places: int = 1) -> str:
    vals = [v for v in vals if v is not None]
    return f"{statistics.median(vals):.{places}f}" if vals else "n/a"


def _ratio(v: float | None) -> str:
    return "" if v is None else f"{v:.2f}"


def _fmt(v: float | None) -> str:
    return "" if v is None else f"{v:,.0f}" if float(v).is_integer() else f"{v:.1f}"


def report(posts: list[Post], as_of: datetime, min_age: timedelta, notes: list[str]) -> str:
    out = [f"# X weekly metrics, as of {as_of:%Y-%m-%d}", ""]
    out += [f"> {n}" for n in notes] + ([""] if notes else [])
    originals = [p for p in posts if not p.is_reply]
    replies = [p for p in posts if p.is_reply]
    mature = [p for p in originals if p.time is not None and p.m['impressions'] is not None
              and as_of - p.time >= min_age]
    young = [p for p in originals if p not in mature]
    set_baselines(posts, min_age)

    out += ["## Original posts", "",
            "| Date | Series | Impr. | x normal | Eng. | Replies | Quotes | Bookm. | Profile visits | Follows | Follows / 1k impr. | Post |",
            "| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- |"]
    for p in sorted(originals, key=lambda p: p.time or as_of):
        flag = (" (date unknown, not judged)" if p.time is None else
                " (analytics unknown, not judged)" if p.m['impressions'] is None else
                f" (under {min_age.total_seconds() / 3600:g} h, not judged)" if p in young else "")
        out.append(f"| {p.time:%Y-%m-%d} | {p.series} | " if p.time else f"| ? | {p.series} | ")
        out[-1] += f"{_fmt(p.m['impressions'])} | {_ratio(p.x_normal)} | "
        out[-1] += " | ".join(_fmt(p.m[k]) for k in ("engagements", "replies", "quotes",
                                                     "bookmarks", "profile_visits", "follows"))
        out[-1] += f" | {_fmt(p.per_k('follows'))} | {p.text[:50].replace('|', '/')}{flag} |"

    out += ["", "## Per series (medians of judged posts)", "",
            "| Series | Posts | Impr. | x normal | Profile visits | Follows / 1k impr. | Bookmarks / 1k impr. |",
            "| --- | ---: | ---: | ---: | ---: | ---: | ---: |"]
    for s in sorted({p.series for p in mature}):
        ps = [p for p in mature if p.series == s]
        out.append(f"| {s} | {len(ps)} | {_median([p.m['impressions'] for p in ps])} | "
                   f"{_median([p.x_normal for p in ps], 2)} | "
                   f"{_median([p.m['profile_visits'] for p in ps])} | {_median([p.per_k('follows') for p in ps])} | "
                   f"{_median([p.per_k('bookmarks') for p in ps])} |")

    def total(ps, k):
        vals = [p.m[k] for p in ps if p.m[k] is not None]
        return sum(vals) if vals else None

    out += ["", "## Posts vs replies", "",
            "| Kind | Count | Impressions | Profile visits | Follows |", "| --- | ---: | ---: | ---: | ---: |"]
    for name, ps in (("Original posts", originals), ("Replies", replies)):
        out.append(f"| {name} | {len(ps)} | {_fmt(total(ps, 'impressions'))} | "
                   f"{_fmt(total(ps, 'profile_visits'))} | {_fmt(total(ps, 'follows'))} |")
    if any(p.origin for p in mature):
        out += ["", "## Package posts vs own posts (judged)", "",
                "| Origin | Posts | x normal | Follows / 1k impr. |", "| --- | ---: | ---: | ---: |"]
        for o in ("package", "own"):
            ps = [p for p in mature if p.origin == o]
            out.append(f"| {o} | {len(ps)} | {_median([p.x_normal for p in ps], 2)} | "
                       f"{_median([p.per_k('follows') for p in ps])} |")
    out += ["", f"Judged posts: {len(mature)}. Treat series and slot differences as directional until two cycles agree."]
    if not mature:
        out += ["No settled analytics observations. Missing values are unknown, not zero; no cadence verdict is supported."]
    return "\n".join(out)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("csv", nargs="+")
    ap.add_argument("--series-map", help="JSON file mapping post ids or keywords to series")
    ap.add_argument("--as-of", help="YYYY-MM-DD (default: now, UTC)")
    ap.add_argument("--min-age-hours", type=float, default=48)
    args = ap.parse_args(argv)

    smap = json.loads(Path(args.series_map).read_text()) if args.series_map else {}
    try:
        as_of = (datetime.strptime(args.as_of, "%Y-%m-%d").replace(tzinfo=timezone.utc)
                 + timedelta(days=1) - timedelta(microseconds=1)
                 if args.as_of else datetime.now(timezone.utc))
        posts, notes = load(args.csv, smap)
    except (ValueError, OSError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    print(report(posts, as_of, timedelta(hours=args.min_age_hours), notes))
    return 0


if __name__ == "__main__":
    sys.exit(main())
