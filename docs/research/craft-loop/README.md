# Craft research loop

Run with the `craft-research-loop` skill. State lives in `ledger/`, read and written through `ledger.py` (sources and candidate rules with status,
evidence and verification); each round has a dated folder.

## Status after Oct 27, 2026 (rounds 1 to 3)

- Round 1 (`2026-10-27/`): five researchers (books and perception research, practitioner newsletters, X presence,
  creative coding, automated QA) and an Opus red-team. 14 rules adopted into present-data, tufte-graphics,
  rahil-design and x-growth references; 14 rejected; 38 duplicates of existing rules.
- Round 2 (`2026-10-27-r2/`): verification. 10 of 11 papers read in full; several round-1 sentences were reworded,
  one clause removed (Ajani "agenda-pushing") and two attributions corrected (Correll vs Yang; swyx vs Rahil's own
  procedure). No new rules adopted, so the loop stopped (stop rule: fewer than 3 adoptions).
- Round 3 (`2026-10-27-r3/`): Healy (ch. 1 and 8), Datawrapper colour and text, X alt-text help, branded social
  charts (Economist, Chartr, Visual Capitalist) and a direct re-read of sources first seen through a summariser.
  8 rules adopted into dataviz, present-data, tufte-graphics and x-growth references (palette structure, ordered
  ramps, gaps between touching fills, pie test, "Others" segment, dual-axis review test, non-zero line headroom,
  alt-text limits); 5 rejected; 32 duplicates; 12 rows corrected (Leo dated 2019, N14, N16, N19, C4, X-R12, CALVI
  30.0% and Rückert F1 framing) and 7 caught up to adopted because the code exists. Four rahil-design edits, five
  hooks and seven decisions wait in `2026-10-27-r3/synthesis.md`. The round cap (3 per sitting) stopped the loop.
  Franconeri 2021 is still unread beyond the APS summary.
- Round 4 (`2026-11-01/`, new sitting): papers (Kim 2021, Hullman 2019, Heer and Agrawala 2006, Xiong, Lundgard
  2022 read in full; Franconeri 2021 still closed), alt/source QA against the Oct 26 week's 26 Post Coach
  rejections, and X code after the pin (weights unchanged). 9 adopted (5 alt/uncertainty rules into cards-and-pages
  and x-post-production rubric, 4 dated unpinned notes into x-growth ranking-signals), 16 duplicate, 7 rejected,
  14 candidates. Stop rule not triggered (9 adopted, round 1 of the sitting), but discovery should pause for
  builds K1 (stale package), C1 (alt/card parity) and C2 (one-line footer) and six decisions in its synthesis.
- Open: 48 candidate rows in the ledger and the decision lists in `2026-10-27/synthesis.md`,
  `2026-10-27-r3/synthesis.md` and `2026-11-01/synthesis.md`.

## Next round should

Verify builds K1, C1 and C2 against the 26 receipt fixtures listed in `2026-11-01/synthesis.md`, after Rahil
decides the footer shape and the `source_doc` field; get Franconeri 2021 through the UMich login. No wider
discovery until then: practitioner sources now mostly duplicate existing rules.
The ledger is kept in chunks under 18 KB by `ledger.py`; reports over 20 KB are split into `-2.md` parts.
