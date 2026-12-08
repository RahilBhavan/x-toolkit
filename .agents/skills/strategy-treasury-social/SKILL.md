---
name: strategy-treasury-social
description: "Draft and check X posts for Strategy's Bitcoin treasury account (@Strategy) from public company data: holdings, purchases, KPIs (BTC Yield, BTC Gain, mNAV), the preferred securities (STRF, STRC, STRE, STRK, STRD), financing and quarterly results. Use for the treasury post bank, its pillar agents and its fact check. Software posts for @MicroStrategy use strategy-software-social. Drafts only; never publishes."
---

# Strategy treasury social

Drafts for **@Strategy**, the corporate account of Strategy Inc. (NASDAQ: MSTR), a public company. Every post on this account is a communication from an SEC registrant about its own securities. That makes the truth rules stricter than for the software account. A draft is useful only if Strategy's investor-relations and legal reviewers could approve it with few edits.

Start with [X Post Production](../x-post-production/SKILL.md) for the general evidence → copy → visual → review flow. This skill adds the treasury rules. Read [the rules](references/rules.md) before drafting and [the output contract](references/contract.md) before writing files. Check every batch with `scripts/check_posts.py`.

## Identity

- **Account:** @Strategy, the corporate account per the Oct 23 source audit. Its display name, badge and avatar are **unverified** (the public avatar lookup on Oct 29 returned the ₿ mark on orange); confirm before making mockups. Not @MicroStrategy, which is the software account.
- **Visual system:** Strategy's own identity: orange #FA660F, ink #111111, paper #F4F4F1, Inter 400/500/600 as observed on strategy.com. These are the same tokens as the software cards in `exports/strategy-proof-pack-2026-10-26/`. Treasury cards add numeric figures, so they also need the present-data figure check.
- **Voice:** plain, dated, sourced. Name the security and the mechanism. Explain; don't hype. The account's own observed formats are earnings reminders, reserve-coverage figures, "digital credit" clips and product tutorials such as the STRC tutorial (`exports/strategy-brand-2026-10-23/01-source-audit.md`).

## Pillars

| Pillar | What it covers | Main public sources |
|---|---|---|
| `holdings` | BTC held, purchases, average cost, the purchase cadence | strategy.com dashboard and purchases page, Form 8-K purchase filings |
| `kpis` | BTC Yield, BTC Gain, BTC $ Gain, mNAV, BTC per share: definitions and latest reported values | 10-Q/10-K KPI definitions, earnings releases, strategy.com |
| `credit` | STRF, STRC, STRE, STRK, STRD: rate, seniority, payment rules, recent changes | 424B5/424B3 prospectus supplements, investor decks, strategy.com security pages |
| `financing` | ATM programs, convertible notes, reserves, dividend coverage, the capital-markets loop | 8-Ks, 10-Q liquidity sections, earnings decks |
| `results` | Quarterly results and the earnings call | Earnings press release, deck and 8-K for the quarter |
| `explainers` | Bitcoin-treasury concepts in Strategy's own published framing: digital capital, digital credit, how to read the dashboard | Company decks, strategy.com explainers, filings |

Rahil's study guide in `docs/research/strategy-bitcoin-guide-2026-10-23/` already maps the securities, ranking and term-sheet links. Start there, then re-check each fact against the current primary source.

## Infographic generation and hill climbing

For infographic design, generation or a requested visual hill climb, read [the infographic production rules](references/infographics.md). To improve how a set reads (text, type, spacing, emphasis), run [the blind design hill climb](references/design-hill-climb.md). Cards render in three themes, whiteout, blackout and orangeout. `scripts/infographics/variants.py` checks every card in each theme, and `image` posts offer all three (see the contract). They choose the visual relationship before the template, bind values to source fields and use `scripts/infographics/` for deterministic exports and hash-bound council records. Complete source review and treasury truth checks still apply. A model score never authorizes publication.

## System v2

[System v2](references/system-v2.md) replaces hand-typed numbers with a facts ledger (`{{fact.id}}` placeholders filled from SEC filings), adds charts, tables and diagrams built from that ledger, and starts from an observed baseline of @Strategy's real posts. It also checks the format mix with `scripts/check_mix.py`. The v1 workflow below still applies to sources, claims and the fact check.

## Workflow

1. **Sources.** Record each fact with URL, as-of date, exact quote and retrieval date in the pillar's `sources.json`. Primary sources only: SEC filings, strategy.com, company decks and releases. News is a pointer, not a source.
2. **Draft.** Write posts in `posts.json` per the contract. Every number in the copy or card must trace to a claim.
3. **Check.** Run `python3 .agents/skills/strategy-treasury-social/scripts/check_posts.py <posts.json>` and fix every failure.
4. **Independent fact check.** A different agent, ideally from a different provider, re-opens the sources and gives each post `pass`, `fix` (with exact new text) or `drop`. Use the `treasury-fact-checker` agent.
5. **Assemble.** Merge passing posts into the package, render sample cards in the client identity and write the handoff. Strategy's IR/legal approval and publication stay with Strategy.

## Hard limits

- No publication, scheduling, account edits, replies or messages to anyone.
- No investment advice, price predictions, return promises or comparisons that imply a buy/sell recommendation.
- Results not yet published by the company are `pending`. Never estimate them.
- Personal opinions of executives are not company facts. Quote them only with attribution and a source.
