# Changes

## 5.1.0 · 2026-11-16

- User requested deletion of QSL. Removed its active rules, variation tokens, CSS components and validator.
- Removed QSL routing mandates; no replacement identity or revival of the older system. Existing exports/history remain historical.


## 5.0.0 · 2026-11-10

- Rahil explicitly retired the old personal visual system and requested QSL evolution and variations. Active authority now lives in DESIGN.md, references/qsl.md and assets/qsl/variants.json.
- Added Relay, Correspondence and Route with independent composition, type and palette roles; no one variant is claimed user-selected.
- Archived the prior entrypoint/DESIGN/VERSION. Legacy implementation remains for history and existing release integrations; those integrations are not claimed migrated.
- Preserve source truth, accessibility, exact-artifact review, no-slogan decision, Orbit/client scope and external-action gates.

## 4.3.2 · 2026-11-09

- Route explicitly requested expert panels/unanimous quality loops to Expert Design Loop: three independent AI lenses grounded in primary designer sources, a defect ledger and exact artifact/dependency review receipts.
- Preserve honest scores, dissent, selected directions and spent repair limits. No designer endorsements, forced consensus, publication authority or global token changes.

## 4.3.1 · 2026-11-09

- After Rahil rejected the type-only preview, added a source-bound expert-reference method in
  `references/expert-inspiration.md`: inspect actual images, distinguish gallery entries and share images
  from awards/live behavior, and turn references into concrete composition and interaction decisions.
- Hill climbs for broad redesigns now include visual benchmarks and the actual subject; comply with
  independent critique when the selected design skill requires it. Contrast or author taste alone does
  not prove the overall design improved. Global palette, fonts and exhibit behavior are unchanged.

## 4.3.0 · 2026-11-09

- Retired the former student slogan across active identity/voice guidance, the component guide and future
  website/about output at Rahil’s request. Use his name or the research identity; no replacement slogan.
- Added `references/design-hill-climb.md`: fixed criteria/content, distinct candidates, real desktop/phone
  inspection, one refinement and one confirmation round, with honest author judgment and artifact receipts.
- Color/font explorations remain scoped prototypes until selected for the shared system. Global palette,
  type tokens, quantitative exhibit renderer and unrelated project identities retain their existing values.

## 4.2.0 · 2026-11-08

- Added all 22 treatments from Rahil’s supplied background screenshot as optional design variations in
  `references/background-variations.md`, with three suggested variants per treatment, uses and boundaries.
- Linked the catalog from the entry point, system specification and restraint guidance. The catalog extends
  available explorations while preserving default surfaces, palette, type, exhibit rules and visual review.
- Documentation only: no texture assets, CSS presets, renderer changes or visually approved examples are supplied.

## 4.1.1 · 2026-11-04

- Added Rahil's twenty screenshot-supplied design-restraint rules in `references/restraint.md`, linked from the
  skill entry point, system specification, composition rules and exact-artifact review checklist. Each warning
  has an actionable default and a functional-use boundary; the rules are manual review guidance.
- Reconciled the later Instrument Serif warning with the earlier font intake: keep its recorded binaries and
  token, exclude it from automatic selection, and use Gloock in the library's ordinary loading example.
- Documentation and version metadata only; font, palette, layout tokens and renderer behavior are unchanged.

## 4.1.0 · 2026-11-04

- Recorded Rahil's four supplied font screenshots: Instrument Serif, Gloock, Climate Crisis and Dela Gothic One.
  Added optional `font.editorial`, `font.editorial-strong`, `font.expressive` and `font.poster` family tokens,
  local font binaries, original SIL OFL licences, immutable upstream URLs and file hashes. The core palette,
  display/body/figure defaults, type scale and exhibit renderer retain their existing values and behavior.
- `references/font-library.md` defines use, pairing and export rules. `assets/editorial-fonts.css` loads the
  optional faces and selects genuine 400 styles, Instrument Serif's real italic and Climate Crisis's `YEAR=1979`
  reference setting. Design lint accepts the four declared font variables and still rejects undeclared families.
- Regenerated the component guide with the added family tokens. Verification is recorded in
  `docs/design/rahil-font-library-2026-11-04.md` in the hub; no finished content image is approved by this change.

## 4.0.2 · 2026-11-04

Weekly red-team round 9 (`docs/research/design-comparison-2026-10-26/independent-score-r9.md`). Checks only; no token,
font, palette or look changes. Regression tests: `tests/test_redteam_r9.py`.

- R9-1: `series_review` accepts only a plain series folder name holding `tokens.json` and `render.py`, in `load` and
  in `state`, and only a card JSON inside the hub. An absolute or `../` value ran another `render.py` and passed any image.
- R9-2: `source_errors` also reads attributes with an HTML parser, so `<body/onload=` and `<body title=">" onload=`
  are refused. This reopened round 8's N1/N2 fix, whose regex needed whitespace before the handler.
- R9-3: `series_review.load` refuses tags in card JSON text other than `sub`, `sup` and `br`. Wei Math's `label_html`
  reached the page raw, so a JSON edit could redraw the hero and stamp while the alt text kept the honest values. The
  gate check is the fix; the renderer in the separate series repo still writes that field raw.

## Unreleased · 2026-11-01 (series design review)

- `review_record.py` can record a design review for an X series card. Given the weekly pack's `series-card.json` as
  `--source`, a pass is judged by the new `scripts/series_review.py` against the card's own series system: its
  renderer must re-draw the exact reviewed bytes from the recorded card JSON (exit 0 means its series rules pass) and
  the pixels must sit on that series' palette (the 4.0 pixel audit's rule, 0.01% limit). The pass stays valid only
  while the series' `tokens.json` is unchanged. 4.0 cards are reviewed exactly as before. Before this, the 4.0
  pixel audit refused every series card (the Sat Math card measured 59.9% off the 4.0 palette), so from Nov 3 the
  Grok Bot kit would have refused all series images.
- `series_review.py` docstring reworded so the design lint no longer reads "the series' colours" as a colour value.

## Unreleased · 2026-11-01

- Tools only; no token, font or palette changes. `scripts/series_manual_measure.py` runs each X series' own
  `render.py` on its example cards and hooks the screenshot call to record every text run's box and computed type, plus
  the graphic boxes. `scripts/series_manual.py` builds a standards manual from that measurement, each series'
  `tokens.json`, `PROFILE.md` and `series/STANDARD.md`. It has a cover, the shared standard and, per series, colour
  with measured WCAG pairs, the type scale at actual size, redlines with the vertical rhythm and the largest open band,
  spacing tokens and the square format. The chrome uses 4.0, and each plate shows its own series system.
- X series standard v2 (`series/STANDARD.md`, round 7): one masthead slot (mark · name No. N · @Bhavanzim), a mark
  per series, every text ≥ 30 px, ≤ 3 weights and ≤ 4 letter-spacings, alt text, colour-blind device pairs, a No. 0
  key card per series, the Use section, the v2 post order, one `tokens.json` schema and one `render.py` CLI.
  `scripts/series_audit.py` checks the audited rules on what each renderer draws: round 6 scored 11/54, round 7 54/54.
  Each series keeps its own look; values in the six `tokens.json` files are the series' own.

## 4.0.1 · 2026-10-28

Weekly red-team round 7 (`docs/research/design-comparison-2026-10-26/independent-score-r7.md`). Checks only; no token,
font or palette value changes.

- Review gate (F1): a source containing `data-exhibit=` skipped every 3.10 hidden-text check. `exhibit_card.render` now
  also runs `GUARD` (browser-parsed CSS, `@font-face` descriptors and bytes, pseudo-element rules, interactive and
  embedded elements, strokes, outlines, opacity, caps, oblique, generated content, contrast including SVG text on its
  filled shape, text covered by anything drawn over it) and `guard_errors` checks glyph coverage against Archivo,
  Archivo Italic and IBM Plex Mono. The exhibit look keeps its allowances (positioned blocks, italic callouts,
  letter-spacing to −0.05em, variable width, the `<mark>` highlighter). All 10 Proof Desk reference exhibits are clean;
  12 attacks are refused (`tests/exhibit_guard_probe.py`). Gate refusals now name the problem instead of "font … in use".
- Card rules (F4): `exhibit_card.sign_errors` refuses a signed number whose receipts all have the opposite sign
  (a "−48%" hero over +48% data passed R5, which compares magnitudes).
- Lint (F7): a colour key's value ends at `;`, `}` or `<`, so `class='c'` later on a one-line card is no longer read as
  the colour "c"; the exhibit face names (`Archivo`, `Plex Mono`) are accepted families. Genuine exhibits pass lint.
- System (F9): `identity_errors` checks the exhibit scale stated in DESIGN.md, references/design.md and checks.md
  against the `exhibit` tokens, that every font file a script loads exists, and that Anton is described only as the
  retired 3.x face (its file stays for released 3.x cards; the docs no longer say it was removed).
- Feed floors for exhibits (round-7 item 2, Rahil chose a bigger phone scale on 2026-10-28): the gate measures an exhibit on
  its 1080 canvas (it scaled by 326/390, as for a 3.x card), so the full square is refused at feed size and Proof Desk's
  new `phone` variant (branch `design/round7-phone-scale`, design review pending) clears the floors. references/design.md
  no longer claims the exhibit scale clears the feed floors.
- Receipts (F3, F5, F6): `exhibit_card.receipt_errors` takes receipts only from data and declared derivations, never
  from note or compare text; treats a 4-digit figure as a number when it is outside 1990–2035 or carries a unit
  ("2048 BTC"); and requires the hero to be the highlighted datum or a declared derivation (a pipeline's stage count
  is allowed). It refuses three reference exhibits until Proof Desk declares their figures: 001's "1,665 vs 1,551"
  (the next three weeks sum to 851; 1,551 is the next three largest), 002's "21 months" and 006's "correlation −0.15".
- Anton (F10): the gate refuses a source that embeds Anton unless its SHA-256 is in the frozen 3.x list
  (`review_record.py freeze-legacy`, written once on 2026-10-28: 788 card sources under exports/ from before 4.0, stored
  beside the local ledger in `data/design-reviews/legacy-3x-sources.json`; missing list = every Anton source refused).
- Lint (F11): redefining `--font-display`, `--font-body`, `--font-figure` or `--font-code` must name token families.
- Card rules (F2): `spec_glyph_errors` refuses exhibit text Archivo cannot draw, before anything is rendered.
- Hook (F12, `scripts/hooks/design_guard.py`): `design-owner:` must name Orbit, rahil-design or `client:<brand>`.
- `exhibit_card.py` is split by responsibility for the 20 KB file limit: `exhibit_rules.py` (glyphs, signs, receipts) and
  `exhibit_guard.py` (the browser guard and its font checks); `exhibit_card` still exposes every name.
- Gate (round 8, N1/N2): card sources with an event-handler attribute or a `javascript:` URL are refused; a body
  `onload` ran script in the gate's browser that blinded the guard or swapped in another face named Archivo.
- Firefox launches wait up to 180 s (the box often runs hundreds of browsers; the 30 s default failed the gate probe).
- Tests: `tests/test_redteam_r7.py`, `tests/test_system_mutations_r7.py`, `tests/test_phone_floor.py`; the Exhibit 001 fixture uses the corrected compare line.

## 4.0.0 · 2026-10-27

Major release: **Rahil Bhavan Research**. Rahil explicitly approved this look on October 27, 2026 ("This looks good. Keep this") after the finished reference exhibits in Proof Desk (`proofdesk/research/`, rendered at `exports/research/v1/`). It is a type and figure-language change; the colour tokens are unchanged.

- Fonts: Archivo (variable width and weight) replaces Anton as `Rahil Display` and sets titles, labels and text; IBM Plex Mono is added as `Rahil Mono` (`font.figure`) for figures in tables and comparisons; IBM Plex Sans stays for long-form web body text. Anton and its licence are removed from `assets/fonts/`; Archivo and Plex Mono OFL licences are added and embedded in exports. Display tokens move from weight 400 to 800, and `components.css` headings drop forced uppercase and use `font-stretch`.
- New `exhibit` token group: hero 128 (88 when longer than 3 characters), title 46, units 24, values 27, labels 23, small 19, stamp 15, top bar 10 and the three canvas sizes. `chart_theme.EXHIBIT` and `chart_theme.FIGURE` expose them.
- Exhibit frame for every figure, eight forms (columns, hbars, ledger, trend, multiples, scatter, timeline, flow), highlighter-in-title, one accent on the finding, italic analyst callout, checked or toy-numbers stamp, thin surface gaps between touching blocks, zero baselines, grey-first motion. Exhibit portrait is 1080×1350; the hub renderer's explainer/reel portrait preset stays 1080×1920 because its stacked scenes overflow at 1350. `pd research render` in Proof Desk is the reference renderer.
- Docs: `references/design.md`, `formats.md`, `checks.md`, `rendering.md`, `DESIGN.md` and `SKILL.md` rewritten for 4.0. The phone-card, project-page and review-record rules moved unchanged in substance to `references/cards-and-pages.md` (design.md was at the 20,000-byte limit); `voice.md` is untouched.
- Code: the font loaders in `render_markup.py`, `social_bars.py`, `social_figures.py`, `social_table.py`, `social_table_checks.py`, `chart_theme.py` and `review_record.py` use the new files and accept `font-stretch` in `@font-face`; the lint knows `var(--font-figure)`. Legacy phone cards render Archivo at weight 800 and 62% width to keep Anton's measure.
- Existing exports keep the 3.14.0 look and the Anton they embedded; they are not regenerated.

## 3.14.0 · 2026-10-27

- Proof Desk's `break_even` and `timeline` diagram forms are ported into the hub renderer as phone-card kinds
  (`social_forms.py`, registered in `FIGURE_KINDS` and `social_figures.BUILDERS`); the hub renderer is the one
  shipping renderer. Mechanism forms are not ported (their look is undecided).
- `break_even`: the printed crossing must equal the computed crossing at displayed precision, and the axis note
  must state where both axes start. `timeline`: 3 to 6 events, sorted, labels of 16 characters or fewer, and
  uneven date gaps must be admitted with "not to scale". Tests in `tests/test_card_rules.py`.
- Straight lines: the measure step now allows a `linear-gradient` only on an empty `data-stroke` mark (no text,
  no children), so `break_even` draws smooth diagonals; any other background image is still refused.
- `break_even`: direct line-end labels from a per-line `end` text replace the legend; the plot is narrower with a label
  column, `PLOT_H` is 120, and overlapping labels raise `ValueError`. `origin` replaces the "Starts:" axis note and
  satisfies the axis-start rule (an axis note still does).
- `timeline`: horizontal axis spaced by real time (grid column per day), labels alternating above and below, refused
  when they would collide; optional `span` draws an outlined yellow bar and is the one accent. The "not to scale" rule
  is removed.
- `change`: optional per-row `delta_text` replaces "from → to" and carries the accent (the dot stays charcoal),
  `scale_text` prints end labels, each row has a faint full-width track, and label/value columns are fixed so rows
  share one scale.
- `units`: rows wrap into lines (default fewest lines with squares of 18px or more, 15 for 30; `per_row` overrides, under
  18px is refused) and hollow squares are outlined in charcoal like `change`'s hollow dot.
- `change` cards with 3 or 4 rows put label, track and values on one line (two lines per row overflowed at 3).
- The measure step no longer reads narrow glyphs as undersized: a drawn width within 1px of the rounded layout
  width counts as unscaled (a lone "C" measured 21.5px).
- `card_rules.rule_warnings`: off-zero `break_even` cards with under a third of headroom warn (untested rule).
- Alt text over X's 1,000-character limit per image is refused (`card_rules.ALT_CHARS`). From craft-loop round 3:
  design.md gains the break_even headroom note, the touching-fills gap rule, the alt limit and a reworded N8 source.

## 3.13.0 · 2026-10-27

- From the craft research loop (Rahil asked to build decisions 1–3, Oct 27). New card kinds in `social_figures.py`:
  `dots`, `bridge` (totals must reconcile) and `change` (title direction must match the data). Range cards take
  `step` and `unit` for non-percent scales; panels rows take a `mark` tick and `hollow` reference bars.
- Cards export at 1080×1080 by default (Post Coach's size); `review_record.py` re-renders at the file's own width.
- `post_consistency.py`: printed numbers vs post, declared direction, cited definitions and pinned-source freshness.
  Replayed against this week's failures, it catches the wrong-definition card, the parser drift and a contradicting
  title.
- `cold_read_score.py` and the `cold-reader` agent: a stranger's read of the image only, scored against the spec and
  bound to the card hash. Haiku and Sonnet both scored 12/12 cards with full number recall, so the agent runs on Haiku.
- Release scripts for the week refuse a card that fails either check.
- Two independent gate reviews (`docs/research/craft-loop/2026-10-27/gate-code-review-*.md`): a refused slot is now
  unselected rather than left on its old package; numbers keep sign, unit, magnitude and comparator; cold reads are
  bound to hash-named images and re-scored at release; bridge totals are checked from the first step; printed text
  must state the drawn value; the shipped bundle text and image must equal what was checked; alt-only numbers are
  recorded as warnings for Rahil.

## 3.12.0 · 2026-10-27

- Rahil's decision (2026-10-27): phone cards state the finding in the title and show the numbers in the figure.
  Two numbers are not a table; a card shows what they summarize (spread, units, parts or whole) or the post is text.
- New phone card forms in `scripts/social_figures.py`, drawn as measured HTML through `social_bars.py`: `range`,
  `units`, `panels` and `fill`. Bars take `label_width` and may carry no accent (`"accent": "none"` with a reason).
  Existing bar and table cards render byte-identically.
- `scripts/card_rules.py` refuses a two-row table, a title that restates every value and an accent the title does
  not name. `design_check.py card spec.json` runs it; the Claude edit hook runs it on `spec.json` under
  `exports/charts/`.
- Card-to-post agreement and a same-day source re-run are part of the release rule (`references/design.md`).
- First use: the Oct 28–Nov 1 week, `exports/charts/x-week-20261026/`.
- Rahil's request (2026-10-27): cards felt "too clustered and big". Clutter budget: title ≤6 words and ≤2 lines,
  ≤22 other words, one-line source note, no wrapped label in the figure (`card_rules.py`, `social_bars.py`).
  Marks 18px (bars in `social_bars.py` were 24px), 8px row gaps, square unit cells, 16px figure padding. Two critique
  rounds took every card to a clutter score of 2 or less at feed size.

## 3.11.0 · 2026-10-26

- Rahil's decision: landscape graphs stay the main post visual. Headline and highlighted value must read in the
  feed; labels grow as far as each layout allows; fine print stays for the tap-through and method notes move to
  the reply. Phone cards keep the 18px/40px floors.
- The two-a-day card template (`exports/content-studio/outbox/_graphics/make.py`) now reads tokens and embeds the
  bundled fonts; landscape headline 50→64px, subtitle 22→27px, footer 18→22px. `cards.py` renders in Firefox and
  fits each figure to the largest scale (1.0–1.35) that adds no overlap or clipping.
- Hastra `landscape-v2/` shows the target: 38px labels and callout, one source line.

## 3.10.0 · 2026-10-26

- Round 9, after the sixth independent red-team (`independent-score-r6.md`: D4 reached 3; stopping condition met).
- The gate reads the CSS the browser parsed instead of matching text: `@font-face` descriptors and `src` come from
  `CSSFontFaceRule`, so comments, escapes and unquoted `local()` cannot hide a rule, and each parsed face must embed
  its role's bundled bytes. Pseudo-element styling (`::first-letter`, `::first-line`, `::marker`), form and list
  elements, negative margins, outlines over 3px and synthetic caps are refused.
- Text properties are an allow-list: style, writing mode, orientation, numeric and positional variants, features,
  stretch, emphasis marks, decoration, stroke and shadows must stay at their defaults (tabular numbers and
  uppercase allowed).
- Rahil's decision (2026-10-26): the Grok Bot kit refuses unreviewed images by default from November 3, 2026,
  after the posting trial. One rule (`review_record.review_required`) drives `build_kit` and the live content
  connector, which from that date adds a design-review gap, refuses the image bytes and refuses a passing posting
  review (`tests/test_content_connector.py`). Independent re-score: D9 3 from Nov 3 (`independent-score-d9b.md`).
- `tests/test_review_gate.py` builds 40 attacks from rounds 3–6 and requires each refusal. Genuine cards and all
  regression renders are byte-identical.

## 3.9.0 · 2026-10-26

- Round 8, after the fifth independent red-team (`independent-score-r5.md`: only D4 behind, on the face drawn).
- Glyph coverage: every character a card draws must exist in the bundled font for its role (Anton for display,
  Plex otherwise); `₿`, `Ξ` or `✓` in an Anton title is refused with "spell it out". `@font-face` may use only
  family, weight, style, display and src, and each family must embed its own role's font bytes.
- Hidden or distorted text is refused: transparent or differently filled text, shadows and background images,
  positioned or negatively layered boxes, any `::before/::after` content, text-indent, bidi or rtl reordering,
  negative letter or word spacing, and text cut off by hidden overflow.
- Edit-hook stamp is keyed per repository, so parallel worktrees no longer reset each other.
- `tests/test_review_gate.py` now builds 25 attacks from rounds 3–5 and requires each refusal. Genuine cards and
  all regression renders are byte-identical.

Older releases (3.8.0 and earlier): [changelog/3.0-3.8.md](changelog/3.0-3.8.md).
