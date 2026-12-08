# The figure brief

One JSON file per figure, kept next to the post or document it belongs to (outside Git for private or unpublished
work, for example `exports/content-studio/outbox/<post>/briefs/`). Fill it honestly: a field claims a check you did.

| Field | Type | Meaning |
|---|---|---|
| `id`, `set`, `template` | str | Figures in one `set` (a week of posts, a deck) must share `template` |
| `reader`, `decision` | str | Who reads it, what they should believe or do |
| `point` | str | The one sentence with a number or a quantifier (every, all, none, only N) |
| `comparison` | str | Compared with what |
| `title`, `subtitle`, `caption` | str | Exactly as on the figure |
| `form` | str | sentence, table, bar, line, step, dot, scatter, stacked-bar, waterfall, pie, area, histogram, small-multiples, before-after, map |
| `values_count`, `shape_reason` | num, str | Distinct values shown; for 4 to 20, why the shape (not a table) is the point |
| `encodings` | list | `{mark, baseline, axis_min, axis_min_labeled, scale, scale_labeled, series}` |
| `accents` | num | Distinct highlight cues (accent color, bold emphasis, a size jump). Not the number of marks |
| `accent_meaning` | str | `title-value`: the accent marks the value the title names, on every figure in the set |
| `estimates` | obj | `{present, labeled, treatment}`; treatment is dashed, open, band, lighter, hatched or range |
| `illustration`, `illustration_labeled` | bool | Toy numbers carry "Illustration" on the figure |
| `compare_with`, `scale_id` | list, str | Figures a reader compares must share `scale_id` |
| `sources` | list | `{title, url, as_of}`; `as_of` is ISO (`2026-10-17` or `2026-10-17T16:37Z`) |
| `alt` | str | The point and the values |
| `sizes_checked` | list | Each export viewed, as `1080x1080` |
| `feed_width_viewed` | bool | Viewed shrunk to about 400 px wide |
| `min_label_px`, `point_px` | num | Rendered px on the smallest export: font size x rendered width / viewBox width. Prefer `inspect_render.py --brief`, which measures them |
| `contrast_min` | num | Lowest text contrast ratio on the figure (measured by the inspector) |
| `measured_by` | str | `inspect_render` when the inspector wrote the size and contrast fields |
| `five_second_test` | obj | `{by: "agent" or a reader, date, said, result}`; see reader-test.md |
| `attached_in` | obj | `{post, image}`: the post file and the image filename it should name |
| `verdict_allow` | list | `{word, reason}` for a flagged word that is a fact here (for example "sell" in "sell orders") |
| `warn_reasons` | obj | `{"text in the warning": "why it's acceptable"}`; shown as `WARN*` |

Booleans are JSON `true`/`false` and numbers are JSON numbers; strings like `"false"` or `"0"` are rejected as
malformed.
