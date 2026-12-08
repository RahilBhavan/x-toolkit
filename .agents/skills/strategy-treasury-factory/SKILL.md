---
name: strategy-treasury-factory
description: Run the weekly @Strategy treasury content factory - EDGAR intake, fact ledger, signals, ledger-driven image cards (eight chart forms plus weekly bars and ATM capacity), story-scout ideas and text drafts, independent fact check and a 12-slot queue for Rahil's approval. Use for "run this week's Strategy posts", the Monday-after-8-K run, replaying a past week, or adding a chart form or signal. Drafts only; never posts, sends or schedules. Single posts or the evergreen bank use strategy-treasury-social.
---

# Strategy treasury factory

A weekly pipeline for Strategy's Bitcoin treasury account. Strategy files its weekly 8-K on Monday; the run for the week
ending Sunday D starts after that filing. Every number in every draft traces to an archived filing. A model check is
never approval: design review, Strategy IR/legal review and Rahil's per-slot approval stay separate.

## Stages

| Stage | Tool | Output | Kind |
|---|---|---|---|
| intake | `scripts/edgar.py fetch` | `FACTORY/archive/`, `sources.json` (hash, URL, filed) | script |
| ledger | `scripts/ledger.py build` | `ledger.json`, `ledger-check.json` (continuity, problems) | script |
| signals | `scripts/signals.py` | `RUN/signals.json`: sourced candidate facts, strength 1-5 | script |
| package | `scripts/weekly_package.py` | `RUN/package/`: 7 cards bound to the ledger | script |
| render | treasury skill `build.py`, `check.py`, `variants.py` | round `w<date>`, `RUN/design.json` | script (gated) |
| ideas | `treasury-story-scout` agent | `RUN/ideas.json`, `RUN/drafts/posts.json` | agent (Sonnet) |
| factcheck | Sol via `delegate_task`, or `treasury-fact-checker` | `RUN/factcheck/*.json` | agent (independent) |
| queue | `scripts/approval_queue.py build` | `RUN/QUEUE.md`, `queue.json`, `APPROVAL.json` | script |

`scripts/factory.py run --week-end D` runs the scripted stages in order and stops at an agent stage after writing its
brief (`BRIEF-scout.md`, `BRIEF-factcheck.md`). Run the agent, then re-run the same command; finished stages are
skipped. `factory.py status --week-end D` prints the stage table. Heavy render steps go through the box workload gate.
FACTORY defaults to `exports/strategy-treasury-factory/`; RUN is `FACTORY/runs/D/`.

After Rahil marks slots in `APPROVAL.json`, `approval_queue.py record --run RUN --factory FACTORY` appends approved slots to
`FACTORY/history.json`. History drives novelty: the same copy never repeats, and the same angle waits 21 days unless
its numbers changed.

## Rules

- Read `strategy-treasury-social/SKILL.md`, its `references/rules.md` and `references/contract.md` before drafting.
- EDGAR requests use the generic client name in `edgar.py`; never add personal contact details.
- The parser reports what it cannot read; it never guesses. A ledger with problems or continuity breaks (>1 BTC) stops
  the run. Holdings are "approximately" whole BTC, so ±1 BTC gaps are rounding notes, not breaks.
- Weekly cards are the seven ledger-driven forms (`references/chart-catalog.md`). Quarterly cards (C03 BPS ratio,
  WEB06 cash definitions) stay in the post bank and refresh with 10-Qs.
- Packages are immutable per run. To rebuild, move the run folder aside; do not edit a rendered round.
- Fact-check "fix" verdicts: apply the replacement in the producer (copy profile or draft), re-check once, and only
  "pass" reaches the queue. Repair limit 1; a second failure drops the post for the week.
- Empty slots stay empty rather than padded with unchecked posts. Fill from the checked post bank only by Rahil's choice.
- Do not schedule this pipeline without Rahil's request. Do not post, send, schedule or publish anything.

## Regression and replay

- `scripts/test_parse_8k.py PACKAGE` checks the parser against a hand-checked package (48 weeks, cash, 200 ATM rows).
- `ledger.py build --truth PACKAGE` compares the ledger with the same package.
- Replay a past week: `factory.py run --week-end 2026-10-25 --offline`; rows after the week are dropped, so the cards
  show what was knowable then.

## Commands beyond the weekly run

`factory.py` also has `daily` (the scheduled entry point: today's slot folders, exit 3 when a new week needs its run),
`latest`, `filing --id ID --find PHRASE` (filing text exactly as quotes are verified), `configure --sec-contact`,
`approve --week-end D --id ID --code CODE --by NAME`, `preflight --slot DIR`, `posted --slot DIR --url URL
--live-text-file FILE` and `unlock`. `check_posts.py --archive FACTORY/sources.json` verifies every `source_quote`
verbatim; the drafting stage runs it.

## Publishing installs (strict mode)

Outside this hub (no `scripts/workload_budget.py` above the skills) the factory runs strict: `APPROVERS.txt` is
required, approvals carry the slot's approval code (a hash of the exact text, reply, alt, image and slot), fact-check
verdicts count only from a named checker who is not the named drafter and only for unchanged content (all three theme
images), a week allows one check and one re-check, `--offline`/`--now`/`--date` need `STRATEGY_TEST_MODE=1`, and
`preflight` fails closed (SEC fetch, time window, files equal to the checked versions, no filing since the queue,
publish lock). `STRATEGY_STRICT=1` turns this on here. The Grok Bot release (`exports/strategy-grokbot-factory-*/`,
`make_grok_release.py --test`) packages that install with paste-ready Grok skills and tests every gate from a clean unzip.

References: `references/runbook.md` (step by step, agent briefs, failure handling), `references/chart-catalog.md`
(forms, when each earns a post), `references/idea-rules.md` (what makes a weekly idea new and postable).
