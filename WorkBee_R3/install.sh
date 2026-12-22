#!/usr/bin/env bash
set -euo pipefail
umask 077
cd -- "$(dirname -- "${BASH_SOURCE[0]}")"
command -v python3 >/dev/null || { echo "Python 3.10+ vaaditaan"; exit 1; }
python3 -c 'import sys; assert sys.version_info >= (3,10), "Python 3.10+ vaaditaan"'
if [[ "$(id -u)" == 0 ]]; then echo "Älä käytä sudoa."; exit 1; fi
DEST="$HOME/.local/opt/workbee-r3"
BIN="$HOME/.local/bin"
mkdir -p "$HOME/.local/opt" "$BIN"
if [[ -e "$DEST" || -L "$DEST" || -e "$BIN/workbee3" || -L "$BIN/workbee3" ]]; then
  echo "Asennus / workbee-komento on jo olemassa. Ei ylikirjoiteta."; exit 1
fi
mkdir "$DEST"
cp -r workbee config.example.json tests README_FI.md README_R3_FI.md TEST_RESULTS.txt "$DEST/"
cat > "$BIN/workbee3" <<'LAUNCH'
#!/usr/bin/env bash
set -euo pipefail
export PYTHONPATH="$HOME/.local/opt/workbee-r3"
export PYTHONDONTWRITEBYTECODE=1
exec python3 -m workbee "$@"
LAUNCH
chmod 700 "$BIN/workbee3"
"$BIN/workbee3" init
echo "Asennettu. Käynnistä: ~/.local/bin/workbee3 browser --no-open"
echo "Maksuton hyväksyntätesti: ~/.local/bin/workbee3 acceptance"
