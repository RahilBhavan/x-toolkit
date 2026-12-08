---
name: x-growth
description: Draft and check @Bhavanzim X posts, threads, profile edits and weekly metrics against X's published ranking code. Use to draft or preflight a series post or Grok Bot package, plan the reply routine, edit the bio or pinned post, or read X analytics. Not for the weekly batch (x-weekly-pack) or Strategy client posts (strategy-post-loop). Drafting and checks only; it never posts, replies, follows or changes the account.
---

# X growth

## Shared post production

For every new post or substantive revision, start with [X Post Production](../x-post-production/SKILL.md).
It owns the evidence → copy → visual → exact-review workflow and shared rubric. This skill retains its
account/medium-specific rules. Neither an editorial win nor a clean hook approves publication.


This skill turns X's open-sourced ranker, large posting datasets and the project's own rules into an order of work
and checks a script can run. It owns **how** to post. Other documents own the rest:

- `docs/specs/x-series-by-target.md`: what to post and when (six series; the dated Oct 20–Nov 2 two-a-day trial overrides the three-a-week baseline). Proposed slot or
  cadence changes need Rahil's decision.
- `docs/specs/grokbot-content-link.md` and `docs/run-grokbot-content.md`: T3 builds packages; Grok Bot reviews and
  publishes. This skill adds a pre-review check; it does not change who publishes.
- dat-accretion `~/projects/dat-accretion/.claude/rules/framing.md`: facts, never verdicts; no investment or forecast language; no
  adjectives on numbers; no em dashes. **It wins over any growth tactic here.**
- `rahil-design`, `tufte-graphics` and `dataviz`: chart cards and clips.

Evidence and its limits are in `docs/research/x-growth-best-practices-20261014.md`. Code facts are in
[ranking-signals](references/ranking-signals.md), pinned to a commit.

## Hard limits

- No publishing, replying, liking, following, DMs, profile edits or settings changes. Draft them for Rahil, or for
  Grok Bot within its authorized posting workflow (original series posts only).
- Replies are written by Rahil by hand. Do not generate reply text for pasting; suggest the fact and source and let
  him write it. X's reply scorer sees whether a reply was pasted, and automated replies break X's automation rules.
- No scraping X, browser automation against X, third-party logins or paid API calls without Rahil's approval.
- No invented numbers, handles or results. A figure without a source and date is a placeholder; mark it
  `[NEEDS SOURCE]` and the preflight check fails until it is filled.

## Order of work: a post or thread

For a weekly bank or a refresh, first follow [the production loop](references/production-loop.md).
It adapts Strategy's source, challenger, two-order judgement and independent review process to Rahil's voice.
Editorial wins never establish factual, design or publication approval. Run `scripts/audit_week.py` for the current prepared batch before handoff; it verifies existing artifacts without rebuilding them.

1. **Read the episode** in the plan and its sources. Refresh every figure against the filing or data, with dates.
2. **Write post 1 as a complete statement:** the specific observation or question; for numerical claims include the date
   and comparison (break-even, prior week, claim vs onchain). For scheduled series follow the [format contract](references/playbook.md#formats-by-series);
   other posts can stay text-only when a visual adds no information.
3. **Put evidence in replies:** filing or page link in reply 1, code or CSVs in reply 2 when needed. Use 2 to 4 posts when a thread earns the extra space;
   keep a complete observation or question as one post.
4. **Add one factual question** if the post invites a reply. No bait.
5. **Run the check** on the exact text:
   ```bash
   python .agents/skills/x-growth/scripts/preflight.py <package.json | draft.txt> [--premium] [--allow-root-link]
   ```
   FAIL blocks the package. Each WARN needs a recorded reason (for example "link test episode").
6. **Review by eye** with the checklist below, then hand the package to the Grok Bot workflow.

## Review checklist (pass or fail)

- [ ] Post 1 makes sense without clicking; numerical claims have a source, date and comparison.
- [ ] Every figure matches its source; hypotheticals are labeled as such.
- [ ] When a series calls for a full thread, it covers problem, mechanism, result, evidence limit and next test.
  A complete single observation/question does not need extra posts or a forced next-test ending.
- [ ] No verdict, forecast or investment language; no em dashes (`preflight.py` checks the word lists).
- [ ] No bait, at most one @mention, one hashtag and one cashtag.
- [ ] Links in replies, unless this episode is a recorded link test.
- [ ] The chart card reads at phone width and its numbers match the text.
- [ ] Posting time leaves Rahil 2 hours to answer replies.
- [ ] Not near-duplicate wording of a recent post.

## Daily reply routine

Follow [playbook: reply routine](references/playbook.md#reply-routine-manual-only). In a session, help Rahil pick
3 to 10 conversations from his target list (ask for handles; never invent them), and for each give the one fact
and source he could add. He writes and sends the reply himself.

## Weekly review

Follow [measurement](references/measurement.md). Parse exports or the hand log with:

```bash
python .agents/skills/x-growth/scripts/metrics.py <csv> --series-map <map.json> --as-of YYYY-MM-DD
```

Judge posts at 48 hours or later against his own normal post (`x normal`), compare series by medians, and
change a format or slot only when two cycles agree. Report the goal metric (verified contact from target
companies) separately from reach. Then run the [learning loop](references/learning-loop.md): niche outliers by
each account's own normal, factual questions under them, edits turned into rules, and package posts against
his own.

## Daily posting board

`scripts/daily_posts.py` (status, refresh, check, send to the Mac, alarm) is documented in `docs/run-daily-posts.md`.
It never posts, clears a release hold or catches up a missed slot.

## Keeping it current

Run `python .agents/skills/x-growth/scripts/check_weights.py` before relying on a weight, and monthly. On drift,
update `references/weights-pinned.json`, `references/ranking-signals.md` and the research doc's dated summary.
Re-read X's statements with their dates: product staff changed in 2026.

## Self-test

```bash
python -m unittest discover -s .agents/skills/x-growth/tests -v
```
