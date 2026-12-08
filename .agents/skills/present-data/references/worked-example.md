# Worked example: one week of X data cards (Oct 19 to 24, 2026)

Four cards for three posts, built and reviewed with this skill. Each row is a real mistake found while making them,
and the rule that catches it. Use it as a review drill: cover the right two columns and find the problem yourself.

| Card | What was wrong | Rule | Fix |
|---|---|---|---|
| All four | Two visual styles in one week (a dat-accretion card beside rahil-design cards) | Consistent set | One template for the set; project framing rules still apply |
| All four | Yellow meant something different on each card: filed values, every bar, two answers | Consistent set; one focal point | Yellow marks only the value the title names (`accent_meaning: title-value`) |
| ETH per share, weekly | Title "The weekly line is an estimate" names no number, and the accent sat on the check, not the estimate | Reader and point | "9.59 on Oct 11 rests on an estimate"; yellow on 9.59 |
| ETH per share, weekly | Estimate drawn as the heaviest solid line; the 14 weeks with no filed check looked as certain as the rest | Fit for the claim | Estimate dashed, filed counts as open dots, "No filed check after Jul 9" on the figure |
| ETH per share, main | Title says 4 dates, but 5 yellow marks (the Jul 9 range was yellow too) | One focal point | Jul 9 range drawn open |
| ETH per share, main | Empty space after Jul 9, because both cards share an x scale | Shared scales; words on the figure | Kept the shared scale; used the space for "No filed share count after Jul 9 yet" |
| Price age | Bold multiplier column was a second highlight for a second message | One focal point (count cues, not marks) | Multipliers in regular weight; ink vs gray for non-1 values |
| Price age | Bars had no reference; "from Friday" had nothing to compare against | Context | Dashed line at Friday's 4:00 pm ET close |
| Price age | Value labels crossed the reference line | Hierarchy and alignment | Ages moved to an aligned column (also easier to compare, as in a table) |
| Break-even | Gray series label sat on the other line; later sat far from its own line | Words on the figure | Label placed at the start of its own line |
| All four | Text looked fine in code but rendered smaller: the SVG scaled down to fit its box (0.82x on one card) | Legible (rendered px) | Figures render 1:1; nothing under 18 px; `inspect_render.py` measures it |
| All four | Landscape versions clipped footers and crowded rows | Look at every export | Separate heights per export; inspector checks clipping |
| All four | The post files still named the old images | Container | `attached_in` in the brief; the check reads the post |

What the first round missed by eye and the inspector caught: two value labels touching a 1.5 px dashed line, and a
range label on the estimate line. What only a person could catch: whether the title is the point, and whether the
accent sits on the right thing.
