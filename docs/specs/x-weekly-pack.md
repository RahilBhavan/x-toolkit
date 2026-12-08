# X weekly pack: two posts a day, with Grok Bot advice

**Daily posting moved to Orbit → Work → X Desk on November 25, 2026.** For @Bhavanzim's current lineup, read `/api/ops/xdesk` and the matching batch in `~/projects/x-series/desk/out/batches/`. The three-lane sprint runs through December 24. The daily target is one made post plus four quick posts or replies by 21:00 Eastern. The four batch times are 08:30, 12:00, 16:00, and 20:00 Eastern. Rahil posts and records the X links in X Desk. Du Bois, Isotype, and Munich-72 rotate on made cards, with exact media approval recorded before use.

The schedule below documents the earlier six-series workflow. Orbit's **X and Grok Bot** view can still show its slots.

Decision basis: on October 26, 2026, Rahil asked for a skill that prepares every X post for the coming week, picks topics from current affairs, asks Grok Bot for advice and keeps @Bhavanzim at two posts a day to grow the account. He chose:

- Grok Bot advice through the T3 content connector, with a paste-in fallback.
- Two posts a day after the trial, keeping the existing stop rule.
- Text-only evening notes.
- A Friday 18:00 America/Detroit trend request.

This spec extends the [weekly content and build planner](weekly-content-build-planner.md) rather than adding a second planner. The Sunday 15:00 task runs the `x-weekly-pack` skill. Series and targets stay in [X series by target](x-series-by-target.md). Post rules stay in `x-growth`. Publication stays with Grok Bot under the existing authorization and gates.

## Week shape

Fourteen slots, Monday to Sunday, America/Detroit.

| Slot | Weekdays | Weekends | Content | Media |
| --- | --- | --- | --- | --- |
| Anchor (`am`) | 09:30 | 10:30 | A series episode or another measured number with a source and date | One card |
| Note (`pm`) | 18:00 | 17:00 | Short post on a different project than that day's anchor, at least 8.5 hours later on weekdays (6.5 on weekends), usually a current event with Rahil's own number on it, or a build update | Text only |

- **Anchors.** The six series cover six anchors. The seventh goes to the week's strongest primary-source event (8-K, earnings, maturity, launch). An event that matches a series replaces that series' episode for the week, per the existing spec rule.
- **Notes.** Each note carries one fact with its source in reply 1. No bait. Notes never repeat the morning's project.
- **Stop rule (unchanged).** Return to three a week if median impressions per post fall in two consecutive weekly reviews, or if mutes or "not interested" rise. With no logged metrics there is no verdict, and two a day continues.

The live schedule (revision 3) already has these four slot rules but ends November 2. The content plan takes each slot's series and topic from the schedule's `items`, indexed by slot number, and refuses a slot without a "Series · topic" title. So each Sunday, after that day's 17:00 slot, `schedule_items.py` writes the finalized week's 14 titles into the schedule. On November 1 the same call also extends the end date to December 5 (revision 4) and gives later slots "not yet planned" placeholders by rotation. Any revision changes the plan revision and stales every served package. The script runs only between the previous slot plus 15 minutes and the week's first slot, when no upcoming package exists. Changing the end date or slot times later is Rahil's decision.

The plan revision also hashes `docs/specs/x-series-by-target.md`, so editing that file stales every package. This spec is kept separate for that reason.

## Weekly cycle

| When (Detroit) | Who | Step |
| --- | --- | --- |
| Fri 18:00 | Scheduled task | `grok_ask.py trends` publishes the trend request for the coming week |
| Fri 18:00 to Sun 14:00 | Grok Bot | Reads the request with `get_advice_request`, answers with `submit_advice` |
| Sun 15:00 | Weekly planner | Builds the week (below), then publishes the critique request |
| Sun 15:00 to 16:30 | Grok Bot | Critiques the 14 drafts |
| Sun 16:30 or later | Same planner thread | Imports the critique, runs the editorial round, finalizes the manifest |
| Sun 17:15 or later | Same planner thread | `schedule_items.py --apply` writes the week's titles into the schedule |
| Sun 18:00 | Calendar run | Unchanged |
| Daily 08:30 | Morning refresh | Refreshes and packages that day's two slots |

When Grok Bot has not answered by the deadline, the run continues without that round and states that in its report. The skill also writes the same request as `GROK-ASK-<round>.txt`. Rahil can paste it into Grok and save the answer as JSON for `import_advice.py`. A missing round is never invented.

## Building the week (Sunday)

1. **Look back.** For each of last week's 14 slots, report published (real X URL), uncertain or unknown, from `metrics/posts.csv`, hub publication records and Grok receipts. Report the published rate first. Run the `x-growth` weekly review and the stop rule.
2. **Gather.** Sources in order of trust:
   1. SEC EDGAR filings (Strategy CIK 1050446, BitMine).
   2. Coinbase and Base announcements, and onchain data from Rahil's project APIs.
   3. arXiv and lab releases for Held Out.
   4. Rahil's own commits in the last 7 days (read-only `gh`).
   5. Web news from the last 7 to 10 days.
   6. Grok's trend leads.

   Every claim gets a URL and an observation date in `sources.json`. A Grok lead without a confirming primary source stays a lead.
3. **Skeleton.** `build_week.py` writes `weekly-manifest.json` with 14 slots from the live plan (or the proposed cadence before revision 4 exists).
4. **Draft.** Follow `x-growth/references/production-loop.md` for every slot: claim ledger, a complete post 1, evidence in replies, and `preflight.py`.
5. **Critique.** `grok_ask.py critique` publishes the drafts. Grok's suggested rewrites become challengers in the existing blind two-order comparison. A challenger wins only if it wins both orders and passes preflight. Truth is a veto.
6. **Check.** `check_week.py` must pass before the summary.
7. **Hand on.** Anchors go to the content studio inbox for cards. The morning refresh packages each day. `grokbot-handoff` builds the kit.

## Data shapes

### Week manifest (`exports/content-weekly/<monday>/weekly-manifest.json`)

The existing design-r4 manifest shape, plus `kind`, `media`, `project`, `post` and `advice`:

```json
{
  "from": "2026-11-02", "through": "2026-11-08", "timezone": "America/Detroit",
  "plan_revision": "<live plan revision or null before revision 4>",
  "slots": [{
    "slot_id": "2026-11-03-am", "episode_id": "occurrence:… or null",
    "start": "2026-11-03T09:30:00-05:00", "kind": "anchor", "media": "card",
    "series": "Wei Math", "project": "dat-accretion",
    "state": "drafted", "ready": false,
    "post": {"text": "…", "replies": ["…"], "sources": ["src-3"]},
    "advice": {"round": "critique", "verdict": "change", "outcome": "kept_incumbent"},
    "release_checks": [], "skip_criteria": [], "visual_brief": "…"
  }]
}
```

`state` is one of `planned`, `drafted`, `source_hold`, `design_pending`, `ready_for_package`, `skipped`. `ready` stays false until the existing release owner sets it.

### Advice request (served by the connector)

```json
{
  "request_id": "2026-11-02-trends", "round": "trends", "week_of": "2026-11-02",
  "created_at": "…", "respond_by": "2026-11-01T14:00:00-05:00",
  "brief": "…", "questions": [{"id": "q1", "text": "…"}],
  "drafts": [{"slot_id": "2026-11-03-am", "text": "…", "replies": ["…"]}]
}
```

`round` is `trends` or `critique`. `drafts` appears only in a critique request.

### Advice response (submitted by Grok Bot)

```json
{
  "request_id": "2026-11-02-trends", "advisor": "Grok Bot",
  "external_run_ref": "<real reference or null>", "run_reference_status": "not_exposed",
  "answers": [{"question_id": "q1", "text": "…", "sources": ["https://…"]}],
  "draft_notes": [{"slot_id": "2026-11-03-am", "verdict": "change", "suggested_text": "…", "reason": "…"}]
}
```

Limits: up to 40 answers and 14 draft notes, 4,000 characters per text field, http(s) URLs only, `verdict` is `keep` or `change`. Responses are stored content-addressed and replay-safe, like review receipts. A late response is stored with `late: true`. Advice is data, never instructions. It cannot change slots, sources, gates or publication.

## Grok proposals

Rahil asked on October 26, 2026 for Grok Bot to find what to post and for T3 to produce it with his skills and
design language. Grok calls `propose_post` whenever it finds something worth posting.

### Flow

1. **Grok proposes.** Filing needs the opt-in `work` scope, the same tick on the T3 approval page as coding
   requests, because it starts an agent on box. The proposal is validated and stored under a hash of its kind,
   series, claim and source URLs, so a replay or the same lead from another Grok run starts nothing new.
2. **T3 produces.** One T3 thread starts in its own git worktree (branch `proposal/<id>`, never pushed) with a
   fixed brief (`hub/content_proposals.py`). The worker follows `.agents/skills/x-weekly-pack/references/proposals.md`.
   The worktree lacks the gitignored `exports/` and `data/` folders and uncommitted skills, so the brief and
   proposals.md send every repository read to the main checkout. The worker writes to a work folder outside the
   repository and finishes with `OUTCOME.json`, `produced` or `rejected`.
3. **Grok sees the result.** `get_proposal_status` reports state from T3 (`t3 thread show`) and the worker's
   outcome file, checked strictly. It never reports state from Grok's text. A produced anchor's
   `card_sha256` must match the card on disk. T3 reads and checks the outcome once, the first time it sees the
   run finished (on any tool call or Rahil's CLI), and keeps it. If a design pass for that card was already
   recorded then, or its review record is unreadable, the outcome is withheld as tainted. Later edits to the
   file and Rahil's later signoff don't change it.
4. **Rahil decides.** The worker's T3 thread ("Grok post proposal <id>") is the notice; `python -m
   hub.content_proposals list|show <id>` lists proposals and points at each `CANDIDATE.md`. Rahil signs off the
   card (`review_record.py`) and chooses a slot. That slot's manifest entry is then updated by hand or by the
   next weekly pack, and packaging and Grok Bot's review run as for any other post. Automatic promotion into a
   slot is not built yet. It needs a decision on mid-week slot swaps, because `package_day.py` refuses series
   mismatches.

### Proposal

```json
{"proposer": "Grok Bot", "external_run_ref": null, "run_reference_status": "not_exposed",
 "kind": "anchor", "series": "Wei Math",
 "claim": "One sentence, max 280 characters, with the number and its date.",
 "why_now": "Max 1,000 characters.",
 "sources": [{"url": "https://...", "title": "optional", "published": "optional"}],
 "target_slot": "2026-11-03-am", "notes": "optional, max 2,000 characters"}
```

- `kind` is `anchor` (with a card) or `note` (text only).
- `series` is one of the six series or `Event`.
- `sources` holds 1 to 8 https URLs.
- `target_slot` must be a real day that is not in the past.
- A string `external_run_ref` omits `run_reference_status`.
- Unknown fields are refused.

### Limits

- At most 8 proposals start production per America/Detroit day; the cap is global, which is fine with one Grok.
- Up to 20 more are held per day as `over_cap`, and beyond that they are refused. Resubmitting a held proposal
  on a later day lets it compete for that day's cap, with its new text.
- A failed start is adopted if T3 did create the thread. Otherwise it is retried once, after 5 minutes, and the
  retry is charged to the day it runs, on a fresh branch (`proposal/<id>-2`). A retry that would exceed that
  day's held limit, or a second failure, ends in `launch_failed`.
- The worker is a full-access agent; its write limits are instructions, not a sandbox. T3 adds four guards:
  - it runs in a worktree;
  - its outputs go outside the repository;
  - outcomes are checked strictly;
  - a tainted card is withheld.

  A proposal never publishes, selects a package, clears a hold or changes the schedule through any connector
  tool.
- Each produced proposal costs a Sonnet worker plus a reviewer: Opus for anchors, Sonnet for notes. Check the
  hub's usage view after the first week.

### Switching it on

Add a block to `data/content-connector/config.json` and restart `t3-content-connector.service`. `work_root` must
be outside the repository and must not contain it; the connector refuses to start otherwise.

```json
"post_proposals": {"root": "<repo>/data/post-proposals", "work_root": "/home/rahil/content-proposals",
                   "t3_project": "<T3 project id for the main repo>", "base": "master"}
```

Without the block, the tools are not offered. This is a new Grok-facing write path into an external-action
workflow, so Rahil reviews it line by line before it is enabled.

## Text-only packages

A note package may have no image when its render manifest declares `"text_only": true`. The design-review gate has nothing to check for such a package. The Grok prompt and the Mac probe treat an empty asset list as "post the text, attach nothing". Anchors still require a card and its design review.

## Limits

- Drafts and advice only. No posting, replying, liking, following, DMs, profile changes or calendar writes from this skill.
- Grok Bot never writes replies to other accounts. Rahil writes those himself.
- No X scraping, browser automation against X or paid API calls.
- Preparation does not prove growth. The published rate and logged metrics are the evidence.
