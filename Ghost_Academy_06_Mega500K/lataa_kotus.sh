#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
mkdir -p aineistot
p=aineistot/nykysuomensanalista2024.txt
if [[ -e "$p" ]]; then echo "Already exists: $p"; exit 0; fi
tmp=$(mktemp aineistot/kotus.XXXXXX)
trap 'rm -f "$tmp"' EXIT
curl --fail --location --retry 2 --max-time 180 --output "$tmp" https://kaino.kotus.fi/lataa/nykysuomensanalista2024.txt
python3 - "$tmp" <<'PY'
import sys
from pathlib import Path
p=Path(sys.argv[1]);lines=p.read_text(encoding='utf-8-sig').splitlines()
assert len(lines)>90000 and sum('\t' in s for s in lines[:100])>90,'Unexpected Kotus data format'
print('Kotus rows:',len(lines))
PY
mv -n "$tmp" "$p"
sha256sum "$p"
