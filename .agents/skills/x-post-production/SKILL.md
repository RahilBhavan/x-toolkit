---
name: x-post-production
description: "Produce or improve Rahil's X posts, threads and visual packages using evidence, blind copy comparisons and exact feed review. Use for personal posts, weekly batches and client post production; preserves the account's own identity. Drafts and review only; never publishes."
---

# X post production

Own the path from evidence to a useful post. Start here for new posts and revisions; `x-growth` owns personal-account constraints and metrics, `x-weekly-pack` owns batch/slot mechanics, and the client skill owns client identity. Adapted from Strategy's inner copy loop and outer screenshot review. Read [the rubric](references/rubric.md); it is the shared editorial authority, not a reach prediction.

## Finite standard for the five series and HQ

When working in the five x-series workspaces or Series HQ, [POST-STANDARD.md](/home/rahil/.t3/projects/x-series-hq/operations/POST-STANDARD.md) is the finite draft standard: seven common gates plus three local domain gates. Load the local production skill and run ./scripts/quality check on the final evidence record before substantive handoff. This consolidates the idea/domain instructions; it is not a new release workflow. Structural passes cannot authenticate reviews, establish merit or clear existing publication holds. Other accounts/projects retain their own contracts.

## Idea gate before production

For new substantive posts, run [the insight loop](references/insight-loop.md) **before writing polished copy or making media**. Save the candidate ledger, source-to-argument record, rejection reasons and independent editorial decision in the post packet. A technically correct or well-rendered post can still be DROP. A rejected idea is retired, not rescued with a brand name or more styling. Existing review/publication gates remain separate.

## Decide before producing

For personal X media, resolve [the current X visual route](references/x-visual-route.md) before choosing or running an image or motion renderer. This applies to project-repo posts, Build Notes, video thumbnails, and frames as well as the five HQ series.

Name the account, reader, occasion and **one thing the reader should understand**. Identify the raw source and what would disprove the proposed claim. Choose the smallest useful format: an observation or question may be text only; a thread earns its extra posts; a visual must reveal a comparison, mechanism or artifact. Do not force a number, chart, CTA, question or “next test” into every post. For fresh single posts this format choice supersedes generic thread/number/next-test defaults in older companions; a specific current series contract still applies. Toy-only explanations need no invented real comparison.

Read [skill routing](references/routing.md) for this post's evidence, identity and medium. Use relevant skills, not the whole installed catalog. Preserve current user decisions over templates. Copy the Strategy process, never its client palette, voice, mandatory brand mention or legacy headless model runner. Use native/T3 delegation under current runtime rules.

Create `exports/x-posts/<stable-id>/post-review.json` and adjacent copy, sources and optional visual/alt files using [the packet contract](references/packet.md). Existing weekly and package tools keep their own contracts; reference their exact inputs and keep existing release holds. Migrating an old draft does not approve or replace its active package.

## Evidence → copy → visual

1. **Freeze the facts.** Record source passages or primary URLs, observation dates, numerical definitions/denominators/windows and material limits. Separate reported facts, estimates, illustrations, personal observations and interpretations. Unverified lead or future result stays blocked. A source citation alone does not prove the paraphrase.
2. **Compose one complete thought.** Name the subject and close the payoff. Put the qualification that changes the claim beside it. Keep methodology and secondary statistics in the source reply. Personal first-person claims need actual authorship/experience evidence; client claims retain product/version/preview qualifications.
3. **Compare when rewriting.** Make one challenger aimed at the weakest rubric dimension. Send facts, limits and complete versions to two independent blind judgements with A/B swapped. Keep a challenger only after both wins and truth passes; a tie retains the incumbent only if it is safe. Save actual tasks/models, packets and outputs. For a fresh single draft, a direct independent copy review is enough; don't fabricate an A/B win.
4. **Art-direct before rendering.** Read [the visual contract](references/visual.md). Write the point, choose form, allocate space and reserve the visible caveat before CSS. Render with the owning identity and relevant diagram/data skills. Avoid solving density by shrinking type. Text-only requires no image or fake alt.
5. **Inspect the final package.** Independently review source fidelity, copy and (when present) the exact export, alt and post together. Inspect 360px and 390px feed composites with the actual image crop, plus full resolution. Record the actual takeaway a reviewer reads before revealing the intended takeaway. Label agent and human observations honestly. Run existing preflight/design/figure/palette checks as applicable and retain outputs. Changes invalidate affected receipts.

## Bounded improvement and handoff

For a batch, inspect a fixed sample spanning every format and the hardest/densest cases. Compare baseline and current feed screenshots blind; preserve their mapping separately. Use the rubric's lenses: evidence, reader/copy, visual craft. Fix shared causes in the skill/template instead of patching each card. Council is optional unless requested; do not call multiple same-provider reviewers a multi-provider council.

Before a change to how this skill, the rubric or the insight loop writes copy replaces the version in use, run [the copy-step eval set](references/eval-set.md) on baseline and candidate.

One challenger and **one shared repair allowance** per task, including independent review and CI fixes. Stop on a checked result or the concrete unresolved gate; don't nest extra loops to chase a score. Preserve producer overrides and prior rejection evidence. A source/truth correction is mandatory but still needs recheck; it isn't an editorial win.

```bash
python .agents/skills/x-post-production/scripts/check_post.py exports/x-posts/<id>/post-review.json
python .agents/skills/x-post-production/scripts/check_post.py --require-review exports/x-posts/<id>/post-review.json
```

The first command permits incomplete drafts and reports missing checks as holds. The second requires exact check receipts and independent reviews. Neither approves taste, verifies live sources, signs Rahil's design review or authorizes release. The [hook contract](references/hooks.md) explains automatic scope and limits. Fix failures; never create a passing receipt for an unperformed check.

Return exact files, factual/design limits, check outputs, review identities and remaining holds. Personal visual review stays pending until Rahil's owning review gate passes; client approval stays with its owner. `ready` and schedule/package selection remain under existing release rules. Handoff/publishing requires its separately authorized workflow. After actual publication, use X Growth's measurement loop: missing metrics remain unknown, model scores are not audience outcomes.


## Observed editorial improvement
For Rahil's five-post pilot, use [editorial-learning-cycle](/home/rahil/.t3/projects/x-series-hq/.agents/skills/editorial-learning-cycle/SKILL.md). It records provisional reference research, actual taste/reader observations and usefulness after observed authorized publication. These populate existing idea/copy/presentation evidence; they do not add an unbounded review loop or prove engagement. Unknown human/metric data stays pending; a repeated observed failure in a completed batch can support one proposed process change.
