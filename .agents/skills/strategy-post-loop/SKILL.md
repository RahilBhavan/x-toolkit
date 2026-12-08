---
name: strategy-post-loop
description: "Improve the Strategy (@MicroStrategy) client post bank and image cards with two hill-climbing loops: blind two-order judging of each post against a written philosophy, and a council that scores phone-width feed screenshots and fixes the system. Use to improve, re-score or refresh the Strategy post bank. Not for @Bhavanzim posts (x-growth). Drafts only; it never publishes."
---

# Strategy post loop

## Shared post production

For every new post or substantive revision, start with [X Post Production](../x-post-production/SKILL.md).
It owns the evidence → copy → visual → exact-review workflow and shared rubric. This skill retains its
account/medium-specific rules. Neither an editorial win nor a clean hook approves publication.


The loop makes the post bank better one checked step at a time. It owns how posts are improved. Other documents own the rest:

- [philosophy](references/philosophy.md): the principles the judge scores, the truth veto, and how they compare with common X growth advice. Change rules there, not in prompts.
- `strategy-software-social`: brand, fonts and asset rules for @MicroStrategy software content.
- The package (`exports/strategy-100-posts-<date>/`): posts, sources, card specs, renderer and checks. Its README lists the rebuild order.

## The full pipeline

The loop is the last stage. To build a bank from scratch, run the stages in order:

1. **Sources and drafts.** Audit official Strategy pages into `sources.json`, then draft posts with source IDs, claim type, format and visual brief. Independent source review.
2. **Attention research.** Primary papers on attention, condensed into the rubric in hub `docs/research/attention-psychology-2026-10-24/`. Refresh it when the evidence changes.
3. **Rewrite pass.** Rewrite for attention within `scripts/check_attention.py` (word budget, names, qualifiers, question status, similarity). Independent fact-drift review.
4. **Cards.** Card specs per `cards/SPEC-GUIDE.md`, then `build_cards.py` and `render_cards.mjs`. Independent visual and fact review on the contact sheets.
5. **Hill-climb.** The inner loop, then `--apply`.
6. **Council.** The outer loop below, which repeats 5 after each round of system fixes. Then the final review.

## Run the loop

```bash
cd /home/rahil/.t3/projects/main
python3 .agents/skills/strategy-post-loop/scripts/loop.py exports/strategy-100-posts-2026-10-24 --rounds 3 --patience 2 --budget-usd 40
python3 .agents/skills/strategy-post-loop/scripts/loop.py exports/strategy-100-posts-2026-10-24 --apply
```

Each round, the loop works through every open post in batches of 8:

1. **Challenger** (Sonnet) writes one version per post, aimed at the post's weakest principle from the last judgement.
2. **Gates** reject the version without a model call when it fails the text checks, the card limits, the slide count for its format, or the render fit (clipped text, tight spacing, margins).
3. **Judge** (Opus, blind) applies the truth veto, then scores both versions 1 to 5 per principle and picks a winner. It runs twice with A and B swapped. The challenger replaces the current version only if it wins both orders and passes the truth veto. A tie keeps the current version.
4. A post closes after `--patience` straight losses or `--rounds` rounds.

State is saved in `<package>/loop/state.json` after each batch, so an interrupted run resumes where it stopped. Every challenge, judgement, decision and cost is appended to `loop/ledger.jsonl`. The loop stops at `--budget-usd`. Pass `--ids` to work on specific posts. To start fresh, delete `loop/`.

`--apply` writes winning copy to `attention/rewrites-z-loop.json` (applied after the earlier rewrites; `copy_before_attention` keeps the original) and winning cards into `cards/specs`. It then rebuilds and re-checks the whole package, and stops at the first failing step.

The loop calls headless `claude -p` with no tools, MCP servers, skills or settings. This keeps a call to about a cent. It cannot read files or browse; everything it sees is in the prompt.

## Run the council (outer loop)

Read [council plan](references/council-plan.md) first. It is modelled on Theo's T3 Code UI hill climb.

```bash
S=.agents/skills/strategy-post-loop/scripts; P=exports/strategy-100-posts-2026-10-24
python3 $S/council.py snapshot $P v1      # once: first-draft copy (no cards)
python3 $S/council.py snapshot $P s0      # before an inner-loop --apply
python3 $S/council.py snapshot $P s1      # after it
python3 $S/council.py run $P --previous s0 --current s1 --rounds 2 --budget-usd 80
```

Each round renders 390px feed mockups (X's real 1-, 2-, 3- and 4-image crops) for the 12-post sample in `council/sample.json`, beside the v1 draft and the references. Three Opus reviewers score them blind through different lenses. A Sonnet synthesizer merges their fixes, and a fix becomes MUST when 2 or more reviewers raise it or it is a truth fix. A Sonnet implementer edits only `philosophy.md`, `cards/SPEC-GUIDE.md` and `scripts/build_cards.py`. Out-of-scope edits are restored, and CSS that breaks rendering is reverted. Post-level fixes become critiques for the inner loop, which then reopens the affected posts (all of them when the system changed), runs one round and applies. Reports are in `council/round-N/REPORT.html`. The run stops when no MUST fixes remain, when the score plateaus (under 0.2 gain twice), or at the round or budget limit, and then it scores the final state.

## After the loop

1. Read the decisions in the ledger. If the judge flagged a truth problem in a *current* version (`incumbent-truth-flag`), fix that post by hand.
2. Run an independent review of every changed post and card on the contact sheets (`cards/sheets`). Use a reviewer that is neither the challenger nor the judge. Record it in `loop/loop-review.md`.
3. Repackage, and say what was exercised.

## Limits

- The judge is a model scoring against a rubric, not readers. A win means the judge preferred the version twice. It doesn't predict reach. Real evidence comes from the pilot: matched wording pairs, judged on qualified replies, profile visits and link clicks per impression.
- The challenger and judge are the same model family, so shared blind spots survive. The two-order rule reduces position bias but not taste bias.
- Truth is checked against the recorded source facts, not live pages. Refresh sources before release.
- Nothing here approves, schedules or publishes a post. Strategy's approver reviews the exact copy, image and alt text.

## Final production checks added October 25

The current pilot uses one full-width card per visual post. Check the composite feed as well as the 390px standalone export; canvas font sizes alone cannot prove multi-image feed legibility. The council must receive recorded source facts/limits beside its image brief. Do not turn a naming suspicion into a confirmed factual error without checking that evidence. Keep archived council snapshots distinct from current outputs.

Final producer overrides live in final-edits.json and are applied after model rewrites. Preserve them during rebuilds. Every final fix needs an explicit disposition and a current exported-file check. Source refresh, Strategy approval and observed audience outcomes remain separate. A provider-limit interruption is an incomplete scoring run, not a passing final council.

## Adapting this process to Rahil’s account

For @Bhavanzim weekly batches use X Growth's `references/production-loop.md` and Rahil Design. That file owns the account rules: no Strategy client palette or fonts, the live slot list against newer weekly anchors, feed fit measured inside the image content box after padding and borders, and selected challenger, checked draft, passing design and publishable package kept as separate states.
