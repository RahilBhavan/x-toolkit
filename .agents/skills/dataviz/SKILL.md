---
name: dataviz
description: Check colour, contrast and accessible labelling of a chart, table or card against the owning design tokens (scripts/check_palette.py), plus alt text, CVD and interactive checks. Use for chart colours, palette or contrast validation. Not for chart choice or layout (present-data) or numeric integrity (tufte-graphics).
---

# Data visualization accessibility

This is the hub's own scoped companion, created to replace a missing dependency. It is not a recovered third-party skill. The owning design system chooses fonts and colors; this skill checks their use. Present Data owns message/form and Tufte owns numerical integrity.

For a static figure with neutrals and one accent:

- Keep every category, value, unit and comparison understandable without seeing the accent. Use direct text labels and an outline for a yellow mark on a light surface. Confirm this on the exact exported image; a palette report cannot prove it.
- Run `scripts/check_palette.py --tokens <tokens.json> <card.html> ...`. It checks all literal hex colors against the token palette and the documented text roles against WCAG relative-luminance contrast, conservatively requiring 4.5:1 for all text. Keep the output beside exact HTML/PNG hashes.
- Inspect the actual renderer output for gradients, opacity, inherited colors or image backgrounds that differ from those roles. This validator supports solid-color Rahil cards only; its role matrix is not a general CSS accessibility audit.
- Alt text states the conclusion, numbers, denominator, date and evidence limits. The post, visible image and alt must agree. Color must not be the only carrier of meaning.
- Check phone/feed text sizes and actual font loading with Present Data's renderer inspector. Contrast and layout are separate checks.

For multiple categorical hues, do not treat this single-accent validator as sufficient: inspect color-vision-deficiency simulations and provide direct labels or redundant shapes/patterns. Record the method and exact export; do not claim a CVD simulation ran when it did not.

Match the palette's structure to the variable. Unordered categories get distinct hues of similar visual weight, so none dominates unless it is the highlight; past about seven, regroup or change the form. Ordered magnitude gets one hue from light (low) to dark (high), never shades of one hue for unordered categories, which read as a ranking. Use a diverging palette only around a real midpoint such as zero or a target. Ordered ramps step evenly in lightness so equal numeric steps look equal, still read when converted to greyscale and are never rainbow; a diverging midpoint is the lightest neutral. (Healy, *Data Visualization*, 2019, ch. 1 and 8, summarising vision research; Muth, Datawrapper, "What to consider when choosing colors", 2018-05-29; practitioner.) Rahil's chart tokens order `series-1/2/3` by emphasis, not by category, and keep one accent; these rules govern any other multi-hue figure.

For interactive graphics, additionally exercise keyboard access, visible focus, touch targets and a text/data alternative. Essential values must be visible without hover. Static social cards have no keyboard or hover interaction; record this as not applicable, not tested.

A passing report is evidence for its listed checks, not proof of complete WCAG compliance, reader comprehension, factual correctness or publication approval. Unknown pairs and unsupported styles remain unresolved rather than guessed as passing.

Primary references: [W3C contrast](https://www.w3.org/WAI/WCAG22/Understanding/contrast-minimum.html) and [use of color](https://www.w3.org/WAI/WCAG22/Understanding/use-of-color.html), inspected October 26, 2026 UTC (October 25 in America/Detroit). Color is accompanied by labels; ordinary text requires at least 4.5:1. Do not round a failing ratio up to a pass.
