# Chart catalog

Every form lives in `strategy-treasury-social/scripts/infographics/` (derive, copy profile, layout, checks) and renders in
whiteout, blackout and orangeout. Data comes from `derive.py`; wording comes from `references/infographic-copy.json`.
A form earns a post when its shape shows something a sentence would hide.

| Card | Form | Shows | Earns a post when | Signal kinds |
|---|---|---|---|---|
| W01 | weekly-bars | BTC bought in each of the last 13 weekly 8-Ks, latest highlighted, prior average marked | the latest week is far from the prior average (about 1.5× or more, or under 0.5×), or a pause | purchase, pace, pause |
| A01 | capacity-bars | "Available for Issuance and Sale" per ATM program as of the week | capacity moved (new program, large draw) or the split between programs is the story | atm_capacity, atm |
| H01 | holdings-path | BTC held at each period end this year, from the prior year-end | a milestone, a pause or a sale changes the path's shape | milestone, pause, sale |
| C01 | concentration | share of this year's BTC bought in the largest periods | a large week changes the top-k share | purchase, ytd |
| C02 | timing | preferred ATM net proceeds by month, largest 3-month run highlighted | a month joins or displaces the highlighted run | atm |
| C06 | observed-ranges | purchase prices vs all-holdings average cost over the year | this week's price is far above or below the cost basis | price_vs_cost |
| W02 | weekly-bars (atm) | ATM net proceeds, all programs, per weekly 8-K | the week is far from the prior average | atm |
| W03 | weekly-bars (repurchase) | stock repurchases per weekly 8-K | the week is far from the prior average | repurchase |
| A02 | capacity-bars (atm_ytd) | ATM net proceeds by program, year to date | the program mix shifts | atm, ytd |
| S01 | series-path | USD Reserve at each weekly 8-K; the headline's stretch (peak to latest, or the rise) in accent | the reserve moves or hits a high | reserve |
| N01 | hero-stat | BTC added this year, with held now and at the prior year end | a milestone or a big week | milestone, ytd |
| R01 | rate-path | STRC stated monthly rate steps since the prior year end | a rate announcement changes the step | strc_rate |

Quarterly forms (bank, not weekly): ratio (C03, BPS from a 10-Q), cash-use, purposes (WEB06).

Not yet built (candidates for a new form; each needs derive, copy profile, layout, build checks and a test round):
- convertible maturities by year (from the 10-Q notes table in `analysis.json` `converts`).

Adding a form: follow `strategy-treasury-social/references/infographics.md` and `design-hill-climb.md`; a new form is
not ready until a blind feed review has looked at it in all three themes.

Weekly-bars cards are skipped for a week within ±20% of their prior average (no finding), and the capacity card when the
8-K has no ATM table; `RUN/package/skipped.json` records why. The queue never puts the same chart form on consecutive days.
Blind feed review (Nov 10 2026) set these rules: accent only on the headline's stretch; the hero number is the headline's
number; the latest weekly value sits under its bar; programs under 1% of the largest share one muted line.
