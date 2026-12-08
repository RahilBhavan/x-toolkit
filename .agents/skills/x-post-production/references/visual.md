# Art direction before export

**From the week of Nov 2, 2026, every card is a research exhibit (rahil-design 4.0).** Make it with the
`research-exhibit` skill: write and lint a `*.exhibit.json`, run `pd research hubspec` into the slot's chart folder, and
render it with `social_bars.py`, which draws `"kind": "exhibit"` specs through Proof Desk. The exhibit rules (R1 to R13,
`pd research rules`) replace the 3.x six-word title and 22-word body counts for that kind. The rest of this page still
applies to the choice of point, form and qualifier.

The card is evidence for the post's point. Owning design tokens/fonts and current user choices win. Rahil's current landscape preference permits finer source notes on expanded view; do not replace it with a universal phone-card template or apply phone-card floors to every format.

## Composition decisions

- Write one plain takeaway. The headline names the subject and conclusion; acronyms/ratios get a visible definition when needed. Display type adds emphasis, not more claims.
- Choose the form from the question. A few before/after values often need aligned numbers. A trend needs the intervening shape to matter. A mechanism needs labeled causal steps. A screenshot needs real provenance and an annotation that shows where to look.
- Reserve the artifact/evidence as the dominant reading area. Headline, evidence, material caveat and source have different weights. Shorten or move secondary statistics to the reply before fitting the layout. Do not fill every available pixel with text.
- Use the accent for the value/step the title names. Avoid competing badges/endpoints/bold figures that all demand attention. Keep alignment/gutters around labels, highlights and marks.
- Numeric graphics follow Present Data, Tufte and dataviz: units, denominator, window, labeled truncated scales and real uncertainty/sensitivity definitions. A tiny percentage change must not become an unexplained dramatic slope.
- Keep the qualifier that changes the conclusion visible at phone size. Method detail can move to the reply, but not the reason the headline might be false. Source notes distinguish reporting period from observation date.

## Exact-output inspection

Render after fonts load, then inspect full resolution and actual 360px/390px feed composites, including image content width after padding/borders and multi-image crops when used. Record the source/export hashes, design version, measured type/contrast/overflow, check command outputs and actual reviewer takeaway. Test post/image/alt agreement on the final bytes. A clean layout report does not test whether the headline is useful or the inference justified. An agent reader test is weaker than a human test and must be labeled as such.

## Regression: rejected BitMine square

Input: the user-supplied October 26 card headed “BOUGHT BACK 2.04M SHARES. ETH/SHARE WITHIN ERROR.” Treat its figures as supplied copy, not verified financial facts.

Observed defects:

1. Buyback and per-share inference compete in a three-line display headline; the company is absent.
2. The evidence line is compressed into a strip while dates and prose dominate.
3. 9.6912 and 9.6938 float without a clear before/after relationship or visible comparison window for that pair.
4. “Within error” has no displayed range/method. A 0.044% weekly staking sensitivity is mentioned, but sensitivity is not automatically measurement error or statistical significance.
5. Holdings, staking, buyback price, definition and source crowd the lower half. The claim-changing caveat is buried.
6. Yellow badge plus yellow endpoint and heavy headline create competing emphasis.

A revision must select one supported point, show the comparison directly, bring its material limit beside it and move unrelated detail to the source reply. If “within error” cannot be justified, replace that inference with a checked statement of the observed change and the named modeling sensitivity. Do not invent an interval or redraw a nicer unsupported claim.

Success is a reviewer identifying the intended distinction from the final feed composite, with no unresolved source or design defect. Palette compliance, no clipping and model preference alone are insufficient. Keep original/current hashes and review dispositions; never promote this fixture to source evidence.
