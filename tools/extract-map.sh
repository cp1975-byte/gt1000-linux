#!/usr/bin/env bash
# Regenera data/gt1000map.json a partir do PDF oficial "GT-1000/GT-1000CORE MIDI Implementation".
# O PDF não está incluído neste repositório (é da Roland); descarrega-o da página de suporte do GT-1000.
#
# Uso: tools/extract-map.sh /caminho/para/GT-1000_GT-1000CORE_MIDI_Imple_eng12_W.pdf
# Requer: pdftotext (poppler-utils), python3
set -euo pipefail
PDF=$(readlink -f "${1:?indica o caminho do PDF}")
ROOT=$(cd "$(dirname "$0")/.." && pwd)
WORK=$(mktemp -d)
trap 'rm -rf "$WORK"' EXIT

PAGES=$(pdfinfo "$PDF" | awk '/^Pages:/{print $2}')
# O documento tem duas colunas por página: extrai cada coluna em separado.
for p in $(seq 1 "$PAGES"); do
  pdftotext -layout -f "$p" -l "$p" -x 0   -y 0 -W 298 -H 842 "$PDF" - >> "$WORK/cols.txt"
  pdftotext -layout -f "$p" -l "$p" -x 298 -y 0 -W 298 -H 842 "$PDF" - >> "$WORK/cols.txt"
done

cd "$WORK"
python3 "$ROOT/tools/parse_tables.py" cols.txt params.json
python3 "$ROOT/tools/parse_subblocks.py"
python3 "$ROOT/tools/postprocess.py"
cp gt1000map.json "$ROOT/data/gt1000map.json"
echo "OK: data/gt1000map.json atualizado."
