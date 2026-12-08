# Weekly runbook

D is the Sunday that ends the reporting week. Strategy files the weekly 8-K on Monday (D+1). Paths are relative to the
hub root; FACTORY is `exports/strategy-treasury-factory`, RUN is `FACTORY/runs/D`.

1. `python3 .agents/skills/strategy-treasury-factory/scripts/factory.py run --week-end D`
   - intake fetches filings since a week before the last archived one; ledger stops if no 8-K period ends on D yet.
   - The run stops at `ideas` with `RUN/BRIEF-scout.md`.
2. Scout: start the `treasury-story-scout` agent (model sonnet, foreground) with the brief's paths. It writes
   `ideas.json` and `drafts/posts.json`; `check_posts.py` must pass. Re-run step 1.
3. Fact check: the run stops at `factcheck` with `RUN/BRIEF-factcheck.md`. Send it to GPT-6.2-Sol through T3
   `delegate_task` (providerInstanceId `codexPool`, model `gpt-6.2-sol`, reasoningEffort high, async; completion wakes
   the thread, do not poll), or the `treasury-fact-checker` agent (Opus, independent review). The checker writes
   `RUN/factcheck/<checker>.json`.
4. Fixes: for an image card, change the copy profile or data rule in the treasury skill (never the rendered text), then
   rebuild the run (move `RUN/package` aside, re-run). For a text draft, apply `fixed_copy`, re-run `check_posts.py`.
   Re-check the fixed posts once and write the verdicts to a later `factcheck/*-recheck.json`. One repair only.
5. Re-run step 1: `queue` writes `QUEUE.md`, `queue.json` and `APPROVAL.json` (every slot `pending`).
6. Optional design review before Rahil: `feed_mock.py` and a fresh blind reviewer per
   `strategy-treasury-social/references/design-hill-climb.md` ("See it in the feed"). Record it; it is not approval.
7. Rahil reads `QUEUE.md`, marks `approve` or `reject` per id in `APPROVAL.json`, and posts approved slots himself.
8. `approval_queue.py record --run RUN --factory FACTORY` appends approved slots to `history.json`.

## Failures

| Symptom | Meaning | Action |
|---|---|---|
| ledger `problems` | a filing block the parser cannot read | read the filing; extend `parse_8k.py`; add the case to `test_parse_8k.py` |
| `continuity_breaks` | holdings do not add up by more than 1 BTC | check the filing (a sale, a correction); never edit the ledger by hand |
| `no weekly 8-K period ends D` | the 8-K is not out yet | wait for the filing |
| weekly_package `No ATM table` | the 8-K had no ATM section | drop A01 for the week (remove from `CARDS` via a run note), do not invent rows |
| derive `partial` week | a quarter-end split made a short week | the window shortens automatically; if under 4 weeks, W01 is skipped |
| check.py layout misses | a label or headline does not fit | rewrite the copy profile wording; never shrink below the set's headline size |
| render stuck | the box workload gate is busy | wait; `workload_budget.py status` shows the queue |

## What stays human

Design approval, Strategy IR/legal sign-off and the decision to post. A pass from Sol, Opus or a script is evidence for
Rahil, not a release.

## Scheduled daily run

One T3 scheduled task runs this every day (approved by Rahil Nov 10 2026). Each run is a fresh session; do only this.

1. `python3 .agents/skills/strategy-treasury-factory/scripts/factory.py daily` (exit 0: done after step 6; exit 3: a new
   weekly 8-K needs its week, continue at step 2).
2. `factory.py run --week-end W` (W = `latest_8k_week` from the output). Stops at `ideas`.
3. Story scout: Agent `treasury-story-scout`, model sonnet, foreground, with the paths in `RUN/BRIEF-scout.md`. Re-run step 2.
4. Fact check: `approval_queue.py request --run RUN --factory FACTORY --name sol-W` then `delegate_task` to
   GPT-6.2-Sol (providerInstanceId codexPool, reasoningEffort high, mode wait, timeoutMs 1800000) with
   `RUN/BRIEF-factcheck.md`, output `RUN/factcheck/sol-W.json`. Verdicts count only for content that still matches
   the request hashes.
5. One repair: card fixes go into the copy profile or data rule (then move `RUN/package` aside and repeat step 2); text
   fixes into `drafts/posts.json`. Record a new request (`--name sol-W-recheck`) and re-check once with Sol. Anything not
   "pass" is held. Never a second repair.
6. `factory.py run --week-end W` builds the queue; then `factory.py daily` again writes today's folder.
7. Report in two or three lines: today's slots (id, form, approval state, freshness), and any held or failed stage.
   If a stage fails twice, stop and report it; never loosen a check to get through.

Never post, send, schedule posts or contact anyone. Rahil approves each slot in `RUN/APPROVAL.json`; the daily folder
`FACTORY/daily/<date>/` holds POST.txt, image.png, ALT.txt, SOURCE-REPLY.txt and STATUS.txt per slot.
