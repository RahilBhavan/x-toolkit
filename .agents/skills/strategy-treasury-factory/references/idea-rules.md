# What makes a weekly idea

A weekly idea is a sourced claim plus a reason a follower would care this week. The scout ranks ideas; the queue keeps
only checked drafts.

## Keep

- A comparison the filing does not state but its numbers support: this week vs the prior 12, this week's average
  price vs the all-holdings cost, capacity left vs what was used this week, this year vs last year to date.
- A change in a stated term: a new STRC rate, a new program, a new security, a repurchase, a sale.
- A milestone the ledger shows (holdings crossing a round number), stated as a count, not market value.
- A mechanism explained with this week's numbers (how ATM proceeds became BTC this week; how a stated rate is set).
- New 10-Q, 10-K or press-exhibit facts, quoted, using the company's own KPI definitions.

## Drop

- The same sentence with a later date (novelty must be a new number, comparison or mechanism).
- Anything needing a market price, yield, return, forecast or a number the company has not published.
- Calling a dividend rate a return, holdings a market value, or ATM capacity a plan to sell.
- Ideas the week's image cards already make; text posts should add a different angle.

## Fields (ideas.json)

`{id, angle_key, signal_ids, claim, numbers: [{value, unit, as_of, source_url, quote}], why_now, chart, strength,
novelty}`. `angle_key` is a stable slug (for example `purchase-vs-prior-avg`, `strc-rate-step`) so the queue can see
repeats across weeks. `strength` follows the signal's strength unless the scout explains a change in `why_now`.

## Mix per week

12 slots, two a day Tuesday to Sunday. Target about half image cards (the seven weekly cards) and half text; no pillar more than twice a
day; never the same theme twice in a row. Thin weeks leave slots empty.
