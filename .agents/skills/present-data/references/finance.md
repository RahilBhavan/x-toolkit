# Money, per-share and filings (Wong, WSJ Guide to Information Graphics; Tufte; project practice)

Rahil's series present treasury-company, onchain and yield data. These cases recur.

## Money and units

- Say the unit in the title or axis: $, $M, $B, ETH, %, basis points, days. Don't mix $M and $B on one axis.
- On a phone card, drop axis titles and rotated labels; put the unit with the first value or tick and in the title or subtitle, and name what each highlighted number counts (for example "152.5 million jobs in February 2020"). Do not leave the unit only in a description. Repeating the unit on every tick is a word-budget choice for phone cards, not a Datawrapper rule (Datawrapper Academy, "Why many charts don't include axis labels"; Muth, "Text in data visualizations", 2022; practitioner).
- Nominal vs real: short windows are nominal by default; say so. Long windows deflate or say "nominal".
- Per share, per token, per user: normalize when comparing entities of different size. Say which share count
  (basic, diluted, estimated) and its date.
- Percent vs percentage points: a change from 5% to 6% is 1 point, or 20%. Say which.
- Rates: name the method (headline quoted APY, time-weighted recorded APY, realized from share price) and the window.

## Dates and freshness

- Every figure states "as of" (a date, and a time with zone when intraday or onchain).
- For filings, give the form and date (8-K Oct 13, 10-Q for the period ending May 31). Pairing a count from one date
  with a value from another is labeled ("within a day", or as a range).
- For onchain reads, give the block number and UTC time.

## Filed, estimated, modeled, illustrative

Each has its own visual treatment and label. Filed values are the check; estimates show their error against the
check; models say their assumptions; illustrations carry "Illustration" on the figure.

## Wong's conventions (paraphrased)

- Bars start at zero; don't break the bar axis.
- Few lines per chart; label them directly.
- Order bars meaningfully (by value, or by time).
- Avoid 3-D, shadows and gradients.
- Round to the precision the reader needs; keep the same decimals across a figure.
- Pies only for a few parts that sum to a whole, largest slice starting at 12 o'clock.

## Wording (dat-accretion framing.md wins)

Facts, never verdicts. No forecast or investment language. No adjectives on numbers ("massive", "only" used as a
judgment). Let the comparison carry the meaning.
