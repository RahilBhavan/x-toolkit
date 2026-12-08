# X desk: the agent framework

Contract: **1 made + 4 quick posts a day by 21:00** (light day: 0 + 2), a floor: batches queue 6 originals a day.
Rahil posts everything. No agent posts, replies, quotes, likes, follows or DMs on X. **Grok Bot finds content and
hands Rahil ready posts on his phone; T3 (the box) makes content and keeps the records** (Rahil, Nov 28, 2026).

Why the shape (X's published ranker, hub `.agents/skills/x-growth/references/ranking-signals.md`): originals and
quotes from small accounts get a lift in their first 2 hours, so the volume is originals and quotes, not replies; a
further post by the same author in one feed load counts half, so slots are 2 h apart; posts leave For You after
48 h, so finds are acted on the same day; replies are scored by a model that sees pasting, so Rahil types them.

Every agent below has one job, fixed inputs and outputs, a limit on what it may do, and a check. Only the scout uses a
model on a schedule. Everything on the box is deterministic code (`xdesk/`), tested in `tests/test_desk.py`.

| Agent | Runs | Input | Output | May | Check |
| --- | --- | --- | --- | --- | --- |
| **Planner** (`xdesk/plan.py`) | `desk.py plan --build` on request | checked bank (`bank/*.md`), `schedule.json` | `made.json`: one made post a day, no repeats | read the bank | test: 30 days, no repeated take, Mondays are Sat Math |
| **Facts** (`coach.facts_pack`) | with every scout request | bank takes not reserved for a made day, ledger's latest 8-K row | `out/facts/<date>.json` = the only numbers Grok may use | read | only `status: ready` takes, no `[REFRESH]` ones |
| **Scout** (Grok Bot routine, `grok/X-DESK-ROUTINE.md`) | on `xdesk.scout_request` (07:45, plus 18:30 when behind) | facts pack + Rahil's three X Lists | up to 6 reply, quote or standalone post drafts → box inbox | read X, POST to the inbox | box refuses any draft with a number not in its cited fact, a post over 12 h old, his own post, or a preflight FAIL |
| **Census** (`xdesk/projects.py`) | inside the 07:45 morning, `desk.py projects` | every git project under `~/projects` and `~/.t3/projects` | `out/projects/<date>.json`: the busiest projects of the last 7 days plus 5 quiet ones in rotation, README lines and commit subjects, scrubbed | read git, `gh repo list` | tests: worktrees skipped; excluded projects (config `projects.exclude`) carry no text; paths, emails, hosts and secrets scrubbed |
| **Suggester** (`xdesk/suggest.py`, Claude Sonnet ×2) | inside the 07:45 morning (cached per day), `desk.py suggest [--refresh]` | the census digest, the bank (to avoid repeats) | `out/suggest/<date>/MENU.md`: text posts, card ideas and `prj-` facts; the facts join the scout's ammo | one drafting call and one separate fact-check call, no tools | gate: every quote is in the digest, every number in the quote, only the project's own public repo linked, no private detail, no repeat, preflight; then the checker must say `pass` (fails closed). A failure is one line in the morning, never a missing morning |
| **Equity feed** (`xdesk/equity.py`) | inside the 07:45 morning (cached per day), `desk.py equity [--refresh]` | the Strategy Model Lab equity desk's JSON on 127.0.0.1:8796 (what-if, premium, stress, attribution, BTC −30% walkthrough, model cards) | `out/equity/<date>.json`: `eq-` facts with numbers, as-of date and source; they join the scout's ammo and the angle writer's facts; one morning line | read the desk, no model call | tests: desk numbers, dates and sources carried; in-review models and plumbing skipped; data older than `equity.max_age_days` (7) or a desk that is down sends no facts and never breaks the morning |
| **Gate** (`xdesk/inbox.py check_candidate`) | inbox `scout` | Grok's candidates | checked card → Grok chat | read | test: an invented number, an old post and his own post are all refused |
| **Coach** (`xdesk/coach.py`) | timers 07:45 · 13:00 · 18:30 · 21:00 · Sun 17:00 | the log | morning card; checkpoint nudges **only when behind**; "never miss twice"; Sunday scorecard | send to Grok chat | test: silent when on track or outside the sprint |
| **Logger** (Grok read + `inbox.py ingest_log`) | 23:30 `xdesk.log_request` → inbox `log` | his timeline for the day, plus counts under his last 3 days of posts | `log/posts.csv` rows with tier, target account, parent post; `log/metrics.csv` views/likes/replies/reposts/quotes | append to the log, retire a used bank take | test: only @Bhavanzim links, a retry adds nothing, made vs quick classified |
| **Analyst** (`xdesk/analyst.py`) | `desk.py analyze <export.csv>`, Sundays | X analytics export + the log + private target roster | reach by format, lane, **target account** and **reply speed**; 3 drop candidates | read | test: the export joins the log; reply speed comes from status ids |
| **Batcher** (`xdesk/batch.py`) | `desk.py batch <start> [--days 5]` on request, twice a week | checked bank, `made.json`, earlier batches | `out/batches/<start>/BATCH.md` + `batch.json` + cards: 4 timed posts a day for Rahil to schedule in X himself | read the bank, render cards | tests: no take in two batches, lanes balanced, no `[REFRESH]`, stale takes placed before they go stale, preflight PASS, scout facts skip batched takes |
| **Trend scout** (Grok routine) | `xdesk.trend_request` 10:30 · 15:30 | his X Lists + X search per lane, last 6 h | up to 6 live conversations (topic, post links, what people say, what nobody checked, optional reason to repost the first source) → inbox `trends` | read X, POST to the inbox | Grok's text is never a fact source; bad lanes and non-X links dropped |
| **Angle writer** (`xdesk/angles.py`, Claude Sonnet ×2) | inbox `trends` | the conversations + every checked fact (ready bank takes, today's `prj-` facts) | `out/angles/<date>.json`; checked quote posts and originals → Grok chat | one drafting call, one separate fact check | gate: cited fact exists, evidence quoted from it, every number in it, quote needs a post, no repeat, preflight; checker must `pass` (fails closed). `tests/test_agents.py` |
| **Promoter** (`xdesk/promote.py`) | inside the 07:45 morning, `desk.py promote [--batch]` | yesterday's and today's checked `prj-` text posts and `ang-` originals | new `status: ready` takes in `bank/<lane>.md` (quotes stay with their conversation) | append to the bank | test: idempotent, only checked items |
| **Auto-batcher** (`promote.autobatch`) | inside the 07:45 morning | the bank | a 3-day text-only batch for the first uncovered day in the next 3 (stops at the sprint end) | build a batch | test: fills gaps, stops at the end, never overwrites |
| **Handoff** (`coach.slot`) | every :15 and :45, 07:15–20:45 | all `batch.json` slots | `xdesk.post_ready`: the exact post, its source reply and card path, to Rahil's phone | send | test: held and already-logged slots skipped |
| **Voice gate** (`xdesk/voice.py`, rules from poseljacob/Inkling-2-Mini-tweet-v5, MIT) | every new draft (inside `inbox.preflight`), batch build | draft text | refusal for new drafts; warning on bank/batch posts | read | `tests/test_voice_human.py`: AI cadence caught, plain fact posts and human tweets pass |
| **Human score** (`xdesk/human.py` → `tools/human_score.py`, 3-model detector in `~/.local/share/x-desk-detector`, CPU) | angles, suggestions, scout cards, slot handoff | the wordings that passed the gate | picks the most human of up to 3 wordings; `human 0.xx` on every phone post, "rewrite it in your words" under 0.35 | read; cached per text | `out/detector/EVAL.md`: reproduces the published 92.6% AUC; Rahil 0.90 vs desk drafts 0.34–0.55; tests never load it (`XDESK_HUMAN_CMD=off`) |
| **Health** (`xdesk/health.py`) | after every `--send` timer run | delivery state, Grok receipts, the log, systemd, batches | `xdesk.alert`, once per problem per day; Mac notification when Grok can't be reached | send | tests in `test_desk.py` |
| **Refill** (Claude drafters + independent fact checkers) | only when Rahil says "refill the bank" | primary sources | new bank takes, `status: check` → `ready` after a separate check | edit `bank/` | a different agent fact-checks; verdicts in `out/factcheck/` |

## Wiring

```
timers (systemd --user, timers/install.py) ──▶ desk.py coach … --send ──▶ T3 Tots (preferred, Nov 28: short Haiku run in T3 thread "X desk alerts" whose reply is the alert; t3listen sends the run end to Grok Bot "T3 questions to chat") ──▶ Rahil's phone
   scout / trend / log requests (JSON, need Grok to act) ──▶ notify.json ──▶ Grok "X desk" routine; if T3 Tots is down everything takes this route
   Grok bots (Nov 28): main "T3 questions to chat" (box + Mac listeners: questions and failures everywhere, finishes only from project "X desk alerts"),
   "X desk" routine (scout, trends, log), "Strategy desk" (t3listen bot `strategy`: all Strategy Model Lab events). Every routine starts with grok/RAHIL-CONTEXT.md
   (goals, lanes, voice, design); tools/grok_kit.py builds the paste-ready kit (private). Daily `desk.py tots-filter` mutes finishes from new box projects; Sun 16:30 `desk.py digest`.
   …else Mac banner (terminal-notifier, click opens a page saying what it means) or box desktop. Every message starts with what it is and what to do (xdesk/page.py).
Grok routine ──POST {kind: scout|log|trends}──▶ T3 webhook task "X desk: Grok inbox" ──▶ desk.py inbox … ──▶ log / review card ──▶ Grok chat
```
- **Private, outside this repo:** `~/.t3/projects/main/data/x-desk/`, holding `notify.json` (routine webhook, mode 600),
  `inbox.json` (the inbox URL) and `targets.csv` (the roster: handle, lane, followers, notes).
- **Before setup:** without `notify.json`, messages go to `out/outbox/` (kept 14 days) and nothing is lost.
- **Removal:** `timers/install.py --remove`, then delete the inbox task in T3 and the Grok routine.

Trend cards can include plain repost leads alongside checked quote and original drafts. The inbox validates
each lead's first X link, author and age. When the scout sends the original payload, the angle writer can recommend
up to two leads from the scout's summaries. Rahil opens the post, checks the source and decides whether to repost.

## Rules that don't change
Facts, not verdicts. Every number is sourced and dated. Grok's drafts are suggestions: Rahil edits each one in his
own words, because X's reply scorer can see pasted replies.
