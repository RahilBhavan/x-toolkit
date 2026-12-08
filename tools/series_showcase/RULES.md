# Series showcase: design rules

design-owner: rahil-design because these are Rahil's five public portfolio series on QSL 5.0.0 (decided 2026-11-12, after Rahil rejected the generated-apparatus cards as AI-looking).

**One sentence:** the frame is fixed per series, the form is chosen per episode, and the image *is* the evidence.

The frame is the colours, type, layout and voice. The form is a table, chart, timeline, quote or number. Machine-readable tokens live in [design/series.json](design/series.json). The code enforces every rule below that it can; the rest are editorial.

## 1. What every card must do

1. **Show the evidence, not a metaphor.** No generated machinery, coins or devices standing in for data. If the evidence is a document, quote it. If it's a test, show the results. If it's a model, chart its output.
2. **Lead with the stake, then the finding with the number.** Use one sentence of at most 72 characters that carries a digit. Slogan cadence ("X. Not Y.", "≠"), em dashes and stock phrases are rejected (`copy.py`).
3. **Keep one caveat, one sentence, in the footer.** The full method and limits go in the reply. Disclaimers are never the loudest text.
4. **Readable on a phone.** On the 1080 px canvas, essential text is ≥46 px (14 px in the feed) and supporting text is ≥38 px (11.5 px). Nothing shrinks to fit. Text wraps, or the card fails.
5. **Labels sit on the data.** Use direct labels, not legends; no "UPPER/LOWER" keys. Chart labels get a paper halo where lines cross them.
6. **Fixtures say so.** `is_fixture: true` replaces the source line with *Layout sample · not real data*.

## 2. The frames (fixed per series, each a different structure)

Every series has its own composition (`layouts.py`). You should be able to tell them apart from the shape alone, before reading a word.

| Series | QSL | Structure | Hero (the scroll-stopper) |
|---|---|---|---|
| Behind the Asset | Route | **clocks**: a navy board with two giant contrasting values joined by "vs", the headline under a rule, the mechanism on paper below | two clocks or amounts: `0h vs 48h` |
| Built for the Job | Correspondence | **sheet**: a record slip (series name and big Gloock number) beside the headline; the evidence sits in a bordered sheet with a tab label; an automatic tally (`1 write · 1 hold · 1 flag`) | the tally of what the tool did |
| Break the Model | Correspondence | **scoreboard**: the question in big type, then a giant score with the finding beside it, then the results table | the score: `1/3`, `92%` |
| Paper to Playground | Relay | **spine**: a full-height red column with a Dela Gothic episode number and the paper-vs-mine values stacked at its foot; the question, finding and chart sit to the right | `3.1` paper / `1.9` my rerun |
| Can You Run It? | Route | **verdict**: the reader's question, a full-width rust answer band (`Yes` + condition + finding), then the model chart | the answer: `Yes`, `No`, `Only if…` |

Each series keeps one accent colour. Status always has words (PASS, FAIL, WRITE, HOLD, FLAG), so colour never carries meaning alone.

## 2b. Engagement rules (content, not decoration)

Every card answers three things in order:
1. **The stake:** why a reader should care. That's the `hook`, a question or setup of at most 64 characters.
2. **The surprise:** the number that contradicts the default assumption. That's the `hero`: 1–2 values of at most 8 characters each.
3. **The proof:** the chosen form.

| Series | Formula | Example |
|---|---|---|
| Behind the Asset | "Same X. Two clocks." Contrast what people assume with what the mechanism does | "Moving it is instant; getting dollars out took 48 hours." |
| Built for the Job | "The tool refused/caught…" What it did *not* do is the story | "The tool refused to write 2 of them. Both refusals were right." |
| Break the Model | A yes/no question, then the score | "Did Q2 revenue rise?" → `1/3` |
| Paper to Playground | "The paper says A. I got B." | "Its headline effect shrank by 39%." |
| Can You Run It? | Ask the reader's decision, answer it with the threshold | "Raise the price from $10 to $12?" → "Yes, if 84 of 100 stay" |

**Traceable hero numbers:** every number in a hero must appear in the evidence or the copy, or be a computed summary such as per-model pass counts (`copy.py`). Big numbers can't be invented for effect.

## 2c. Colour: Poster (default since 2026-11-12, chosen by Rahil)

Rahil rejected the QSL palettes for these series ("the design and colouring is ass"). From the three candidate directions, he picked **Poster**: each series owns one saturated field colour, so it is recognisable in the feed before anyone reads it.

| Series | Field | Ink | Accent | Band |
|---|---|---|---|---|
| Behind the Asset | cobalt `#2440D8` | white | yellow `#FFD84D` | deep navy `#0E1B66` |
| Built for the Job | mint `#CFF5E3` | `#0B2B1E` | green `#0B6B47` | `#0B2B1E` |
| Break the Model | tomato `#FF5A45` | black | black (FAIL chips) | black |
| Paper to Playground | yellow `#FFD43B` | `#141414` | brick `#A11A0A` | black spine |
| Can You Run It? | lilac `#DCD0FF` | `#1B0E46` | violet `#5B21D6` | violet answer band |

- **Tokens:** they live in `design/series.json` → `themes.poster`, and `default_theme` is `poster`. `--theme qsl|signal|night` re-renders the older or alternative directions for comparison.
- **Contrast:** every text pair is ≥4.5:1, checked on every render.
- **Frame:** hairline rules (2 px), no drop shadows, no boxed chrome beyond status chips.

## 2d. Twitter rules (from reviewing the cards at 326 px feed width)

1. **The tweet sets up, the image answers.** The hook and dek live in the post text, not on the card. A post that repeats the card headline is rejected (`copy.py`). If no `post` is written, the default is hook + dek + "Data and method in the reply."
2. **Every card has a giant number** (196–210 px duo/score, 150 px answer, 112 px spine) that reads at thumbnail size. Spine values over 3 characters step down to 84 px instead of clipping.
3. **Small text is kept to a minimum:** kicker, axis ticks, source line and one caveat. No mono lead-ins on the card.
4. **Compact modes switch on automatically:** bar labels move beside the bars when rows are short, and timeline lane names move to the left with labels alternating above and below the line. Nothing shrinks; if it still doesn't fit, the render fails.
5. **Still unverified:** how the live X client crops 4:5 images, and dark-mode feed appearance (the cards carry their own background, so they don't depend on the feed colour).

## 2e. Hill-climb winners (2026-11-12)

Each series renders its judged winner by default (`series.<key>.variant` in design/series.json):
- **asset `b`:** no navy band, yellow second hero, navy footer bar.
- **fde:** the incumbent sheet.
- **test `r`:** muted PASS, "rose" inside FAIL, heavy stacked bars.
- **paper `r`:** vertical spine name, one spine stat, full-height slope, "stopped" marker.
- **play `a`:** one band statement, muted dashed scenario lines, threshold on the axis.

Chart forms for variants other than `base` live in `forms_v2.py`; the `base` variant uses the original forms. The record is in `exports/series-showcase/hill-climb/RESULT.md`. These are model-judge picks, not Rahil's approval.

New gate: chart text crossed by a data stroke fails the render.

## 2f. Expert-loop rules (2026-11-12)

An expert design loop (type, data and craft critics) added these as enforced rules:
1. **No repeated hero number.** A hero number may not reappear in the headline.
2. **Derived numbers are recomputed.** A derived hero must carry `from` arithmetic, which the lint recomputes.
3. **Accent means one thing.** The accent marks the same value in the hero and the chart.
4. **Line breaks.** Numbers stay attached to their units and to "of N" (non-breaking spaces). Headlines are balanced.
5. **Contrast.** Non-text marks need ≥3:1; text keeps ≥4.5:1.
6. **Caveat.** At most 44 characters, on one line.
7. **Refusals are emphasised.** In record sheets, HOLD is filled and WRITE is plain text.
8. **Durations and points.** A duration is labelled where it ends; point events have no connecting lines.

Producing a real episode and reaching "ready for Rahil" is covered in [RUNBOOK.md](RUNBOOK.md).

## 3. The forms (chosen per episode)

An episode lists typed **evidence blocks** (`evidence.py`) and the **point** it is making. `select.py` scores every block × form pair and records the winner, the alternatives and the rejections in `decision.json`.

| Evidence kind | Forms that can draw it | Feed capacity |
|---|---|---|
| `cases` | results_grid | ≤5 cases × ≤3 subjects |
| `record_change` | record_diff | ≤5 rows; unchanged `keep` rows are left out automatically, with a count |
| `timeline` | swimlane | ≤3 lanes, ≤7 events |
| `series` | line (≥3 points), slope (exactly 2) | ≤3 lines / ≤4 slopes |
| `values` | bars (3–6 items), stat (1–2 items) | two numbers are a sentence; over six is a table |
| `excerpt` | excerpt (highlighted verbatim) | ≤260 characters; highlights must appear verbatim |
| `stat` | stat | 1–2 numbers |

**Point → preferred forms:**
- verdict → grid, diff, bars
- sequence → swimlane, line
- threshold → line, bars, stat
- change → slope, line, diff
- compare → bars, slope, grid
- quote → excerpt
- single → stat

**Score:** point fit (+6/+4/+2 by rank) + series affinity (0–3) + `primary: true` (+2). Ties go to the series' affinity order. Overflowing capacity rejects the form with a reason; it never shrinks the type.

**Override:** `"form": {"form": "bars", "reason": "…"}`. It needs a written reason, and the selector's own choice stays on record.

## 4. Layout priority

The figure keeps its space. If the headline, dek and figure don't all fit, the dek moves to the post text, which is recorded as `dek_on_card: false`. If the figure still doesn't fit, the card fails. The author then cuts a row, splits the evidence into a second image or shortens the headline.

Editorial cuts the code can't make for you:
- In a results grid, keep one control row everyone passes; other all-pass rows go to the reply.
- Show the cases that separate the subjects.

## 5. Checks on every render (`manifest.json`)

| Check | What it verifies |
|---|---|
| Fonts | licensed fonts actually loaded |
| Fit | no overflow in the header, figure or footer |
| Type floor | every text node ≥ its floor |
| Labels | no chart labels overlapping or outside the plot; header text doesn't overlap |
| Headline | at most 3 lines |
| Contrast | all text colour pairs ≥4.5:1 |
| Page errors | none |
| Alt text | generated from the same data |

A 360 px feed composite is saved with each card.

**Not checked:**
- the real X client crop
- human five-second comprehension
- source truth

A passing render is a draft, not approval or publication.

## 6. Adding a form or a series

- **New form:** add a renderer in `forms_html.py` or `forms_svg.py`, add an `ACCEPTS` entry, a `CAPACITY` rule, a `POINTS` placement and an affinity per series, an `alt_text` branch, and a test.
- **New series:** add a `series.json` entry using a declared QSL variation. Keep one accent, put its affinities in order and write one voice line.

## 7. Use

```bash
# see which form the selector picks and why (no browser)
.venv/bin/python -m tools.series_showcase choose path/to/episode.json
# render card.png, feed-360.png, alt/post text, decision.json, manifest.json
/usr/bin/python3 scripts/workload_budget.py run --project series-showcase -- \
  .venv/bin/python -m tools.series_showcase render path/to/episode.json [--out DIR]
# tests (add SHOWCASE_RENDER=1 for the real browser render/retry/tamper test)
.venv/bin/python -m unittest tools.series_showcase.test_showcase -v
```

Sample episodes are in `samples/`, written by `samples/build_samples.py`. The paper and play values are computed by that script; everything else is layout sample data.
