# Forms that do the job (VDQI chapters 1, 3, 8; Beautiful Evidence for sparklines)

## Table (chapter 3, "tables for small data sets")

Tables usually beat graphics for 20 numbers or fewer. Right-align numbers, use tabular figures, rule only the header
and the column ends, and order rows by the comparison, not alphabetically. Add a sparkline column when the history
matters.

## Sparkline (Beautiful Evidence, 2006)

A word-sized line (about 100 × 20 px) set inside a sentence or table row. One reference line (zero, 100%, break-even)
in light gray, and the last value marked. Shared scale across rows when rows will be compared; say so in the caption.

## Small multiples (chapter 8)

The same chart repeated per group, with identical scales, sizes and encodings, so only the data changes. Comparisons
happen across panels "within the eyespan". Order panels by a meaningful variable. Label the shared axis once. If a
group needs a different scale, it is no longer a small multiple; say why.

## Before and after (mechanism diagrams)

For a mechanism (a balance sheet change, a trade's effect), draw two panels at the **same scale** with the same
layout, and change only what the action changes. Put labeled toy numbers on the figure ("Illustration: $1,000 of
coins"), name the change in words beside the arrow, and print the real-world figures directly under it. Example:

```
 BEFORE                         AFTER  (retire a $100 claim for $90)
 assets  ███████████ 1,090      assets  ██████████ 1,000
 pref    ███ 300                pref    ██ 200
 common  ████████ 790           common  ████████ 800   +10
```

## Line over time

Lines labeled at the right end (the name and the last value). A reference line (break-even, 100%) is drawn dashed or
gray, with its name at its end. Shade the gap between two lines only when the gap is the subject.

## Scatter with a reference line

For "which side of a threshold" questions (for example m against q with the m = q diagonal), label the two regions in
words on the plot. Join sequential points thinly to show the path. Make the latest point solid, and label only that
point.

## Means

Do not draw a mean as a filled bar: readers judge values inside the bar as more likely than values the same distance above it, with or without error bars, in six experiments with over 1,200 people (Newman and Scholl, Psychonomic Bulletin & Review 19(4), 2012; full text). Showing the runs as dots or a range is the inference from this (not tested in that paper); a later study found little of the bias with point graphs and none removed by confidence intervals (lead, summary-level).

## Not a chart

A single figure goes in a sentence ("STRC closed at $99.41, $20.51 below its break-even of $119.92"). Avoid gauges,
dials and big-number cards when one sentence or a table row says it.
