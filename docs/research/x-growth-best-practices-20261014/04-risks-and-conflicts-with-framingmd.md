# X growth best practices for @Bhavanzim · part 4 of 4

[Index](../x-growth-best-practices-20261014.md)

## Risks and conflicts with framing.md

- **Engagement bait** ("RT if", "comment X for the file", ragebait questions, "you won't believe"): no X policy names it, but it invites "not interested" and mutes, the heaviest weights, and it reads as unserious to recruiters. [Platform manipulation policy](https://help.x.com/rules-and-policies/platform-manipulation) covers inauthentic engagement.
- **Automation**: auto-replies, auto-likes, auto-follows and automated posting about trending topics are restricted by [X's automation rules](https://help.x.com/en/rules-and-policies/x-automation). Scheduled original posts through Grok Bot are within the authorized workflow; replies stay manual.
- **Investment language**: the crypto-treasury audience uses "bullish", price targets and "accretive" as a verdict. Replies and quote posts must keep `framing.md` language even when the parent post doesn't: per-share effect at disclosed prices and where break-even sits, no "right" or "smart", no forecasts. A poll about where STRC or BMNR will trade is out.
- **Hooks**: growth guides push curiosity-gap hooks. Allowed form: lead with the measured number. Not allowed: an adjective on the number or a verdict headline.
- **Em dashes**: drafts from guides and models often contain them; the package check should reject them.
- **Duplicate posting**: posting the same card from multiple slots or reposting one's own posts repeatedly hits the author-diversity decay and dedup filters.
- **Premium dependence**: if the Premium test is run, the comparison must account for it, or the timing and format tests become confounded. Start Premium at a cycle boundary.
- **Stale claims**: the code changes every few weeks, and X staff statements predate staff changes. Re-check `param.rs` before the next plan revision.

## Sources

Primary (code and X):

- xai-org/x-algorithm, README and code at commit `17c96bf`, Oct 14 2026: https://github.com/xai-org/x-algorithm
- Weights: https://github.com/xai-org/x-algorithm/blob/17c96bf346df3d62b90f1bb01830d432dba74485/home-mixer/params/param.rs
- Score arithmetic: https://github.com/xai-org/x-algorithm/blob/17c96bf346df3d62b90f1bb01830d432dba74485/xai-value-model/scoring.rs
- New-author lift: https://github.com/xai-org/x-algorithm/blob/17c96bf346df3d62b90f1bb01830d432dba74485/home-mixer/scorers/author_cold_start.rs
- Out-of-network reply filter: https://github.com/xai-org/x-algorithm/blob/17c96bf346df3d62b90f1bb01830d432dba74485/home-mixer/filters/oon_retweet_reply_filter.rs
- Author diversity defaults: https://github.com/xai-org/x-algorithm/blob/17c96bf346df3d62b90f1bb01830d432dba74485/vm-ranker/params.rs
- Mutual-follow reply boost change log: https://github.com/xai-org/x-algorithm/blob/17c96bf346df3d62b90f1bb01830d432dba74485/docs/BIDIRECTIONAL_BOOST_CHANGE.md
- Bier on the July 2026 boost: https://x.com/nikitabier/status/2076747704248758617
- Bier, "Links are not deboosted": https://x.com/nikitabier/status/2040968250604102105
- X Premium help (reply prioritization): https://help.x.com/en/using-x/x-premium
- X automation rules: https://help.x.com/en/rules-and-policies/x-automation
- X platform manipulation and spam policy: https://help.x.com/rules-and-policies/platform-manipulation

Data studies:

- Buffer, X Premium reach, 18.8M posts, Aug 2024 to Aug 2025: https://buffer.com/resources/x-premium-review/
- Buffer, best time to post, 8.7M posts, March 2026: https://buffer.com/resources/best-time-to-post-on-twitter/
- Buffer 2025 format benchmark via secondary summary: https://gensdinternet.fr/2026/03/23/quel-est-le-taux-dengagement-sur-x-en-2026/amp/
- Ordinal engagement benchmarks, Jan 2024 to May 2026: https://www.tryordinal.com/blog/twitter-x-engagement-data-study
- Nieman Lab, links and news publishers, April 2026: https://www.niemanlab.org/2026/04/do-links-hurt-news-publishers-on-twitter-our-analysis-suggests-yes/
- Gigazine summary of Nieman Lab: https://gigazine.net/gsc_news/en/20260410-x-post-with-link-low-engagement-with-link

News and secondary:

- Social Media Today, X link handling test: https://www.socialmediatoday.com/news/x-formerly-twitter-testing-links-in-app-link-post-penalties/803176/
- Free Press Journal, link penalty statement: https://www.freepressjournal.in/tech/x-product-head-nikita-bier-confirms-link-penalty-removed-over-a-year-ago-tells-mark-zuckerberg-he-can-post-them-directly
- Nikita Bier (role and departure): https://en.wikipedia.org/wiki/Nikita_Bier
- Social Media Today, Grok-based ranking: https://socialmediatoday.com/news/x-formerly-twitter-switching-to-fully-ai-powered-grok-algorithm/803174
- TechCrunch, Communities changes, March 2025: https://techcrunch.com/2025/03/04/x-updates-communities-with-new-filters-sorting-options-and-a-way-to-see-your-own-posts
- Social Media Today, Communities posts visible beyond members: https://www.socialmediatoday.com/news/x-formerly-twitter-makes-communities-posts-visible/739116/
- Storyboard18, Articles for all Premium tiers: https://www.storyboard18.com/digital/x-expands-long-form-articles-access-to-all-premium-subscribers-87544.htm

Analytics access (secondary; verify on the account):

- Sociality, X analytics guide 2026: https://sociality.io/blog/twitter-analytics/
- Neal Schaffer, X analytics 2026: https://nealschaffer.com/twitter-analytics
- OpenTweet, analytics paywall claim and CSV export path (vendor): https://opentweet.io/x-analytics-replacement , https://opentweet.io/tools/x-analytics-csv-analyzer

Anecdote and vendor guides (tactics only; numbers unverified):

- Teract, reply strategy 2026: https://www.teract.ai/resources/twitter-reply-guy-strategy-2026
- Postory, reply strategy: https://postory.io/blog/twitter-reply-strategy
- Tom Butler, reply strategy anecdote: https://x.com/tomlbutler/status/1923972320973967595
- Indie Radar, reply method: https://indieradar.app/blog/reply-guy-method-grow-x-twitter-zero-followers

Gaps: no source found that isolates small finance or engineering accounts; Communities are being retired (see the second pass) and are left out. Premium's causal effect, the analytics tier boundary and @Bhavanzim's own baseline remain unverified.
