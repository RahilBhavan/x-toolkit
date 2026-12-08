> Retired visual-system reference. For new personal work, [QSL rules](qsl.md) and [the active DESIGN](../DESIGN.md) supersede this file. Retained for legacy reproduction; evidence, safety and release requirements remain in force.

# Input and export commands

## Exhibit renderer

`pd research render` in Proof Desk (`~/projects/proof-desk`, package `proofdesk/research/`) is the reference renderer for Rahil Bhavan Research exhibits. It builds every exhibit at every size and mode with one frame (`frame.py`), the type and colour constants (`theme.py`, which mirror the `exhibit` tokens and colour tokens here) and the eight forms (`forms_*.py`):

```bash
pd research render --out DIR [--only ID] [--sizes landscape,square,portrait] [--modes dark,light] [--motion]
```

It writes standalone HTML with embedded Archivo and Plex Mono, a PNG per size and mode, `layout.json` with the layout check (exit 1 when any card fails it), and with `--motion` a dark-mode MP4 reveal (30fps, 2.4 seconds, 4 seconds hold, captured frame by frame through `setT`). Everything it writes stays design review pending until a named reviewer passes the exact bytes. It needs `uv` and the pinned Playwright (`playwright==1.63.0`) and has no publishing capability. This hub's `scripts/render.py` is not a second exhibit renderer: it builds explainers, the website starter and the older phone cards, and loads the same fonts from `assets/fonts/`. Exhibit rules are in [formats](formats.md) and [design rules](design.md); the fonts and their licences are in `assets/fonts/`.

The hub renderer's brief contract below is unchanged.

Run from the project working directory. Resolve `SKILL_DIR` to this canonical bundle, including when invoked through a global symlink. It is `.agents/skills/rahil-design` in this checkout. No shell profile changes are needed.

HTML only, using Python's standard library:

```bash
python "$SKILL_DIR/scripts/render.py" brief.json --out exports/rahil-design
```

Images, using the optional pinned browser library:

```bash
uv run --with playwright==1.63.0 python "$SKILL_DIR/scripts/render.py" brief.json --out exports/rahil-design --images --preset landscape
```

Reel:

```bash
uv run --with playwright==1.63.0 python "$SKILL_DIR/scripts/render.py" brief.json --out exports/rahil-design --video --preset portrait --cards stable-card-id --hold 6
```

The renderer uses a local `chromium` executable when found. `--chromium /path/to/browser` overrides it. When using Playwright's downloaded browser instead, install it with `uv run --with playwright==1.63.0 playwright install chromium` and pass `--chromium ''`. Video also requires `ffmpeg` on PATH. A missing media dependency does not prevent HTML-only output. Do not install system packages or change the host browser configuration merely to render content; state the actual missing dependency.

Presets: landscape 1200×675, square 1080×1080, portrait 1080×1920 for the hub renderer's stacked reel scenes (exhibits use portrait 1080×1350 in the Proof Desk renderer; the scenes overflow at 1350). These are house export sizes, not current platform crop guarantees. `--motion none` makes a still clip; `--motion reveal` reveals diagram stages for two seconds then holds. `--hold` accepts 2–60 seconds. No audio/narration is generated. `--space bottom` or `--space right` reserves presenter space on portrait; check the actual fit and use shorter scenes if needed.

`--cards` selects exact stable IDs; all cards are selected by default. Unknown or duplicate selections fail. No caption matching or inferred selection. The shorter `export_title` and `export_body` are explicit editorial versions, not automatic truncation.

The command prints the exact output directory. Each artifact ID contains immutable revision directories derived from content, system files and export options. Generated files include `artefact.html`, `index.html`, `posts.md`, `alt-text.md`, `brief.json`, `script.json`, `scenes/`, font license, and `manifest.json`. Optional exports add `images/` and `reel/` with actual decoded first/middle/final frames. A complete manifest's file hashes must still match before reuse. Incomplete exports can be rerun; a dead local-process lock can be recovered. Do not manually change generated HTML then expect a retry to preserve that change: edit the brief or system instead.

## Brief contract

For the small, directly labelled X comparisons, `scripts/social_table.py` provides the shared card HTML.
The current weekly producer renders that HTML and runs both Present Data's inspector JS and
`social_table_checks.CHECK_JS` after font loading. The latter additionally checks highlighted backgrounds against
neighbouring text and each figure child's padded bounds. Font/canvas settings are part of the owning design rules;
run the actual 360px and 390px feed checks before recording any export as inspected. No clipping, font shrinking or
line clamping is an acceptable fit repair.

Use [examples/learning-notes.json](../examples/learning-notes.json) as a working example. It covers the supported diagrams. Required top-level fields:

```json
{
  "schema_version": 1,
  "id": "unique-artifact-id",
  "title": "The reader's question",
  "summary": "The useful point and context.",
  "status": "draft",
  "voice_status": "illustrative",
  "sources": [],
  "posts": ["An optional plain-text draft."],
  "cards": [{
    "id": "stable-card-id",
    "kind": "question",
    "title": "What needs explaining?",
    "body": "The full explanation.",
    "export_title": "Short image title",
    "export_body": "Optional shorter image copy.",
    "diagram": {"type": "none"},
    "caption": "Context, assumptions or a caveat.",
    "alt": "The essential takeaway or visual relationship.",
    "sources": []
  }]
}
```

IDs: lowercase letter first, then lowercase letters/digits/hyphens, maximum 64 characters. `kind`: note, project, question, correction. `status`: draft, reviewed, approved. Illustrative content must be draft. `voice_status: agent` identifies agent-written wording grounded in supplied evidence; it is not an authentic user writing sample or publication approval. `voice_status: user` means the content was supplied/confirmed by the user; it is not a statement of truth or permission to publish. Do not set it to user merely because an agent wrote plausible first-person copy.

Sources are objects with `title`, public HTTP(S) `url`, and optional `observed_at`. Dates/definitions should remain in the content where they matter. Raw private paths and source histories stay in private context. Global sources appear on the explainer; card sources also accompany that card, including readable source titles on exported scenes. Long source titles may need a shorter accurate title or fewer sources in the image, with the full references on the page.

Optional card fields: `question`, `series`, `code`, `say`. `say` drafts a presenter beat; it does not synthesize speech. `diagram` types:

- `none`: text-only card, caption retained.
- `flow`: two to four `nodes` and one `labels` entry per connection. Label direction precisely; diagrams do not imply timing unless that is the intended relation.
- `ratio`: `before` and `after`, each with nonnegative `assets` and positive `shares`; `unit` names the asset unit. Ratio values are calculated rather than independently invented.
- `comparison`: `left` and `right`, each with `title` and one to three `lines`.
- `bars`: `unit`, `basis`, and two to six `values` entries containing `label` and nonnegative finite `value`. State hypothetical/modeled/observed basis in the caption. Zero-based quantitative scale; negative series need a deliberately designed extension rather than misuse of this component.

Inputs are plain text and data. HTML is escaped. Custom SVG/JavaScript is not accepted through the brief. Deliberate custom components belong in the trusted bundle or actual website implementation.

## Component guide

```bash
python "$SKILL_DIR/scripts/render.py" "$SKILL_DIR/examples/learning-notes.json" --guide "$SKILL_DIR/assets/style-guide.html"
```

Rebuild this guide after approved component/token changes. It is an output excluded from the system fingerprint. Token JSON uses semantic groups and `$type`/`$value` containers; its hex color values are a local convention, not a claim of complete DTCG-format validation.


## Compatible project cases

Schema version remains 1; existing week-brief.json inputs require no edits. A project card can add `case` with five required plain-text fields (`problem`, `decision`, `artifact`, `verification`, `next_test`) and two explicit enums: `project_status` is `proposed`, `prototype`, `implemented` or `unknown`; `evidence_status` is `not-run`, `partial` or `checked`. “Implemented” and “checked” are always shown as within stated scope, never shipped, certified or universally verified. Put actual check scope and limits in `verification`. Missing case data is shown as unrecorded, not inferred from review approval.

Optional card `voice_status` uses the same `illustrative`/`agent`/`user` meanings as the brief. Illustrative cards require a draft brief and retain their label on website, explainer and exported scenes. The whole brief and per-card fields are retained in immutable brief.json. Case fields enrich the reading pages; social scenes continue to use existing body/export_body, caption and diagram fields. Use explicit shorter image copy rather than forcing a full project case into one feed image.

Re-render this week's unchanged brief:

```bash
python .agents/skills/rahil-design/scripts/render.py exports/recruiting-redesign-20261012/week-brief.json --out exports/design-refinement-20261012/public-system/week
uv run --with playwright==1.63.0 python .agents/skills/rahil-design/scripts/render.py exports/recruiting-redesign-20261012/week-brief.json --out exports/design-refinement-20261012/public-system/week --images --preset square
```

New system hashes create new revisions; previous 3.0 exports stay untouched. Generate final outputs after system/reference edits are finished, since reference files participate in the fingerprint.
