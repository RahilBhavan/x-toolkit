# Council loop: hill-climbing the system that makes the posts

Modelled on Theo's T3 Code UI hill climb (X, 25 October 2026). In each round, a review council scores screenshots of the current UI, the previous version and outside references by category. It says what the current version already does better and gives prioritized fixes with exact values and the file to change. The next round re-scores. Here, the "UI" is a Strategy post as it appears in the X feed: the tweet text plus its card.

## Two loops

| | Inner loop (`loop.py`) | Outer loop (`council.py`) |
|---|---|---|
| Improves | One post at a time | The method: philosophy, card guide, card CSS, and the posts the fixes touch |
| Evidence | Text of incumbent vs challenger | Phone-width feed screenshots of a fixed sample of posts and references |
| Judge | Blind pairwise judge, both A/B orders | Three-reviewer council, columns anonymised and shuffled |
| Accepts | Challenger wins twice and passes the truth veto | A fix raised by 2 or more reviewers, or any truth fix; it must pass every package check, or it is reverted |
| Stops | Patience or round limit | Score gain under 0.2 for two rounds, no MUST fixes left, round limit or budget |

## One council round

1. **Snapshot.** Render feed mockups at 390px for a fixed, stratified sample of 12 posts (every format and pillar, seeded). Use four columns:
   - **Draft v1**: the first draft copy, which had no card.
   - **Previous round**: the posts as they stood before this round's fixes.
   - **Current**: the posts as they stand now.
   - **Reference**: the five real @MicroStrategy posts from 19 to 22 October and the five reviewed v3 redesigns. Drop approved screenshots from other accounts into `references/` to add more columns. Collecting them from X needs Rahil's approval.
2. **Brief.** `BRIEF.md` lists the categories, the scoring scale, the philosophy summary and last round's fixes. Columns appear only as Set A to D in a shuffled order, and the mapping stays out of the reviewers' view.
3. **Council.** Three Opus reviewers read the brief and open every image, each through a different lens:
   - an attention and copy editor;
   - a visual designer working in Strategy's identity;
   - a sceptical BI practitioner who checks the truth.
   Each returns:
   - scores from 1 to 10 for each category and set;
   - what the current set does better;
   - fixes marked MUST, SHOULD or COULD, each with its target (`philosophy.md`, `SPEC-GUIDE.md`, `build_cards.py` CSS, or a post ID), the exact change and the evidence.
4. **Synthesis.** Average the scores into a table like Theo's. Merge duplicate fixes. A fix becomes MUST when 2 or more reviewers raise it, or when it is a truth problem. Write `round-N/REPORT.html` and `fixes.json`.
5. **Implement.** An implementer (Sonnet) applies the MUST fixes and then the agreed SHOULD fixes, editing only the target files. Files are backed up first. If any build, render, text or desk check fails, that fix is reverted and logged.
6. **Re-climb.** Reopen the posts the fixes affect, plus a sample of the rest. Run one inner-loop round under the updated philosophy, then `loop.py --apply`.
7. **Next round** scores again. Reference scores are fixed anchors: if they move by more than 0.5 between rounds, the round is flagged as miscalibrated rather than counted as improvement.

## Categories (1 to 10)

These adapt Theo's UI categories to a feed post:

1. **Hook:** the first line.
2. **Clarity:** the takeaway lands in 3 seconds.
3. **Concreteness.**
4. **Truth and qualifiers.** A truth problem caps the set at 5.
5. **Hierarchy:** text against card.
6. **Typography.**
7. **Spacing and density.**
8. **Colour and contrast.**
9. **Consistency and brand.**
10. **Phone legibility.**
11. **Card adds information.**
12. **Overall.**

## Limits

The council is three model reviewers, not readers. A higher score means reviewers preferred the set, not that it will reach more people. The real evidence is the pilot. References from 19 to 22 October are event promotions, a different job from teaching posts, so the comparison is about craft, not topic. Nothing is published.
