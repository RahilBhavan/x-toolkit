# Learning loop: baselines, the niche and edits

How the weekly review gets better from Rahil's own numbers and edits. Adapted from Tobia Donadon, Viral Machine
(fetched 2026-10-19); the review of what was taken and what was left is
`docs/research/viral-machine-review-2026-10-19.md`. Everything here is reading and writing notes: nothing
fetches X, posts, replies or follows. `framing.md` wins over every rule below, and no rule learned here may
loosen it or the [hard limits](../SKILL.md#hard-limits).

## The yardstick: his normal post now

Judge a post against the account's own recent normal, not a fixed number. `metrics.py` prints **x normal**: a
post's impressions divided by the median of up to 30 earlier original posts that were already 48 hours old
when it went out. It needs 5 such posts; before that the column is blank. It uses only earlier posts, so a
result never changes later as the account grows. Reading it:

- About 1 is an ordinary post; 2 or more is a hit for this account; 5 or more is an outlier.
- Impressions alone can mislead. A post at 3 x normal with few follows and replies from bots or sellers is
  reach, not a win: read its replies before calling it one. Follows per 1,000 impressions and target-company
  contact stay the scoreboard ([measurement](measurement.md)).
- With 3 posts a week, one week is anecdote. Same rule as before: change a format or slot only when two
  cycles agree.

## Reading the niche (weekly, by hand)

Rahil keeps a list of peer accounts with his reply targets (private, in the hub or ignored `data/`). Include
some peers at 0.5 to 3 times his size as the realistic benchmark, not only the larger accounts he replies to.
Brand and company accounts are news sources, not peers.

- **Outliers by each account's own normal.** A peer post counts as an outlier when its views are 3 or more
  times that account's typical post (the median of its last 10 to 30 originals on the profile), not because
  the raw number is big. A 3,000-view post from an account that usually gets 500 says more than a
  20,000-view post from one that usually gets 15,000.
- **Name the mechanism, never the words.** For each outlier on a series topic, one line: what made it
  forwardable (a table, a claim checked against a filing, a clip). No run of 6 or more words from someone
  else's post goes into a draft.
- **Questions under the outliers.** Read the first replies. A factual question real people asked and liked
  ("what is the break-even at today's STRC price?") is a candidate: the fact Rahil adds in a reply, the
  closing question of a planned post, or an episode idea for Rahil to decide. Use the need, not the asker's
  wording; never quote or tag the asker. Questions asking for price calls or forecasts are out (framing).
- Source of reads: Rahil in the app, or Grok Bot's built-in X reading if he chooses to use it. This skill
  does not scrape X, run browser automation against it or call a third-party X API.

Record the week's niche notes in the hub: outlier link, x its own normal, mechanism, any question found.

## Edits become rules

Every change between a package and what went out, whether Rahil's edit or a Grok Bot changes-requested
review, is a labeled example. In the weekly review:

1. Compare the package text with the published text (receipt URL) and any review notes.
2. Name each change in a few words: "cut the closing question", "moved the date to line 1", "removed 'only'".
3. The same kind of change twice is a rule. Add it below with the two package ids as evidence. A mechanical
   rule may become a `preflight.py` check.
4. A rejected package is a signal too: record the reason, his words or the best guess marked as a guess.
5. A rewrite of more than half a post: note what he kept; that part was right.

## Drafts vs his own posts

If Rahil posts originals he wrote alone, mark the weekly log's `Origin` column `own`, and package posts
`package`. `metrics.py` then compares their median x normal. If package posts lose to his own for two weeks
running, with at least 2 judged posts on each side in both weeks, change **how** packages are written
(post 1 shape, line length, what he does that drafts don't), not only which episode is proposed. Fewer
posts than that is anecdote: note it and wait.

## Changing how drafts are written

At most 3 changes per weekly review, each with its evidence (package ids, x normal, the edit). Date each
change below. Two weeks later, check it against the same numbers; if it made things worse, revert it.
Process changes only: the series plan, cadence and slots stay Rahil's decision
(`docs/specs/x-series-by-target.md`).

## Rules from edits

| Date | Rule | Evidence (package ids) | Checked on |
| --- | --- | --- | --- |
| | None yet. | | |

## Planned experiments (craft loop, Oct 27, 2026)

Two cheap tests from the craft research loop; the rest wait for two clean weeks of baseline (`docs/research/craft-loop/2026-10-27/synthesis.md`). Judge each at 48 hours or later against his normal post, and change the default only after two agreeing cycles.

1. **Line-item source reply.** Reply 1 names one specific filing line item, table or page beside the link (Willison's "a detail that shows I read past the first paragraph"). Measure: replies and profile clicks on the post versus his normal post.
2. **Dated correction replies.** When a reader corrects a number, reply with the dated corrected figure and its source, without verdict words (Rahil's own procedure; swyx for the attitude). Measure: whether the corrector or a target-company account engages again within a week.

