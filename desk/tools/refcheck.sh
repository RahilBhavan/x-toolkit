#!/usr/bin/env bash
# Render the reference cards and compare them pixel for pixel with cards/reference/<system>/ (the baseline).
# usage: tools/refcheck.sh [OUTDIR]        exit 1 if any card changed; writes OUTDIR/<system>/diff-<id>.png
#        tools/refcheck.sh --update        replace the baseline with fresh renders (only after Rahil approves the change)
# cards/reference/approved-v8/ holds the 18 cards Rahil approved on Nov 26, 2026; the baseline differs from them only
# by computed-layout shifts of a few pixels (see cards/reference/README.md). Rendering is deterministic on the box.
set -euo pipefail
cd "$(dirname "$0")/.."
py=${CARD_PY:-/home/rahil/.t3/projects/main/.venv/bin/python}
update=0; out=${1:-$HOME/scratch/x-series/refcheck}
[ "${1:-}" = --update ] && { update=1; out=$HOME/scratch/x-series/refcheck; }
bad=0
for d in cards/reference/*/; do
  st=$(basename "$d"); [ "$st" = approved-v8 ] && continue
  ids=$(ls "$d"*.png | xargs -n1 basename | sed 's/\.png$//' | tr '\n' ' ')
  mkdir -p "$out/$st"
  "$py" desk.py card $ids --style "d:$st" --out "$out/$st" >/dev/null || { echo "$st: checks failed"; bad=1; }
  for id in $ids; do
    if [ $update = 1 ]; then cp "$out/$st/$id.png" "$d$id.png"; continue; fi
    ae=$(magick compare -metric AE "$d$id.png" "$out/$st/$id.png" "$out/$st/diff-$id.png" 2>&1 | cut -d' ' -f1 || true)
    if [ "$ae" != 0 ]; then echo "$st $id changed: AE $ae (diff $out/$st/diff-$id.png)"; bad=1; fi
  done
done
[ $update = 1 ] && echo "baseline updated" || { [ $bad = 0 ] && echo "all reference cards unchanged"; }
exit $bad
