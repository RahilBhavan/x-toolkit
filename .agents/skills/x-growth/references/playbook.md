# Playbook: posts, replies and profile

Evidence labels: **code** (see [ranking-signals](ranking-signals.md)), **data** (a dataset with a stated n,
correlational), **anecdote** (creator or vendor report). Full citations are in
`docs/research/x-growth-best-practices-20261014.md`. The approved cadence and episode list live in
`docs/specs/x-series-by-target.md`; this file proposes how to execute them, not what to publish.

## A post

1. **Lead with the measured number.** Post 1 states the filed figure, its date and what it is compared with, plus
   one chart card. It must make sense without a click. *Code: only the root gets the new-author lift; dwell and
   click-dwell count.*
2. **Links go in the first self-reply.** Filing or page first, code or CSVs second. Each number in post 1 still
   names its source and date in words. *Data: Buffer, non-Premium link posts at 0% median engagement since March
   2025. Code: no explicit link penalty; X said in July 2026 links are no longer deboosted. Treat link placement as
   a test (One Lever may test the link in post 1), not a settled rule.*
3. **2 to 4 posts per thread.** Post 1 complete; later posts are optional detail and evidence. *Code: one
   candidate per conversation.*
4. **Make it worth forwarding.** One claim, one figure, one comparison, readable at phone width. *Code: copy-link
   share 20, DM share 5.*
5. **Invite a factual reply, not an opinion.** "What number do you get for week X?" or "Which input would you
   change?" Never a bait phrase. *Code: reply and quote 5 each; bait is a labeled spam type.*
6. **One hashtag at most, one cashtag at most and only for the subject.** Cashtags now render as Smart Cashtags
   with live charts. *No ranking effect in code; hashtag abuse is a spam type.*
7. **At most one @mention.** *Code: two or more trigger a real-time spam check.*
8. **Run `scripts/preflight.py`** on the exact text before it enters a package.
9. When quoting or replying to a primary source, name the entity, the document and its creator, and say what the post adds so the reader gains something without clicking (Willison 2024-12-22: credit the creator, add something extra). Say why the document matters, never a verdict on the person; that limit comes from framing.md, not Willison.
10. **Alt text per image.** Each image takes its own description of at most 1,000 characters, added before posting
   ("+Alt" in the app, "Add description" on x.com); it is not shown in the feed, screen readers and braille displays
   read it, and videos cannot take one. X's only quality instruction is concise and descriptive. *X Help, "How to
   make images accessible for people", Wayback snapshot 2024-12-28. X claims no reach effect; write it for readers.*

## Formats by series

In a source reply, name beside the link one detail that shows the filing was read past its opening (a line item, page or table) (Willison, "My approach to running a link blog", 2024-12-22; practitioner).

| Series | Main post | First reply | Notes |
| --- | --- | --- | --- |
| Sat Math | Break-even sentence ("adds net sats per share while STRC trades below $X; it closed at $Y") + gap card | 8-K link and date | Same day as Strategy's Monday 8-K is strongest (48 h window). |
| Wei Math | ETH per share from the 8-K + per-share card | 8-K link | Past-fact poll allowed: "did net ETH per share go up or down that week?" with the answer and filing in a reply. |
| Receipts | Claim vs onchain figure, with block or date range | Explorer or Dune link, method | Quote the company's own announcement when checking it (quote weight 5). |
| Requested | The ask (quoted, linked in reply), the prototype in one line, the one finding + card | Repo and demo link, incumbents credited | Say "prototype". A build with no finding isn't posted. |
| Held Out | Results table card (n, answered, correct abstentions, failures) | Failure examples, repo link | Engineers forward tables. |
| One Lever | Text-first: user task, friction, the one change, the metric it moves; a 10 to 30 s captioned slider clip when a live page exists | Metric tree image or live page link | Text matches or beats images on X in Buffer and LigoSocial data. Clips under 10 s aren't eligible for video-view prediction. Was Spec It and Drag the Number until Oct 28. |

Polls: past facts only, never forecasts. Thin reach evidence; once per cycle at most.

## Timing

- Post when Rahil can answer replies for the next 2 hours (new-author lift window). *Code.*
- Proposed test: 09:30 America/Detroit weekdays against the current 18:00. *Data: Buffer 8.7M posts ranks 6 to 11
  p.m. worst every day and Saturday the worst day; engagement rate, Buffer users, normalized to local time.* The
  18:00 slot is marked tentative in the plan. Changing slots is Rahil's decision.
- Event first: a filing reaction within hours beats the scheduled slot.

## Reply routine (manual only)

Replies are written by Rahil in the app, never generated and pasted unedited, never automated. *Code: the reply
scorer sees whether a reply was pasted, near-duplicate replies are labeled, and X's automation rules restrict
automated replies.*

- **Daily, 20 to 30 minutes on weekdays, 5 to 10 replies.** Vendor guides suggest 15 to 50 a day; at this account's
  credibility, volume risks mutes and the low-quality-reply label. *Anecdote vs code.*
- **Targets:** a list Rahil supplies, kept private in the hub or under the ignored `data/` (template below). Never
  invent handles; ask. Mostly accounts 2 to 10 times Rahil's size that post about Strategy, BitMine, Coinbase/Base, RWA,
  PM work, LLM evals or frontend explainers, plus a few large accounts when Rahil has a number they lack.
- **Content:** one measured fact the parent lacks, with source and date, in `framing.md` language even when the
  parent uses price talk. One reply per conversation; don't stack self-replies (multi-step reply spam check).
- **Corrections:** expect corrections and treat them as part of posting in public (swyx, "Learn in Public", 2018: "let the internet correct you"; practitioner). Rahil's own procedure when a reader corrects a number is a reply with the dated corrected figure and its source, in framing language, without verdict words.
- **Mutuals:** follow people whose work Rahil reads; never follow-for-follow. *Code: mutual reply boost 15.*
- **Own posts:** answer substantive replies in the first 2 hours.

Reply-target template:

```
| Handle | Why (series) | Size band | Last replied | Mutual? |
| --- | --- | --- | --- | --- |
```

## Profile

- **Bio:** what is measured, for whom, where the receipts are. Draft: "Student. I measure what capital actions do
  per share (Strategy, BitMine) and test LLMs on SEC filings. Every number links to its filing." Rahil edits.
- **Pinned post:** the best receipts post by follows per 1,000 impressions. Never pin a post whose link could be
  rated low quality (shorteners, unknown redirectors). *Code: pinned bad links label the account for 7 days.*
- **Link:** rahilbhavan.com with the six series listed.
- *Anecdote: profile conversion advice is consistent across guides but untested.*

## Premium (Rahil's money decision)

Evidence for a 4-week test: Premium accounts receive part of the credibility PageRank's random-jump mass (code),
reply prioritization in conversations (X Help), long posts and Articles. Buffer's 18.8M-post study found median
reach under 100 impressions for regular accounts and about 600 for Premium (data, not controlled). If tested, start
at a cycle boundary and note it in the weekly log so timing and format tests aren't confounded.
