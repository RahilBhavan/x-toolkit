# Card rules: use case, chart rules from the books, the colour system and the hand layer

These rules govern every X card the desk renders (`desk.py card`). The scripted checks in `xdesk/card.py` enforce the
mechanical ones; the rest are judged by eye in the feed mock and by the critics.

## 1. The use case
- The account: @Bhavanzim. A student analyst posts about bitcoin treasuries, tokenized Treasuries and AI engineering.
  There is one "made" post with a card per day, plus quick posts. The goal is to get hired by the companies he
  covers, so his profile grid of cards should say "this person finds real numbers and shows them well".
- Where it's seen: the X mobile timeline, mostly in dark mode. The card is about 310 px wide and gets about a
  second while the thumb is moving. It sits next to dark terminal screenshots, candle charts, neon crypto
  graphics, dashboards, memes and AI-made slides.
- The card's job:
  - 0.5 s: something unseen today (colour, an odd shape, scale) stops the thumb.
  - 2 s: one claim lands from the image alone: one number and one shape that proves it.
  - 10 s: the detail and source earn trust.
  - Over weeks: the cards are recognisably his without looking identical. Rotate palettes and forms; never
    repeat a template.
- What failed (Nov 24-25): headline-over-labelled-bar-chart, in any colours; two-colour austerity; many small
  elements; polish mistaken for stopping power; near-black cards that vanish in dark mode.

## 2. Chart rules from the visualization books
Tufte, *The Visual Display of Quantitative Information* (1983) and *Envisioning Information* (1990)
- T1 Lie factor 1: the size of the effect shown equals the size in the data. Bars start at zero; areas are
  proportional only when area encodes; a curled or bent bar keeps its true length.
- T2 Maximise data-ink: delete gridlines, boxes, legends, ticks and backgrounds that carry no data. Every mark
  either is data or directly helps read it.
- T3 No chartjunk: decoration must not compete with the data. The hand layer (section 4) decorates the frame
  and the type, never the encoding.
- T4 Label directly on the marks, not in a legend.
- T5 Small multiples share one scale.

Cleveland & McGill (1984) and Cleveland, *The Elements of Graphing Data* (1985)
- C1 Ranking of how accurately people judge each encoding: position on a common scale, then position on
  unaligned scales, then length, then angle/slope, then area, then volume, then colour. Put the claim on the
  most accurate encoding available. Use area or angle (spirals, discs, rings) only when the gap is huge (about
  2x or more) or the exact value is printed beside it.
- C2 Never compare arcs of different radii; their lengths are not comparable. Concentric-ring "progress" charts
  fail this.

Bertin, *Semiology of Graphics* (1967)
- B1 Match the visual variable to the data: position and size for quantity; hue for category, never for amount;
  value (light to dark) for order.
- B2 One variable carries the claim; the others stay constant.

Few, *Show Me the Numbers* (2004); Wong, *The Wall Street Journal Guide to Information Graphics* (2010)
- F1 Sort bars by value unless order itself means something (time).
- F2 Emphasise one thing. One highlight colour for the subject; everything else neutral.
- F3 Round to what is needed, and print the same precision the take states.
- F4 Never use 3D, shadows or gradients on data.

Cairo, *The Functional Art* (2012) and *How Charts Lie* (2019)
- K1 Form follows the question. Decide the one comparison the reader must make, then pick the encoding.
- K2 The title states the finding. The chart proves it.
- K3 A chart can lie through truncation, wrong encodings, dual axes, cherry-picked windows or hidden
  denominators. State the window and the denominator.

Knaflic, *Storytelling with Data* (2015); Schwabish, *Better Data Visualizations* (2021)
- S1 Remove clutter first, then add emphasis with colour, size and position.
- S2 Text is part of the chart. Use an active title and annotate the mark that matters, in place.

Wilke, *Fundamentals of Data Visualization* (2019); Munzner, *Visualization Analysis and Design* (2014)
- W1 Use colour as a tool: qualitative palettes for categories and one accent for emphasis. Check contrast.
- W2 Proportions: stacked bars or a square divided into parts beat pies for more than two parts. A pie is fine
  for one part against the rest.

Du Bois's 1900 Paris charts; Neurath/Arntz Isotype; Bayer, *World Geo-Graphic Atlas* (1953)
- D1 Strange forms are allowed when they are exact and the claim is a huge contrast (spirals, bent strips,
  squares of triangles).
- D2 Isotype: one symbol equals one fixed amount, printed once. Counted symbols beat abstract bars for "how
  many". Avoid "boring rows of pictograms". The arrangement itself must make a shape.

Dear Data (Lupi & Posavec, 2016), Lupi's Data Humanism (2017), Mona Chalabi's hand-drawn charts
- H1 Hand-drawn marks signal a person made it. Keep the numbers exact under the hand.

### Sparse distributions and outliers

- At feed size, check whether the usual observations still have enough room to read when one outlier sets the range. Every region of the card should carry the finding, evidence, or a qualifier. Keep open space when it shows a meaningful gap or separates comparisons.
- For a tight cluster and a few distant values, prefer a frequency plot for the cluster and direct labels for the tail. State the threshold and units. If the point is the size of the gap, use one linear scale and keep the outlier at its measured position. Add a source-backed summary in otherwise unused chart space only if it helps the reader interpret the marks.
- A strip can compare shares from different samples when both denominators are printed alongside their bars. Name the population for each. Keep inferred matches visibly qualified and avoid suggesting the two groups partition the same whole.
- Check at 310 px in both light and dark feeds. The headline, units, group labels and claim-changing caveat should read without zooming. Compare viable forms on how quickly the reader gets the point and whether the underlying quantities remain inspectable.

### Overview and breakdown

- Preserve the selected lane design’s palette roles, type, proportions, and recognizable layout. A reference from another publisher can inform the graph structure, reading order, and labeling.
- Pair a timeline with a breakdown when it answers the next question. Carry the same highlight between views. Label each population, denominator, and reporting window directly.
- Use a common zero and scale for signed changes. Put signed values at the bar tips. Add starting and ending shares when they explain the move and fit at feed size. Distinguish percentage points from percent.
- Connect the running balances in waterfalls, anchor opening and closing bars at zero, and reconcile the remainder before rendering. Put amounts close to their bars and state the unit and reporting window.
- Use common-zero paired bars for comparable monthly values, preserve negative months, and mark partial periods. State the month assignment rule and calculate period summaries from unrounded source values.
- When a legend is useful, pair all swatches with their labels in the order the marks appear. Leave more space between entries than between a swatch and its own label. Check this distinction at feed size even when the render’s overlap check passes.

## 3. Colour
- Each system carries 8-9 colours. Each lane owns a hue family; the post picks the pairing, so consecutive posts
  differ (Albers: choose colours as relationships, judged side by side).
- Hue marks category or the subject, never amount (B1). One accent per card (F2).
- Every card's field has at least 1.4:1 contrast against both black and white, and text at least 4.5:1 on its
  ground. Near-black or pure-white fields are not allowed.
- Test new colors as complete, system-specific pairings on frozen figures. Compare them at 310 px on white and black. Keep the lane’s signature hue and one dominant emphasis.
- For candidate pairings, require 3:1 at essential mark boundaries against the adjacent field. An inset contrast outline can recover the boundary while preserving measured mark geometry. Confirm that labels, positions or patterns carry the meaning with color removed.
- Record the frozen data, contrast and feed checks. Promote a pairing to rotation after Rahil reviews the exact render.

## 4. The hand layer (naive design, 2026)
- A light human hand on top of an exact chart: hand-lettered annotations (Caveat, Shantell Sans), a circled
  number, a drawn arrow to the mark that matters, slightly uneven strokes on frames and rules.
- Wobble lives only on non-data strokes (frames, rules, arrows, underlines). Data edges and value endpoints stay
  exact; measure them.
- At most two hand marks per card. If it looks like a template "doodle pack", remove it.

## 5. The mechanical rules (enforced by `xdesk/card.py` and `xdesk/card_checks.py`)
- Every number read off the rendered card comes from the bank take or a declared derived entry. That includes numbers
  a form computes, such as a multiple or rank numerals.
- Every data mark is measured in the browser (`data-m`, `data-q`, `data-v`, `data-enc`). Each one must sit within 1.5%
  (or 2 px) of its group's fitted scale, which is T1 measured rather than trusted.
- No shape may cover text. The ground under every glyph must reach 3:1 against the text colour.
- System keys in `cards/<id>.json` hold words and named choices only. Sizes and positions are computed by the form
  from the data (tests/test_cards.py).
- At most 20 visible words. Text at least 34 px. Keep the safe area. No collisions. No bypasses: no data or words
  as SVG text, and no meta or overlap markers on real content.
- Keep the hook inside the central 1200x1200 square of the 1200x1500 card.
- Show Rahil's name and the source, small.
