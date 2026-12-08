> Retired visual-system reference. For new personal work, [QSL rules](qsl.md) and [the active DESIGN](../DESIGN.md) supersede this file. Retained for legacy reproduction; evidence, safety and release requirements remain in force.

# Choose the format by the content

## Exhibit frame

Every exhibit, whatever the form, has the same frame, top to bottom:

1. A yellow top bar, 10px tall, full width.
2. The masthead: a yellow square, "RAHIL BHAVAN RESEARCH" and a series tag (for example "· BITMINE") on the left; "Exhibit NNN · @Bhavanzim" on the right. NNN is a three-digit number.
3. The title, at most 2 lines, with its key words on a yellow highlighter, then the units line (what is measured, per what, over which dates).
4. The hero, at the right of the title: one big yellow number and an italic caption.
5. The figure, in the remaining box. Its height is the canvas height minus the title block and the footer.
6. The footer, a hairline above two parts: "Source:" and an optional "Note:" on the left, and the stamp on the right, either "✓ CHECKED · …" or "ILLUSTRATION · TOY NUMBERS".

The frame is the same at every size; only the figure box and the title width change. Landscape and square put the hero beside the title, and the title leaves room for it. Every exhibit has a stable id, a number, a series, a title with its key words, a units line, a hero (value and caption), a source, a stamp text, a form and that form's parameters.

## Sizes and modes

Landscape 1200×675, square 1080×1080 and portrait 1080×1350 (4:5, the feed shape). All three are rendered from one exhibit; adapt the figure, never stretch or crop the frame. Dark mode (charcoal `#111214`, ink `#F5F5EF`, yellow marks) is for X. Light mode (paper `#F5F5EF`, ink `#111214`, yellow marks with a 2px ink outline) is for docs and the web. The type scale and the legibility floor are in [design rules](design.md); the sizes are not guaranteed platform crop areas.

## Exhibit forms

Eight forms. Choose by the comparison sentence, not by the data's shape.

- `columns`: values over time or by period, bars from a zero baseline; one column carries the accent. Parameters: items, hi, unit, a note and an optional mono compare line.
- `hbars`: ranked shares or amounts as horizontal bars on one zero-based scale, with a whole-of-total strip when a total exists. Parameters: rows, total caption, axis maximum.
- `ledger`: three to twenty values a reader looks up, in Plex Mono, with one result row whose last cell is the finding. Parameters: heads, rows, result, sentence.
- `trend`: one series over dates as a line, with labelled events and optional crossing; the accent defaults to the last point (`hi` moves it), and an optional second line in context grey (`ref`) shares the scale. Parameters: points, y range, unit, digits, prefix, events, note, hi, label, ref, cross.
- `multiples`: small multiples of the same measure on one shared x and y scale, with a reference line; one panel carries the accent. Never two panels of one measure on different scales.
- `scatter`: two measures per item, one item highlighted and directly labelled. Parameters: points, hi, axis labels, digits, note.
- `timeline`: events on a true date scale, labels alternating above and below the axis so they never collide; one event carries the accent.
- `flow`: a mechanism as nodes and the labelled edges between them, with an optional loop arrow; the node the title names carries the accent.

Each form takes grey for context and yellow for the finding. A new form needs the same frame and the rules in [design rules](design.md). The reference parameter shapes are the docstrings in `proofdesk/research/forms_*.py`.

## Posts

One thought can be one short text post. A thread is justified by a useful sequence, not by a target number of posts. Draft plain copy, with no obligatory headline, hook, numbering, hashtag, link or CTA. Check current platform limits when the actual publication target is specified; the local draft exporter reports lengths but does not claim platform validation.

Use learning notes for a changed understanding; project logs for experiments and actual outcomes; open questions for unresolved mechanisms; corrections for revising earlier work. Retain existing series names without inventing cadence or installment counts. Suggested text can be reviewed independently of visuals.

## Visuals and charts

One mechanism or useful comparison per image. Add a visual only when it helps. Title states the question or idea; diagram makes the relationship visible; caption identifies assumptions. Supply alt text describing essential relationships.

For charts state units, denominator, date basis, source and whether observations are hypothetical, modeled or observed. Keep labels readable. Do not imply causal certainty through a visual trend. The bundled chart example is hypothetical arithmetic, not market data.

## Explainer pages

An ordered argument benefits from multiple sections, but five to nine is not a requirement. Start with the reader's question; use examples and figures where they help. Include limits and sources near the relevant content. Each card has a stable ID that survives caption edits. A long explanation can have a short export title/body, recorded explicitly in the brief instead of silently truncated.

## Websites

Use Notes/Projects/About as the personal-site starting architecture. Notes include questions and reading/experiment notes. Projects expose artifacts and true status. About can use the confirmed student identity. The local starter is functional but contains illustrative content until replaced with user-owned material. Do not promote it as Rahil's live website or rewrite an existing site without examining it.

Case studies: problem and scope, approach/artifact, checks/results, limitations, next questions. Adapt emphasis to the work; hardware may need waveforms, finance may need methods, a personal note may need neither. No invented projects, tests, screenshots, testimonials or statistics.

## Reels and decks

Reuse selected stable card IDs, adapt the visual composition to the canvas, and write presenter beats from genuine notes. The local exporter makes silent H.264/30fps clips with optional deterministic diagram reveals and frame checks. `say` text in its script is a presenter draft, not generated narration. Captions/subtitles require actual speech or an approved script; do not claim synchronization.

Images are exported independently; landscape stills can also be used in decks. Reserve presenter space with the explicit export option. Inspect the output crop, first/middle/final frames, text fit, duration and codec. Source approval does not authorize posting.

## Series post preparation

Use the current six-series spec and live schedule for cadence, including its dated two-a-day trial. The earlier three-item Build Notes limit is a historical baseline, not a veto on that explicit override. One thread is one item; skipped slots create no catch-up debt. Mark each thread and individual segment boundary in review copy and record plain character lengths separately from renderer strings. Plain lengths do not prove platform-weighted composer acceptance.

Use the same stable card IDs for square, landscape and portrait adaptation. Write short export copy deliberately; preserve the mechanism, units, exact-replay qualifier or hypothetical label when reflowing. Supply alt text for essential relationships, not decoration. Adapt composition rather than stretching/cropping; inspect finished exports before claiming fit. Private local source paths belong in separate evidence notes, never the public brief’s HTTP(S) sources. Distinguish content validation from rendered-media and native verification.
