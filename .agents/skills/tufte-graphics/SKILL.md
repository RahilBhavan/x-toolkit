---
name: tufte-graphics
description: Tufte's integrity, form and ink rules for a quantitative figure (Lie Factor, zero baselines, shared scales, data-ink, small multiples, sparklines, range frames, direct labels). Use to make a chart honest or decluttered, or for a mechanism diagram (balance sheet, before/after). Order of work lives in present-data, colour checks in dataviz.
---

# Tufte graphics

Tufte's book is a test for whether a graphic tells the truth about its data efficiently. This skill turns it into an
order of work and a review you can run. It owns **integrity, form and ink**. Other skills own the rest:

- `dataviz`: color assignment, palette validation, mark specs, hover and accessibility. Run its validator for any
  categorical palette.
- The project's design system (DESIGN.md, `rahil-design`, a site's own tokens) owns fonts, palette and voice. Tufte
  edits remove ink. They do not replace an identity.
- `design-system-workflow`: task-centered page composition and review receipts.
- `present-data`: the order of work around this skill (reader and point, chart choice, truthfulness beyond the
  drawing, layout, titles and the post, slide or memo the figure sits in) and the figure-brief check.

If a rule here conflicts with a project's recorded decision, the decision wins. Name the conflict and its cost
instead of silently overriding it.

## Order of work

1. **State the comparison.** Write one sentence: "Compared with what?" Example: "STRC close against its break-even,
   each week, for three firms." A graphic without a stated comparison is decoration. The sentence becomes the title
   or caption.
2. **Lead with the mechanism when readers lack it.** If the reader can't yet say why the number matters, put the
   economic or causal intuition first. Draw a small diagram with labeled toy numbers, then show the real figures.
   Formulas go after the intuition, not before it.
3. **Pick the form** ([forms](references/forms.md)):
   - 20 numbers or fewer: a table, optionally with sparklines.
   - The same chart for several groups: small multiples on one shared scale.
   - Change over time: a line, labeled at its ends.
   - Before and after: two panels at the same scale.
   - One headline value: a number in a sentence.
4. **Check integrity** before styling ([integrity](references/integrity.md)). Compute the Lie Factor for anything
   drawn with length or area. Bars start at zero. Panels that will be compared share a scale. Money over long periods
   is deflated or stated as nominal. Each value shows its context (prior period, break-even, total).
5. **Edit the ink** ([ink and labels](references/ink.md)). Erase non-data ink, then redundant data ink, *within
   reason*. Mute grids or remove them. Use range frames. Put labels on the data instead of in a legend where four or
   fewer series allow it (keep a legend for two or more series if `dataviz` requires one). Use one accent for the
   thing the sentence is about and gray for everything else.
6. **Integrate words and graphic.** Put the explanation on the graphic: annotate events, label line ends, and let the
   caption say what to compare and what the reader should see. Don't send readers to a legend or a footnote to decode
   the main point.
7. **Review** with the checklist below, render the result, and look at it at the real reading width.

## Review checklist (each item is pass or fail)

- [ ] The comparison sentence is written and visible (title, dek or caption).
- [ ] Lie Factor is between 0.95 and 1.05 for every length or area encoding. Bars have a zero baseline. A truncated
      axis appears only on position encodings (lines, dots), and its range is labeled.
- [ ] Panels a reader will compare share x and y scales. If they can't, the caption says so and why.
- [ ] Encoded dimensions don't outnumber data dimensions: no 3-D, no area for a 1-D value, no varying shapes that
      carry nothing.
- [ ] Every number has its context: a reference line, a prior value or a stated basis.
- [ ] Data variation, not design variation: a change in color, weight or style means a change in the data.
- [ ] No moiré hatching unless it encodes a distinct state (estimated, unexplained). Grids are muted or gone. No
      boxes, shadows or backgrounds behind the plot.
- [ ] Colors: one accent plus neutrals, unless identity across a shared axis needs categorical hues. Then follow
      `dataviz` order and run its validator.
- [ ] Labels sit on or next to the data. A legend exists only where direct labels can't do the job.
- [ ] Small data (20 numbers or fewer) is in a table, or the graphic says what the table can't.
- [ ] The graphic reads at its real size. Shrink it to the smallest size that still reads, and use the space saved
      for more data or more words.
- [ ] Toy or illustrative numbers are labeled as such on the figure, and the real figures appear beside them.
- [ ] Interactive pages: the static rendering already makes the point. Tooltips add detail; they don't carry the
      message.

## Where Tufte is not enough

- **Interaction, accessibility, color science:** the book is about print. Use `dataviz` for hover, keyboard, contrast
  and CVD checks.
- **Minimalism has limits:** Bateman et al. (CHI 2010) found that readers recalled embellished charts better. Erase
  decoration, never explanation. Keep the words that teach the mechanism.
- **Evidence:** many of Tufte's rules are argued from examples, not tested on readers. Where a page's audience
  matters, run a reader test.

## Sources

Edward R. Tufte, *The Visual Display of Quantitative Information*, 2nd ed. (Graphics Press, 2001), chapters 1 to 9.
Sparklines come from his later *Beautiful Evidence* (2006). Color and layering come from *Envisioning Information*
(1990). The references cite which book each rule comes from.
