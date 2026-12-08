> Retired visual-system reference. For new personal work, [QSL rules](qsl.md) and [the active DESIGN](../DESIGN.md) supersede this file. Retained for legacy reproduction; evidence, safety and release requirements remain in force.

# Rahil Bhavan Research

Rahil approved this look on October 27, 2026 ("This looks good. Keep this"). It keeps the 3.x colour tokens (charcoal, warm white, yellow and its greys) and replaces the type and the figure language: Archivo for display, titles and text, IBM Plex Mono for figures, and one repeated exhibit frame. The student voice stays curious and candid. Anton, the 3.x display face, is retired: its file stays only so 3.x cards released before 4.0 still pass, and new cards never use it.

This page states the current rule for each topic. History lives in [CHANGELOG](../CHANGELOG.md); the version lives only in [VERSION](../VERSION). The frame, the eight forms, sizes and modes are in [formats](formats.md). Phone cards, project pages and the review record are in [cards and pages](cards-and-pages.md).

## Authority, tokens and versions

`assets/tokens.json` owns every published value: colours, chart colours, font families, the `exhibit` type scale and canvas sizes, radii, spacing and feed-size floors. `assets/components.css` owns implemented components and reads only `var(--token)` values. The renderer derives CSS properties from the tokens and embeds licensed fonts. Root `DESIGN.md` still governs the private Orbit hub. The public bundle's `DESIGN.md` records this system and must agree with the tokens.

`pd research render` in Proof Desk (`proofdesk/research/`: `theme.py`, `frame.py` and the form modules) is the reference renderer for exhibits. This bundle documents its rules and tokens; if the two disagree, the reference output Rahil approved wins until this bundle is corrected. The hub renderer (`scripts/render.py`) still builds explainers, the website starter and legacy phone cards.

`python scripts/design_check.py system` fails on drift: a version that disagrees with VERSION, a `DESIGN.md` value that disagrees with a token, a hard-coded value in `components.css`, a dated patch heading, or a declared colour pair below its contrast target. `python scripts/design_check.py lint FILE...` rejects any colour or font family that is not a token. Run both before calling a change finished.

Versions follow semver. **Major**: identity changes (font pairing, palette, display convention); these need Rahil's explicit decision. **Minor**: new token roles, components or formats; existing outputs keep rendering. **Patch**: corrections that keep tokens. A removed or renamed token is listed in the CHANGELOG with its replacement, and stays as an alias for one minor version. Exports are immutable: an export records the version it was made with and is not regenerated silently. Real photographs and screenshots require provenance and suitable usage rights.

## Color

Canvas and surface are dark; ink and secondary text are light. Yellow carries links, selected controls, focus and the finding in a figure. Selection uses yellow with charcoal text. Error and success colours have separate semantic roles. Light mode puts the figure on paper (`#F5F5EF`) with charcoal ink; do not put white page text into a light figure.

**One accent, on the finding only.** Everything that is not the finding is grey. The finding is the value the title names, and the title's key words carry the same yellow, so the headline is the legend (Knaflic). A figure where no value is the answer carries no accent and says why in its spec.

Charts use the `chart` tokens and nothing else: `series-1` (charcoal) for the series the title names, `series-2` and `series-3` for context in falling emphasis, `grid` for any remaining gridline, `highlight` for the one compared value and `highlight-tint` for a highlighted zone behind marks. Transparency is flattened to a token, never written as `rgba()`. On paper, a yellow mark always has a charcoal outline, and a `highlight-tint` zone always has a charcoal boundary line and a direct label: yellow differs from the paper by hue, not brightness (about 1.1–1.25:1), so the fill alone is invisible to some readers. On charcoal, yellow has high contrast and needs no outline. If a figure needs a fourth context series, label the extra lines directly in `series-3` or split the figure; do not invent a grey.

Contrast targets: text 4.5:1 and meaningful non-text marks 3:1 against their surface (WCAG 2.2 AA). `design_check.py system` checks every declared pair, and simulates protanopia, deuteranopia and tritanopia (Machado 2009) on the chart fill pairs that carry meaning: each must keep its brightness order and at least 1.1:1. One yellow plus a grey ramp ordered by brightness survives all three, so the system needs no separate colour-blind theme. Divider strokes (`border`, `figure-border`, `chart-grid`) are decorative and must never carry meaning alone.

## Typography and composition

Apply [Design restraint](restraint.md) to new typography and layout choices. Its twenty guardrails cover unnecessary ornament, copy and navigation as well as type; it also excludes Instrument Serif from automatic selection while retaining the recorded files and token.

**Archivo** (variable width 62–125% and weight 100–900, embedded as `Rahil Display`) sets default display, titles, labels and text. Titles use weight about 750 at 96% width; the hero number uses 850 at 118%; the masthead and stamp use bold at 110% with tracking; tables and units lines use regular weight. **IBM Plex Mono** (`Rahil Mono`) sets figures in tables and comparisons so digits align; use tabular lining numerals everywhere. **IBM Plex Sans** (`Rahil Plex`) may remain for long-form body text on web pages that need it. Local `@font-face` names use these aliases, and the SIL OFL licences travel with exports. The [approved font library](font-library.md) adds Instrument Serif, Gloock, Climate Crisis and Dela Gothic One for optional editorial and expressive headings outside exhibits. Follow its role and pairing rules; use no unlisted face.

Type scale for exhibits, in canvas px at the 1200px reference (the frame scales with width): hero 128 (88 when the hero text is longer than 3 characters), title 46, units 24, values on marks 27, labels 23, small 19 and stamp 15. These are the `exhibit` tokens. The units line sits under the title; the footer runs at one step below small. Two families and these seven steps are the whole scale: do not add a size for one figure.

The website opens with Rahil's oversized name in Archivo display weight, the student introduction and an actual note from the current brief. Artifact leads: diagrams now, actual project screenshots or personal photography when supplied. Never use somebody else's racing imagery as Rahil's work, generate a fake personal portrait, or invent a successful project to fill space. Keep Notes/Projects/About, native navigation, meaningful empty states and visible draft status.

## Highlight, callout and stamp

**Highlighter.** The title's key words sit on a solid yellow band with charcoal text, at most 2 title lines. The highlighted words name the value the figure marks in yellow.

**Callout.** An italic analyst callout gives one concrete comparison beside the number ("about a month of the fund's buying") rather than a bare ratio (after Heath, Made to Stick). A leader curves from the callout to the mark and ends in a dot on it. Callouts and the hero caption are italic; nothing else is.

**Hero.** One big yellow number states the finding, with an italic caption beneath it. In light mode the hero is ink, not yellow, because yellow text on paper fails contrast.

**Stamp.** A solid yellow stamp ends the footer. "✓ CHECKED · …" names what was checked (for example the source commit or the run date) and appears only after the figure passes the scripted checks; "ILLUSTRATION · TOY NUMBERS" labels invented values. The stamp states a scripted check, never Rahil's approval or a design review pass.

**Charts.** Bars and columns start at zero wherever length encodes the value. Touching filled blocks of different tokens keep a thin gap of the surface colour (after Healy), so adjacent shades do not exaggerate each other.

## Feed size

Design for the attached raster inside the feed, not its standalone canvas. The `feed` tokens hold the floors: labels at least 18px and the point at least 40px as displayed, inside an image content box as narrow as 326px (a 360px feed). A 1080px card shows at about 0.30 of its size there, so every text needs about 60 canvas px and the point about 133. The full exhibit scale (labels 23, values 27, title 46) is for the expanded view, articles and the site: in the feed its labels fall far below the label floor, and the review gate refuses it. X feed images use the phone variant (Proof Desk size `phone`, design review pending until Rahil approves it): the same frame, colours and faces with the masthead, units line, note, tick ladders and stamp detail cut, every text at 60 canvas px or more and the hero at 133 or more; what it cuts goes in the post or alt text, and it prints no number the exhibit does not already hold.

Briefs record `min_label_px`, `point_px`, `sizes_checked` and `measurement_basis` (`canvas` for CSS px at the inspected viewport, `displayed-feed` for px measured inside the feed); `python scripts/design_check.py feed brief.json` scales canvas measurements into the 326px box and fails below the floors. A 1200px landscape canvas shrinks to about a third in a phone feed, so exhibits carry few, large labels. Square and portrait suit the feed best; landscape is for expanded view and the web.

Check titles after wrapping and every figure child against its padded container. A fixed-height figure must not center overflowing content over its title or source. Shorten the words or reduce the data shown; never hide overflow or shrink labels or caveats.

## Quantitative figures

Charts, tables and mechanism diagrams follow the `tufte-graphics` skill, with `present-data` for the order of work and `dataviz` for colour. Before drawing, write the comparison sentence. When the reader lacks the mechanism, lead with it as a labelled toy-number diagram and put the real figures beside it. Compare on one scale; compute the Lie Factor for any length or area encoding. Label data at line ends and beside marks instead of in legend boxes. Mute or remove grids and use range frames. No shadows or borders inside a figure. Small sets of 3 to 20 numbers go in a ledger (a table), optionally with sparklines. Two numbers are not a table: show what they summarise or post text only. Illustrative numbers carry the toy-numbers stamp on the figure itself.

The title states the finding, including its direction, in words; the figure shows the numbers. A title may carry the one number the finding rests on, but a title that restates every value leaves the figure nothing to do. The title carries the result's direction, including a failed decision gate. Do not accept a generic topic title with an arbitrary highlighted answer.

Name any visual transformation that is not data (smoothing, a scale factor, an index base) and give its size in the note. Use the project-local dataviz companion for solid-colour validation alongside the Present Data inspector.

## Motion

Reading stays static; text is visible at frame one of a still. A reel reveals in order: grey context first, then the yellow finding, then the hero, the note and the stamp. Frames are captured by stepping a `setT(t)` reveal from 0 to 1, so a reel is deterministic. No loading screen, sound, heavy scroll control or speech synchronisation. Reduced motion disables animation, transitions and smooth scrolling on the website.

## Task and state craft

For interactive public pages, identify the reader's primary task and make the result visible: finding a note, opening an artifact or understanding a diagram step. Keep controls in sentence case. Error and empty copy gives a useful next step without inventing personal work.

Use the shared [craft and review guide](../../design-system-workflow/references/craft-and-review.md) for interaction states, platform adaptation and purposeful motion. Native app work keeps its own project design authority. App Designer Pro's Linux check has an Apple SF font failure, so faithful iPhone typography needs Mac verification. Its exploration defaults do not change this identity.
