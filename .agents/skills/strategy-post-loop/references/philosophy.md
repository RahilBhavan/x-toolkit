# Design philosophy for Strategy software posts

The judge scores every post against these principles, and the challenger aims at the weakest one. Evidence is in hub `docs/research/attention-psychology-2026-10-24/`. The studies come from other platforms, eras and audiences, so treat each rule as a hypothesis for the pilot. Wording is a weak lever: in the best controlled tweet study, people picked the better of two wordings 61% of the time.

## Truth gate (veto, not a score)

**T. Every claim is traceable and no stronger than its source.** It must come from the post's recorded source facts and limits. Hedges stay hedges ("can help" never becomes "does"). Preview, version month, permission, "illustrative" and "suggested" qualifiers stay on the post and on every slide that needs them. There are no invented numbers, UI labels, menu paths, dates, customers or outcomes. Any truth failure rejects the version, whatever its other scores.

**Qualifier position.** "Illustrative", "Suggested" and "Preview" go after the claim in the tweet (or in its first clause) and always in the card footer. They are never the first words and never only a trailing fragment. Test: a standalone last sentence such as "Illustrative example." or "Preview…" fails unless the same qualifier also appears in the first clause, e.g. "In an illustrative example, …" or "Illustrative: …" after the claim. Use at most one trailing qualifier sentence per tweet.

## Scored principles (1 to 5 each)

| ID | Principle | Test the judge applies |
|---|---|---|
| F | Front-load | Do the first 2 to 5 words name the object, failure or distinction itself, not a softener such as "Some metrics…"? |
| C | Concrete | Does it name the real field, setting, step or example rather than an abstraction? |
| P | Real cost | Is the practitioner's actual failure mode stated plainly, without alarm? |
| G | Closed gap | If it opens a question or tension, does the post itself answer it? Is no payoff withheld? |
| S | One true surprise | Does it lead with a distinction a practitioner wouldn't assume? Only one per post. |
| R | Fluent | Short sentences, one idea each, jargon defined. Is every product or component named or defined the first time it appears (e.g. "Strategy Sentinel, the audit/monitoring component…")? Would it read in about 3 seconds? |
| B | Product named, no hard sell | Is the Strategy product tied to the mechanism, with no slogan, superlative or "try now"? |
| V | Card states the takeaway | Does the visual title state the point, and does the card add structure (A vs B, order, checklist) rather than repeat the tweet? |

## How our philosophy compares with common X growth advice

| Common growth tactic | Our rule | Why |
|---|---|---|
| Curiosity-gap hook ("You won't believe…", "Here's why 🧵") | Open the gap and close it in the same post (G) | Curiosity aids attention and memory, but withheld payoffs cost credibility. Trust is this account's asset. |
| Add a question to every post | Ask only when the post answers the question | Question headlines are mixed: positive in one 2013 Twitter test, worse in a Dutch news dataset. |
| Negativity and outrage drive clicks | Name the real failure mode, factually (P) | About 2.3% more clicks per negative word on Upworthy, but in bait-style headlines. Alarm doesn't fit a data audience. |
| Hashtags, @mentions, "RT if you agree" | None | @mentions lowered retweets in controlled pairs. X's ranker labels bait. |
| Big claims and superlatives | No stronger than the source (T); name the product, no hard sell (B) | B2B posts that named the brand and avoided hard sell earned more likes (Swani et al.). |
| Decorative images and stock faces | The card must add structure (V) | Chart titles that state the message improved recall (Borkin et al. 2015). Faces data is consumer Instagram. |
| Post more variations of the same idea | One idea per post, distinct from neighbours | Repetition fatigues a small expert audience. Distinctness is checked mechanically (similarity ≤ 0.70). |
| Optimize for likes | Judge on qualified replies, profile visits and link clicks per impression | Likes aren't qualified demand. Small organic samples are directional only. |

## Card system (fixed by the renderer, not scored)

The cards use Strategy's observed Inter roles (500 headings, 400 body, 600 labels) and orange #FA660F on #F4F4F1. They are 1080px square with 64px margins and a shared grid. The footer carries the qualifier. Text must fit without clipping and read at 390px phone width. X shows at most 4 images per post.
