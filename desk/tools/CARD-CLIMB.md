# X Desk design improvement loop

Run this loop for one change in color, chart form, or hierarchy. Start from the current lane renderer and choose fixtures for every affected form, including a small mark, a dated qualifier and a long label where relevant. The bank facts and date windows stay fixed during a comparison.

1. Write one hypothesis and the failure it addresses. Use up to two candidate modules that accept the same saved specs.
2. Render the live control and candidates through Firefox. For example, after adding a local candidate module:

   ```sh
   ~/.t3/projects/main/.venv/bin/python tools/card_climb.py rwa-008 \
     --candidate isotype_cobalt --out ~/scratch/x-series/isotype-check
   ```

   The output contains 310 px light, dark and grayscale boards, paired checks and exact PNG hashes. A failing card remains visible on the board and makes the command exit unsuccessfully.
3. Apply the contrast, geometry and number checks in [the rulebook](../cards/RULES.md). Inspect the exact boards with the same five council criteria: identity, feed legibility, mark discrimination, editorial hierarchy and rotation fit. Give each criterion 0–2. Record concrete failures even when a variant has a higher total.
4. Repair demonstrated issues in one bounded pass, use a new output directory, and repeat the checks. When Rahil asks for a council, send each reviewer the same sealed board and collect independent decisions before adjudicating.
5. Verify the selected card through its normal lane command and check existing references with `tools/refcheck.sh`. Adopt an exact render after Rahil approves it. Keep the previous evidence and the reason for promotion.

The tool runs on demand. Its candidate modules and output directory are local, and it writes no posting schedule.
