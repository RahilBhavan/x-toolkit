# Runbook: from reserved question to a card ready for Rahil

design-owner: rahil-design because these are Rahil's five public series on the Poster theme he chose (2026-11-12).

This is the production path for **real** episodes. Design rules are in [RULES.md](RULES.md). Nothing here publishes, posts, or edits HQ reservations.

## Who does what

| Step | Owner | Rule |
|---|---|---|
| Reserve the question | HQ coordinator (`x-series-hq/operations/episode-reservations.json`) | One stable ID per episode; no duplicates ([NO-DUPLICATES.md](/home/rahil/.t3/projects/x-series-hq/operations/NO-DUPLICATES.md)). This tool only *reads* reservations. |
| Gather evidence and write the episode | Series production owner | Primary sources only. Sample or invented values make an episode a fixture, and fixtures can never be ready. |
| Render and pass the gates | Same owner, via this tool | Every renderer gate must pass; nothing shrinks to fit. |
| Independent review | An agent or person who did not make the card (for example, the `card-reviewer` agent) | Writes `review.json` bound to the exact card hash. |
| Approve and post | **Rahil only** | A `ready` pass means "ready to hand to Rahil", never approval. Posting stays with Rahil / Grok Bot under the existing gates. |

## The five steps

```bash
cd /home/rahil/.t3/projects/main
# 1. Scaffold, tied to an HQ reservation; refused if the reservation is missing or belongs to another series
.venv/bin/python -m tools.series_showcase new test 2026-11-19-millions --reservation 2026-11-19-break-the-model \
    --dir /home/rahil/.t3/projects/x-break-the-model/showcase
# 2. Fill every TODO in episode.json from primary evidence
# 3. Check the form choice and the copy rules (fast, no browser)
.venv/bin/python -m tools.series_showcase choose <episode.json>
# 4. Render (heavy, so it goes through the shared gate)
/usr/bin/python3 scripts/workload_budget.py run --project series-showcase -- \
    .venv/bin/python -m tools.series_showcase render <episode.json>
# 5. After the independent review writes review.json beside the episode
.venv/bin/python -m tools.series_showcase ready <episode.json>
```

`ready` checks:
- no TODOs remain;
- the episode is real (not a fixture) and its HQ reservation matches the series and isn't already published;
- a primary source and its date are pinned;
- the copy rules pass, and the post and caveat are written;
- the render was made from this exact episode file and passes every gate;
- the independent review passed on this exact card hash.

Exit code 0 means ready to hand to Rahil.

## Copy contract (enforced by `copy.py`)

- **Post (tweet):** the hook and the stakes, ≤280 characters. It never repeats the card headline.
- **Headline:** the finding or its cause, ≤72 characters. No number already shown as the hero.
- **Hero:** 1–2 values of ≤8 characters each. Every number must appear in the evidence or carry a `from` derivation that the lint recomputes.
- **Caveat:** one short sentence, ≤44 characters so it stays on one line.
- **Banned:** slogan cadence ("X. Not Y."), "≠", em dashes, stock hype phrases.

## Per series: what real evidence looks like

### Behind the Asset (cobalt, two clocks)
- **Evidence:** the fund's offering memorandum or redemption terms, plus on-chain transfer data (Etherscan or Dune), for times, cutoffs, NAV timing and settlement asset.
- **Usual form:** `timeline` with a `sequence` point. Use `values` with `compare` for cross-fund comparisons.
- **Lanes:** separate lanes for separate paths ("Transfer", "Redeem"). Put the time inside event labels when ticks would crowd ("NAV struck · 6h").
- **Pitfalls the reviewers caught:**
  - The hero accent must mark the same thing as the chart accent.
  - "Cash" is not "USDC".
  - Say business days, not just days.

### Built for the Job (mint, record sheet)
- **Evidence:** the actual filing (EDGAR URL with item and page) and the tool's actual run log or diff.
- **Usual form:** `record_change` with a `verdict` point, or `excerpt` with a `quote` point for the sentence that decides a write.
- **Pitfalls:**
  - A unit change is not a value change.
  - Every model value carries its period.
  - Two episodes must agree about the same number.
  - Refusals are the story: HOLD is filled, FLAG is outlined, WRITE is plain text.

### Break the Model (tomato, scoreboard)
- **Evidence:** saved prompts and raw model outputs with the model ID, date and settings, plus the acceptance rule written *before* running.
- **Usual form:** `cases` with a `verdict` point (≤5 cases × ≤3 models). Use `values` with `of: n` for pass counts.
- **Pitfalls:**
  - Credit a result only to the change that produced it.
  - Show k-of-n when n ≤ 20.
  - The hero ("1 of 3 passed every case") must not reuse the table's notation for something else.
- **HQ boundaries:** respect each reservation's boundary. Some say "authored fixtures, no model benchmark claim".

### Paper to Playground (yellow, black spine)
- **Evidence:** the paper (DOI or arXiv plus the figure or table number), its released code and data, and your rerun log with seed and versions.
- **Usual form:** `series` slope with a `compare` point (paper vs rerun), or `series` line with a `sequence` point for a mechanism.
- **Pitfalls:**
  - Every effect needs a unit.
  - Intervals: show them, or say "point estimates; intervals not shown".
  - "Didn't survive" needs a stated threshold.
  - Teaching models must say so.

### Can You Run It? (lilac, verdict band)
- **Evidence:** the calculator's inputs from a cited source (a company's published pricing or churn, or a filing), plus the formula.
- **Usual form:** `series` line with a `threshold` point, or `stat` with a `single` point and a `fraction` unit grid.
- **Pitfalls:**
  - A "Yes" always carries its condition.
  - Label the break-even point on the chart.
  - Scenario lines nobody asked about belong in the tweet.
  - 83.3 kept means 84 must stay.

## Still human-only before the first real post

1. **Crop check:** look at one real card in the actual X app (a draft or private post, Rahil's call) to confirm how it crops 4:5.
2. **Five-second read:** one person who hasn't seen the card says what they took from it in five seconds.
3. **Approval:** Rahil approves the exact card and post. No agent review, score or `ready` pass substitutes for that.
