> **Superseded (Nov 1, 2026).** This was the Oct 31 round-0 draft inside rahil-design 4.0. The standard for this series is now [series/held-out/PROFILE.md](../../series/held-out/PROFILE.md) plus [series/STANDARD.md](../../series/STANDARD.md). Where this file conflicts, those win. Its editorial notes (episodes, data sources) are history only.

# Held Out: series layer

Status: proposed, design review pending

Friday anchor. One experiment on LLM tools over financial filings, scored on questions frozen before the run.
The promise is the score a stranger can trust: n, the baseline beside it and the failures. This layer sits inside
rahil-design 4.0 and changes no token, font or frame part.

## 1. Tag, kicker and numbering

- Masthead series tag: `· HELD OUT`. Until the lint list carries "Held Out" (see proposals), specs use
  `"series": "Eval Log"`, which prints `· EVAL LOG`.
- Post kicker: `Held Out #N`, N counting posted Held Out anchors from 1. The Oct 21 post is #1 if Rahil counts it.
- Exhibit number: the Proof Desk registry's global number, never a per-series number. Ids are
  `held-out-<NNN>-<slug>` with NNN the kicker number, so the id survives caption edits.

## 2. Forms

- **Primary: `ledger`.** The results table is the series. Columns are fixed: `Baseline`, `Change`, the model or
  engine. Rows are counts with their denominator in the label (`Complete answers /20`). The phone cut keeps
  baseline and model only, which is the comparison the series promises.
- **Secondary: `range`**, for a rerun episode (same questions, new model, several seeds): each row a run spread,
  the finding's mean as the one yellow marker, at most 2 rows on phone.
- **Banned:** `columns`, `hbars` and `multiples` of accuracy rates without counts (a bar of 65% hides n=20);
  `trend` across model versions scored on different question sets; `flow` as the anchor (pipeline diagrams go to
  Requested or the reply); `scatter` of per-question scores (n too small to read as a relation).

## 3. Signature exhibit

Title states the score and its condition ("On untouched held-out questions, BM25 got 13 of 20"), key = the score
in words. Hero top right = the same score as `k/n`. Under it, italic: what was counted and the 95% interval.
Figure = the ledger: first row is the headline metric (the result row, yellow on the model cell), then false
abstentions, then correct abstentions, then failures if they differ. The ledger sentence names what was held
constant ("Same 30 questions, no model calls in either"). Footer note = the baseline with its interval and
whether the gap clears both intervals. A follower should recognise it as: score top right, baseline left column,
yellow cell bottom right of the header.

## 4. Hero number conventions

- Always `k/n` (`13/20`), never a bare percentage. Percentages appear only as interval bounds, whole numbers.
- n is the number of scored questions in the metric's denominator, printed in the hero and in every row label.
- Interval: 95% Wilson score interval, declared under `derived` with the full arithmetic. Caption form:
  `<what was counted>, 95% CI <lo> to <hi>%`. Do not use the normal approximation (it breaks at 10/10).
- Sign: changes in the ledger carry `+`/`-` with an ASCII hyphen; a 0 change is `0`, not blank.
- If the gap between model and baseline sits inside both intervals, the note says so in plain words. The title may
  not say "beats" or "improves" then.
- A score from a set that was inspected before the run is not a held-out score. It never goes in the hero; it goes
  in the reply labelled "after I read the failures".

## 5. Stamp, Source, Note, reply receipt

- `CHECKED · RERUN <date>, <commit7>` only when the score was reproduced from the repo at that commit and the
  labels have an independent review. Agent-written labels cap the stamp at `SINGLE SOURCE · AGENT LABELS`
  (series guardrail). An archived run that cannot be rerun is `SINGLE SOURCE` as well and the Source says
  "archival". `ILLUSTRATION · TOY NUMBERS` only for a scoring-rule explainer, never for a result.
- Source: `<repo>, <split and version> results` in the footer; full file path and sha256 in the reply.
- Note: baseline score with its interval, then the comparison sentence.
- Reply receipt, in this order: repo link and commit; results file path and sha256; question-set file and sha256
  (proves the freeze); the command that reproduces it and its exit status; two failure examples quoted with
  question id; label provenance (agent-written or reviewed by whom).

## 6. Evening note (text, no card)

One failure, told as: the question (verbatim, with its id), what the system did, what the label expected, why.
No score in the evening note unless it repeats the morning's exactly. Voice: a student logging an experiment,
first person, past tense for runs ("I froze 30 questions, then ran"). Say "abstained", "answered wrong",
"cited a different paragraph"; never "hallucinated" without a quoted output. No leaderboard words (SOTA, crushes).

## 7. Anti-patterns

- A score without its n, or n hidden in the units line only.
- A model score with no no-model baseline beside it.
- Calling a rerun on a set you tuned against "held out" (the v2 18/20 in the sample's source is this case).
- Rounding 13/20 to "65%" in the title; intervals that are not declared under `derived`.
- Mixing question sets across rows of one ledger.
- Yellow on the baseline cell or on the change column; the accent is the model's headline cell only.
- CHECKED on agent-written labels.

## Proposals needing Rahil

1. Add "Held Out" (and the other Oct 28 names) to `SERIES` in Proof Desk `proofdesk/research/rules.py` so the
   masthead reads `· HELD OUT`, not the retired `· EVAL LOG`.
2. A `ci` field for `range` (or a new `interval` form): today `range` means "spread of many runs", so plotting a
   confidence interval with it overloads the meaning.
3. Ledger with more than three value columns (n, answered, correct, correct abstentions, failures, as the series
   guide's table lists). The current form fixes three columns, so this layer moves those into rows.
