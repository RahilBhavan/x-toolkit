> **Superseded (Nov 1, 2026).** This was the Oct 31 round-0 draft inside rahil-design 4.0. The standard for this series is now [series/sat-math/PROFILE.md](../../series/sat-math/PROFILE.md) plus [series/STANDARD.md](../../series/STANDARD.md). Where this file conflicts, those win. Its editorial notes (episodes, data sources) are history only.

# Sat Math: series design layer

Status: proposed, design review pending

Slug `sat-math` · Monday anchor · Strategy (MSTR) · promise: what this week's capital action did to bitcoin per
share, measured with Strategy's own KPI definitions. This layer sits inside rahil-design 4.0 "Rahil Bhavan
Research". It changes no token, face, frame part or size.

## 1. Tag, kicker, numbering

- Masthead series tag: `· SAT MATH`. **Blocked today:** `pd research lint` R8 only accepts `Sats per Share` (the
  old name), so cards ship with `· SATS PER SHARE` until Rahil approves adding `Sat Math` (see Proposals).
- Post kicker: `Sat Math #N`, where N counts published episodes from #1 (Nov 2, 2026). The kicker lives in the
  post's first line, never on the card. A skipped Monday creates no number gap.
- The exhibit number stays the global Proof Desk registry number (`Exhibit NNN`); the series has no separate counter.
  Record N in the spec `id` (`sat-math-NN-<slug>`) so the post and the card can be matched.

## 2. Forms

- **Primary: `ledger`** (before / change / after) for one action or one quarter: rows for Bitcoin held, Basic
  shares and Sats per share, with the result row last. It shows the mechanism (coins vs shares) and the per-share
  result in one look, which is the whole promise.
- **Secondary: `trend`** of sats per share over dates, for a break-even or a "where this leaves the run" episode,
  with the action as a labelled event and the break-even as `ref`.
- **Banned:** `hbars` and `scatter` (no ranked whole or two-measure relation in the promise); `multiples` (that
  is the cross-company comparison of Wei Math / dat-accretion, keep Monday Strategy-only); `flow` except as an
  ILLUSTRATION mechanism explainer; `columns` of raw BTC bought (it rewards coin count, the exact anti-pattern
  below). The year-end ranking (Dec 30) may use `columns` of sats-per-share change per action, zero-based.

## 3. Signature exhibit

The "three-row ledger": columns `<date before> | Change | <date after>`; rows in fixed order
`Bitcoin held`, `Basic shares`, `Sats per share`; the yellow box sits on the after value of Sats per share. The
title follows "<action> <did X to coins>, <yet/and> bitcoin per share <rose/fell> N%". The hero is the
signed percent change in sats per share. The ledger sentence names both growth rates ("Shares grew A% while
coins grew B%, so ..."). A follower learns to read the bottom-right cell.

## 4. Hero number

- Unit: percent change in sats per basic share (or signed sats, `+179`, when the change is under 1%).
- Precision: whole percent at or above 1%; one decimal under 1%; sats as whole integers with thousands commas.
- Sign: always signed with a true minus (`−`) or `+`. Never unsigned.
- Caption must say the measure and the dates ("sats per share, Jun 30 to Sep 30"), and whether the window is a
  weekly 8-K or a quarter. Weekly 8-K sums are never captioned as a quarter (series guardrail).

## 5. Stamp, Source, Note, reply

- `CHECKED · MODEL + FILINGS` when shares are the ledger's model (10-Q cover plus weekly ATM shares).
  `CHECKED · 10-Q` when both ends are filed values. `SINGLE SOURCE · <8-K date>` when only one 8-K stands behind
  it. `ILLUSTRATION · TOY NUMBERS` for any mechanism or break-even explainer with invented inputs (units line
  starts "Illustration:").
- Source: `Strategy 8-Ks and 10-Q covers (SEC CIK 1050446).` One line at square size; ledger paths go in NOTES.
- Note: names the share model and any re-anchor date; one line.
- Reply receipt: `Receipt: 8-K filed <Mon DD, YYYY> <sec.gov URL>`; for a quarter, the 10-Q URL plus the last 8-K.

## 6. Evening text note

No card. Three lines: the one number from the morning card restated, the limit ("this is basic shares, not
diluted; converts excluded"), the next test with a date ("next 8-K Monday Nov 9"). Same Sat Math #N kicker.
Voice: student checking the math, not a bull/bear take; "Strategy's own KPI" when using their definition. No
price targets, no advice, no "should"; votes, dividends and MSCI only after the primary source is confirmed.

## 7. Anti-patterns

- Celebrating BTC bought as if coins per share rose (the sample shows +1,666 BTC with −13% per share).
- Mixing basic and diluted shares, or Strategy's "BTC Yield" with our sats per basic share, without saying so.
- Printing a weekly 8-K sum as the quarterly figure.
- A break-even without the closing price it is compared to, and its date.
- Accent on the BTC bought row instead of the per-share result.

## Proposals needing Rahil (not applied)

1. Add `Sat Math` to Proof Desk R8 `SERIES` (and the hub registry) so the masthead tag matches the kicker.
2. The ledger form leaves a large empty band at square size with three rows; consider a square-size ledger
   layout that vertically centres or enlarges the table (renderer change, Proof Desk).
