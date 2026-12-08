# X desk: the system (from Nov 25, 2026)

> **Nov 24, 2026, later: superseded in part.** The contract is now **1 made + 4 quick a day** (Rahil's call). The running
> system (agents, timers, Grok inbox, analysis) is described in [AGENTS.md](AGENTS.md), with the plan in
> [../plan/2026-11-24-accountability-system.md](../plan/2026-11-24-accountability-system.md). The floors, tables and scheduled-task notes
> below are history. Commands: `python3 desk.py -h`.


Rahil asked on Nov 24, 2026 for a schedule and a system that works. Plan and reasoning:
[../plan/2026-11-24-three-niche-overpost.md](../plan/2026-11-24-three-niche-overpost.md).

**Why the old system failed:** about five weeks of drafted, carded, packaged posts, and 1 confirmed post. Every post
needed the full card → review → Grok Bot → link path. This desk makes most posts cost Rahil under 5 minutes and
measures only what reaches X.

## Defaults chosen for Rahil (he said "idk", Nov 24). Change any of them in config.json or here.
- Three lanes: `btc` Bitcoin & MSTR, `rwa` RWA & tokenization, `ai` AI engineering. Wei Math and One Lever are
  retired from scheduled posting. Their backlogs stay in `series/` for occasional use.
- Bitcoin lane stance: **neutral checker**. Facts from filings, every number sourced, no verdicts or price calls.
  It's not Strategy marketing. Public sources only. Nothing from Rahil's @Strategy client drafts.
- Rahil posts quick takes, quotes and number posts himself. Flagships use the drafts here. Grok Bot is not in the loop.
- Nov 24 (Rahil: "we need to post more"): floor 6 originals (2 per lane) + 10 replies a day. Target 8 + 15. Light days
  (finals) 3 + 5: add the dates to `light_days` in config.json. Eight standalone posts about 2 h apart; reasons in the plan file.
- Sprint Wed Nov 25 to Thu Dec 24. Reviews Tue Dec 8 and Thu Dec 24.

## Daily rhythm (America/Detroit)
| Time | What | Who |
| --- | --- | --- |
| 07:00 | Open today's section of the sprint plan (or run `desk.py menu`) | Rahil |
| 07:30 | Post one take | Rahil |
| 12:00 | Replies 5–10 under accounts on his lane lists | Rahil, by hand |
| 17:00 | Second and third take, replies, answer every reply within 2 h | Rahil |
| 21:30 | `desk.py today`: under the floor, post a bank take. Never miss twice | Rahil |

## Weekly rhythm
| Day | Flagship / job |
| --- | --- |
| Mon | 09:15 Sat Math draft from Strategy's 8-K (auto-retries 12:15), every number checked against the filing. Rahil posts within the hour |
| Tue | RWA flagship |
| Wed | AI build log |
| Thu | Ship the Strategy product of the week, record the 10 s clip |
| Fri | Week in three numbers + product release post |
| Sat | Write 3 bank takes |
| Sun | Monday setup post. 15:00 scorecard arrives: one thing to double, one to drop |

## Strategy product of the week (schedule.json)
| Ship | Product |
| --- | --- |
| Mon Nov 30 | Monday report v1 (`satmath.py`, working now) |
| Fri Dec 4 | Preferred dividend coverage |
| Fri Dec 11 | Filing diff (small, finals-safe) |
| Fri Dec 18 | Funding mix chart (small, finals-safe) |
| Thu Dec 24 | Treasury board v0 (Strategy, Metaplanet, Twenty One, Strive, MARA) |
Later: capital stack explorer, ask-the-filings agent with a public accuracy test, labelled price scenarios,
earnings-day kit. Each product reuses the ledger → analyst → maker → independent checker → Rahil pattern.

## Commands (run from this folder, or tell the T3 thread in plain words)
```
python3 desk.py post <x link> --lane btc|rwa|ai [--tier take|quote|number|flagship|thread] [--bank <id>]
python3 desk.py replies <n>        # adds to today's tally
python3 desk.py today | menu | nudge | week
python3 satmath.py --refresh       # Monday: fetch the 8-K, build the draft, run preflight
python3 desk.py models --refresh   # Base Stablecoin Mix and Macro Lab → Strategy draft candidates
python3 desk.py models --current-affairs  # preview model-backed quote drafts from the latest fresh desk scan
python3 desk.py models --current-affairs --refresh  # fetch public inputs and draft a post per model
python3 desk.py equity [--refresh]  # Strategy Model Lab equity desk numbers as dated, sourced post facts
python3 -m unittest discover -s tests
```
In the T3 thread Rahil can just write `posted <link> btc` or `replies 12`, and the agent runs the command.

## Files
- `config.json` lanes, floors, sprint, paths. `schedule.json` weekly jobs + product roadmap.
- `log/posts.csv`, `log/replies.csv`: the only record that counts. A post needs its @Bhavanzim link. Duplicates are ignored.
- `bank/<lane>.md`: ready takes. `status: check` waits for an independent fact check. `hold` is blocked (e.g. a private repo).
  Logging with `--bank <id>` retires a take.
- `out/equity/<date>.json`: the equity desk's facts for that day (`eq-` ids, git-ignored). The desk must be running on 127.0.0.1:8796 (user unit `sml-equity-desk`).
- With both flags, the desk runs the Base collector against a fresh block and the latest DefiLlama series. It also fetches Coinbase BTC/USD and the latest relevant Strategy SEC filing, then reruns the two SML-014 cases with the new quote. The November Strategy balance sheet, rates, and claims stay pinned. The new SEC filing supplies story context. Results and inputs are archived by SHA-256 in `out/models/live/`. Each draft uses a specific calculation. Base reconciles the seven- and 30-day changes. Strategy requires filing evidence that ties the STRC buyback to common-stock proceeds in the same reporting period. The command displays drafts that pass preflight and reasons for held drafts.
- With `--current-affairs` alone, previews use the latest saved Grok trend scan with a linked X post from the last six hours. The draft and relevance checker both see the conversation, and the numbers come from the model receipt. Previews stay out of angle history and the bank.
- `out/models/` holds model facts and exact source snapshots keyed by SHA-256. The facts pack and angle writer read the two local exports. To use a new export, set `XDESK_MODEL_BASE` or `XDESK_MODEL_MACRO` to its JSON path. Keep the observation date or scenario date in the post.
- `out/satmath/<week-end>/`: facts.json (every number with its 8-K link) and post.md. `out/factcheck/`: verdicts.

## Scheduled tasks
The model-drafts timer refreshes both models daily at 07:45 America/Detroit and sends the draft or hold reason for each model to Rahil through T3 Tots. The existing morning brief runs independently. The model timer can be installed by itself with `python3 timers/install.py model-drafts`. Add `--dry-run` to the live refresh command to save the two messages without delivering them. The posts for the whole sprint are in [../plan/2026-11-25-sprint-posts.md](../plan/2026-11-25-sprint-posts.md).

## Rules that don't change
Never post, reply, like, follow or DM for Rahil. Replies are his own words. Every number has a source and date.
No verdicts, forecasts, investment language, adjectives on numbers or em dashes (`x-growth/scripts/preflight.py`).
