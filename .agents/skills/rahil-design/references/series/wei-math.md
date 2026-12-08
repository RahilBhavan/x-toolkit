> **Superseded (Nov 1, 2026).** This was the Oct 31 round-0 draft inside rahil-design 4.0. The standard for this series is now [series/wei-math/PROFILE.md](../../series/wei-math/PROFILE.md) plus [series/STANDARD.md](../../series/STANDARD.md). Where this file conflicts, those win. Its editorial notes (episodes, data sources) are history only.

# Wei Math: series layer

Status: proposed, design review pending

Tuesday anchor · BitMine (BMNR) · ETH per share, from the Monday 8-K. This is a layer inside rahil-design 4.0
("Rahil Bhavan Research"). It changes no token, font, size or frame part. Sources: `~/projects/x-series/series/wei-math.md`
and the hub outbox `exports/content-studio/outbox/2026-10-20-eth-per-share/`.

## How it differs from Sat Math in the feed

Both series are about coins per share. A reader tells them apart by three things that already exist in 4.0:

| | Sat Math (Mon, Strategy) | Wei Math (Tue, BitMine) |
| --- | --- | --- |
| Primary form | `trend` and break-even lines | `ledger` (the per-share ledger) |
| Hero unit | sats per share, whole numbers | ETH per 1,000 shares, 4 decimals, or a signed % |
| Shape on the card | a line across the figure box | three or four rows of Plex Mono digits, one yellow cell |

Wei Math is the numbers-in-a-table series. Sat Math is the line series. Neither uses the other's primary form for its
weekly card.

## 1. Tag, kicker and numbering

- Series field: `Wei Math`, so the masthead tag reads `· WEI MATH`. This is blocked until the lint accepts it (see
  Proposals). Until then the spec uses `ETH per Share`, and the tag reads `· ETH PER SHARE`.
- Post kicker: `Wei Math #N`, where N counts posted episodes from 1. Polls and evening notes take no number.
- The exhibit number is the Proof Desk registry number (`Exhibit NNN`), shared across all series. Do not restart it per
  series. The kicker carries the series count.

## 2. Forms

- **Primary: `ledger`.** It is the weekly change: last week, this week and change, for ETH held, shares and ETH per
  1,000 shares. The result row is ETH per 1,000 shares, and its change cell is the finding. Use it for estimate checks
  (filed, estimate, miss) and BMNP break-even (before, rotation, after).
- **Second: `trend`.** Use it only for a run of weeks that is the finding, for example staked ETH that stayed flat for 10
  weeks. Use `ref` for the filed anchors.
- **Banned:** `hbars` and `flow`. `hbars` implies a share of a whole, and BitMine's weekly data has no such whole. A
  `flow` repeats the NAV mechanism exhibit (009). `scatter` and `multiples` are allowed only in the comparison
  episode with other companies. `columns` of weekly ETH bought belongs in a Strategy-style buys exhibit and is
  not a per-share figure.

## 3. Signature exhibit: the weekly per-share ledger

From top to bottom: the frame, then the title with the direction ("ETH per share rose 0.47% last week"), with its key words
highlighted. The units line is fixed: `BitMine, week to <date>: ETH held, estimated basic shares, ETH per 1,000 shares`.
The hero is the signed weekly change of ETH per 1,000 shares. The ledger heads are `Last week · This week · Change`, with
the rows `ETH held`, `Shares (est.)` and `ETH / 1,000 sh`. The last row is the result row. Only its Change cell is yellow.
The footer note always has the estimate error (rule 4). A follower sees the same three rows every Tuesday. Only the
digits change.

## 4. Hero number conventions

- Unit: ETH per **1,000** basic shares (a per-share figure is about 0.0096 ETH, which is unreadable). 4 decimals in tables.
  The hero is either a signed % change with 2 decimals (`+0.47%`, `−0.26%`) or the level with 4 decimals (`9.6510`).
  Use at most 7 characters (R4).
- Always sign changes. Use the true minus sign (−), not a hyphen.
- The caption names the basis: `per 1,000 est. shares, week to Oct 25` or `estimate minus filed`.
- Gross (ETH only) is the default. Use net n (dat-accretion, counts cash, diluted) only when the title says "net".
  Never mix the two on one card.

## 5. Stamp, Source, Note, reply receipt

- `CHECKED · <what>` only when a script reproduced every number on the card (`eth_table.py` or `monday_refresh.py`,
  each with its run date) or when an independent filed figure was compared, for example `CHECKED · 10-Q COUNTS VS XBRL`.
  If the card rests on one 8-K and has no second check, use `SINGLE SOURCE · BITMINE 8-K <date>`.
  Use `ILLUSTRATION · TOY NUMBERS` for the "after 5% of supply" mechanism and for hypothetical BMNP prices.
- Source: `BitMine 8-K <filed date>, SEC EDGAR` plus `10-Q cover` when a share count is filed. Keep it to one line.
- Note: required on every card that uses estimated shares: `Shares estimated since Jul 9 10-Q; error there −0.26%`,
  or the latest out-of-sample error. This is the guardrail from the series guide.
- Reply receipt: `8-K, filed <Mon date>: <EDGAR ex99-1 URL>`. Add the 10-Q URL when a filed count is used.

## 6. Evening text notes and voice

- An evening note has no card. Its form is one line: the 8-K fact, then what it does per share, then the open check.
  Example: "Staked ETH printed 5,067,309 again. Tenth week. Either staking stopped growing or the line is stale."
- Say "estimated shares" every time. The 8-K gives no count. Never write "BitMine says ETH per share is …" unless
  the filing says so.
- Use the "Wei" pun only in the kicker. Copy says ETH and never wei amounts.
- Facts only, as in dat-accretion's `framing.md`: no adjectives on numbers, no advice and no em dashes.

## 7. Anti-patterns

- An ETH-per-share figure without the estimate error.
- Extrapolating a flat staked-ETH print. Treat it as the finding, not as a number to carry forward.
- Highlighting ETH held. More coins is not more per share, and the per-share row is the finding.
- A y axis that does not start at zero on bars. Trend lines may use a range frame, and the units line says so.
- Copying Sat Math's line card for the weekly post. That makes the two series look the same in the feed.
- Adding up weekly 8-Ks and calling the sum the quarterly figure.

## Proposals needing Rahil

1. Add `Wei Math` (and the other renamed series) to `SERIES` in `proofdesk/research/rules.py` (R8). This changes the
   masthead tag text. The tag is a frame part, so it needs his decision.
2. Ledger in square: the table uses about half of the figure box, and the sentence sits at the bottom with a large gap
   above it. Changing this needs a renderer layout change in `forms_bars.ledger`.
3. Phone-size ledger: labels overlap values with 9-digit numbers (L5 fails). Either the phone ledger needs a label row
   above its values, or Wei Math phone cards print only ETH / 1,000 sh (4-digit values). This is a renderer change.
