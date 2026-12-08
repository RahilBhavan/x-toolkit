# Output contract

Each pillar agent writes to `exports/strategy-treasury-posts-2026-10-29/pillars/<pillar>/`:

- `sources.json`: a list of `{"id": "S-<pillar>-01", "title", "url", "publisher", "as_of", "retrieved": "2026-10-29", "kind": "8-K|10-Q|10-K|424B|deck|release|webpage", "notes"}`.
- `posts.json`: a list of posts in the shape below.
- `notes.md`: what was searched, what failed to load, open questions and anything the fact checker should look at first.

```json
{
  "id": "T-HOLD-001",
  "pillar": "holdings",
  "format": "text | card | thread",
  "copy": ["post 1 text", "post 2 text for threads only"],
  "card": {"title": ["line 1", "line 2"], "layout": "pairs|steps|figure", "pairs": [["A", "detail"]], "steps": ["..."], "figure": [{"label": "BTC held", "value": "640,808", "unit": "BTC"}], "footer": ["qualifier", "Source: ..."]},
  "claims": [{"text": "the sentence or number used", "value": "640,808", "unit": "BTC", "as_of": "2026-10-26", "source_id": "S-holdings-01", "source_quote": "exact words from the source"}],
  "qualifiers": ["Company-defined KPI", "..."],
  "refresh_before_posting": true,
  "status": "draft"
}
```

`card` is omitted for `text` and `thread` posts. Every digit-bearing token in `copy` or `card` must appear in some claim's `value` or `text`. Dates written in words ("October 26") must match a claim's `as_of` or `text`. The value above is a format example, not a fact.

## Source-bound infographic analyses

A calculated multi-filing result uses claim type `source-bound-analysis`: `text` contains current copy, source reply and alt; `as_of`, `input_source_ids`, `derivation`, `fact_ledger` (same hashed field bindings as its figure), and `source_evidence` (each source ID, archived path, hash and locator) are required. It has no single `source_id` or `source_quote` pretending the issuer stated the calculation. A direct supporting statement can live in `reported_evidence` with its actual source ID and exact quote. Infographic `audit.py` additionally checks current text/spec/source agreement and archived bytes. The general post checker alone is not this provenance audit. Original reported claims retain the existing quoted-source format.

## Image posts (themes)

`format: "image"` attaches a checked infographic export instead of a hand-built card:

```json
"media": {"card_id": "C01", "round": "<package>/rounds/vN (frozen)", "theme": "orangeout",
          "options": {"whiteout": "img/whiteout/C01.png", "blackout": "img/blackout/C01.png", "orangeout": "img/orangeout/C01.png"},
          "alt": "same alt as the infographic post", "variants_report": "variants.json"}
```

`theme` is the suggested default. `options` gives the same card in every theme, so the account can vary its feed without a new fact check. Paths are relative to the posts file. `check_posts.py` requires each option to exist and, when `variants_report` is given, to have passed `scripts/infographics/variants.py`. The alt counts as post text: its numbers need claims, and it may not contain banned words, even in a negation. Copy, reply, alt and claims come from the frozen infographic round unchanged.
