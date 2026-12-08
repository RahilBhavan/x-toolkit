# X ranking signals, from the published code

Pinned to [xai-org/x-algorithm](https://github.com/xai-org/x-algorithm) commit `17c96bf` (2026-10-14). Values drift
between commits: run `scripts/check_weights.py` before relying on a number, and update this file and
`weights-pinned.json` when it reports drift. Never use the 2023 `twitter/the-algorithm` weights (reply 13.5,
"author reply 75", report −369): they are a different system.

`B` below means `https://github.com/xai-org/x-algorithm/blob/17c96bf346df3d62b90f1bb01830d432dba74485`.

Labels: **[R]** read in the code. **[I]** inferred from the code. The README says production defaults are synced
into the repo by cron, experiments under about 10% of traffic may be absent, and some anti-spam rules, model
prompts and thresholds are withheld.

## How a post is scored [R]

The For You ranker predicts the probability that this viewer takes each action on this post, multiplies each
prediction by a weight and adds them up. Weights apply to **predicted probabilities, not counts**: the code
comments call "one report cancels 468 likes" a misreading (`B/home-mixer/params/param.rs#L291-L319`).

| Action | Weight | Note |
| --- | ---: | --- |
| Share via copy link | 20.0 | Largest positive weight. |
| Reply | 5.0 | Plus a 15.0 boost on original posts when viewer and author follow each other (shipped July 2026, `B/docs/BIDIRECTIONAL_BOOST_CHANGE.md`). |
| Quote | 5.0 | |
| Share via DM | 5.0 | |
| Follow author | 4.0 | |
| Share | 2.0 | |
| Repost | 1.0 | |
| Like | 0.66 | `vm-ranker/params.rs` has 0.5; which set is live is unclear. |
| Continuous click dwell time | 0.4 | Reading time after opening the post. |
| Click | 0.3 | |
| Open link | 0.2 | Positive. No explicit link penalty exists in the ranker. |
| Dwell, photo expand | 0.05 each | |
| Video open | 0.02 | No separate video-view or watch-time weight (both 0.0). |
| Profile click | 0.0 | Profile visits matter for follows, not for ranking. |
| Not interested | −52.272 | |
| Mute author | −58.8 | |
| Block author | −31.2 | |
| Report | −234.0 | |

Bookmarks are not a scored action; they feed the viewer's interest history.

## Distribution mechanics [R]

- **48-hour window.** Posts older than 48 hours are filtered out of For You.
- **New-author lift.** Original posts (not replies or reposts) from authors with 50,000 followers or fewer, under
  2 hours old and under 200 home impressions, can be lifted to a higher slot by sampling
  (`B/home-mixer/scorers/author_cold_start.rs`). It is gated by experiment arm, so not every viewer gets it.
  The sampling is Thompson sampling on likes over home impressions, Beta(0.75 + likes, 49.25 + impressions
  without a like), a prior like rate of 1.5%; of the 2 highest draws, the post the ranker scores higher gets
  the slot (`sample_reward`, `B/home-mixer/scorers/author_cold_start.rs#L243-L255`; enabled by default in
  `B/home-mixer/params/param.rs#L533-L550`, not in `weights-pinned.json`). **[I]** Likes from the first
  followers who see it decide the lift, so post 1 must land for people who already follow Rahil.
- **Out-of-network discount.** Posts from accounts the viewer doesn't follow are multiplied by 0.75
  (`B/vm-ranker/params.rs#L214`).
- **Author diversity.** An author's k-th further post in a feed load is multiplied by 0.75 × 0.5^k + 0.25: 0.625
  for the second, 0.4375 for the third, never below 0.25 (`B/xai-value-model/scoring.rs#L183-L185`, decay and
  floor in `B/vm-ranker/params.rs#L170-L186`). Corrected 2026-10-19; this file said "halved".
- **One post per conversation.** `dedup_conversation_filter` keeps the best-scoring candidate per root post, so
  posts in one thread compete with each other [R]; only the root gets the new-author lift.
- **Replies don't travel to strangers.** Replies from accounts the viewer doesn't follow are dropped from For You
  by default (`EnablePhoenixOonReplies` = false). `self_reply_chain_filter` shows a reply only if the viewer follows
  the author being replied to [R]. **[I]** A reply to a large account reaches the people reading that conversation
  and those of Rahil's followers who also follow the large account.

## Account credibility [R]

`user-cred-v2` runs PageRank over follows plus likes and reposts received in the last 7 days, weighted by the
engager's own credibility. Half the random-jump mass goes **only to Premium or verified accounts**
(`B/user-cred-v2/UserCredV2App.scala#L170-L190`). Score 0 to 100. Thresholds that use it: 50 skips some
abuse enforcement, 54 is a "high PageRank" exemption, 66 exempts replies from the low-quality-reply label.
**[I]** A new small account sits below all of them, so no exemptions apply; Premium raises the score directly.

## Reply quality and spam labels [R]

- Every reply to someone else's post is scored 0 to 3 by an LLM (Grok when the root or parent author has more
  than 250k followers, Gemma otherwise; `B/grox/flows/reply_spam/task_filter.py`). The model sees the replier's
  replies in the last 24 hours, follower count, blocks received in the last 24 hours, the root author's bio and
  **whether the reply was pasted** (`B/grox/core/lm/thread.py#L36-L63`). The rubric prompts are withheld.
- A score of 0 adds `RiskyHighVizReply` unless the replier has credibility 66 or more.
- Two or more of your own replies stacked under a post whose root author has 1,000 or more followers are checked
  as "multi-step reply spam".
- Posts with two or more @mentions get a real-time spam check. Spam types include engagement baiting, engagement
  farming, financial scam, hashtag abuse, scam links and mention abuse (`B/grox/flows/ptos/state.py#L34-L44`).
  Engagement baiting and farming are labeled even for high-credibility accounts.
- Near-duplicate text across posts or replies gets `COPYPASTA_SPAM`.
- A link whose redirect chain has a low-quality verdict labels the post `SPAM_HIGH_RECALL`. Pinning a post with a
  bad or low-quality link labels the account for 7 days.
- `llm_slop_post` and `llm_slop_user` scores add labels for 30 days (model not published).
- Account-level spam scores (`agatha`) relate an account's follows, engagements, hashtags and bio words to report
  and suspension labels. **[I]** Engaging heavily with spam-dense crypto clusters can raise this score.

**Effect of the labels:** `SPAM_HIGH_RECALL`, `DO_NOT_AMPLIFY` and `MALICIOUS_URL` drop a post from
**non-followers'** For You; followers' home timelines drop only `SPAM` (`B/visibility-filtering/rules/levels.rs`).
For a growing account, non-follower reach is the reach that matters.

**Check your own labels:** X's Under the Hood page, <https://x.com/i/jf/under_the_hood>, shows aggregate labels on
an account and its posts (pilot; availability may vary). Read it while logged in; never script it.

## Not in the code

- No Premium term in post ranking (Premium acts through credibility, reply prioritization in conversations per
  [X Help](https://help.x.com/en/using-x/x-premium), and long posts).
- No hashtag or cashtag ranking effect. No poll handling found.
- Grox classifiers run on a minimum-traction stream, not at the moment of posting; `slop_score` and `isHighQuality`
  annotations are written but no ranking reader is published.

## Seen after the pin (not pinned)

Read on 2026-11-01 at head `9106e9f` (2026-10-31). `check_weights.py` reported all pinned weights unchanged, so the
pin above stands; these notes record mechanics added since it. Re-read them when the pin moves.

- **[R]** The README says the ranking model estimates time spent "much better" (Oct 8) and retrieval is also trained
  to surface posts people read all the way through (Oct 13). **[I]** Reward a post that takes real seconds to read;
  the code still gives no reward for length itself.
- **[R]** A retrieval source serves posts that have no likes as their own served type
  (`ForYouPhoenixRetrievalZeroFav`, `home-mixer/sources/phoenix_source.rs`); `zero_fav_codivert_filter.rs` removes
  them only in experiment buckets. **[I]** A post with no likes yet can still be served; do not delete and repost to
  retry.
- **[R]** `fair_share_ranking_filter.rs`, on by default (`EnableFairShareRanking`, `params/param.rs`): when there are
  more candidates than slots, each retrieval source is cut by the same fraction. No posting action follows.
- **[R]** The post-safety category list (`grox/flows/ptos/state.py`) adds `FraudAndFinancialCrime`,
  `LocalLawSensitiveContent` and `NonConsensualNudity`. The rubric prompts are withheld; keep the framing guard
  (no return promises, price targets or buy/sell language) and assume nothing more about what trips it.
