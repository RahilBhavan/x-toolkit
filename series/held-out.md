# Held Out

**Friday anchor · AI engineering / FDE · kicker "Held Out #N" · was Eval Log**

One experiment per post on LLM tools over financial filings, with held-out evals, abstention and failures.

## Format
- **Post:** the question set (frozen before runs), the score, the abstentions, the failure that matters.
- **Card:** results table (n, answered, correct, correct abstentions, failures). **Reply:** failure examples
  and the repo link. Engineers forward tables.

## Sources
- `~/filing-research-assistant` and `~/financial-metrics-analyst`; the filing-tracker diff tool.
- 10-K season (Feb–Mar) and new model releases refresh the sets.

## Guardrails
- Labels written by an agent are said to be agent-written until independently reviewed.
- Report the no-model baseline beside every model score.

## Backlog
| Episode | Ready |
| --- | --- |
| Failure taxonomy: where the answerer abstains wrongly, and why | D |
| Microsoft FY2026 profit has two right answers | R |
| Rescore the unanswerable questions with a penalty for confident wrong answers | B (small) |
| MCP server for financial metrics: exact decimals and provenance | R |
| 10-K diff tool finds 46 of 46, ranks 3 of 28 | R (if Oct 21 note never posted) |
| LLM vs BM25 on the frozen 60 questions | B |
| Same questions, new model: does the score move? | B (per release) |
| Independent label review: how many labels changed | B |
