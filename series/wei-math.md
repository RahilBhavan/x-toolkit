# Wei Math

**Tuesday anchor · BitMine (BMNR) · kicker "Wei Math #N" · was ETH per Share**

BitMine's Monday 8-K, per share: ETH held, ETH per share, staking yield per share, buybacks and BMNP.

## Format
- **Post:** the weekly change in ETH per share and what drove it; say the share count is estimated when
  the 8-K doesn't give one.
- **Card:** per-share change exhibit. **Reply:** the 8-K link. A past-fact poll is allowed ("did ETH per
  share go up or down last week?") with the answer in a reply.

## Sources and refresh
- BitMine 8-Ks on EDGAR; `~/projects/dat-accretion` (BitMine side).
- Hub: `exports/content-studio/outbox/2026-10-20-eth-per-share/build/monday_refresh.py --no-cards`
  (`--weeks N` after a missed Monday); `daily_posts.py refresh` runs it on event days.

## Guardrails
- The estimate error vs the last 10-Q is printed with any ETH-per-share figure.
- Staked ETH printed unchanged for weeks is a finding, not a number to extrapolate.

## Backlog
| Episode | Ready |
| --- | --- |
| Weekly 8-K line, per share (every Tuesday) | E |
| 8-Ks give ETH held but no share count: how good is the estimate? | R |
| Staked ETH printed 5,067,309 for 10 weeks | R |
| Staking yield per share | D |
| BMNP rotation break-even | R |
| After 5% of ETH supply: what changes for BitMine | D |
| Past-fact poll: net ETH per share, last week | R |
| FY2026 10-K vs the weekly 8-K estimates | E (10-K date unconfirmed) |
