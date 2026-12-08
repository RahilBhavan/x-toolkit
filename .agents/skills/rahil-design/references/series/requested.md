> **Superseded (Nov 1, 2026).** This was the Oct 31 round-0 draft inside rahil-design 4.0. The standard for this series is now [series/requested/PROFILE.md](../../series/requested/PROFILE.md) plus [series/STANDARD.md](../../series/STANDARD.md). Where this file conflicts, those win. Its editorial notes (episodes, data sources) are history only.

# Requested: series design layer

Status: proposed, design review pending. Inside rahil-design 4.0 "Rahil Bhavan Research"; no token, font or frame change.

Promise: someone published a request for a product; Rahil builds a narrow prototype and posts the one finding it
produced. Thursday anchor. Season 1 = YC's October 2026 Crypto RFS, eight asks (Rahil's split, not YC's).
Reader: an engineer or PM at Coinbase / an AI-FDE team, skimming at phone width.

## 1. Tag, kicker, numbering, seasons
- Series tag (masthead): `· REQUESTED` once R8 allows it (see Proposals). Until then use `Research`, as build 1's card does.
- Kicker: `Requested #N`, first item of the units line (`sub`) and first words of the post. N runs across seasons
  and never resets, so the feed count only goes up. #0 is a season opener.
- Season marker follows the kicker in the units line: `S1 ask K of 8`. K is the ask number in that season's list;
  N and K may diverge (dropped or reordered asks), K never changes once printed.
- Build-log posts (allowed only with a real intermediate result) reuse the episode: `Requested #N · log`.
  They never take a new N.
- Exhibit numbers are the global Proof Desk registry number (`Exhibit 033`), not the episode number. Never write
  N into `number`.
- Season system: each season has an opener (#0-style, `timeline` of the asks with build status, stamp
  `SINGLE SOURCE · MY BUILD SCHEDULE`) and a closer (`ledger` of all asks: ask, prototype, finding, status;
  weak or dropped findings listed, not hidden). Season 2 = the next published request list Rahil picks; the
  frame, kicker and tag do not change between seasons, only the `S2` marker and the opener.

## 2. Forms
- Primary: `ledger` (test cases / routes / vectors tallied, one result row as the finding) and `flow`
  (the mechanism the prototype exercises: where the two systems diverge; the diverging node carries the accent).
- Allowed when the finding is literally that shape: `columns` (cost by route, ask 3), `trend` (stress path, ask 7),
  `timeline` (opener and season progress only).
- Banned: `scatter` and `multiples` (prototypes have tiny n; a scatter of 16 test cases implies a distribution
  that does not exist); `hbars` share-of-whole (no whole exists in a test suite); any progress bar or "% done"
  build-status chart (activity is not a finding).

## 3. Signature exhibit
Title = the finding as a sentence naming both sides ("X and Y differ on Z"), key words = the difference.
Hero = the finding's count in the form `k of n` (or the measured value) with the denominator always visible.
Figure = tally ledger with the like-for-like row first and highlighted, the excluded row(s) next, the all-cases
row last, so the full denominator is never hidden. Ledger sentence = the concrete case in one line
("Case 2: MetaMask accepts a 0-token transfer, Coinbase reverts."). Note = the honesty qualifier
("Design difference, not a bug."). Recognition comes from: kicker + `k of n` hero + tally ledger + qualifier note.

## 4. Hero conventions
- Counts: `k of n`, integers, n = the like-for-like denominator stated in the caption. No percentages for n < 20.
- Money: `$` and 2 decimals under $100, whole dollars above; testnet values say "testnet" in the caption.
- Rates/costs: unit in the hero if it fits 7 chars (`4.1%`), else in the caption. Sign shown only for a delta.
- Caption must say what n is and what the rest did ("like-for-like cases differ; the other 9 agree").

## 5. Stamp, Source, Note, reply receipt
- `CHECKED · INDEPENDENTLY REPRODUCED` only after the second reviewer's rerun passed (`reviews/NN-*.md`).
- Before that: `SINGLE SOURCE · MY TEST RUN`. Schedules/openers: `SINGLE SOURCE · MY BUILD SCHEDULE`.
- `ILLUSTRATION · TOY NUMBERS` for mechanism flows with invented amounts; never on a finding card.
- Source: `<build repo> <file> at <short sha> (<reproduce command>)`. Note: the limit or qualifier, one clause.
- Reply receipt (reply 1): mechanism in two sentences + permalink to the pinned upstream line (full SHA).
  Reply 2: method and every case count. Last reply: "A prototype for <publisher>'s <list>. Not affiliated with
  ...", credits to incumbents, repo link (or "link once public"; never invent one).

## 6. Evening text notes and voice
- Evening notes (no card): one build-log observation, test name or failing case, what it changes next; must carry
  a real intermediate result or it is not posted. Prefix `Requested #N · log:`.
- Say "prototype" or "demo"; never imply YC endorsement or a company. Testnet or read-only only; Reg CF token is
  "not an offering". First person only for what Rahil ran. Weak finding says so. "Test agent" not "agent" when it
  is a spender address.

## 7. Anti-patterns
- Posting a build with no finding, or a "shipped it" screenshot as the card.
- Highlighting the agree count (9) instead of the difference; dropping excluded cases to make the tally cleaner.
- Calling a design difference a bug or vulnerability; implying deployed-contract behaviour from local tests.
- Quoting YC's ask as a number of asks YC published (the 8 is Rahil's split).
- Re-using N for a log post as a new episode; resetting N per season.

## Proposals needing Rahil
1. Add `Requested` to Proof Desk `rules.py` SERIES (R8) so the masthead reads `· REQUESTED` (sample uses `Research`).
2. Phone variant cuts the units line, so the `Requested #N` kicker disappears in the feed. Either let the phone
   card keep the kicker (renderer change) or rely on the post's first words. Current default: the post.
