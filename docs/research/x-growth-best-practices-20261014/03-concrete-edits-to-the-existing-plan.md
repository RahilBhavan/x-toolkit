# X growth best practices for @Bhavanzim · part 3 of 4

[Index](../x-growth-best-practices-20261014.md)

## Concrete edits to the existing plan

Each edit names the series it affects. Cadence, slot and Premium changes need Rahil's approval before the hub schedule or Grok Bot routine changes.

### Cadence and timing

| Edit | Series | Why | Evidence |
| --- | --- | --- | --- |
| Keep at most 3 original posts a week. Do not raise post volume to grow; add replies instead. | All | Author-diversity decay, and the plan's evidence rule takes real work per post. | Code |
| Run a timing test: Cycle weeks of Oct 27 and Nov 3 at 09:30 America/Detroit; Nov 10 and Nov 17 at 18:00; compare each series against itself. | All | 18:00 is in Buffer's worst window and is already tentative. Two weeks per arm gives each series 1 post per arm per pair of cycles, so the readout is directional only. | Data + method |
| Move the Saturday slot (Eval Log, Drag the Number) to Wednesday. New grid: Tue / Wed / Thu. | Eval Log, Drag the Number | Saturday is the weakest day in Buffer's data, and the engineering audience reads on weekdays. | Data |
| Choose a posting time when Rahil is free for the next 2 hours to answer replies. If classes block 09:30, use 12:00 to 13:00 instead. | All | New-author lift window is 2 hours; replies are weighted 5. | Code |
| Monday filing reaction: within 2 hours of Strategy's or BitMine's Monday 8-K post, a **quote post** of the company's announcement with the per-share figure. Count it as a reply-type action, not one of the 3 series slots, or count it against the Tuesday slot and skip Tuesday. Rahil decides which. | Sats per Share, ETH per Share | The 48-hour age window and attention peak sit on Monday. Quote weight is 5. The plan already says primary-source events take the slot. | Code + plan rule |

### Formats

| Edit | Series | Detail |
| --- | --- | --- |
| **Chart card first.** Main post = one sentence with the filed figure, the break-even and the date, plus one chart card. Link to the page, filing or repo in the first self-reply. | Sats per Share, ETH per Share, Onchain Receipts | Example rewrite of the Oct 11 thread: post 1 becomes the current post 2 ("Week ending Oct 11: STRC closed at $99.65; Strategy's rotation adds bitcoin per share below $119.07 ...") with `gap-MSTR.png`; the tool link moves to reply 1; the definition and the code link go to reply 2. |
| **Receipts thread, 2 to 4 posts.** Root complete on its own; each reply carries one filing link and the exact figure it supports. | Onchain Receipts, Sats per Share | Matches the code (only the root gets the new-author lift) and keeps evidence one tap away. |
| **Past-fact polls only.** A poll asks what a filed number did, and the answer follows in a reply with the filing. Never ask where a price or ratio is going. | ETH per Share, Sats per Share, Spec It | The Oct 11 BMNP poll ("Did net ETH per share go up or down that week?") is the template and fits `framing.md`. Poll reach evidence is thin; test once per cycle at most. |
| **Short clip only where the interaction is the content.** 10 to 30 seconds of dragging the input and the outcome flipping, captioned, with the live page in the reply. | Drag the Number | No video bonus in the published weights; a clip earns its place by showing the mechanism. Keep it at 10 seconds or more if it's a video, because shorter clips aren't eligible for the video-view head. |
| **Eval table as an image.** One results table (n, answered, correct abstentions, failures) as a card, failure examples in the reply, repo link last. | Eval Log | Dense, accurate tables earn dwell; engineers send them. |
| **Text-first teardown.** One user task, one friction, the metric tree as an image, and one question to PMs that asks for their measurement, not their opinion of the company. | Spec It | Text performs well on X in both Buffer datasets; the question invites replies (weight 5). |
| **Articles (optional, Premium only).** One monthly long-form methods page per finance series, pinned or linked from replies. | Sats per Share, Eval Log | Articles reached all Premium tiers in January 2026 ([Storyboard18](https://www.storyboard18.com/digital/x-expands-long-form-articles-access-to-all-premium-subscribers-87544.htm)). Reach evidence is thin. |

### Reply routine (manual, never automated)

Keep replies human-written and outside the Grok Bot posting workflow. The [Grok Bot spec](../../specs/grokbot-content-link.md) already excludes replies, and [X's automation rules](https://help.x.com/en/rules-and-policies/x-automation) restrict automated replies and automated engagement.

- **Daily, 20 to 30 minutes, on weekdays.** About 5 to 10 substantive replies. Quality over count; vendor guides cite 15 to 20 a day with unverified results ([Teract](https://www.teract.ai/resources/twitter-reply-guy-strategy-2026), [Postory](https://postory.io/blog/twitter-reply-strategy)), but every off-topic reply risks a mute (−58.8).
- **Who (build the list from public posts; no outreach):**
  - Sats per Share: Strategy's corporate and executive accounts when they post a purchase or issuance, and independent analysts who model mNAV and preferred dividends.
  - ETH per Share: BitMine's accounts on 8-K Mondays, and ETH-treasury analysts.
  - Onchain Receipts: Coinbase, Base and Coinbase engineering/product accounts posting launches; onchain-data analysts (Dune, Ondo/RWA researchers).
  - Spec It: crypto and fintech PMs who post teardowns.
  - Eval Log / Drag the Number: AI engineers and forward-deployed engineers who post evals, and frontend people who post interactive explainers.
  - Size guide from the guides: mostly accounts 2 to 10 times Rahil's size, a few large ones only when he has a number they don't (anecdote).
- **What a reply contains:** one measured fact the parent post lacks, with its source and date, written per `framing.md`. Example shape: "At the Oct 11 close, STRC was $19.42 below the $119.07 level where the rotation adds net sats per share. Filing: [link]". Never "great buy", "bullish", "undervalued" or price talk, even when the parent post uses it.
- **When:** within the first hour of the parent post when possible (anecdote; consistent with the 48-hour window).
- **Mutuals:** follow people whose work Rahil actually reads; reply to their posts over weeks. Don't follow-for-follow.
- **Answer every substantive reply on his own posts in the first 2 hours.** The 2023 "author reply = 75 likes" figure is from the old code and is not in the 2026 weights; the reason now is the reply weight and the relationship, not a bonus.

### Link placement

- Default: no link in the main post. First self-reply carries the page or filing; second reply carries code or CSVs.
- Exception: Drag the Number may test the link in the main post once (the live page is the deliverable). Compare against a reply-link episode before deciding.
- Every number in the main post still names its source and date in the text, so the post is checkable without clicking.

### Profile

- **Bio** (draft, for Rahil to edit): what is measured, for whom, and where the receipts are. Example: "Student. I measure what capital actions do per share (Strategy, BitMine) and test LLMs on SEC filings. Every number links to its filing." No ticker cheerleading, no forecast language.
- **Pinned post:** the best receipts post (the STRC break-even card with the filing reply chain), refreshed when a newer one beats it on follows per 1,000 impressions.
- **Link:** rahilbhavan.com, with the six series listed there.
- **Header:** a static chart card in the public design system, labeled with its data date.
- Cashtags: at most one, only when the ticker is the subject. No evidence either way was found for cashtag reach; treat as a test.

## Weekly metrics checklist

Source: X's free per-post analytics in the mobile app (impressions, engagements, profile visits, link clicks per post, per [Sociality](https://sociality.io/blog/twitter-analytics/) and [Neal Schaffer](https://nealschaffer.com/twitter-analytics)), and the account analytics page at `x.com/i/account_analytics` with its CSV export where available ([OpenTweet](https://opentweet.io/tools/x-analytics-csv-analyzer); a vendor; verify on the account). Which tier unlocks the account dashboard is disputed ([OpenTweet claims Premium+](https://opentweet.io/x-analytics-replacement); others say Premium). No paid API is needed. Record the numbers in the hub by hand.

Per post, read at 48 hours (the end of the For You window):

- [ ] Impressions
- [ ] Engagements: replies, quotes, reposts, likes, bookmarks (separately)
- [ ] Profile visits
- [ ] Link clicks (from the reply link)
- [ ] New followers that day (follower count delta), and **follows per 1,000 impressions**
- [ ] Replies or quotes from accounts on the target list (names)

Weekly:

- [ ] Net followers; followers who work at or cover Strategy, BitMine, Coinbase or the AI/PM targets
- [ ] Mutual follows with the target list (count and names)
- [ ] Reply routine: replies sent, profile visits the day after, and which parent accounts produced visits
- [ ] Negative signals seen: hide/mute indications, reports, or a sudden impressions collapse
- [ ] Outcome: inbound DMs, recruiter or employee contact, interview mentions of a post. This is the real goal metric.
- [ ] Timing-test arm for the week and its per-series medians

Per cycle (two weeks): for each series, median impressions, profile visits and follows per 1,000 impressions. Decide on a change only after at least two cycles agree, and record that the sample is tiny.
