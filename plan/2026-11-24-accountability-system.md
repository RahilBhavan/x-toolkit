# Accountability system: 1 made + 4 quick a day (plan, Nov 24, 2026)

Rahil's decisions on Nov 24, 2026:
- **The daily unit:** one thing made + 4 quick posts (quote posts, replies, opinions).
- **Grok Bot's role:** it **scouts and drafts**. Rahil edits and posts every item himself.
- **Nudges:** they arrive in **Grok chat on his phone** (T3 Tots).
- **Logging:** **Grok reads his timeline** each night, so the streak counts with no pasting.

This replaces the 8-a-day volume ramp in `2026-11-25-sprint-posts.md`. That file stays as the bank of 167 checked
takes. The made-thing calendar and the quick-post facts both come from it.

## 1. The daily contract

| | What | Counts when |
| --- | --- | --- |
| **Made (1)** | The day's planned post: Mon Sat Math, Tue Receipts, Wed build log, Fri product release or week in three, other days the best bank take for the lane in rotation | Its link is on @Bhavanzim |
| **Quick (4)** | Any mix: a quote post with the missing number, a reply under a target account, a one-line opinion that stays in framing (facts, not verdicts) | Each link is on @Bhavanzim |
| **Deadline** | 21:00 America/Detroit | |
| **Light day** (finals, travel) | 0 made + 2 quick. Rahil sets it the day before with "light tomorrow" | |

**Never miss twice.** A missed day costs the streak. A second missed day in a row starts the next morning's message with it, before
anything else.

## 2. The day, as Rahil sees it (all in Grok chat)

| Time | Message | Made by |
| --- | --- | --- |
| 07:45 | **Morning card:** streak and day N/30. Today's made post, copy-ready with its source. **4+ quick candidates**: a fresh post from a target account (link, its age), why it's worth answering, and a drafted quote or reply carrying one checked number. Rahil edits each in his own words and posts it | Grok scout routine + desk facts from box |
| 13:00 | Only if nothing is logged yet: "0 of 5. Fastest one: <candidate>" | box → T3 Tots |
| 18:30 | Only if under 3 of 5: what's left + 2 fresh candidates | box → T3 Tots |
| 21:00 | Only if under the contract: "never miss twice" line | box → T3 Tots |
| 23:30 | Silent: Grok lists today's @Bhavanzim posts and replies (read-only) and sends them to the box. The desk logs them by tier and target account | Grok log routine |
| Sun 17:00 | **Scorecard** (section 4) + one decision: what to double, what to drop | box → Grok chat |

If the contract is already met, the 13:00, 18:30 and 21:00 messages don't fire.

## 3. Grok Bot's two routines (scout and log)

**Scout (07:45, plus a short re-scout at 18:30 when behind):**
- **Input:** Rahil's target lists (15 per lane) and today's facts pack from box: unused bank takes, the latest ledger
  numbers and fresh RWA figures.
- **Steps:** find target-account posts from the last 12 hours that are still under about 2 hours old at 07:45, or are
  getting conversation. Pick the ones where a checked number adds something. Draft the quote or reply in framing
  language, with the source to go in a follow-up reply.
- **Never:** posts, replies, likes, follows, DMs. Drafts only, per the standing Grok Bot rule and X's automation rules.
  Rahil retypes or edits each one, because X's reply scorer can see a pasted reply.

**Log (23:30):**
- Read-only: today's @Bhavanzim posts, quotes and replies. For each: link, type (post, quote, reply), the account
  replied to or quoted, the time.
- Sends them to the box inbox as a new allowlisted `x_log` kind. The box validates every link (must be
  @Bhavanzim) and runs `desk.py post ... --tier made|quote|reply|opinion --target @handle`. Duplicates are ignored.
- Fallback: if Grok fails a night, Rahil pastes the links or "replies n" and the streak still counts.

## 4. Better analysis: accounts, not just posts

The scorecard grows from counts into a picture of which accounts and formats bring followers.

**a. Account roster** (`data/x-desk/targets.csv` in the hub, private, git-ignored):
- **Columns:** handle, lane, follower count, posts a day, usual posting hours, whether they answer small
  accounts.
- **Upkeep:** Grok refreshes the columns weekly. Rahil owns the list. Grok suggests 3 new accounts a week (2 to 10 times his size, active
  in a lane, answers replies); Rahil adds or ignores them.

**b. Interaction log:** every quick post is tied to its target account (from the 23:30 log).

**c. Outcomes** (weekly, from the X analytics export Rahil downloads on Sunday):
- Per post: impressions, likes, replies, profile visits and follows, where the export has the column.
- Per **target account**: replies made, median impressions per reply, how often the author answered or liked,
  and profile visits and follows on those days. Ranked by follows and profile visits per reply.
- Per **format** (made, quote, reply, opinion) and per **lane**: impressions over his own median (the
  x-growth learning-loop method, judged at 48 hours or later).
- **Timing:** minutes between the target's post and his reply vs the reply's impressions. This tests the
  "first 15 to 30 minutes" rule on his own data.
- **Who followed:** a weekly list of new followers who work at target companies or are on the lists. This is the
  internship-relevant number.

**d. Decisions it drives (Sunday):**
- Drop the 3 target accounts with the lowest return after 4+ replies each, and add 3 from Grok's suggestions.
- Double the format or lane with the best ratio over his median. Never change more than one thing a week.
- Small samples stay labelled small. No verdict on anything with fewer than 5 posts.

## 5. Build order and owners

| # | Step | Owner | Proof before counting on it |
| --- | --- | --- | --- |
| 1 | Finish T3 Tots: "Add to Grok Bot", run its setup, say "phone answers", then `node t3listen setup --machine box` | **Rahil** (accepts xAI's terms) | A test push reaches the phone |
| 2 | Send the target lists (3 × 15 handles) | **Rahil** | File saved, private |
| 3 | Desk: tiers `made/quote/reply/opinion`, `--target`, contract 1 + 4, light days, streak on the contract; tests | Claude | Unit tests + a fake day logged end to end |
| 4 | Daily facts pack + the made-post calendar (30 days, one a day, from the 167 checked takes) | Claude | Pack rebuilds from live data; calendar has no repeats |
| 5 | Box inbox `x_log` kind + validation; 13:00, 18:30, 21:00 and Sunday pushes through T3 Tots (4 box scheduled tasks, notify-only) | Claude; **inbox and connector hunks need Rahil's line-by-line review** | One real Grok log night logs correctly; duplicates and a non-Bhavanzim link are refused |
| 6 | Grok routines: the scout and log prompts, installed on the Mac side | Claude drafts, Rahil installs | One real morning card with 4 usable candidates; one real 23:30 log |
| 7 | Analytics import (X export CSV to the account and format report) | Claude | Report built from a real export |

Unverified until step 6 runs on real data: whether Grok Bot can run timed routines, read the timeline completely and
search target accounts' recent posts reliably. If it can't, the fallback is box-built morning cards (made post +
facts) and Rahil picks the quick targets himself from his X Lists.

## 6. What stays the same

- Facts, not verdicts. Every number is sourced and dated. Preflight runs on every draft.
- No agent posts, replies, likes, follows or DMs for Rahil.
- The bank and fact-check pipeline: "refill the bank" on request.
