# Treasury content system v2

v1 (29 Oct 2026) produced 130 sourced posts, but it had three structural weaknesses:
- Every number was typed into each post by hand, so a weekly refresh meant rewriting 66 posts.
- 99 of the 130 posts were plain text, and the bank had no charts.
- No one looked at what @Strategy actually posts.

v2 fixes those with four layers. Each layer has one owner and one check.

## 1. Observe: what the account does now
`observe/baseline.md` and `observe/posts.json` hold @Strategy's recent original posts: date, link, first line, format, topic, and engagement where visible. They are built from Grok Bot's answer to advice request `2026-10-29-trends` when it arrives, and from public mirrors until then: the strategy.com media page and its archive snapshots, Wayback captures of x.com/Strategy, and X's public embed or syndication feed. Mark every item with how it was seen. The baseline sets the format mix and names the questions readers ask.

## 2. Facts: one ledger, every number once
`facts/facts.json` is a list of `{"id": "holdings.btc", "value", "unit", "as_of", "source_id", "source_quote", "extracted_by"}`. `facts/series/*.csv` hold time series, one row per filing, each row carrying `source_url` and `as_of`. `scripts/extract_facts.py` rebuilds both from SEC EDGAR (CIK 0001050446) and company PDFs. It is idempotent, and re-running it after a new 8-K is the whole weekly refresh. Posts no longer hard-code changing numbers: they write `{{holdings.btc}}`, and `scripts/fill.py` substitutes the values and fails on any unknown or stale fact. A fact is stale when a newer filing of the same kind exists.

## 3. Exhibits: charts, tables and diagrams from the ledger
`scripts/charts.py` renders exhibits from `facts/series/` in Strategy's identity (orange #FA660F as the single accent, ink #111111, paper #F4F4F1, greys for context, Inter) at 1080×1350. Every exhibit has a figure brief (`exhibits/<id>.brief.json`) that passes `.agents/skills/present-data/scripts/check_figure.py`. It also follows `tufte-graphics` (zero baselines for bars, no chart junk, direct labels, a range frame) and `dataviz` (validated palette, colour never the only cue). The title states the finding and the footer gives the source and as-of date. Kinds:
- line: BTC held over time
- bars: weekly purchases, split by funding source
- step: the STRC rate path
- ladder: convertible note maturities and put dates
- stack: capital-structure seniority
- small multiples: the five preferreds' terms
- table images: the ATM capacity and KPI definitions
- annotated dashboard explainer

## 4. Posts: a planned mix, checked for variety
The `plan/mix.json` targets (adjusted by the baseline):

| Format | Share |
|---|---|
| chart or table exhibit | 30% |
| mechanism diagram (steps or stack) | 10% |
| short text | 25% |
| Q&A from real reader questions | 10% |
| thread with exhibit | 10% |
| definition card | 10% |
| "how to read this filing" walkthrough | 5% |

`scripts/check_mix.py` reports the format and pillar mix against the targets. It fails when the same format appears more than three times in a row, or when two posts are near-duplicates (token Jaccard ≥ 0.6). `check_posts.py` still runs on every post.

## Review
- **Facts:** cross-provider fact check, as in v1.
- **Exhibits:** `check_figure.py`, the layout inspection and an independent visual reviewer who sees the PNG at 360 px feed width.
- **Mix:** `check_mix.py`.

One repair pass, then hold whatever still fails. Strategy's IR/legal approval and publication stay with Strategy.
