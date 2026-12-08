# Graphical integrity (VDQI chapters 2 and 3)

## Tufte's six principles

1. Physical measures on the graphic are proportional to the numbers they represent.
2. Clear, detailed, thorough labels defeat distortion and ambiguity. Write explanations on the graphic and label
   important events in the data.
3. Show data variation, not design variation.
4. For money over time, use deflated, standardized units. Nominal values are almost always worse.
5. The number of information-carrying dimensions shown doesn't exceed the number of dimensions in the data.
6. Don't quote data out of context.

## Lie Factor

```
Lie Factor = (size of effect shown in graphic) / (size of effect in data)
size of effect = |second value − first value| / first value
```

Tufte treats values outside 0.95 to 1.05 as substantial distortion. Compute it; don't eyeball it.

Worked example: STRC close $99.41, break-even $119.92. The data effect is 20.6%. Bars drawn from an axis that starts
at $95 have heights 4.41 and 24.92, a 465% effect, so the Lie Factor is 22.5. Drawn from $0, the factor is 1.0.

```js
const effect = (a, b) => Math.abs(b - a) / a;
const lieFactor = (a, b, base) => effect(a - base, b - base) / effect(a, b);  // bars drawn from `base`
```

## Rules that follow

- **Bars and areas start at zero.** A line or dot chart can use a non-zero range, because position doesn't imply
  "how much ink". Label the range (a range frame does this for free). Rule of thumb for a non-zero line axis:
  leave at least a third of the plot height empty below the lowest point, so a small change does not fill the
  frame (Francis Gagnon's rule as cited by Leo, The Economist, "Mistakes, we've drawn a few", 2019-03-27;
  practitioner, untested). Lines and dots only; bars keep zero.
- A break marker or an explanatory warning does not remove the inflated impression of a truncated bar: axis-break designs did not noticeably reduce perceived effect size in Correll's test (N=32), and a taught warning cut but did not remove it in Yang's five studies; graph literacy did not predict who was misled and quantitative PhD students were susceptible too (Correll, Bertini and Franconeri, CHI 2020; Yang, Vargas Restrepo, Stanley and Marsh, JARMAC 2021; full text; subjective-rating tasks).
- **Area for 1-D data distorts.** If a circle's radius scales with the value, the area scales with its square. Use
  length or position. Scale area only when area itself is the quantity.
- **Shared scales for compared panels.** Three panels each on their own y scale all look like similar lines, and the
  reader compares shapes that the data doesn't share. Put compared panels on one scale. Normalize when units differ:
  percent of a reference, basis points of a base, per share.
- **Index or normalize to make firms comparable.** "Percent of break-even" or "basis points of net value" puts
  groups of very different sizes on one ruler.
- **Context:** show the reference the reader needs (break-even, prior period, total). A single number needs a
  comparison.
- **Honest smallness.** If the true effect is invisible at true scale (a $28.9M change on a $57.5B base is 0.05%),
  that *is* the finding. Draw the mechanism with labeled toy numbers and print the real ratio. Don't zoom with a
  stretched axis.
- **Estimates and gaps are marked:** estimated values use a distinct, labeled treatment (hatching or an open mark).
  Missing data shows as a gap, never interpolated silently.
