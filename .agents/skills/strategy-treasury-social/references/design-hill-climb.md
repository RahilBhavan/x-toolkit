# Blind design hill climb for infographic cards

design-owner: client:Strategy because this governs treasury-account infographic drafts.

Use this when asked to improve how a set of cards reads (text amount, type, spacing, emphasis), not their facts. It was used on Nov 10 2026 (`exports/strategy-infographics-refresh-2026-11-09/docs/HILL-CLIMB.md`), and it found faults that the scripted checks did not catch.

## Before round 1

1. Write the protocol into the package as `docs/HILL-CLIMB.md`:
   - scope;
   - fixed constraints: the 54px text floor, Inter only, "~" for rounded values, qualifier meanings, the client wordmark, and "orange marks only the finding";
   - how candidates are scored;
   - the stop rule: every criterion ≥9, or a round with no accepted improvement, or a round limit (four by default).
2. Record the baseline: run `check.py`, then copy each card's `layout` block from `checks/geometry-and-type.json`.

## Each round

1. Change the skill: `layouts.py`, `drawing.py`, the copy profiles or `copy_contract.py`. Never hand-edit a PNG or spec. Build a new immutable `rounds/vN` and run the full pipeline: build, check (geometry, fonts, contrast, mark contacts and `layout_rules.py`), feed view, audit, briefs, the semantic suite and freeze. A round that fails before review gets a `REJECTED.json` and is never shown to a reviewer.
2. Blind the comparison. In a scratch folder, copy the incumbent and the candidate per card as `<id>-A.png` / `<id>-B.png` plus their 282px feed files. Randomise A/B for each card with a recorded seed, and keep the key outside the folder the reviewer reads.
3. Brief a **fresh** reviewer each round (Claude Opus, because this is design review) so it is not anchored on the last round. The brief contains:
   - the client identity;
   - the folder, with an instruction to read only that folder;
   - that the 282px files decide legibility;
   - the scope (design, not facts);
   - the fixed constraints, including that any space a fix needs must come from somewhere;
   - the JSON output: per card, the preferred version, why, 1–10 scores for text economy, hierarchy, spacing, feed legibility, main-mark prominence and overall, plus fixes ranked by impact; then cross-card issues.
4. Unblind. A candidate replaces the incumbent for a card only if the reviewer prefers it. Compare scores only within a round, because reviewers differ.
5. Merge the next round from one skill state. Where advice reverses between rounds (it will: gap sizes and rules oscillated), let the blind pick decide. Don't follow the latest reviewer.

## See it in the feed

Per-card checks do not show how a card sits in X. Run `scripts/infographics/feed_mock.py PACKAGE --version vN --out DIR`. It renders:
- **timelines:** a 390-pt phone timeline in X's light, dim and lights-out modes, after X-like JPEG recompression;
- **stress sheets:** per card and theme, a squint blur, grayscale, protanopia, deuteranopia and a dimmed screen.

Review those blind, A/B against the incumbent, as both a designer and a fast scroller.

Lessons from Nov 10 2026:
- A luminance-correct but darker context line lost twice, because it faded on dimmed screens and in colour-vision-deficiency views.
- Removing the unit line under the headline lost on clarity.
- Lifting the dark surface to #161616 won against X's dim and black modes.

Trust the in-feed blind result over contrast arithmetic.

## After the last round

- If any wording changed, run an independent source fact check (GPT Sol) on the changed card text, the post, reply and alt, against the archived sources. Ask for exact replacement text for every fix.
- Document rules that generalise in `infographics.md` and turn measurable ones into `layout_rules.py` checks, so the next set starts where this one ended. A documentation change alters skill hashes, so rebuild a final round and confirm its images are byte-identical to the fact-checked round.
- Report the actual scores, the rounds rejected before review, the suggestions not applied and why, and that model scores are not client, IR/legal or human-reader approval.
