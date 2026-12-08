# Truthful figures (Cairo, The Truthful Art and How Charts Lie; Tufte ch. 2; Wilke)

Run the `tufte-graphics` integrity checks first (Lie Factor, zero baselines for bars, shared scales, context). This
page adds the questions Cairo asks about the data and the reader, which a well-drawn chart can still fail.

## Cairo's qualities of a good visualization (The Truthful Art)

1. **Truthful:** based on thorough, honest research and appropriate data.
2. **Functional:** the encodings let the reader do the task the figure is for.
3. **Beautiful:** attractive enough that the reader engages, never at the cost of the first two.
4. **Insightful:** reveals something that would be hard to see otherwise.
5. **Enlightening:** changes understanding for the better.

## Ways charts mislead (How Charts Lie)

| Failure | Check | Fix |
|---|---|---|
| Bad encoding | Truncated bars, distorted areas, dual axes | Zero baselines, length or position, one axis or two panels |
| Dubious data | Where does the number come from, and when? | Source and date on the figure; mark gaps `[NEEDS SOURCE]` |
| Too little data | Is the window or sample large enough for the sentence? | State n and the window; avoid trend words on few points |
| Concealed uncertainty | Is it an estimate, a forecast, a model output? | Ranges, error bars or an "estimated" label; say what the error was against a known check |
| Misleading pattern | Cherry-picked start date, one outlier as headline, correlation as cause | Show the full window, use a time-weighted or median value, say "associated with", not "caused" |
| Wrong aggregate | Average hides two groups; totals hide per-capita or per-share effects | Show the distribution or normalize (per share, per user, % of base) |

Our figures do not use dual axes (`check_figure.py` fails them). When reviewing someone else's: a dual axis is
defensible only for different measures in different units (Muth, Datawrapper, "Dual-axis charts", 2026-07-23;
otherwise index the series or align the scales), and its two scales must span the same proportional change over the
plotted range. Two series that track each other too neatly suggest scales chosen to make them; redraw as two panels
(Leo, The Economist, "Mistakes, we've drawn a few", 2019-03-27; practitioner).

## Uncertainty and estimates (Wilke ch. 16; Cairo)

- Show estimates with a distinct, labeled treatment: an open mark, a lighter or dashed line, a range bar.
- When a known check exists, print the error against it ("lands 0.26% under the Jul 9 filed count").
- Distinguish measured, estimated, modeled and illustrative values in the caption, not only in the methods.
- For "how often would this happen" over many runs, show one dot per outcome (a quantile dotplot of 20 to 50 dots; a 100-dot version lost the advantage because people stop counting) rather than an interval in text: in an incentivised bus-timing experiment with 408 online workers, the 50-dot display gave the best average decisions of ten, a CDF came close, and text-interval performance depended on which interval was quoted (Fernandes, Walls, Munson, Hullman and Kay, CHI 2018; Kay et al., CHI 2016, which designed it for phone screens; full text). Until the `dots` card kind exists, use `range`.

## Context the reader needs

Every headline number gets one comparison: prior period, reference value (break-even, target), peer, or total.
Money over long periods: say nominal or deflate. Rates: say the window and the method (realized vs quoted).

## The choice of headline value

A single snapshot that swings within a day is a weak headline (the Oct 16 88.25% APY read). Prefer a value with a
stated method and window (time-weighted over the same window as the comparison), and keep the volatile reading as
evidence of the swing.
