---
name: present-data
description: Plan and check how to present numbers, from the reader and one point to sentence, table or chart, title, caption and the post, slide or memo, with figure-brief and render checks. Start here for any chart, table, data card or figure post, or "which chart" / "how should I show this". Integrity and ink go to tufte-graphics, colour to dataviz.
---

# Present data

A figure is an argument with evidence attached. This skill is the order of work from "what is the point" to "it reads
at feed size". It sits above the specialist skills and hands work to them:

- `tufte-graphics` owns **integrity, form and ink**: Lie Factor, baselines, shared scales, data-ink, direct labels.
  Run its checklist on every quantitative figure. This skill repeats only the hooks it needs (bars at zero, labeled
  truncated axes) so the brief check can enforce them; the full rules and reasons live there.
- The project-local [dataviz companion](../dataviz/SKILL.md) owns the scoped solid-color palette check and accessible labeling. Read its SKILL.md for categorical-color and interactive checks; its static validator does not certify those cases.
- The project's design system owns fonts, palette and voice (`rahil-design` for public posts, `DESIGN.md` for the
  Orbit hub, a repo's own theme elsewhere). Never invent a new look per figure.
- `x-growth` owns posting rules for X; dat-accretion `framing.md` owns finance wording (facts, never verdicts).

If a rule here conflicts with a project's recorded decision, the decision wins. Name the conflict and its cost.

## Order of work

1. **Name the reader and the decision** ([message](references/message.md)). Who reads this, what do they already
   know, and what should they do or believe after? A recruiter skimming X at phone size is a different reader from a
   PM reading a PRD.
2. **Write the point as one sentence with a number and a comparison** (Knaflic's "big idea", Minto's governing
   thought). "A $10 deposit breaks even in 3 days at the shown APY and 10 days at the realized one." If you can't
   write it, you aren't ready to draw. This sentence becomes the title or the first line of the post.
3. **Choose the form from the question** ([forms](references/forms.md)). Comparison, change over time, deviation from
   a reference, distribution, relationship, part of a whole or mechanism. Prefer position and length encodings. One
   to three numbers: a sentence. Up to about 20 where readers look up values: a table. A chart earns its space only
   when the shape is the point: a trend, a gap, a distribution, a crossing (record why in `shape_reason`). Tufte, Few
   and Knaflic all make this point; the thresholds are this skill's.
4. **Make it truthful** ([truthful](references/truthful.md)). Run `tufte-graphics` integrity. Then Cairo's checks:
   is the data fit for the claim, is the sample big enough, is uncertainty shown, could the pattern mislead (a
   dual axis, cherry-picked window, an outlier snapshot as the headline)?
5. **Design for the glance** ([design](references/design.md)). One focal point, set by a single highlight cue (the
   accent), and in a set the accent always means the same thing: **the value the title names**. Hierarchy: title, then data, then labels, then source. Align to a grid, group by proximity, repeat
   encodings across a set of figures. Use the project's tokens.
6. **Put it in its container** ([narrative](references/narrative.md)). Action title, caption that says what to
   compare, source and date on the figure. In a thread, deck or memo: conclusion first, support after (Minto), one
   idea per slide or post, and a stated next test.
7. **Check and look** ([finance and recurring cases](references/finance.md) for money, per-share and filings). Fill a
   [figure brief](references/brief.md), kept next to the post or document, and run the check. Then view every export
   at full size and shrunk to feed width (about 400 px), and confirm it is the image the post actually attaches:
   ```bash
   # measure the rendered page (HTML or SVG card), once per export size; fills the brief's size and contrast fields
   uv run --with playwright==1.63.0 python .agents/skills/present-data/scripts/inspect_render.py card.html \
     --size 1080x1080 --brief brief.json
   # then check the briefs, together when they form a set
   python .agents/skills/present-data/scripts/check_figure.py <brief.json> [more briefs...]
   ```
   The inspector finds text collisions, text on lines or bars, clipping, rendered sizes and contrast. The brief check
   covers what a render can't show: reader, point, form, sources, estimates, set consistency and the post link.
   FAIL blocks. Each WARN needs a reason in `warn_reasons` (shown as `WARN*`). Then the checklist below, by eye, and a
   [five-second reader test](references/reader-test.md) before publishing. The
   [worked example](references/worked-example.md) shows the mistakes these checks caught in one real week.

## Review checklist (each item is pass or fail)

- [ ] **Reader and point:** the brief names the reader, and the title states the point with a number or a quantifier
      ("every", "only 4") and its comparison. A topic label ("ETH per share") is not a point.
- [ ] **Five-second test:** shown for five seconds at its real size (phone width for X), a reader can say the point.
      Record who did it; an agent's self-test is weaker than a real reader's.
- [ ] **Form fits the question:** the chart type matches the question in the brief. No pie for more than a few parts,
      no dual axis, no 3-D, no area for 1-D values.
- [ ] **Integrity:** `tufte-graphics` checklist passes (zero baselines for bars, labeled truncated axes, shared scales).
- [ ] **Fit for the claim:** the window, sample size and source support the sentence. Estimates, uncertainty and
      gaps are labeled and drawn differently (dashed, open, band), and spans with no check are marked.
- [ ] **One focal point:** one highlight cue, on the value the title names. Count cues, not marks: an accent color
      and a bold column are two cues. Everything else is ink or gray.
- [ ] **Consistent set:** figures that appear together share the template, the accent meaning and, where they will
      be compared, the scales.
- [ ] **Words on the figure:** direct labels, a caption that says what to compare, the source with a date.
- [ ] **Hierarchy and alignment:** title, data, labels, source in that order of weight. Edges align. Labels sit next
      to what they name. Nothing overlaps or is clipped at any exported size.
- [ ] **Legible:** on every export, the point renders at about 40 px or more and no label under 18 px (rendered px,
      [design](references/design.md)). Footers count.
- [ ] **Accessible:** alt text gives the point and the numbers. Contrast passes. Meaning never rides on color alone.
- [ ] **Container:** conclusion first; the post, slide or memo makes sense without the figure, and the figure without
      the post. The post names this image file.
- [ ] **Voice and limits:** no verdicts, forecasts or investment language where the project forbids them. Toy numbers
      are labeled "Illustration".

## Sources and their limits

The [reading list](references/sources.md) says which rule comes from which book. The rules are paraphrased, not
quoted; check the book before quoting it or citing a page. Several rules (data-ink minimalism above all) are argued
from examples rather than tested on readers; the reading list notes where research disagrees.
