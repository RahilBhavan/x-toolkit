# Receipts

**Wednesday and Sunday anchors · Coinbase (Base, RWA, x402) · kicker "Receipts #N" · was Onchain Receipts**

A public claim about Coinbase, Base, stablecoins or tokenized assets, checked against chain data or filings.

## Format
- **Post:** quote the claim (quote the company's own announcement), the onchain or filed figure with a block
  or date range, the gap, the limit.
- **Card:** claim-vs-figure exhibit. **Reply:** explorer, Dune or repo link and the method.

## Sources
- `~/projects/spine` and `spine-midnight` (Morpho loan book, Midnight maturities),
  `~/projects/x402-ground-truth`, `~/projects/mev-sandwich-batch-study`, `~/projects/coin-revenue-bridge`,
  Ondo flows, `~/projects/beefy-yield-fidelity-monitor`.
- Proof Desk's daily radar (`~/projects/proof-desk`, `python3 -m proofdesk.cli daily`) feeds new claims.
- Onchain Desk is a separate account; Receipts may quote its checked tables, never its unchecked ones.

## Guardrails
- No wallet addresses or named individuals unless the project's own privacy rule allows it.
- A synthetic or simulated result is labelled synthetic in the first post.
- Each repo's own publication gate (e.g. the DefiLlama gap under 2%) must pass first.

## Backlog
| Episode | Ready |
| --- | --- |
| Morpho Midnight Oct 30 maturity: repaid, rolled, liquidated late | E (gap gate; Oct 28: DefiLlama gap 8.50% > 2%, wallet review unconfirmed; public counts 122 repaid / 2 rolled / 24 late of 148) |
| Coinbase Q3: one filed figure | E (Oct 29) |
| x402 ground truth: $44,690 of $386,106 passes; one payer pair is 85% | Rahil: PRD + publish |
| Coinbase's Morpho loan book: liquidator capital, not the haircut, binds | R |
| Tokenized stocks as Aave collateral: the weekend reference price is 17–50 h old | D |
| Ondo USDY weekly instant flows and wallets | R |
| USDC's share of stablecoin and RWA mint/redeem flow | D |
| 236 sandwiches on the busiest WETH/USDT pool | R |
| Attackers took 98% of slippage tolerance | R |
| Beefy on Base: 5 of 50 vaults miss their APY | R |
