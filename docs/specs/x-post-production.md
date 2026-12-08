# X post production framework

## Problem and outcome

The rejected BitMine card puts two claims in a giant headline, compresses the evidence, buries the qualification and shows no basis for “within error.” Existing copy wins and token checks did not prevent it. Rahil needs one production workflow that returns a clear, evidence-backed draft for exact review across his personal X posts and client work.

Authorized October 26, 2026: plan and implement with full-send and PR babysitting. The Strategy loop is the process baseline, not permission to copy its identity or run its legacy headless model calls.

## Scope and decisions

- One discoverable `x-post-production` skill owns editorial workflow and routes to existing specialists. Personal identity and client identity keep their owners.
- Every new managed draft lives in `exports/x-posts/<id>/` with `post-review.json`. Existing weekly/package artifacts may be referenced without being rewritten. Migrate an older draft when revising it; no bulk approval or forced regeneration.
- Mechanical checks bind files, evidence/check receipts and independent reviews to exact content. Editorial judgement evaluates clarity, density and the visual's usefulness. A successful checker never approves publication or signs Rahil's design review.
- Text-only questions and observations stay valid formats. Numbers, charts, threads, questions and CTAs are not mandatory decorations.
- One challenger, two opposite blind orders when comparing versions, one shared repair allowance. Missing evidence or unresolved rejection means blocked, not another loop.

## Reader value review for personal X posts

Review the opening and every reply individually before handing off a personal post or thread.

- **State the payoff up front.** A reader should be able to say what they learned and why it matters from the opening alone. Put the observation and the implication together. Keep the qualification that changes the claim next to it.
- **Give each reply a job.** A reply earns its place by adding evidence, a comparison, a mechanism, a material limit, or a source that lets the reader verify the claim. Say what the source verifies when the link alone leaves that unclear.
- **Use the deletion test.** Remove each reply mentally. If the reader loses no evidence, explanation, qualification, or way to verify the claim, merge or cut it. A complete observation can stay a single post.
- **Check the takeaway before the score.** Ask the reviewer to state what the opening teaches and what each reply adds. If the opening needs a later reply to explain why the finding matters, revise it before grading. A high score cannot make a redundant reply useful.

For the Apple dividend thread, the opening explains that Apple's calendar gives the dividend dates and the onchain record gives each token's adjustment time. The first reply adds the four observed timestamps. The second defines what those timestamps measure and links the evidence.

## Non-goals

No X publication, account access, messages, calendar/schedule changes, recurring automation, hub runtime/schema changes, external-action gate edits, new brand palette/fonts or audience-performance claims. No automatic taste approval from pixel geometry. No inclusion of unrelated dirty-checkout work.

## Acceptance criteria

AC-1. Single posts, threads, quantitative figures, learning/build notes and client posts route through one skill with the appropriate identity and evidence specialists. Existing discoverable entry points point to it without duplicating its rubric.

AC-2. The rubric separates truth vetoes from editorial scores, compares challengers in both orders and independently reviews the final exact package. A tie or veto cannot promote a challenger; an unsafe incumbent remains blocked.

AC-3. The visual contract covers one takeaway, content hierarchy, visible material caveats, chart justification, scale/uncertainty, post/image/alt agreement and 360/390px feed inspection. The rejected card is a regression case with explicit failure evidence. No new universal word/font/format caps override the owning design system.

AC-4. An offline checker rejects malformed manifests, missing or changed artifacts, wrong account/identity, incomplete numeric provenance, stale receipts, self-review, unresolved rejection and unsupported uncertainty language. Text-only drafts can be saved without fabricated review receipts. Reviewable is distinct from human-approved and publishable.

AC-5. Claude edit/Bash hooks check managed post directories. The pre-commit hook checks staged bytes and their staged dependencies, so a clean working copy cannot mask a broken staged package. Missing manifests on managed output are reported. Unrelated Orbit/client files outside managed scope remain unaffected.

AC-6. Behavioral tests exercise the failure cases, staged-vs-working behavior, valid text-only and visual review packets, changed bytes and repeated checks. An independent forward test applies the skill to a realistic post task; independent review covers the final change.

AC-7. The PR contains only scoped files, passes applicable checks and independent review, and merges only after the live latest-head gate passes. Any unavailable check, audience evidence or human design approval is reported honestly.

## Verification and stopping condition

Run the framework's offline suite, existing X preflight tests, skill validation, reference/diff checks and real hook subprocesses on isolated Git fixtures. Use the supplied image as qualitative regression evidence, not a verified finance source. Retain reviewer findings and dispositions. Stop after one independent review and at most one corrective pass plus verification. No claim that a model preference predicts reach.

## Change log

- 2026-10-26: Initial scope from Rahil's request and the supplied rejected card. Preserve landscape preference and current identity rules; no publication authorization.
