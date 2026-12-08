#!/usr/bin/env bash
# Render every card spec in one or more styles, make dark and light feed mocks, and build comparison sheets.
# usage: tools/cardsheet.sh OUTDIR style [style...]      e.g. tools/cardsheet.sh ~/scratch/x-series/try d:dubois2 d:munich2
# Writes OUTDIR/<style>/<id>.png, feed-<id>.png, feedL-<id>.png, OUTDIR/sheet.png (one row per style) and
# OUTDIR/feed.png (first card of each style in the dark feed). Heavy batches: wrap in workload_budget.py run.
set -euo pipefail
cd "$(dirname "$0")/.."
out=$1; shift
py=${CARD_PY:-/home/rahil/.t3/projects/main/.venv/bin/python}
ids=$(ls cards/*.json | xargs -n1 basename | sed 's/\.json$//' | tr '\n' ' ')
rows=(); feeds=()
for st in "$@"; do
  d="$out/${st#d:}"; mkdir -p "$d"
  "$py" desk.py card $ids --style "$st" --out "$d"
  for id in $ids; do
    /usr/bin/python3 tools/feedmock.py "$d/$id.png" "$d/feed-$id.png"
    /usr/bin/python3 tools/feedmock.py "$d/$id.png" "$d/feedL-$id.png" --light
  done
  magick $(for id in $ids; do echo "$d/$id.png"; done) -resize 400x +append "$d/row.png"
  rows+=("$d/row.png"); feeds+=("$d/feed-${ids%% *}.png")
done
magick "${rows[@]}" -background '#222' -splice 0x16 -append "$out/sheet.png"
magick "${feeds[@]}" +append "$out/feed.png"
echo "$out/sheet.png"
