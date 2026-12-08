# Personal X visual routing

**Lane posts (Rahil, Nov 30, 2026): use only the three lane designs.** Bitcoin, tokenization and AI engineering desk
posts and their posters use Du Bois, Isotype or Munich-72 (`lane-cards` skill; `~/projects/x-series/desk/desk.py card`;
for upcoming posts, Review Panel `posters.py`). The Poster frames below are retired for them. A post those designs
cannot draw goes out as text. The rest of this page applies only to the five registered series and their
video work.

Read this before rendering. Rahil's November 27 correction makes the current
Twitter design the default for Build Notes as well as the five X series.
The selected direction is the evidence-first Poster theme. See
[design rules](../../../../tools/series_showcase/RULES.md) and
[renderer runbook](../../../../tools/series_showcase/RUNBOOK.md).

| Evidence | Poster frame | Key |
| --- | --- | --- |
| Asset or settlement sequence | Behind the Asset, clocks | asset |
| Filing, tool action or source excerpt | Built for the Job, record sheet | fde |
| Acceptance test or benchmark comparison | Break the Model, scoreboard | test |
| Paper result or reproduction | Paper to Playground, spine | paper |
| Decision, condition or threshold | Can You Run It?, verdict band | play |

A registered series keeps its own frame. Build Notes is an editorial label:
choose the frame by the evidence, document the reason, and keep the label in
copy. For Filing Claim Check use the mint record sheet with the exact filing
passage. The deliberate test goes in the caveat. Keep claims and publication
requirements tied to their actual series or project.

Run `python .agents/skills/x-post-production/scripts/check_x_design.py <route.json>`
before rendering. Record a nonempty `series` (one of the five keys or
`build-notes`), `frame` (one of the five keys), `renderer`
(`tools/series_showcase`), and `theme` (`poster`). Build Notes also needs
`reason`. A new or unmatched visual needs an explicit current user choice
before production. Follow that choice in the brief and cite its source.

For motion, use the selected frame for the opening thumbnail and evidence
frames. Produce the card first, then animate the evidence or present the
actual run in that same design. Keep labels and sources readable without
audio. When revising, keep the old export as superseded and verify the new
card/video, exact copy, and both phone widths. A card or clip from a generic
portfolio or motion preset does not satisfy the series route. Proofline
continues to govern the approved portfolio/research scope. Historical QSL
renderer internals are not a palette or a separate design authorization.

Add `design_route` to the visual post manifest. For these routes use
`identity.version: "X Poster"` and the SHA-256 of the renderer's
`design/series.json` as `identity.tokens_sha256`. Check the route against the
actual render manifest via `design_route.render_manifest`, a packet-local path
to a declared visual source. Include the renderer’s exact card as media, or
as a visual source for video, and inspect the exact export. Neither the route
checker nor the renderer approves publication.
