#!/usr/bin/env bash
# Regenerates data/gt1000map.json from the official "GT-1000/GT-1000CORE MIDI Implementation" PDF.
# The PDF is not included in this repository (it belongs to Roland); download it from the GT-1000 support page.
#
# Usage: tools/extract-map.sh /path/to/GT-1000_GT-1000CORE_MIDI_Imple_eng12_W.pdf
# Requires: pdftotext (poppler-utils), python3
set -euo pipefail
PDF=$(readlink -f "${1:?give the path to the PDF}")
ROOT=$(cd "$(dirname "$0")/.." && pwd)
WORK=$(mktemp -d)
trap 'rm -rf "$WORK"' EXIT

PAGES=$(pdfinfo "$PDF" | awk '/^Pages:/{print $2}')
# The document has two columns per page: extract each column separately.
for p in $(seq 1 "$PAGES"); do
  pdftotext -layout -f "$p" -l "$p" -x 0   -y 0 -W 298 -H 842 "$PDF" - >> "$WORK/cols.txt"
  pdftotext -layout -f "$p" -l "$p" -x 298 -y 0 -W 298 -H 842 "$PDF" - >> "$WORK/cols.txt"
done

cd "$WORK"
python3 "$ROOT/tools/parse_tables.py" cols.txt params.json
python3 "$ROOT/tools/parse_subblocks.py"
python3 "$ROOT/tools/postprocess.py"
cp gt1000map.json "$ROOT/data/gt1000map.json"
echo "OK: data/gt1000map.json updated."
