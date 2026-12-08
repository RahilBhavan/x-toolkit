# Copy-step eval set

A fixed set of recorded post briefs for this skill's copy step: evidence to copy (steps 1–3 of SKILL.md). Run it when a change to this skill's prose, the rubric, the insight loop or `x-growth` copy rules would replace the version in use. It answers one question: did the change make the copy worse on cases it does not target? It does not approve a post, score taste, or test scripts. Script changes in `x-weekly-pack`, `x-growth` and `grokbot-handoff` are most of their recent commits and belong to their unit tests.

Scheduled callers of this step: the Sunday 15:00 weekly planner (drafts the week) and the 07:45 daily package's one repair after a Post Coach `changes_requested` receipt. The daily package itself only refreshes figures and packages slots.

## What is frozen

`eval-cases.json` (tracked) lists each case's ID, account, format, claim count, local source files, the incumbent's review status, its control label, why it was chosen and the SHA-256 of its brief. The briefs are private, in ignored `exports/evals/x-post-production/briefs/`, so the set runs only in the box's main checkout. A fresh worktree or CI runner reports every case `missing`, and that is expected.

A brief holds `account`, `reader`, `takeaway`, `format`, `visual_kind`, `claims`, `uncertainty`, the text of each local claim source (`source_excerpts`) and the incumbent copy, copied from a real `exports/x-posts/<id>/post-review.json`. Https sources are not frozen and may have changed since a claim's `observed_at`.

Control labels come from the incumbent's copy file and its latest copy review receipt bound to the packet's current subject:

| Label | Meaning | Cases on Nov 20, 2026 |
|---|---|---|
| `positive` | Copy file matches its declared hash; latest bound copy review has verdict pass, no findings, every copy score 4 or above | claude-cache-clock, P088 |
| `known_weak` | Reviewed, but below the rubric's bar (`pass_below_4`, `pass_with_findings` or `changes_requested`) | P001, P071, yc-rfs-05 |
| `unreviewed` | No copy review, only reviews of an older subject (`none`, `stale`), or the copy file no longer matches its declared hash (`copy_changed`) | can-you-run-it-poster, yc-rfs-03 |

Only positive controls show what good copy looks like. Known-weak cases are still useful: a change should not make them worse, and a candidate may beat them.

`verify` fails when the manifest is empty or a brief is missing or no longer matches its pinned hash. That is a frozen-input problem, not a pass or fail for the candidate. Re-freeze on purpose with `freeze --replace --why ...` and say why in the change. `freeze` reads and checks every packet in the batch before it writes anything, so one bad packet leaves the set unchanged. Each file is replaced by rename, and the manifest is written last.

## Run it

```bash
E=.agents/skills/x-post-production/scripts/eval_set.py
T=~/scratch/main/<task>
python3 $E verify
python3 $E prompt --out $T/producer      # one producer input per case, without the incumbent copy
# With the old skill, then the new skill, same model and harness: write $T/baseline/<id>.txt and $T/candidate/<id>.txt
python3 $E check $T/candidate
python3 $E judge $T/baseline $T/candidate --out $T/judge --seed <int>
```

Give the producer only the `prompt` file for a case, never the brief: the brief contains the incumbent copy. Record provider, model and harness for both runs.

`check` is a narrow lint, not a truth check:

- `empty` (veto): no candidate copy for a case.
- `number_not_in_frozen_inputs` (veto): a number in neither the frozen claims nor the incumbent copy. Dates and digits inside URLs are ignored on both sides, so a claim's date cannot support "11 of 12". A date is an ISO date (with a time only after `T`, or after a space as `HH:MM`) or a whole month word with a day: "2026-11-20 23 users" keeps 23, and "decisions" or "margin" are not months. Minus signs, leading decimals and leading zeros are normalized.
- `number_only_in_incumbent_copy` (warning): a number supported only by the incumbent copy, usually derived arithmetic. A reviewer checks it against the claims. A candidate that swaps one incumbent number for another passes the lint; the judge's truth check must catch it.
- `uncertainty_without_basis` (veto): "within error", "statistically significant" and similar phrases when the brief records no `uncertainty.basis`. Same pattern as `post_packet.UNCERTAINTY`.

Spelled-out numbers, units, direction and the relationship between numbers are not checked. Neither are length, links or card agreement; `x-growth` preflight and the weekly-pack gates own those.

`judge` writes two blind packets per case (A/B and B/A) under `--out/packets/`. The mapping goes to a sibling file, `<out>.mapping.private.json`, outside the folder handed to reviewers. Each packet carries the claims and frozen source excerpts and asks for copy dimensions only. Give each packet to a fresh reviewer who has not seen the other order or the mapping.

## Decision rule

The candidate replaces the baseline when all of these hold:

1. `check` has no veto on any case.
2. No truth veto on the candidate in any packet.
3. No regression: on no case do both orders prefer the baseline.
4. The change does what it was for: on the cases it targets (name them before running), both orders prefer the candidate.

Ties are fine on cases the change does not target. When the rule fails, keep the baseline and record which case and dimension failed, unless the baseline itself has a `check` veto or a truth veto in any packet. Then neither version passes, and the result is **blocked**, not "keep the baseline". Record the case and veto and tell Rahil. The baseline stays in use, with that failure on record, until a candidate passes this rule. A single-post rewrite still uses the rubric's two-order win rule.

## Cost and limits

`verify`, `prompt` and `check` are free. A full judged run costs 14 producer runs (7 cases, old and new skill) and 14 fresh reviews. Run it for changes that alter how copy is written, not for a typo fix. Seven cases are a regression net, not a measure of quality or reach. Model judges are model observations. Rahil's design and release gates still apply. Not yet exercised on a real skill change.
