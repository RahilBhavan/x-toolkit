> **Superseded (Nov 1, 2026).** This was the Oct 31 round-0 draft inside rahil-design 4.0. The standard for this series is now [series/one-lever/PROFILE.md](../../series/one-lever/PROFILE.md) plus [series/STANDARD.md](../../series/STANDARD.md). Where this file conflicts, those win. Its editorial notes (episodes, data sources) are history only.

# One Lever: series design layer

Status: proposed, design review pending (Oct 31, 2026). Lives inside rahil-design 4.0 "Rahil Bhavan Research";
no token, font or frame change. Series guide: `~/projects/x-series/series/one-lever.md`.

Promise: one product change and the metric it moves. Saturday anchor (10:30 card, 17:00 text note). PM and
frontend audience.

## 1. Tag, kicker, numbering
- Masthead tag: `· ONE LEVER` (spec `series: "One Lever"`). Until proof-desk lint R8 knows that name, specs use
  `"Drag the Number"` (the merged predecessor); see Proposals.
- Kicker in the post's first line: `One Lever #N`, N counted per series from #1 (Nov 7). The card keeps the global
  `Exhibit NNN` from the registry; the kicker never goes on the card.

## 2. Forms
- Primary: `ledger` (before / lever / after). It is the static form of a slider: one input moved by a stated
  amount, every other input printed and held, the output read off.
- Secondary: `flow` for a metric tree (user task, friction, change, metric) when the lever is a UX change with
  no number yet; then the stamp is ILLUSTRATION and the card states no effect size.
- Banned: `scatter`, `multiples`, `timeline`, `hbars`. They show the world, not a change to it. `trend` only as
  the reply's context, never the anchor.

## 3. Signature exhibit (the "lever ledger")
- Heads exactly: `<base period>` | `Lever` | `After`.
- Row 1: the lever input. Lever cell is signed (`+10`, `-0.25`).
- Middle rows: every other model input, Lever cell reads `held`. This is the printed-inputs rule from the guide.
- Last row (`result`): the outcome metric. The After cell carries the yellow (renderer rule).
- Title: `<lever amount> <lever> <verb> <effect> <period>` with the effect as `key`. Sentence under the table:
  the sensitivity per unit (`$14.3M of revenue per $1B of volume`).
- Drag the number, statically: the card is one stop of the slider. The reply links the live page; an optional
  10 to 30 s MP4 (`--motion` reveal or a captioned screen capture of the live slider) may replace the card only
  when the live model exists, and its first and last frames must equal the card's values.

## 4. Hero number
- The hero is the change, not the after level: always signed (`+143`, `-2.1`). 7 characters or fewer, so units go
  in the caption when `$` and `M` would overflow (square overflowed at `+$143M`; see NOTES).
- Precision: the coarsest that keeps the receipt (whole $M, one decimal for %, whole days).
- Caption must say the unit, the period and what was held: `$M revenue a quarter, take rate held`.

## 5. Stamp, Source, Note, receipt reply
- A lever on real inputs is a model: stamp `SINGLE SOURCE · <filing>` when all inputs come from one document;
  `CHECKED · <what>` only if an independent second source matched; toy or hypothetical levers
  `ILLUSTRATION · TOY NUMBERS`. Never CHECKED for the effect itself; the effect is arithmetic, the inputs are what
  is checked.
- Source: document and form, short enough for two footer lines. Note: the lever's size against the base
  (`+$10B is 17% of Q3 volume`), satisfying R11.
- Reply receipt: `Model: <output> = <formula>. Inputs: <values, source, page>. Held: <list>. Live: <url or none>.`

## 6. Evening text note and voice
- 17:00 note, no card: the user task, the friction, the one change, the metric and how you would measure it,
  in that order, under 280 characters where possible.
- Voice: "should move", "if held", never "will". Critique a product, never a person; no company named critically
  (pm-portfolio-planner rubric).

## 7. Anti-patterns
- Two levers on one card (that is a scenario table, not One Lever).
- Hiding held inputs, or a slider with no inputs printed (decorative interactivity).
- Presenting the modelled After as a forecast or result.
- Hero showing the After level while the title states the change.
- GIF-style motion that changes values the card does not show.

## Proposals needing Rahil (not applied)
1. Add `"One Lever"` (and the other renamed series) to proof-desk `rules.py` SERIES so the tag reads ONE LEVER.
2. Ledger form option to put the yellow on the Lever cell of the result row (today it marks the After cell, so
   hero `+143` and yellow `986.5` point at two numbers).
3. Ledger figure on square leaves ~40% empty below 3 rows; consider vertical centring or larger row steps.
