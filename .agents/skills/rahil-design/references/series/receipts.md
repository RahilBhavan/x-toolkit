> **Superseded (Nov 1, 2026).** This was the Oct 31 round-0 draft inside rahil-design 4.0. The standard for this series is now [series/receipts/PROFILE.md](../../series/receipts/PROFILE.md) plus [series/STANDARD.md](../../series/STANDARD.md). Where this file conflicts, those win. Its editorial notes (episodes, data sources) are history only.

# Receipts: series design layer

Status: proposed, design review pending (Oct 31, 2026). Sits inside rahil-design 4.0 "Rahil Bhavan Research".
Changes no token, font, size or frame part. Series guide: `~/projects/x-series/series/receipts.md`.

Promise: a public claim about Coinbase, Base, stablecoins or tokenized assets, checked against chain data or filings.
Posts Wednesday and Sunday, so the signature must read as the same object twice a week without becoming wallpaper:
the layout repeats, the claim and the number change.

## 1. Tag, kicker, numbering

- Masthead tag: `· ONCHAIN RECEIPTS` today, because `pd research lint` R8 only accepts `"Onchain Receipts"`.
  Target is `· RECEIPTS` once the lint registry learns the Oct 28 name (proposal below).
- Kicker in the post's first line: `Receipts #N` (N counts Receipts episodes only, no zero padding, never reused
  after a correction; a correction is `Receipts #N, corrected`).
- Exhibit number: the shared Proof Desk registry number (`Exhibit NNN`). Never a per-series counter on the card;
  the kicker carries the series count, the masthead carries the global count.

## 2. Forms

- Primary: `ledger`. Columns: claimed (what the company or protocol shows), gap, checked figure. The result row's
  last cell is the checked figure and takes the only yellow. This is the claim-vs-figure exhibit the guide asks for.
- Secondary: `trend` with `ref`, when the claim is a level over time (claimed line in context grey, onchain line
  with the accent), and `hbars` when the finding is a concentration (the x402 "one pair is 85%" kind), where the
  finding is the largest row.
- Banned: `flow` (a mechanism is not a receipt; send it to the evening note), `scatter` (no claim to check against),
  `paired` (prints "before/after", which reads as time, not claim vs check), and `columns` for decimal rates
  (the renderer rounds column labels to whole numbers: 11.5% printed as 12).

## 3. Signature exhibit (what goes where)

1. Title: `<Subject> <verb> <checked figure>, not the <claimed figure> <claim verb>`. Key = the checked figure.
2. Units line: measure, population with its count, chain or filing, end date.
3. Hero: the checked figure. Caption: `<how it was measured>, vs <claimed> <claimed-by>`.
4. Figure: ledger, header row `<Claimant> shows | Gap | <Realized onchain / Filed>`; first row the population
   (same count in both columns proves like-for-like), result row the measure.
5. Ledger sentence: the like-for-like condition, at most five words ("Same vaults, same intervals.").
6. Note: the gap in money or units on the base it applies to.
A follower should recognise it from the yellow cell in the bottom-right of a table under a "not the X" title.

## 4. Hero number

- Same unit as the claim (APY vs APY, USD vs USD). Never convert the claim into a unit the claimant did not use.
- Precision: the claimant's own precision, at most one decimal for rates; money in $K/$M with 3 significant figures.
- Sign: the hero is a level, unsigned. The signed gap lives in the ledger (`-2.9 pts`, ASCII minus, "pts" for
  percentage points, never "%" for a difference of rates).
- Caption must name the method and the claimed value.

## 5. Stamp, Source, Note, reply

- `CHECKED · <CHECK> VS <CLAIM SOURCE>` when the figure comes from chain or filing and the claim from a separate
  source. `SINGLE SOURCE · <what>` when both numbers come from one feed. `ILLUSTRATION · TOY NUMBERS` for any
  simulated or synthetic result (the guide also requires "synthetic" in the first post).
- Source: claimant source; then chain plus block number or filing form plus date. No wallet addresses.
- Note: the gap's consequence on a stated base. Repo publication gates (e.g. DefiLlama gap under 2%) pass first.
- Reply receipt: `Receipt: <repo or Dune URL> · block <N> / <form, date> · method: <one sentence>`.

## 6. Evening text note (no card)

One limit or one method detail from the morning's exhibit: the population excluded, the interval rule, or what
would change the result. Plain text, no new number that the card or repo cannot reproduce, no kicker.

Voice: quote the claimant's own words; say "shows" or "reports", never "lies", "misleading" or "scam". The gap
is the story; motive is not ours to state.

## 7. Anti-patterns

- A claim nobody made (a strawman number). Every claimed figure has a link.
- Two receipts on one card. One claim per episode.
- Stale snapshot presented as live: the units line always carries the end date.
- Unequal populations between claim and check (claimed APY for 26 vaults vs realized for 9).
- Repeating the same claimant on consecutive Wednesday/Sunday slots; alternate subjects so the repeat is the
  layout, not the target.
- Quoting Onchain Desk's unchecked tables.

## Proposals needing Rahil

1. Add `"Receipts"` to `SERIES` in `proofdesk/research/rules.py` (R8) so the masthead says `· RECEIPTS`.
2. Let `columns` take `digits` (it rounds 11.5 to 12) so a two-bar claim-vs-figure chart is possible.
3. Let `ledger` shrink its figure box when it has two rows; the sample leaves about half the square empty.
