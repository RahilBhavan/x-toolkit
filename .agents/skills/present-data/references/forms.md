# Choosing the form (Few; Wilke; Munzner; Knaflic ch. 2; Wong; Tufte)

Pick the form from the question, then let `tufte-graphics` refine it.

## By question

| Question | Usually best | Avoid |
|---|---|---|
| How do a few values compare? | Sentence; small table; horizontal bars sorted by value | Pie with many slices, 3-D bars |
| How did it change over time? | Line (few series, labeled at the end); slope chart for two dates | Bars for long daily series; dual axes |
| How far from a reference? | Dots or bars against a labeled reference line (break-even, target, 0) | Two unlabeled lines the reader must subtract |
| How is it distributed? | Histogram, strip or dot plot, box plot for many groups | A single average with no spread |
| How are two variables related? | Scatter, with a reference line or labeled regions | Connecting unordered points |
| What is it made of? | Stacked bar (2 to 4 parts) or a table with shares; waterfall for a bridge | Pie beyond 3 or 4 parts; donut "progress" rings |
| How does the mechanism work? | Before and after panels at one scale with labeled toy numbers | A flowchart without numbers |
| Many groups, same chart? | Small multiples on shared scales | One chart with ten colored lines |
| Exact lookup? | Table | Any chart |

Choose the bar arrangement from the comparison sentence: viewers mostly compare bars that are close together and aligned. Put the bars you want compared next to each other on one shared axis (a grouped bar) for same-item comparisons across groups and for the overall highest or lowest; use one panel per group to read the items within a group; the same data drew different typed takeaways under each arrangement, and expert choices only partly matched (Xiong, Setlur, Bach, Lin, Koh and Franconeri, IEEE VIS 2021, arXiv:2108.06370, n=74 typed takeaways, no accuracy measure; full text). Keep stacking for parts of one whole; this study found no comparison that stacking helps.

If the stack or share shows only the parts the text names, add an "Others" segment so the parts sum to the whole; if no honest whole exists, do not stack (Leo, The Economist, "Mistakes, we've drawn a few", 2019-03-27; practitioner). If every pie wedge needs a printed number to be read, the form has failed: use a table or sorted bars. Pies also fail for ordered categories, two pies side by side and colour-legend look-up (Healy, *Data Visualization*, 2019, ch. 8, "Saying no to pie"; opinion with a worked redraw).

## Encoding accuracy (Cleveland and McGill 1984; Mackinlay 1986; as used by Munzner and Few)

People judge quantities most accurately from **position on a common scale**, then position on unaligned scales,
then **length**, then angle and slope, then area, then volume and color saturation (Cleveland and McGill). Mackinlay
extended the ranking to other channels: hue is poor for quantities but good for categories. So:

- Put the comparison that matters on a shared position or length axis.
- Use color for category or for the single highlight, not for magnitude when position is available.
- Angles (pies) and areas (bubbles) are for rough part-to-whole impressions, not precise comparison.

## Tables vs graphs (Few, Show Me the Numbers)

- **Table** when the reader looks up exact values, the values have different units, or there are few of them.
- **Graph** when the message is in the shape: trend, pattern, exception, crossing.
- Table craft: right-align numbers, tabular figures, consistent decimals, units in the header, sort rows by the
  comparison, light or no rules, group with whitespace.

## Bars, lines and dots

- **Bars** encode length from a baseline, so they start at zero (Wong, Tufte, Few). Horizontal bars when labels are
  long; sort by value unless the categories have a natural order.
- **Lines** encode position and slope; a non-zero axis is fine if labeled. Keep to about four lines per chart, or use
  small multiples (Wong, Knaflic).
- **Dots** (dot plots) for comparisons that don't start at zero or where bars would waste ink.
- **Step lines** for quantities that change in discrete jumps (rounded days, rate tiers), so the reader doesn't read
  a fake slope.
- **Log scales** for values spanning orders of magnitude or for rates of change; always label "log scale".

## Aspect ratio

Time series read best wider than tall. Cleveland's "banking to 45°" says to choose an aspect ratio where the important
slopes sit near 45°. Feed images: test the square and the landscape crops separately; don't assume one fits both.
