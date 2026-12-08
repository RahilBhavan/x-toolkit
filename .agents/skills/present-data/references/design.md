# Design for the glance (Knaflic ch. 3 to 5; Williams; Lupton; Müller-Brockmann; Norman; Krug)

The project's design system supplies fonts, palette and components. These rules decide how to use them.

## Focus attention (Knaflic, preattentive attributes)

The eye notices a few attributes before reading: color hue and intensity, size, position, enclosure, added marks,
orientation. Use **one** of them for the value the title names. If everything is highlighted, nothing is. Count cues,
not marks: ten yellow bars are one cue when the title is about all ten; a yellow bar plus a bold column is two.

**In a set, fix the meaning.** The accent marks the value the title names on every figure. Context and checks are
ink or gray (open marks for filed checks, dashed lines for estimates), so a reader moving between figures never has
to relearn the colors.

- Start everything in gray, then bring the point forward with the accent.
- Bold or larger type for the labels of the highlighted data, regular for the rest.
- Remove a cue before adding one.

On a card, the short explanation under the title names the highlighted value and why it matters, within the 22-word budget; keep the source note visible, since pilot participants leaned on it when judging trust, and expect a few readers to find a strongly focused chart pushy, which the study saw in open-ended comments but not in trust ratings (Ajani et al., IEEE VIS 2021; full text).

## Clutter (Knaflic ch. 3, Gestalt principles)

Proximity, similarity, enclosure, closure, continuity and connection explain how readers group things. Use them
instead of boxes and lines: put a label next to its mark (proximity), give one series one color everywhere
(similarity), let whitespace separate groups. Borders, heavy grids, data markers on every point and diagonal text
add cognitive load without information.

Leave a thin gap of the surface colour between touching filled areas whose shades the reader compares (stacked
segments, unit squares, heat-map cells): adjacent shades exaggerate each other's contrast at the shared edge (Mach
bands and simultaneous contrast, classic perception demonstrations summarised in Healy, *Data Visualization*, 2019,
ch. 1; not tested at feed size). A gap is whitespace, not a border.

## The four principles (Williams, The Non-Designer's Design Book)

- **Contrast:** if two things differ, make them clearly different (title vs body, data vs context). Weak contrast
  reads as a mistake.
- **Repetition:** reuse the same template, fonts, colors and encodings across a set. A week of posts should look like
  one series.
- **Alignment:** every element aligns to something. Pick one left edge for title, subtitle, figure and source.
- **Proximity:** related items close together, unrelated items apart. Source sits with the figure, not the page edge.

## Type (Lupton, Thinking with Type)

- Hierarchy through size and weight, with as few steps as possible (title, subtitle, body, small print).
- Body and labels in one readable sans; tabular figures for numbers that line up.
- Line length of roughly 45 to 75 characters for running text; captions shorter (the range is Bringhurst's, *The
  Elements of Typographic Style*).
- Avoid all-caps for long text. A short display headline in caps is a design-system choice, not a default.

## Grid (Müller-Brockmann, Grid Systems)

Set margins and a column grid before placing anything. Consistent margins and baselines across sizes make a set look
deliberate. Each export size (square, landscape, portrait) gets its own layout on the same grid logic, not a squashed
copy.

## Legibility at real size

Rules of thumb, not research. For a 1080-px-wide image, X's phone feed shows it at roughly 360 to 430 CSS px, about
a third of its size. Measure **rendered** px, not the font size in code: font size x rendered width / viewBox width
(an SVG squeezed to fit a box shrinks its text). Check every export; the landscape footer is usually the smallest
text.

- **The point reads unexpanded:** the title or headline number carrying the point is about 40 canvas px or larger.
- **Labels read when opened:** axis labels, values and source at least 18 canvas px; under 14 is unreadable.
- View the export at feed width (shrink it to about 400 px) and at full size before shipping.
- If text has to shrink to fit, cut words or split the figure instead.
- Contrast: aim for WCAG AA (4.5:1 for small text, 3:1 for large text and graphical marks).

## Interactive figures (Norman, The Design of Everyday Things; Krug, Don't Make Me Think)

- **Signifiers and feedback:** a control looks operable and the result changes visibly and immediately.
- **Mapping:** the control sits next to the number it changes.
- **Don't make me think:** the default view already makes the point; interaction adds detail.
- Keyboard and screen-reader paths work; disabled states say why.
