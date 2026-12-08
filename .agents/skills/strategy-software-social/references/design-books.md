# Design philosophies applied to Strategy software X

Research checked October 23, 2026. This is a practical adaptation of six books, verified through author/publisher descriptions, contents and publicly available summaries. It is not a claim to have read the full books. No quotations or page references are supplied. These books inform communication quality; none establishes an increase in X reach, followers or sales.

## Six sources, six production decisions

### Ellen Lupton — Thinking with Type, third edition (2024)

[Publisher: Princeton Architectural Press / Chronicle Books](https://papress.com/products/thinking-with-type-3-edition). The publisher describes typographic organization, spacing, alignment and grids. **Paraphrased principle:** make relationships legible through a deliberate typographic hierarchy.

**Apply:** keep Strategy's bundled Inter, weights 400/500/600. Use size, spacing and alignment rather than another typeface. Semantic-definition cards place the metric name above its definition and result; no accidental single-word source lines. Headline text communicates the lesson rather than a category such as BLOG. This adaptation changes composition, not Strategy's typography.

### Josef Müller-Brockmann — Grid Systems in Graphic Design

[Publisher: Niggli](https://niggli.ch/en/products/rastersysteme-fur-die-visuelle-gestaltung). The publisher documents grid construction with application examples. **Paraphrased principle:** organize recurring information on a consistent underlying structure.

**Apply:** all cards share a 1080px canvas, 64px outer margins, and an 8px spacing rhythm. The headline, diagram and source block share a left edge. Comparability examples use equal-width panels; don't enlarge one panel to make its result seem more important. Reserve the footer before laying out the body; never squeeze it into leftover space.

### Edward R. Tufte — The Visual Display of Quantitative Information, second edition (2001; original 1983)

[Author / Graphics Press](https://www.edwardtufte.com/book/the-visual-display-of-quantitative-information/). **Paraphrased principle:** preserve graphical integrity and use the marks to convey the evidence.

**Apply:** the $10,000/$9,400 metric example uses aligned numbers and explicit definitions, not decorative bars. Gross and net can both be valid; neither gets a red cross unless a business question explicitly calls for the other definition. No fabricated benchmark charts, 3D bars or improvement arrows without measured data. A mechanism diagram is labeled an illustration, not presented as an observed workflow.

### Cole Nussbaumer Knaflic — Storytelling with Data

[Author's book overview](https://www.storytellingwithdata.com/books); [Wiley, tenth-anniversary edition](https://www.wiley.com/en-us/storytelling-with-data-a-data-visualization-guide-for-business-professionals-10th-anniversary-edition-p-9781394388097). **Paraphrased principle:** choose the visual and emphasis around the audience's specific takeaway.

**Apply:** write the takeaway before drawing. Semantic definitions: “Same label. Different definitions.” Query governance: “Valid SQL still needs business context.” Permissions: “One question. Different authorized views.” Comparability: “Compare definitions before comparing totals.” Highlight exactly the component the headline discusses. These are educational framings, not performance promises or verified product specifications.

### Don Norman — The Design of Everyday Things, revised and expanded (2013)

[Author's edition overview](https://jnd.org/books/the-design-of-everyday-things-revised-and-expanded-edition/); [author's preface](https://jnd.org/preface-design-of-everyday-things-revised-edition/). Norman distinguishes possible actions from signals that communicate those actions. **Paraphrased principle:** make the system understandable and avoid misleading signals.

**Apply:** remove button-shaped “Learn more” decorations from static images; the post link carries the action. Directional connectors mean an actual relationship, not generic motion. A future permissions demonstration should identify the user, policy and resulting view; P06 currently limits itself to two review questions. A real UI capture is marked as such; schematic cards never pretend to be Mosaic screenshots.

### Richard E. Mayer — Multimedia Learning, third edition (Cambridge, 2020)

[Publisher's book overview](https://www.cambridge.org/highereducation/books/multimedia-learning/FB7E79A165D24D47CEACEB4D2C426ECD); [Fiorella and Mayer, Cambridge chapter summary on coherence, signaling and contiguity](https://doi.org/10.1017/9781108894333.019). **Paraphrased principle:** exclude irrelevant material, show the organization, and place explanatory words next to the visual they explain.

**Apply:** P02 places the governing role beside its step; P06 places each review question beside its concept. A future branching permissions diagram should label branches directly instead of using a distant legend. Carousel slides introduce one necessary step at a time. Motion overlays arrive with the action they describe. This research concerns learning from instructional material; applying it to social posts is a design hypothesis, not evidence of X distribution. Do not use the redundancy principle as a reason to remove accessibility captions.

## Applied v4 treatments and future extensions

1. **Semantic definitions (P01):** three aligned decisions: included transactions, refund treatment, reporting period. P05 separately uses gross/refund/net arithmetic. Neither claims the software decides a disputed business definition.
2. **Governed query (P02):** three labeled steps: interpret the question, apply governed logic, generate the query. The footer calls the flow conceptual and preserves the possibility of model errors. A policy branch is a future extension only after product-specific evidence.
3. **Permissions (P06):** two aligned review questions separate meaning from access. It does not depict a permission configuration or an executed result. A regional/company-wide branch is a possible future synthetic example, not implemented v4 artwork.
4. **Metric comparability:** pair every value with its time window, units and definition. Put differences next to values. If definitions differ, state that before visually comparing magnitude. Show no trend line without a real dated series.

## Phone-size production rules (house rules, not book quotations)

- Render at 1080px and inspect a 390px-wide version. Scale factor = 390/1080 = 0.3611.
- Headline target 96–112px at export (35–40px at phone width); body 52–60px (19–22px); footer and meaning-bearing labels at least 50px (18px). If the content cannot fit, shorten it or use a second slide. Do not shrink essential text.
- Keep source name, date and “Illustrative example” to a deliberate, readable block. Full URLs and detail belong in the accompanying source notes and optional linked reply. A short footer must still identify the source honestly.
- Leave at least 48px between body and footer (17px at phone width), with 64px outer margins (23px at phone width). These replace the previous crowded footer. The earlier 24–32px spacing suggestion was not tied to export scale; this spec is.
- Start with the same footer top edge across a set. If a genuine approved logo occupies the opposite corner, align it to the footer block and preserve its required clear space. Do not put “approved logo” placeholders in export images.
- Keep text contrast at least 4.5:1 for all copy. Use near-black text on orange instead of assuming white on orange is readable. Never encode a difference with color alone.
- One title, one visible mechanism, one source block. A subtitle must clarify rather than repeat. Orange identifies the lesson-bearing element, not a random headline word.
- Review the image and exact tweet as one unit. The post must not call one metric wrong while the image calls both valid. Alt text communicates the lesson and synthetic status, not merely the colors.

## Acceptance checks and limits

Reject clipping, accidental wraps, missing labels, tiny sources, unverified logos, unsupported arrows, contradictory copy or unlabeled synthetic values. Review source fidelity before aesthetics. Record any unresolved product claim as blocked. A human five-second comprehension test remains outstanding until a person actually performs it; an agent's inspection cannot be recorded as that test. Attention, comprehension and conversion remain separate outcomes requiring observations.
