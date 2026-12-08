# Sat Math

**Monday anchor · Strategy (MSTR) · kicker "Sat Math #N" · was Sats per Share**

What this week's capital action did to bitcoin per share, measured with Strategy's own KPI definitions.

## Format
- **Post:** the action (ATM, STRC/STRF/STRK/STRD issuance or buyback, credit, dividend), its effect in sats
  per share, the break-even ("adds net sats per share while STRC trades below $X; it closed at $Y"), the
  limit, the next test.
- **Card:** one break-even or change exhibit. **Reply:** the 8-K link and date.
- Same day as the Monday 8-K is strongest.

## Sources and refresh
- SEC EDGAR 8-Ks and 10-Qs (CIK 1050446); `~/projects/dat-accretion` holds the series.
- `python3 .agents/skills/x-growth/scripts/daily_posts.py refresh` (hub) runs the Strategy refresh on
  event days. A 10-Q or 10-K needs a manual re-anchor.

## Guardrails
- Weekly 8-K sums aren't the quarterly figure. Say which one you're printing.
- No price targets or advice. A vote, a dividend or an MSCI decision goes in only once its primary source
  is confirmed.

## Backlog
| Episode | Ready |
| --- | --- |
| Q3 10-Q vs the 8-K sums (+179 sats from STRC buybacks, −43 from BTC trades) | E (Oct 29) |
| First daily STRC dividends: what they cost in sats per share | E (Oct 28 vote) |
| STRC rotation break-even vs the closing price | R |
| mNAV vs the level where selling BTC beats issuing stock | R (mara-credit-case) |
| The $3.0B preferred buyback program: how much sats per share it can add | D |
| More coins, less per share: a quarter where holdings rose and per-share fell | R (illustration) |
| MSCI index decision, per share, if confirmed on msci.com | E |
| Year in Sat Math: every action of 2026, ranked by sats per share | B (Dec 30) |
