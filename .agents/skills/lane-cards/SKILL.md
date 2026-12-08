---
name: lane-cards
description: Make, improve or extend the X desk's data cards for @Bhavanzim in the three liked systems (Du Bois, Isotype, Munich-72), with the chart rules from the visualization books, a restrained professional tone (typeset annotation, no hand layer), feed-mock judging and a hill climb with critics. Use for "make a card for a bank ID", "new design for the cards", "improve the charts", "hill climb the cards", a new lane or take, or when cards "look like AI" or "wouldn't stop anyone". Drafts only; never posts.
---

# Lane cards

Rahil's X desk (`~/projects/x-series/desk`) renders one image card per "made" post: `desk.py card <bank-id>`.
This skill makes, extends and improves those cards the way the Nov 24-25, 2026 climb did. That climb went through
Proofline, lane designs, NASA-manual systems and Du Bois/Isotype/Munich. Rahil rejected everything until the
Du Bois/Isotype/Munich round, then said "I really like these designs".
On Dec 1, 2026 Rahil approved a professional-tone pass ("not a full redesign, just a more professional
tone"): the hand layer is retired, Du Bois uses straight bars for magnitude claims, and wording is neutral. The
approval record is `desk/cards/reference/approved-v10/`; `approved-v8/` is the earlier one.

Authority: `desk/cards/RULES.md` holds the use case, chart rules with ids, colour, annotation and tone, and the mechanical
rules. Read it first. Every card must pass it. rahil-design keeps voice, provenance and the review gate: a
rendered card is a draft. Design review stays pending until Rahil approves the exact PNG. Nothing here posts.

## The systems (keep their DNA; improve, don't restart)
Rahil approved the 18 v8 cards on Nov 26, 2026 (`desk/cards/reference/approved-v8/`) and asked to **rotate all three**.
Modules live in `desk/xdesk/designs/` and are named `dubois2`, `isotype2` and `munich2`. Each renders every lane via `ctx['lane']`.
- **Rotation:** with `desk.py card <id>` (style `lane`), `card_page.system_for` picks the system from the post's place
  among the made posts in `made.json`, so consecutive made posts never share a system. A spec can pin one with
  `"system"`. Inside a system, colour also rotates by bank number.
- **Data, not layout:** each card's data lives at the top level of `desk/cards/<id>.json`: `rows` (subject =
  `highlight`, optional `prior`), `series` (`{start, end, counts}`), `rest_share`, `claim`, `headline`, `post`,
  `source` and `derived`. A system key holds only `kind`, words and named choices. The forms compute every size and
  position. The one informative note per card still uses the old key name `hand`, but renders as upright typeset
  text with a straight leader; each form reads it differently:
  - Du Bois `budget`: `{"text": "Half", "at": "half"}` (the 50% rule); Du Bois `strip`: `{"at": "end"}` (prints the
    series end date, or `text`; dropped if the card is over the word budget).
  - Isotype `shares`: `{"text": "led 30 days ago", "at": "prior_leader"}`; placed beside the earlier leader's label,
    else by the grid; if no position fits, the render fails as unsupported (shorten the note).
  - Munich `stack`: `{"text": "{gain} pts in 30 days"}`, anchored to the prior tick (`at` is ignored).
  - Any other `hand` key renders nothing (the old decoration-only marks).
- **Claims and forms** (`CLAIMS` in `card_page.py`; `FORMS`, `fits` and `draft` in each module):

| claim | Du Bois | Isotype | Munich |
| --- | --- | --- | --- |
| multiple (A is k x B) | pair | towers | bars |
| growth (then vs now) | rise | stack | step |
| rank | ledger | stairs | towers |
| lead_change (shares with priors) | flip | shares | stack |
| shares (one subject, several measures) | budget | levels | whole |
| days (daily series) | strip | spikes | days |

- **Du Bois** (W.E.B. Du Bois's 1900 Paris charts):
  - Ground: warm cream paper #E3D3B8, ink #17120E.
  - Colours: crimson #D41F3A, gold #F2B320, royal blue #2443B0, green #2E7D46, pink #F4A3B4, brown #6B4226.
  - Type: condensed capitals.
  - Forms: thick flat bars and one distinctive but exact form per card: straight bars from one zero for a multiple
    (`pair`) or a then-vs-now gain (`rise`), ranked straight bars from one zero rule (`ledger`), a square of columns, ribbons that cross
    for a lead change, or a bent day strip. Never curl or bend a bar that carries a magnitude claim; `spiral`,
    `crook` and `fan` (retired Dec 2, 2026 at Rahil's request) stay only so old specs render.
  - Text in colour needs darker text tints to reach 4.5:1.
  - Scans: `~/scratch/x-series/refs/dubois/` (Library of Congress, public domain).
- **Isotype** (Neurath/Arntz):
  - Ground: full flat colour fields, two per lane.
  - Palette: vermilion #E5432A, saffron #F2A900, ultramarine #2B44C8, sky #79BEEA, green #1C9A5B, pink #F59BBE,
    cream #F7EEDB, ink #17140F.
  - Type: Jost.
  - Forms: one symbol equals a declared, derivable unit, printed once. Cut symbols keep their outline, with the fill
    stopping at the value. The arrangement must make one shape, never rows.
- **Munich-72** (Otl Aicher):
  - Palette: off-white #F5F2EA, silver #BFC4C8, sky #5AAEE6, blue #1F55A6, navy #16275C, green #2E9E52,
    orange #F08C1E, violet #6E4FA6. No red, no black.
  - Type: Archivo at 62% width.
  - Layout: poster scale, one huge number and one geometric data shape.
  - Rotation: lane home hue (bitcoin orange, tokenization sky, AI green); post number mod 4 picks the field.

Colour rotates within a system so consecutive posts differ. A lane owns a hue family. The card field must reach
1.4:1 against both black and white, and text 4.5:1 on its ground.

## Order of work (a new card)
1. **Take first.** Every number on the card must be in the bank take (`desk/bank/<lane>.md`) or a `derived` entry.
   - A formula must use at least one take number (plus 100 and 1000).
   - A scale unit is declared as `{"show": "$0.25B", "unit": true}`, and must be 0, or 1, 2, 2.5 or 5 x 10^k.
   - A rank is declared as `{"show": "3", "rank": true}`.
   - The check reads the *rendered* card, so numbers a form computes (a multiple, rank numerals) need support too.
   - Magnitudes count: `$2M` in the take does not support `$2B`, and `10` does not support `10%`. Unit and rank labels
     count on the card only, never as claims in the post. Each row's `value` must match its `display` up to a power of ten.
   - If a card needs a number the take lacks, re-read the source and add it to the take with `status: check`.
     Save a receipt in `desk/out/factcheck/<date>-<id>.json`. A separate agent's fact check restores `ready`
     (the desk's Refill rule in `desk/AGENTS.md`). Never invent a number.
   - Lesson: a then-vs-now mark on one row implies an overtake, so draw priors on every row or on none.
2. **Spec the data:** write `cards/<id>.json` with `bank`, `claim` (K1: the one comparison), `headline` (K2: the
   finding), `rows`, any `series`, `post` (it sets up; the card answers; it must not repeat the headline) and `source`.
3. **Pick and draft:** run `python3 tools/cardpick.py <id> --write`.
   - It infers or uses the claim, takes the rotation's system and chooses the first form whose `fits` accepts the
     data. If none fits, it falls to the next system and pins it.
   - It writes a words-only draft and declares any scale unit and ranks it uses.
   - Draft the other two systems too (`--system <name> --write`), so a pin or rotation change still renders.
   - `--write` never overwrites an existing system key (the output says `(key exists)`): the printed form is the
     current preference, but the saved `kind` still renders. When updating an older card, compare the saved `kind`
     with the printed one; if it is `spiral` or `crook`, migrate deliberately with `--force` (or edit `kind` by
     hand) and carry over any hand-edited words before rendering.
4. **Render:** `cd ~/projects/x-series/desk && ~/.t3/projects/main/.venv/bin/python desk.py card <id>` renders the
   rotation; `--style d:<module>` renders a specific system. Renders use Firefox, because box Chromium has no
   animation frames. The checks are:
   - numbers;
   - at most 20 words;
   - text at least 34 px;
   - safe area;
   - text collisions;
   - fonts;
   - every data mark measured (Lie factor 1);
   - no shape over text, and at least 3:1 contrast under every glyph.

   Never bypass a check: no data or words as SVG text, and no meta or overlap markers on real content.
5. **Edit the words (neutral and exact: amounts and windows, not verdicts; no "about" when the precise figure
   fits), then judge in the feed, not at full size:** `/usr/bin/python3 tools/feedmock.py <png> <out> [--light]`. Ask: at
   310 px in a dark crypto feed, would I stop? If not, change the idea, not the details.
6. **Hand to Rahil.** A rendered card is a draft, and design review stays pending.

## Changing a system
- Tag every new data mark (`data-m`, `data-q`, `data-v`, `data-enc`: w, h, len or area). Add the claim to `FORMS`,
  then update `fits` and `draft`. A form raises `ValueError('unsupported: ...')` for data outside its `needs`.
- Stress it: `/usr/bin/python3 ~/.t3/projects/main/scripts/workload_budget.py run --project x-series -- /usr/bin/python3 tools/cardfit.py <module> <ids> --n 4`,
  and again with `--long`. Look at the variant PNGs; a card can pass every check and still look broken.
- Regression: `tools/refcheck.sh` must report all reference cards unchanged. A deliberate change needs Rahil's look,
  then `tools/refcheck.sh --update`.
- Run `/usr/bin/python3 -m unittest discover -s tests` in `desk/`.

## Hill climb (when asked to improve or explore)

To run a repeatable control-versus-candidate round, use `~/projects/x-series/desk/tools/card_climb.py` with the desk’s normal Python environment. The companion `tools/CARD-CLIMB.md` describes the local run, evidence, and review steps.

For chart and color refinement inside the three approved systems, start with the Overview and breakdown and Colour sections of the X Desk rulebook. Freeze representative graphs and show the current render next to two complete palette pairings per fixture. Check measured marks and text before and after recoloring, then compare at 310 px in light, dark, and grayscale. Review new hues as optional palette pairings for existing systems. Use the council workflow for an explicitly requested cross-provider review, with the same sealed board, contrast receipt, scoring rubric and adoption rule for each seat. Run one shared refinement on demonstrated defects and confirm the changed renders before recommending a pairing. Keep the original rotation and references available until Rahil reviews the exact candidate.

Use this protocol, as on Nov 24-25:
- **Briefs.** Write one brief in `~/scratch/x-series/<round>/BRIEF.md` naming the use case, references, rules,
  mechanics and the known weak spots per system.
- **Designers.** Run one Opus designer per system (design step, so Opus is justified) and at most 6 subagents.
  Each copies its module to a new number and edits only that file plus its own spec key, read-modify-write just
  before each render. At most 6 render rounds.
- **Critics.** Run two Opus critics, information design (book rule ids, data, measured proportions) and art/feed
  (stopping power, Albers colour, professional tone, no AI look). Have them give a verdict per card, new or old, and flag
  any BLOCKER. A haiku `cold-reader` is optional.
- **Refinement.** Send one batched refinement to the same designers (SendMessage keeps their context). Then run one
  confirmation. Stop at that limit and report the open list honestly.
- **Judge.** Critics judge craft and integrity; only Rahil judges whether he would stop. Show him the sheet and
  feed mocks, and never pass reviews for him.

## Cement
- The rotation lives in `SYSTEMS` in `desk/xdesk/card_page.py`. A new winning version replaces its predecessor there,
  and its six reference specs must pass `tests/test_cards.py`.
- Re-render, run the tests and `tools/refcheck.sh`, and record the round in `desk/out/cards/climb-v6-record.md` (box-local: `out/` is not tracked).
- Commit on a branch in `~/projects/x-series`. Push or open a PR only when Rahil asks.

## Fonts (bundled, OFL, in `desk/xdesk/fonts/`, SOURCES.md)
Archivo (wdth axis), Sofia Sans Extra Condensed, Jost, Inter, Gloock, Instrument Serif/Sans, Newsreader, Zilla Slab,
Martian Mono, Climate Crisis, Dela Gothic One, Hanken Grotesk, IBM Plex, Shantell Sans and Caveat. Shantell
and Caveat are bundled for history only: the hand layer is retired (Dec 1, 2026), so no current card uses them.

## References
- Rules: `desk/cards/RULES.md`.
- Books behind the rules:
  - Tufte, *The Visual Display of Quantitative Information*.
  - Cleveland, *The Elements of Graphing Data*.
  - Bertin, *Semiology of Graphics*.
  - Few, *Show Me the Numbers*.
  - Wong, *The Wall Street Journal Guide to Information Graphics*.
  - Cairo, *The Functional Art* and *How Charts Lie*.
  - Knaflic, *Storytelling with Data*.
  - Schwabish, *Better Data Visualizations*.
  - Wilke, *Fundamentals of Data Visualization*.
  - Munzner, *Visualization Analysis and Design*.
  - *W.E.B. Du Bois's Data Portraits* (2018).
  - Isotype and Bayer's *World Geo-Graphic Atlas* (1953).
  - The NASA (1976), NYCTA (1970) and EPA (1977) standards manuals.
  - Albers, *Interaction of Color*.
  - *Dear Data* and Lupi's Data Humanism.
- The climb history and scores are in `desk/out/cards/climb-v6-record.md`, on the box only (untracked). The NASA manual analysis is in
  `~/scratch/x-series/nasa/BRIEF.md`; it was rejected as cold.
