# Treasury infographics: relationship before template

Use for @Strategy financial infographic generation and a requested hill climb. Client identity remains Strategy's verified marks/fonts, with the chosen light or dark client palette recorded in the packet. No personal Rahil branding, publishing or invented financial flows.

## Compose

Name the one thing a stranger should understand from the image alone. Choose the relationship before the layout:

- Share of a total: one proportional strip, with a named whole. Use unequal subsegments only when those distinctions matter. Never enlarge a small remainder to fit text; put its label outside.
- Timing: period columns with a common zero baseline, an explicit period-end grouping and visible zero observations; distinguish the historical observation window from actual transaction dates.
- Per-share change: numerator and denominator **growth factors**, not divided/subtracted growth percentages. Source-rounded growth factors preserve rounding. A shared1× reference makes relative growth visible; do not label the length difference as a per-share percentage. This growth-only layout rejects numerator/denominator contraction factors, which require another form. Per-share change can be negative; use a signed formatter and require its reported factor to match numerator/denominator within0.0005 (0.05 percentage points) for source rounding. Larger discrepancies require source reconciliation, never a wider tolerance to force admission. Gross per-share metrics retain senior-claim and investor-return limits.
- Cash use: opening balance partitioned into explicitly documented use plus closing balance. A separate reserve stays spatially separate; an intention is not a legal restriction or guarantee.
- Spread: observed low/high positions on one shared scale, directly labelled. State observed ranges; do not imply a confidence interval, individual trade prices or a market-price series.
- Definitions: parallel purpose lanes, with a shared limitation visibly spanning both. Equal conceptual lanes are not equal balances. Use nondirectional definition rows; arrows can falsely suggest transfers and are excluded from this form.

Use one complete finding and a dominant shape. Verified semibold values/headings establish hierarchy. Qualifications are legible and subordinate, near their subject. Remove duplicate descriptions before shrinking type. A roughly 25–35 word starting budget is an editorial heuristic, not a truth veto or research-derived threshold. Dense concepts can become a sequence; do not force everything into one photo.

Use `scripts/infographics/build.py PACKAGE --version v1` with `figure-specs.json` containing `id`, `relationship`, `headline`, `source_line`, `data`, `sources`, `alt` and form-specific labels. Each output is a new immutable round. The renderer validates core numeric constraints and emits SVG, HTML, PNG, 282/312px attachments and hashes. It does not fetch or verify sources. Source intake must separately retain primary passages, retrieval/observation dates, units, formulas and rounding. Missing fields stop the candidate; no model-filled guesses. Every number needs a field-level lineage, not one catch-all claim attached to an unrelated quote.

## Check before council

Run the owning treasury copy check, Present Data, Tufte and dataviz checks. Inspect full-size exports and 282/312px attachments. Geometry checks must cover content margins, text/label collisions and labels actually attached to marks, not merely inside the canvas. Use renderer-loadable static Inter weights and require pdffonts on the actual check PDFs to report only the intended Inter faces. fc-scan alone is not proof: the first native renderer silently fell back on the browser WOFF2. Keep the browser and native font bytes/provenance explicit. Never treat an unused role in a palette checker as a used color pair; record the scope and validate actual combinations.

Retain exact copy/source/alt agreement. Historical source windows remain historical after a design refresh. All body copy and qualifications live in the spec, with complete required text bindings. Missing a binding is rejected, including when other bindings are present. Numeric/definition fields resolve against a hashed fact ledger with units and hashed raw input snapshots. The renderer compares values and units at admission; this does not independently establish source truth. Reserve opening/closing values must match before claiming unchanged. Explicit source tokens prevent omitting a document used for a visible condition.

Human comprehension, Strategy approval and posting permission are separate from visual judgments.

## Requested council hill climb

Use the requested members only. This run's user explicitly excluded Gemini and authorized further redesign after the prior allowance was exhausted. Record that authorization with the run, preserve old ledgers and do not generalize it to other tasks. Defaults elsewhere still apply unless overridden by the user.

1. Freeze the new output hashes, the skill's output-affecting files, source facts, target sizes and rubric. Show each reviewer the exact images independently, before the intended takeaway or peer conclusions when feasible.
2. Ask for each card's read takeaway, score and concrete remaining defects, plus a separate generation-skill score. A 10 means no worthwhile unresolved improvement in the declared static-artifact scope, not universal perfection or human-tested reach. Do not require, suggest or average a 10.
3. Convert substantiated findings into generator/spec changes, preserving truths and raw critiques. Rebuild affected artifacts in a new round and run checks before a fresh review. If findings are about composition, fix the reusable rule rather than only one SVG. Mark deliberate exceptions in the spec instead of silently changing global defaults.
4. Keep stronger artifacts only without numeric/meaning regressions. Score disagreement remains visible. Repeated score changes without a concrete improvement are not progress; stop and report a genuine plateau, unavailable reviewer or external dependency rather than cycling synonyms or coercing agreement.
5. `scripts/infographics/council_state.py` freezes rounds and accepts only actual review records bound to the same visual+skill hashes. It records the 10/10 target only when both required reviewers give every card and the generation skill 10, with no open material defects. Human testing and release remain separate even then.

Do not use the legacy software loop's headless CLI or silently switch models. Use the runtime's available Claude and GPT Sol routing, preserve exact settings/task IDs and exposed usage. No Antigravity, recurring job, publishing, account edits or message sending.

The six-card failure evidence and subsequent review packet live in `exports/strategy-visual-research-2026-11-09/reviews/infographic-council/`. Those judgments explain the corrections; they are not approval of this generator or its future outputs.

## Implemented evidence checks

`check.py` checks the actual Pango glyph ink with the same native Inter files as librsvg, rendered PDF font names, text/text and text/mark clearance, containing-surface contrast, canvas margins and phone-scale type. It does not claim pixel-perfect proof of all possible vector geometry, word comprehension or audience outcomes. A small typed fact ledger supports this account’s selected relationships, not an unrestricted website parser. `council_state.py status` invalidates changed media, checks, sources or live skill files before recognizing scores. The full provenance inputs, check receipts and native font settings are part of the freeze.

## Repeatable candidate checks

Keep specs and the fact ledger under review together: editing the ledger is new source preparation, never proof that a changed claim is true. This account's complete example packet is `exports/strategy-infographics-2026-11-09/` in the operations-hub repository; its immutable rounds retain both successes and rejected candidates.

For a new candidate, run these in order (scripts are under `scripts/infographics/`):

1. `build.py PACKAGE --version VERSION`
2. `check.py PACKAGE --version VERSION`
3. `audit.py PACKAGE --version VERSION` for source, post, claim and archive agreement
4. `briefs.py PACKAGE --version VERSION` for actual measured sizes and relationship-specific rationale
5. `semantic_check.py PACKAGE SCRATCH --version VERSION`
6. Present Data’s `check_figure.py` on the candidate briefs, then inspect the actual exports
7. `council_state.py freeze PACKAGE --version VERSION` (rechecks receipts and runs Present Data afresh)

Timing supports 2–12 explicit observations and renders every slot; dense ticks may be selected separately without hiding observations. Ratio bars derive their common domain and reserve actual label width. Purpose rows accept exactly two lanes with bounded line counts (two purpose lines in the first row, three in the second). Timing and concentration refuse negative observations. Each text binding includes a specific quote locator or formula, matched to the copy ledger. Retain the exact fetched source response and its hash; identify extracted page text separately from original HTML. Inputs outside supported composition are refused rather than truncated. Keep captions, linked-source replies and alt text with the images.

Period-based forms require a hashed primary-source coverage calendar matching the visible window; uncited intervals are errors, including zero-activity weeks. Coverage annotations still require independent source interpretation. Source-bound analyses use the output contract’s calculated-claim format, never one unrelated issuer quote. Tiny positive timing observations keep their true height and add >0 when below one feed pixel; they are never enlarged or labelled zero. Freeze requires matching source/post and semantic receipts, exact briefs and a fresh Present Data PASS as well as native geometry.

The source audit also checks each extracted reporting period, nonzero BTC/cost/proceeds token and definition passage against its own named archive, and reconciles monthly proceeds from the frozen per-filing ATM rows. This detects transcription drift, not incorrect column interpretation or a coincidentally repeated number; independent fact review remains necessary. Geometry and source-audit receipts name/hash their producing code, and freeze rejects stale code receipts.

`derive.py` recomputes each quantitative figure’s values from the retained source-checked inputs at admission. An edited ledger and spec cannot substitute for that calculation. Monthly keys/security totals compare in both directions; coverage and holdings rows must match; each named weekly filing must contribute its full ATM rows or explicitly report no sales. Conceptual definition paraphrases and narrative meaning remain subject to independent semantic review. The supported table schema is deliberate; changed source formats require reviewed intake, never guessed values.

Data-bearing prose uses the reviewed `infographic-copy.json` profiles via `copy_contract.py`. Counts, approximate shares, highlighted periods, money, dates, growth statements, directions and range descriptions are rendered from derived data; admission/audit rejects stale figure or post text even if its ledger was edited to match. To propose refreshed copy, run `copy_contract.py PACKAGE` and reconcile the JSON proposal with the source-bound spec/post ledger before a new build. Editorial profile changes are skill changes and require re-review. Approximate two-thirds wording is allowed only within 0.5 percentage points of 2/3, and "nearly two-thirds" only for a share up to 1.5 points below it; a stable cost-range description uses a declared 2% width heuristic and states its printed endpoints. Semantic source interpretation and fresh release approval remain independent requirements.

Scope words are data too. `copy_contract.py` derives "in YEAR through DATE" only for a window starting 1 Jan of its end year, and otherwise names both ends. It calls a cash observation "the week ended" only when the record covers exactly seven days. The periodic-report label must match exactly one cited archive's XBRL document type (see below). Timing period labels come from the monthly aggregation keys. A stable all-holdings series is stated with its printed endpoints ("between $75.0k and $76.1k"), never a rounded centre. The cash-use record's sentence must appear in its archived 8-K, and the amount and the single security named in that sentence must equal the typed record. The post's direct quote must be that same sentence. Every infographic post carries `release_holds` and visible `qualifiers`. A highlighted timing group is labelled once, with a bracket over its contiguous periods, so the headline share can be checked against the stated total. A precise qualification stacks onto a second line rather than being shortened into an ambiguous one. Freeze hashes every file SKILL.md links, and a missing link fails.

A period-based window must start and end on reporting-period boundaries: a window that cuts a filing's period is refused, never trimmed, because an aggregate filing cannot be split. The timing axis always labels the first and last highlighted periods that the headline names. A ratio result is printed at a precision that a reader can reproduce by dividing the printed factors. Council status applies the same binding rules as recording a review: right reviewer, this exact manifest and every card scored.

`check.py` regenerates each SVG from its spec and layout and each PNG and feed size from that SVG; any byte difference is a stale export and fails. The geometry receipt binds the SVG, HTML, PNG, feed, PDF, spec file and font configuration hashes, and freeze refuses any export changed after its receipt. A periodic-report label must be backed by exactly one cited archive whose XBRL document type matches (a 10-K only at 31 Dec). Equal reported balances are stated "at both dates", never "unchanged". Result-label bases state the printed precision.

A ratio card whose package already holds later share sales says so: the second note reads "Before later share sales", and the reply states the later 8-K share and BTC figures. The cash-use footer shows the filing's stated use period, and the opening balance must be dated the day before it. A crowded month axis labels every period with its initial. The geometry receipt also binds the check PDF and every asset byte, including the native fonts. Text must stay inside the 1016 px content edge. `feed_view.py` records the operator's viewing of the exact 282 px feed bytes; `briefs.py` sets feed_width_viewed only from that record, and accepts a Present Data warning only when its measured floor or a relationship-specific reason holds. Freeze refuses any unaccepted warning.

Each source reply posts on its own, so check_posts.py refuses one over 280 weighted characters. Freeze recomputes every brief's feed-view flag from the recorded viewing receipt and refuses a mismatch.

A refreshed package may hold fewer cards than the reference packet. Run `semantic_check.py PACKAGE SCRATCH --version V --fixtures REFERENCE --fixture-version RV`: it admits every target card and runs the boundary suite on the reviewed reference packet. A form the fresh data cannot state truthfully is left out, never forced. For example, a cash week whose balances do not reconcile from the filing alone gets no cash-use card.

Rounded figures on a card carry "~" (the bundled Inter has no ≈ glyph; check.py refuses a fallback font) whenever the printed rounding changes the value, and negative results use a true minus sign. Timing proceeds state their netting basis: weekly 8-K amounts are net of sales commissions, while the 10-Q also deducts expenses. Observed ranges say "at reported period ends" and name the first and last observation dates. A later-sales disclosure must cite every 8-K it relies on.

Text and spacing rules (Nov 10 2026 hill climb, `exports/strategy-infographics-refresh-2026-11-09/docs/HILL-CLIMB.md`). Headlines use one size across a set, 78 px (about 1.45× the 54 px floor), with the last line anchored at one height. Rewrite a headline that does not fit; don't shrink it. Qualification notes end about 45 px above the footer (`NOTE_LAST`, `NOTE_PITCH`), and the last chart label ends 45 px above the first note (`CHART_FLOOR`). The footer sits 66 px from the bottom edge. Orange marks only the finding, and context data is light grey with an ink outline:
- C03: both bars are grey up to the shorter bar; only the longer bar's excess is orange.
- C06: the narrow overall range is orange at its true width (its height is free), and the purchase range is grey.

Context labels are grey and finding values bold ink. A ratio headline states the per-share result at `result_label` precision, and `build.py` refuses a headline that does not. Ratio bars start from a labelled 1× line. A run of empty timing periods gets one muted bracket and label. A total label sits beside its bracket when there is room. Purpose cards have one bold level: the defined terms. `docs/design_metrics.py` in that package measures words, scale, gaps, gutter and plotted share; its targets are editorial heuristics.

Layout rules are enforced, not just advised. `scripts/infographics/layout_rules.py` runs inside `check.py`, and freeze refuses a card with any `layout_misses`. A card misses when:
- the footer ink sits less than 48 px from the bottom edge;
- the last note sits less than 36 px above the footer;
- the notes sit less than 36 px under the chart labels;
- side-by-side text is less than 48 px apart;
- headline sizes differ within the set.

Word count over 35 is an advisory only. These rules were tested on the climb itself: they flag every spacing fault the blind reviewers named in round-0 v6 and pass the final round.

Further card rules from the follow-up round:
- **C01:** the headline leads with the share, because BTC is what was bought ("Nearly two-thirds of BTC / came in 5 of 29 periods."). The hero number is 160 px, so it supports the headline, and the part-to-whole strip is 164 px tall.
- **C03:** ratio bars stay 72 px with a 70 px gap; 84 px bars pushed the first label too close to the headline, and blind round 5 preferred 72 px.
- **C06 (kept as v17):** the overall-cost mark is 70 px tall at its true width, ending above the axis with a thin guide down to it. Two variants lost blind comparisons: a mark running down to the axis read as crossing it (round 6), and a leader stub before its label read as a minus sign (round 5).

Tried and not adopted:
- **C03 dashed guide:** a guide from the end of the shorter bar cannot clear the "Assumed-diluted shares" label, and the grey-to-orange edge already marks the same point.
- **WEB06 two-line purposes:** this needs a column split that cuts the gutter to 16 px.

Themes (Nov 10 2026). Every card can render in **whiteout**, **blackout** or **orangeout** (`THEMES` in `drawing.py`). Set it with the spec's optional `theme` field; the default is whiteout, and `build.py` refuses unknown names.

| Theme | Field | Text | Finding | Context data | Wordmark | Lowest text contrast |
|---|---|---|---|---|---|---|
| whiteout | paper #EFEFEB (1.15:1 against X's white, so the card keeps an edge) | ink #111111, grey #555550 | orange | light grey, ink outline | official black | 6.8:1 |
| blackout | #161616 (1.16:1 against X's black mode, so the card keeps an edge) | #F4F4F1, grey #BDBDB5, footer #A8A8A0 (survive a dimmed phone) | orange | grey #66665F (3.1:1), separated by field-coloured gaps | official reversed (media kit `03_Reversed`) | 5.5:1 |
| orangeout | orange #FA660F | black #000000, brown #431A06 | black | peach #FDC4A0 with a brown #3A1606 outline | official black | 5.0:1 |

Blind theme reviews on Nov 10 2026 settled these colours. On black, outlining every mark read as a wireframe, so marks are separated by field-coloured gaps. On orange, white context outshone the black finding, so context stays peach with a brown outline; pure black is used only for the finding and primary text. Empty-period strokes use a muted `ZERO` tone, and rules and axes on orange are #8D3E10 so they stay visible at 282 px. Orange text is never used: it fails on paper, and on orange it would be invisible. Where a finding is filled with the outline colour (orangeout), adjacent segments are separated by the field colour, so C01's five segments stay distinct. On orangeout the grey-brown secondary text sits close to ink, so hierarchy rests on weight and size there.

`scripts/infographics/variants.py PACKAGE --version vN` renders every card of a built round in all three themes into `rounds/vN/variants/<theme>/`. Each export goes through the same font, glyph-geometry, contrast, mark-contact and layout-rule inspection as `check.py`, and the script writes `variants/variants.json` and a contact sheet per theme. The round's own charts remain the frozen candidate; choosing a theme for a post is an editorial decision recorded in the spec.

Time-series forms (hill climb 2, Nov 10 2026, `examples/infographic-package/docs/HILL-CLIMB-2.md`).
- **holdings-path:** BTC held at each weekly 8-K period end. `derive.py` marks the first period end that reaches at least 90% of the window's net rise; the path up to it is the finding, and the rest is context. The headline states the growth and the share reached by the mark.
- **weekly-bars:** BTC bought in each weekly 8-K period (periods filed together, such as a quarter-end split, are summed), the last 4-16 periods, common zero. The latest period is the accent; a muted rule and its legend mark the average of the prior periods. 8-K periods run 5-9 days around holidays, and the card says so. The headline states the latest week as a multiple of the prior average, or that no BTC was bought.
- **capacity-bars:** "Available for Issuance and Sale" per ATM program from the one 8-K ATM table dated on the observation day, largest first, common zero. The two largest carry the headline share. No table that week means no card; an older table is never shown under a newer date.
- **rate-path:** STRC's monthly stated annual rate from the archived rate 8-Ks, drawn as steps. The final unchanged run is the finding. Every plotted rate's 8-K must be cited, and the first announcement must state the prior rate.
- **observed-ranges (C06):** now a time series. Each buying period's average purchase cost is a dot (`DOT` fill), and the all-holdings average cost is the finding line. The printed endpoints must equal the plotted extremes.

Rules for these forms:
- Non-zero axes get short labelled ticks, not full gridlines, which cut through direct labels.
- Time axes label quarter months only.
- Finding lines are 10 px and context lines 3 px, with round caps, so weight separates them in every theme.
- Value labels sit where the shape leaves space: under a rising staircase's run starts, and under a flat tail.
- Each spec's day fields use the unit "days from window start".

A blind review preferred each form or redesign over its predecessor in all three themes, at 8 overall.

`scripts/infographics/feed_mock.py` previews a round inside X timelines (light, dim and lights-out) and under perception stresses; see `design-hill-climb.md`. Feed reviews on Nov 10 2026 set the dark surface to #161616. They also kept the unit line above the H01 and R01 charts, and the 3 px muted context lines, over darker luminance-matched alternatives.

Holdings-path opens at the holding before the window's first period: Dec 31 for a 1 Jan window, which the 10-Q and the Jan 5 8-K both state as 672,500. Its headline then carries one number, "~96% of 2026's net rise in BTC came by May 17", and the end label carries the growth ("850,364 (+26%)"). C06 keeps its finding line over the dots: ringed dots on top broke the line into dashes in a blind feed review.
