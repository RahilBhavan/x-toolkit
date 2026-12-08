# Treasury drafting rules

## Truth gate (veto)

A post fails if any of these is false:

1. **Every number is sourced and dated.** Holdings, prices, rates, yields, counts and dates in the copy or card appear in a claim with `value`, `unit`, `as_of`, `source_url` and an exact `source_quote`. Round only in the direction the source allows and say "about" when rounding.
2. **No stronger than the source.** "Targets", "intends", "subject to", "may" and "cumulative / non-cumulative" survive. A company intention never becomes a fact. A proposal is never described as approved until the filing or announcement says so.
3. **Company KPIs carry their definition.** BTC Yield, BTC Gain, BTC $ Gain and mNAV are company-defined non-GAAP KPIs. When a post states a value, it says what the KPI measures or links the definition, and it never calls the KPI a return, profit or yield to investors.
4. **Securities posts keep risk visible.** A post about a security's dividend, rate or price names one material condition from the term sheet: seniority, cumulative or not, payment form, the issuer's discretion or redemption. Dividends are "declared" or "stated rate", never "guaranteed" or "safe".
5. **Pending results stay pending.** Before the company publishes a quarter's numbers, posts about that quarter may announce the call (date, time, where to watch) but state no results.
6. **Time-sensitive facts are marked.** Holdings, prices, mNAV and STRC's rate change often. Each such post sets `refresh_before_posting: true`.

## Banned language

"guaranteed", "risk-free", "safe yield", "can't lose", "to the moon", "buy", "sell", "price target" (unless quoting a filing), "will rise", "will go up", "outperform", "best investment", "free money", "passive income", "financial advice", "number go up". Avoid superlatives that the source doesn't state, and avoid hashtags and @mentions of people.

## Craft (scored by the reviewer, 1–5)

Use the same principles as the software account (`../strategy-post-loop/references/philosophy.md`): front-load the object, be concrete, close any gap you open, one true surprise, fluent, no hard sell, and a card that states the takeaway. Two treasury additions:

- **Mechanism over milestone.** "Strategy bought X BTC" is a fact; the better post also says how it was paid for (which program, which security) if the filing says so.
- **One security per post.** Comparing securities is fine in an explainer, but each one must be correctly described.

## Formats

- `text`: one post, at most 280 characters.
- `card`: a post plus one 1080×1080 card. The card spec is a title (the point), then `pairs` (A vs B), `steps` (an order) or `figure` (a few labelled numbers), and a footer (qualifier and source).
- `thread`: 2–5 posts; every post carries its own sources.
