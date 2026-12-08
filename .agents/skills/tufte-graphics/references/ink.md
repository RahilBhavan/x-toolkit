# Data-ink, chartjunk and labels (VDQI chapters 4 to 7 and 9)

## The five data-ink principles (chapter 4)

1. Above all else show the data.
2. Maximize the data-ink ratio, within reason.
3. Erase non-data-ink, within reason.
4. Erase redundant data-ink, within reason.
5. Revise and edit.

**Data-ink ratio = data-ink / total ink used to print the graphic.** Data-ink is the part of the graphic that can't
be erased without losing data.

## Erase or mute (chapter 5, chartjunk)

| Remove | Replace with |
|---|---|
| Boxes, borders, card shadows around a plot | Whitespace |
| Heavy or dense grids | No grid, a few faint lines, or white grid lines over bars |
| Moiré hatching used as decoration | Solid tones. Keep hatching only to encode a distinct state |
| Legend boxes | Labels at line ends or beside the largest segment |
| A marker and a value on every point | Values at the ends and at labeled events only |
| Firm or series color when each panel shows one series | The panel title. Use ink color |
| Repeated axis labels on every small multiple | One shared axis, labeled once |
| 3-D, gradients, decorative icons ("ducks") | Nothing |

## Multifunctioning elements (chapter 7)

- **Range frame:** draw the axis line only from the data's min to its max and label those two values. The axis then
  reports the range.
- **Dot-dash plot:** marginal ticks on the axes show each variable's distribution.
- **Data-based grid:** grid lines only at meaningful values (break-even, 100%, zero).
- **Labels as data:** the number itself, set in place, can be the mark (a table cell, a label at a line end).

## Words and graphics together (chapter 9)

- Labels go on the graphic, next to what they name. Avoid legends and codes where direct labels fit.
- Captions say what to compare and what is notable. They don't restate the axis titles.
- Annotate events in the data (a filing, a rule change, an anchor date).
- Text runs horizontally. Avoid rotated axis titles where the axis can be named in the caption or at the axis end.
- Proportion: time series and most data graphics read best wider than tall, about 1.5 to 2 times. Small multiples
  can be squarer.
- Thin lines for data, thinner for reference. The heaviest ink goes to the data the sentence is about.

## Color in a Tufte edit

- Default: ink for data, gray for context, **one accent** for the comparison the caption names.
- Categorical hues only where groups share one axis and labels alone can't keep them apart. Then apply `dataviz`
  ordering and validation.
- Never color a series just because it is a different firm, when each panel already names the firm.
