# X series by internship target

Decision basis: on October 12, 2026, Rahil asked for one X series for each internship target: Strategy,
BitMine, Coinbase (crypto, tokenization and RWA), product management, and AI engineering / forward-deployed /
frontend engineering. On October 28 he asked for better names, series that can run for a long time, and his
YC Crypto RFS build series in the line-up, then chose the names below. This revision (in effect from Mon Nov 2,
2026) renames every series, merges Spec It and Drag the Number into One Lever, and adds Requested. The rule for what a post must contain, and its
evidence limits, still come from the [Build Notes plan](recruiting-content-system.md).

Rahil chose the names on Oct 28; the rhythm and episode order were drafted by an agent. The editorial home
(series guides, backlogs, the dated plan and weekly scorecards) is the x-series project at
`~/projects/x-series`; its `plan/2026-11-02-to-12-31.md` holds the day-by-day plan. Episode topics are planned work, not published
posts. Figures must be refreshed against the source before a post goes out.

## Operating rule

- Two posts a day through Dec 5 (decided Oct 26): a morning card anchor at 09:30 on weekdays and 10:30 on
  weekends, and an evening text note at 18:00 on weekdays and 17:00 on weekends. The stop rule is unchanged:
  go back to 3 a week if median impressions per post fall in two weekly reviews in a row, or if mutes rise.
- Each morning anchor has a fixed series by weekday (table below). A primary-source event (an 8-K, earnings,
  a maturity) takes the slot of its own series. Evening notes may use any series.
- In a busy week, skip a slot instead of carrying catch-up debt. Issue numbers follow actual publication.
- Each post covers the problem, the decision or mechanism, the result with a real number or a clearly
  labelled hypothetical, the limit of the evidence, and the next test.

| Mon | Tue | Wed | Thu | Fri | Sat | Sun |
| --- | --- | --- | --- | --- | --- | --- |
| Sat Math | Wei Math | Receipts | Requested | Held Out | One Lever | Receipts |

## The six series

| Series | Target | Premise | Built on |
| --- | --- | --- | --- |
| **Sat Math** | Strategy (MSTR) | What each capital action (ATM, STRC/STRF/STRK/STRD issuance or buyback, credit, dividends) did to bitcoin per share, using Strategy's own KPI definitions. Runs as long as the weekly 8-Ks do; other bitcoin treasury companies can join. | dat-accretion, mara-credit-case, Monday 8-K refresh |
| **Wei Math** | BitMine (BMNR) | BitMine's Monday 8-K decoded: ETH held, ETH per share, staking yield per share, buybacks and BMNP. Other ETH treasury companies can join. | dat-accretion (BitMine side), Monday 8-K refresh |
| **Receipts** | Coinbase (Base, RWA, x402) | Check a public claim about Coinbase, Base, stablecoins or tokenized assets against onchain data or filings. | spine, spine-midnight, x402-ground-truth, MEV study, Ondo, coin-revenue-bridge |
| **Requested** | Coinbase, AI/FDE, PM | Someone published a request for a product; build a narrow working prototype and post the one finding it produced. Season 1 is YC's October 2026 Crypto Request for Startups, eight asks, one at a time. | yc-rfs-builds; later seasons from other published asks |
| **Held Out** | AI engineering / FDE | One experiment per post on LLM tools over financial filings, with held-out evals, abstention and failures reported. | filing-research-assistant, financial-metrics-analyst |
| **One Lever** | Product management, frontend | One product change and the metric it moves: user task, friction, metric tree, the change to ship, and a live slider when one exists. Takes its inputs from the other five series. | write-ups, rahilbhavan.com explainers, beefy monitor, revenue bridge |

## Planned episodes

The dated plan for Nov 2 to Dec 31 is `~/projects/x-series/plan/2026-11-02-to-12-31.md`. Each Sunday's
weekly pack writes the coming week's titles into the live schedule.

## Retired from public posting

- **Renamed (Oct 28, 2026):** Sats per Share is now Sat Math, ETH per Share is Wei Math, Onchain Receipts is
  Receipts, Eval Log is Held Out, and Spec It and Drag the Number are One Lever. Old posts and schedule titles
  keep their labels and count under the new name.
- **Series:** Capital/365, CE/365, the public AI infrastructure/CUDA track, the 80-project Digital Assets
  series, the 30-day RWA series (cancelled earlier) and x365 (stalled at Day 5 and archived).
- **Projects:** auctionflow, operatoros, summer-fi-risk-analysis (replaced by spine), the KYA/agent-wallet
  scaffolds, the systems/embedded repos, the early-2026 experiments and the forks. They stay on GitHub but
  aren't posted.
- Retirement changes only what gets posted. It doesn't mark any technical work completed or cancelled.
