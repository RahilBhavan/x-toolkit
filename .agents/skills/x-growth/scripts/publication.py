#!/usr/bin/env python3
"""Close the loop after a post goes out: record its X link in the hub and keep posts.csv metrics current.

    python3 publication.py posted URL [--date YYYY-MM-DD --time HHMM] [--yes]   # after posting, from box or the Mac
    python3 publication.py import-analytics EXPORT.csv                           # weekly, X analytics post export
    python3 publication.py link-export EXPORT.csv [--apply]                      # match exported posts to open slots

`posted` records the link against the hub occurrence for that slot (the hub's own idempotent record_url) and
adds the post to exports/content-weekly/metrics/posts.csv with blank metrics. Without --date/--time it picks the
most recent started slot that has no link yet and asks before recording. A slot outside the hub schedule is
still written to posts.csv, and the output says the hub has no occurrence for it.

`import-analytics` fills impressions and engagement columns in posts.csv from X's export, matched by post id.
Posts in the export that posts.csv lacks are added with a note, because a post X reports is a published post.
Rerunning either command with the same input changes nothing.
"""
import argparse, csv, datetime as dt, hashlib, json, os, re, sys, urllib.error, urllib.request
from pathlib import Path
from zoneinfo import ZoneInfo

REPO = Path(__file__).resolve().parents[4]
TZ = ZoneInfo("America/Detroit")
HUB = os.environ.get("HUB_URL", "http://127.0.0.1:8791")
DAILY = REPO / "exports/content-weekly/daily"
METRICS = Path(os.environ.get("POSTS_CSV", REPO / "exports/content-weekly/metrics/posts.csv"))
COLUMNS = ["date", "series", "slot", "x_url", "text", "impressions", "engagements", "replies", "reposts",
           "likes", "bookmarks", "profile_visits", "new_follows", "notes"]
ACCOUNT = "Bhavanzim"
POST_URL = re.compile(r"https://(?:www\.|mobile\.)?(?:x|twitter)\.com/([A-Za-z0-9_]{1,15})/status/(\d+)")
# X has renamed export columns over time (Tweet -> Post, Retweets -> Reposts); each metric accepts every name seen.
EXPORT_NAMES = {
    "id": ("post id", "tweet id", "id"),
    "link": ("post link", "tweet permalink", "permalink", "link"),
    "date": ("date", "time", "created at"),
    "text": ("post text", "tweet text", "text"),
    "impressions": ("impressions",),
    "engagements": ("engagements",),
    "replies": ("replies",),
    "reposts": ("reposts", "retweets", "shares"),
    "likes": ("likes",),
    "bookmarks": ("bookmarks",),
    "profile_visits": ("profile visits", "user profile clicks"),
    "new_follows": ("new follows", "follows"),
}


def fail(message):
    sys.exit(f"error: {message}")


def status_id(url):
    match = POST_URL.match(url.strip())
    if not match: fail(f"not an X post link: {url}")
    if match[1].lower() != ACCOUNT.lower(): fail(f"that post is by @{match[1]}, not @{ACCOUNT}")
    return match[2]


def canonical(post_id):
    return f"https://x.com/{ACCOUNT}/status/{post_id}"


def hub(path, body=None, key=None):
    headers = {"X-Hub-Request": "1", "Content-Type": "application/json", "Idempotency-Key": key} if body is not None else {}
    request = urllib.request.Request(HUB + path, json.dumps(body).encode() if body is not None else None, headers)
    try:
        with urllib.request.urlopen(request, timeout=20) as response: return json.load(response)
    except urllib.error.HTTPError as error:
        fail(f"hub refused {path}: {error.code} {json.load(error).get('error', '')}")
    except urllib.error.URLError as error:
        fail(f"hub not reachable at {HUB}: {error.reason}")


def read_posts():
    if not METRICS.exists(): return []
    with METRICS.open(newline="", encoding="utf-8") as handle: return list(csv.DictReader(handle))


def write_posts(rows):
    METRICS.parent.mkdir(parents=True, exist_ok=True)
    tmp = METRICS.with_suffix(".csv.tmp")
    columns = COLUMNS + [c for c in dict.fromkeys(k for row in rows for k in row) if c and c not in COLUMNS]  # keep columns written by hand, like mutes
    with tmp.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, columns, extrasaction="ignore")
        writer.writeheader()
        writer.writerows({c: row.get(c) or "" for c in columns} for row in rows)
    tmp.replace(METRICS)


def ids_of(rows):
    return {POST_URL.match(r["x_url"])[2]: r for r in rows if r.get("x_url") and POST_URL.match(r["x_url"])}


def first_line(date, hhmm):
    for folder in sorted((DAILY / date).glob(f"{hhmm}-*")):
        post = folder / "POST.txt"
        if post.exists(): return next((l.strip() for l in post.read_text().splitlines() if l.strip()), "")
    return ""


def pick_slot(rows, date, hhmm, url, assume_yes):
    if date:
        clock = f"{hhmm[:2]}:{hhmm[2:]}"
        return next((r for r in rows if r["local_date"] == date and r["local_time"] == clock), None)
    now = dt.datetime.now(TZ)
    open_rows = [r for r in rows if r["past"] and r["state"] not in ("published", "skipped")
                 and now - dt.datetime.fromisoformat(r["starts_at"]) < dt.timedelta(hours=36)]
    if not open_rows: fail("no started slot in the last 36 hours is missing a link; pass --date and --time")
    row = max(open_rows, key=lambda r: r["starts_at"])
    print(f"Slot: {row['local_date']} {row['local_time']}  {row['series']}  {row['topic']}")
    if not assume_yes and input(f"Record {url} for this slot? [y/N] ").strip().lower() != "y": fail("not recorded")
    return row


def posted(args):
    post_id = status_id(args.url)
    url = canonical(post_id)
    if bool(args.date) != bool(args.time): fail("pass --date and --time together")
    if args.time and not re.fullmatch(r"\d{4}", args.time): fail("--time is HHMM, like 0930")
    rows = read_posts()
    METRICS.parent.mkdir(parents=True, exist_ok=True)  # fail on the local file before the hub write, not after
    ledger = hub("/api/ops/content")
    recorded = next((r for r in ledger.get("rows", []) if r.get("publication") and POST_URL.match(r["publication"]["reference"])
                     and POST_URL.match(r["publication"]["reference"])[2] == post_id), None)
    if recorded and args.date and (recorded["local_date"], recorded["local_time"].replace(":", "")) != (args.date, args.time):
        fail(f"{url} is already recorded for {recorded['local_date']} {recorded['local_time']}")
    if recorded and not args.date and post_id in ids_of(rows):
        print(f"Already recorded: {url} for {recorded['local_date']} {recorded['local_time']}. Nothing changed.")
        return
    row = recorded or pick_slot(ledger.get("rows", []), args.date, args.time, url, args.yes)
    if row:
        if recorded: print(f"Hub: {url} already recorded for {row['occurrence_id']}.")
        else:
            if row["state"] == "published" and status_id(row["publication"]["reference"]) != post_id:
                fail(f"the hub already has {row['publication']['reference']} for this slot")
            key = "posted:" + hashlib.sha256(f"{row['occurrence_id']}:{post_id}".encode()).hexdigest()[:32]
            hub("/api/ops/content/record_url", {"occurrence_id": row["occurrence_id"], "url": url,
                                                 "observed_at": dt.datetime.now(TZ).isoformat(timespec="seconds")}, key)
            print(f"Hub: recorded {url} for {row['occurrence_id']}.")
        date, hhmm, series = row["local_date"], row["local_time"].replace(":", ""), row["series"]
    else:
        if not args.date: fail("no hub slot matched")
        date, hhmm, series = args.date, args.time, ""
        print(f"Hub: no occurrence at {date} {hhmm} in schedule revision {ledger.get('schedule_revision')}. "
              "Only posts.csv was updated.")
    if post_id in ids_of(rows):
        print("posts.csv: already listed.")
        return
    rows.append({"date": date, "series": series, "slot": "AM" if int(hhmm[:2]) < 12 else "PM", "x_url": url,
                 "text": first_line(date, hhmm), "notes": f"posted {hhmm}"})
    write_posts(rows)
    print(f"posts.csv: added. Run import-analytics after 48 hours for its numbers.")


def export_rows(path):
    with Path(path).open(newline="", encoding="utf-8-sig") as handle:
        reader = csv.DictReader(handle)
        headers = {re.sub(r"\s+", " ", (h or "").strip().lower()): h for h in reader.fieldnames or []}
        column = {field: next((headers[n] for n in names if n in headers), None) for field, names in EXPORT_NAMES.items()}
        if not (column["id"] or column["link"]) or not column["impressions"]:
            fail(f"export needs a post id or link column and an impressions column; it has: {', '.join(headers.values())}")
        for raw in reader:
            link = raw.get(column["link"] or "", "") or ""
            post_id = (raw.get(column["id"] or "") or "").strip() or (POST_URL.match(link)[2] if POST_URL.match(link) else "")
            if not post_id.isdigit(): continue
            yield post_id, {field: (raw.get(name) or "").strip().replace(",", "") for field, name in column.items() if name}


def import_analytics(args):
    rows = read_posts()
    known = ids_of(rows)
    filled = added = 0
    for post_id, values in export_rows(args.export):
        metrics = {f: values[f] for f in COLUMNS[5:13] if f in values}
        row = known.get(post_id)
        if row is None:
            day = values.get("date", "")[:10]
            row = {"date": day if re.fullmatch(r"\d{4}-\d{2}-\d{2}", day) else "", "x_url": canonical(post_id),
                   "text": (values.get("text") or "").splitlines()[0][:200] if values.get("text") else "",
                   "notes": "from analytics export; no slot linked"}
            rows.append(row); known[post_id] = row; added += 1
        if any(row.get(f, "") != v for f, v in metrics.items()):
            row.update(metrics); filled += 1
    write_posts(rows)
    print(f"posts.csv: {filled} posts updated, {added} added from the export, {len(rows)} total.")


def normal(text):
    return re.sub(r"\s+", " ", re.sub(r"https?://\S+", "", text or "")).strip().lower()[:280]


def slot_texts(rows):
    texts = {r["occurrence_id"]: set() for r in rows}
    for package in REPO.glob("exports/*/packages/*/package.json"):
        data = json.loads(package.read_text())
        occurrence = data.get("episode", {}).get("episode_id")
        if occurrence in texts and data.get("posts"): texts[occurrence].add(normal(data["posts"][0]))
    for r in rows:
        line = first_line(r["local_date"], r["local_time"].replace(":", ""))
        if line: texts[r["occurrence_id"]].add(normal(line))
    return texts


def link_export(args):
    import difflib
    ledger = hub("/api/ops/content").get("rows", [])
    linked = {POST_URL.match(r["publication"]["reference"])[2] for r in ledger if r.get("publication") and POST_URL.match(r["publication"]["reference"])}
    rows = [r for r in ledger if r["past"] and r["state"] not in ("published", "skipped")]
    texts = slot_texts(rows)
    proposals, unmatched = [], []
    for post_id, values in export_rows(args.export):
        if post_id in linked: continue
        body = normal(values.get("text", ""))
        scored = sorted(((max((difflib.SequenceMatcher(None, body, t).ratio() for t in texts[r["occurrence_id"]]), default=0), r)
                         for r in rows), key=lambda pair: -pair[0])
        best = scored[0] if scored else (0, None)
        runner = scored[1][0] if len(scored) > 1 else 0
        if best[0] >= 0.6 and best[0] - runner >= 0.1: proposals.append((post_id, best[1], best[0]))
        else: unmatched.append((post_id, values.get("text", "")[:70], round(best[0], 2)))
    claimed = {}
    for post_id, row, score in proposals: claimed.setdefault(row["occurrence_id"], []).append((post_id, row, score))
    for occurrence, hits in claimed.items():
        if len(hits) > 1:
            print(f"ambiguous: {len(hits)} posts match {hits[0][1]['local_date']} {hits[0][1]['local_time']}; keeping the closest, add the rest by hand")
            hits.sort(key=lambda hit: -hit[2]); claimed[occurrence] = hits[:1]
    for post_id, row, score in (hits[0] for hits in claimed.values()):
        print(f"{row['local_date']} {row['local_time']}  {row['series']:<17} {score:.2f}  {canonical(post_id)}")
        if args.apply:
            posted(argparse.Namespace(url=canonical(post_id), date=row["local_date"], time=row["local_time"].replace(":", ""), yes=True))
    for post_id, text, score in unmatched: print(f"no slot ({score}): {canonical(post_id)}  {text}")
    open_left = [r for r in rows if r["occurrence_id"] not in claimed]
    print(f"{len(claimed)} matched, {len(unmatched)} export posts without a slot, {len(open_left)} open slots left"
          + ("" if args.apply else ". Dry run: rerun with --apply to record."))


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    commands = parser.add_subparsers(dest="command", required=True)
    p = commands.add_parser("posted", help="record a published post's X link")
    p.add_argument("url"); p.add_argument("--date"); p.add_argument("--time"); p.add_argument("--yes", action="store_true")
    p.set_defaults(run=posted)
    a = commands.add_parser("import-analytics", help="fill posts.csv metrics from an X analytics export")
    a.add_argument("export"); a.set_defaults(run=import_analytics)
    m = commands.add_parser("link-export", help="match exported posts to open hub slots by text")
    m.add_argument("export"); m.add_argument("--apply", action="store_true"); m.set_defaults(run=link_export)
    args = parser.parse_args(argv)
    args.run(args)


if __name__ == "__main__":
    main()
