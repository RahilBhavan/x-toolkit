> Retired visual-system reference. For new personal work, [QSL rules](qsl.md) and [the active DESIGN](../DESIGN.md) supersede this file. Retained for legacy reproduction; evidence, safety and release requirements remain in force.

# Approved font library

Rahil supplied four font screenshots on November 4, 2026 and asked: “Go through and record these fonts and update my system design.” These families extend the public system with optional heading roles. Archivo remains the default for display and exhibit text, IBM Plex Mono for figures, and IBM Plex Sans for long-form web text. His later [design-restraint request](restraint.md) excludes Instrument Serif from automatic selection: it stays recorded for reference and direct requests. Choose the other optional faces when their roles help the content; routine use within those roles needs no additional font approval.

## Families and roles

| Family | Available styles | Token and CSS class | Use |
| --- | --- | --- | --- |
| **Instrument Serif** | Regular 400; Italic 400 | `font.editorial` · `.type-editorial` | Recorded reference; avoid automatic selection. If directly requested, use for a short editorial heading or pull quote. |
| **Gloock** | Regular 400 | `font.editorial-strong` · `.type-editorial-strong` | A substantial serif headline for a feature, project story or cover. Use when the title needs more presence than Instrument Serif. |
| **Climate Crisis** | Regular 400; variable `YEAR` axis 1979–2050 | `font.expressive` · `.type-expressive` | A very short, expressive cover or campaign heading. Start at `YEAR=1979`, matching the supplied reference label. |
| **Dela Gothic One** | Regular 400 | `font.poster` · `.type-poster` | A short, bold poster title, section opener or project announcement. The heavy appearance is part of its regular design. |

These use recommendations are system decisions, not claims made by the font authors. The names, styles and licence information were checked against the primary Google Fonts metadata: [Instrument Serif](https://github.com/google/fonts/blob/main/ofl/instrumentserif/METADATA.pb), [Gloock](https://github.com/google/fonts/blob/main/ofl/gloock/METADATA.pb), [Climate Crisis](https://github.com/google/fonts/blob/main/ofl/climatecrisis/METADATA.pb) and [Dela Gothic One](https://github.com/google/fonts/blob/main/ofl/delagothicone/METADATA.pb). The downloaded revision and exact asset hashes are in [the font catalog](../assets/fonts/catalog.json).

## Composition and pairing

- Use **one optional heading family per page or composition**, paired with Archivo or Plex for supporting text. Use the existing display/headline size tokens and inspect the actual wrapping; a new family does not imply a new scale.
- Give the heading space, keep it to one or two lines and retain the charcoal, warm white and yellow palette. The screenshots supply font references; their purple, orange, balloon and landscape treatments are not new brand tokens or licensed image assets.
- Keep prose, controls, navigation, captions, sources, chart labels and numeric values in their established faces. Quantitative exhibits keep Archivo and Plex Mono throughout, including the title, masthead, callouts and stamp. This addition also leaves client, Orbit and separately governed series systems with their own type decisions.
- Use the actual **400** weight for all four additions. Do not request a synthetic bold or italic. Instrument Serif has a real italic file; the other three have no italic in this library. `.type-editorial.is-italic` selects the supplied italic.
- Climate Crisis's **1979 is an axis setting**, not a weight, a separate family or a claim about the publication date. Declare `font-variation-settings: 'YEAR' 1979` to reproduce that setting. Choose other years deliberately; do not animate an apparent measurement unless its meaning is explained.
- Recheck thin serif strokes, dense counters, line breaks and clipping at the final phone/feed size. Existing legibility floors and exact-artifact review still apply. An approved font is not an approved finished visual.

## Loading and export

The four family stacks are in [tokens.json](../assets/tokens.json). The existing renderer emits their `--font-*` CSS variables, while its default pages continue embedding only the core faces. Load [editorial-fonts.css](../assets/editorial-fonts.css) **after the token CSS** when a page uses one of these heading roles. That optional sheet registers the five local font files and supplies the classes above. It does not choose a heading size.

For example, after loading both stylesheets, a substantial editorial heading uses Gloock:

```html
<h1 class="type-editorial-strong">A question worth keeping</h1>
```

When moving a web page, copy the optional stylesheet and the `fonts/` paths it references, together with the relevant `OFL-*.txt` licence files. For standalone HTML, embed the selected font bytes and its complete licence; a link to this local bundle will not make an export portable. The existing exhibit renderer and review gate are not extended to these faces.

All four additions are distributed under the **SIL Open Font License 1.1**. Original font binaries and licence texts are stored in [assets/fonts](../assets/fonts/); authors, immutable download URLs and SHA-256 hashes are recorded in the catalog and [font provenance](../assets/fonts/SOURCES.md). The bundle is shared through the existing global Rahil Design skill links, so future agents can find the same choices.
