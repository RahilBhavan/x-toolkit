# Measurement

The goal metric is recruiting outcomes: verified contact from people at Strategy, BitMine, Coinbase or the
AI/PM targets, and interview mentions of a post. Follower counts are a means.

## Where the numbers come from

| Source | What it gives | Cost | Notes |
| --- | --- | --- | --- |
| Mobile "View analytics" on each post | Impressions, engagements, profile visits, link clicks, new follows (fields vary) | Free | Copy into `templates/weekly-log.csv` by hand; `Origin` is `package` or `own`. |
| `x.com/i/account_analytics` content CSV | Per-post rows for a date range | Premium for the full dashboard (sources disagree on tier) | Column names drift; `scripts/metrics.py` maps aliases. Verify access on the account. |
| X data archive | Post text and ids, no impressions | Free | Use for ids and text only. |
| Under the Hood, `x.com/i/jf/under_the_hood` | Visibility labels on the account and posts | Free (pilot) | Read monthly and after any sudden reach drop. |
| X API, pay-per-use | Own-post metrics at about $0.001 per read ([pricing](https://docs.x.com/x-api/getting-started/pricing)) | Paid, small | Optional; needs Rahil's approval and a spend cap. Not built. |

Do not scrape X, use browser automation against X, or log in through a third-party tool for metrics.

## Weekly checklist

Per original post, read at 48 hours or later:

- [ ] Impressions, engagements, replies, quotes, reposts, likes, bookmarks
- [ ] Profile visits, new follows, follows per 1,000 impressions
- [ ] Link clicks on the reply link
- [ ] Target-list accounts that replied or quoted (names)

Per week:

- [ ] Net followers; followers at or covering target companies; new mutuals with the target list
- [ ] Replies sent; profile visits and follows from replies (`metrics.py` "Posts vs replies")
- [ ] Under the Hood: any new label
- [ ] Inbound contact. Verify any "recruiter" before sharing anything: fake Web3 recruiters target job seekers.
- [ ] Which timing or Premium test arm was active

- [ ] Each judged post's `x normal` (impressions over his normal post when it went out); read the replies of
  any post at 3 or more before calling it a win ([learning loop](learning-loop.md))
- [ ] Changes between packages and published text, named; repeated ones added as rules
- [ ] Niche notes: peer outliers by their own normal, mechanism, factual questions found

Per cycle (two weeks): per-series medians from `metrics.py`. Change a format or slot only when two cycles agree;
note that each series has one post per cycle.

## Running the report

```bash
python .agents/skills/x-growth/scripts/metrics.py <export-or-log.csv> \
  --series-map <private-map.json> --as-of YYYY-MM-DD
```

Keep exports and logs out of Git (store under the ignored `exports/` or `data/`). Record results in the hub.
