# X growth best practices for @Bhavanzim · part 2 of 4

[Index](../x-growth-best-practices-20261014.md)

## What the current ranker does

Sources: [README](https://github.com/xai-org/x-algorithm), [`home-mixer/params/param.rs`](https://github.com/xai-org/x-algorithm/blob/17c96bf346df3d62b90f1bb01830d432dba74485/home-mixer/params/param.rs) (weights at lines 320 to 437), [`xai-value-model/scoring.rs`](https://github.com/xai-org/x-algorithm/blob/17c96bf346df3d62b90f1bb01830d432dba74485/xai-value-model/scoring.rs).

The For You feed gathers posts from followed accounts and from outside the viewer's network, predicts the probability that this viewer takes each of about 25 actions on each post, and adds those predictions with fixed weights. The code comments warn that weights multiply predicted probabilities, not raw counts: "one report cancels 468 likes" is explicitly called a misreading.

| Signal | Default weight | What it means for these posts |
| --- | --- | --- |
| Like | 0.66 | Lowest-value positive action. |
| Repost | 1.0 | Worth less than a reply or quote. |
| Reply, quote | 5.0 each | A post that invites a factual correction or a "here's my number" reply is worth more than one that collects likes. |
| Reply from a mutual follow | +15 boost on the reply weight | Shipped July 2026 ([change note](https://github.com/xai-org/x-algorithm/blob/17c96bf346df3d62b90f1bb01830d432dba74485/docs/BIDIRECTIONAL_BOOST_CHANGE.md), [Bier post](https://x.com/nikitabier/status/2076747704248758617)). Mutuals matter more than follower count. |
| Share via copy link / DM / share | 20 / 5 / 2 | The single biggest positive weights. |
| Follow author | 4.0 | A post that makes someone follow is valued; the bio and pinned post support it. |
| Link open | 0.2 | Positive, not a penalty. |
| Dwell, click dwell time | 0.05, 0.4 (continuous) | Time spent reading counts; a dense chart card earns it. |
| Photo expand, video open | 0.05, 0.02 | Small. |
| Video quality view, video watch time | 0.0 in the home-mixer defaults | **No separate video bonus** in the published defaults. Videos under 10 seconds aren't eligible for the video-view head at all (`MinVideoDurationMs` = 10,000). |
| Bookmark | not a scored action | Bookmarks feed the viewer's interest history but have no weight in the final score. Track them as a value signal, not a reach lever. |
| Not interested / mute / block / report | −52.3 / −58.8 / −31.2 / −234 | The largest weights in the file. |

Other mechanics in the code:

- **Age**: posts older than 48 hours are filtered out of For You ([README](https://github.com/xai-org/x-algorithm)). A post's reach window is about two days.
- **New-author lift**: original posts (not replies or reposts) from authors with 50,000 or fewer followers, under 2 hours old and under 200 home impressions can be lifted to a higher feed position by sampling ([`author_cold_start.rs`](https://github.com/xai-org/x-algorithm/blob/17c96bf346df3d62b90f1bb01830d432dba74485/home-mixer/scorers/author_cold_start.rs), params at lines 490 to 516 of `param.rs`). The code gates it by experiment arm, so it may not apply to every viewer. This is why the first 2 hours matter.
- **Replies outside the viewer's network**: dropped from For You candidates under the current default (`EnablePhoenixOonReplies` = false, [`oon_retweet_reply_filter.rs`](https://github.com/xai-org/x-algorithm/blob/17c96bf346df3d62b90f1bb01830d432dba74485/home-mixer/filters/oon_retweet_reply_filter.rs)). Replies to big accounts are seen in the conversation view, not pushed into strangers' feeds.
- **Out-of-network discount and author diversity**: posts from unfollowed authors are multiplied by a factor below 1 (0.75 in the scoring tests). The `vm-ranker` defaults halve each further post by the same author in one feed load, down to a floor of 0.25 ([`vm-ranker/params.rs`](https://github.com/xai-org/x-algorithm/blob/17c96bf346df3d62b90f1bb01830d432dba74485/vm-ranker/params.rs), lines 170 to 186). Posting in bursts has diminishing returns; the plan's spacing is right.
- **Account reputation**: `user-cred-v2` runs PageRank over the follow and engagement graph; `agatha` labels accounts from blocks, reports and spam reports relative to likes ([README table](https://github.com/xai-org/x-algorithm)). Who follows and engages with Rahil matters, not just how many.
- **Premium**: no Premium or verification term appears in the published ranking code (searched `home-mixer`, `xai-value-model`, `vm-ranker`, `phoenix`). X's [Premium help page](https://help.x.com/en/using-x/x-premium) lists tiered reply prioritization, which acts in conversations. Buffer's reach gap may come from that, from other surfaces, or from who buys Premium. Unresolved.
- **Links**: X staff said in 2026 that links are not deboosted ([Bier, X](https://x.com/nikitabier/status/2040968250604102105); [Free Press Journal report](https://www.freepressjournal.in/tech/x-product-head-nikita-bier-confirms-link-penalty-removed-over-a-year-ago-tells-mark-zuckerberg-he-can-post-them-directly)), consistent with the code. Bier has since left X ([Wikipedia](https://en.wikipedia.org/wiki/Nikita_Bier)), so treat his statements as dated. Observed link performance is still weak: Buffer's non-Premium link median is 0% ([Buffer](https://buffer.com/resources/x-premium-review/)), and a Nieman Lab comparison of 18 news accounts found link posts underperform ([Nieman Lab, April 2026](https://www.niemanlab.org/2026/04/do-links-hurt-news-publishers-on-twitter-our-analysis-suggests-yes/); page blocked to the fetch tool, read via search excerpts and [Gigazine's summary](https://gigazine.net/gsc_news/en/20260410-x-post-with-link-low-engagement-with-link)). The likely mechanism is lost on-platform actions after a click, not a rule.

What the data says about format and timing:

- **Format**: Buffer's 52M-post 2025 benchmark (via a [secondary summary](https://gensdinternet.fr/2026/03/23/quel-est-le-taux-dengagement-sur-x-en-2026/amp/); original not reached) gives X engagement rates of text 3.56%, image 3.40%, video 2.96%, links 2.25%. Buffer's Premium study shows text near 0.9% and images 0.4 to 0.5% for Premium accounts. [Ordinal](https://www.tryordinal.com/blog/twitter-x-engagement-data-study) (B2B and startup accounts, Jan 2024 to May 2026) reports image 0.79%, text 0.68%, video 0.54%, and says threads lead. These sources disagree on image versus text; all put video and links below text. *Correlational, mixed.*
- **Timing**: [Buffer 2026](https://buffer.com/resources/best-time-to-post-on-twitter/), 8.7M Buffer-scheduled posts, engagement rate, normalized to local time: best Tue 9 a.m., Wed 10 a.m., Wed 9 a.m.; best days Wed, Tue, Thu; Saturday worst; evenings 6 to 11 p.m. worst every day. Buffer itself says timing "might not be as vital" as before. Sprout and Hootsuite point at midday and 9 to 11 a.m. respectively (reported in the same search; not opened). *Correlational, general audience.*
- **Polls**: Ordinal reports polls at 0.89% engagement but low reach (via search excerpt; the figure isn't on the fetched page). Thin.
