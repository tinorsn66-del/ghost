#!/usr/bin/env bash
set -euo pipefail
cd -- "$(dirname -- "$0")"
umask 077
if [[ -e "$HOME/.config/ghost-ai/STOP" ]]; then echo 'External STOP active'; exit 1; fi
PYTHON="${GHOST_PYTHON:-$HOME/GhostAI/venvs/fingpt/bin/python}"
test -x "$PYTHON"
# Original checkpoint-bound sources remain unchanged. The overlay observes them.
mkdir -p bridge/build
exec 9>bridge/build/.build.lock
flock 9
"$PYTHON" -B bridge/build_observed.py bridge/build/ghost_nn_observed.cpp
BIN=bridge/build/ghost_nn_observed
if [[ ! -x "$BIN" || bridge/build/ghost_nn_observed.cpp -nt "$BIN" || bridge/semantic_readout.hpp -nt "$BIN" ]] || find core/neural -maxdepth 1 \( -name '*.cpp' -o -name '*.hpp' \) -newer "$BIN" -print -quit | grep -q .; then
  g++ -O3 -std=c++17 -ffp-contract=off -Icore/neural -Ibridge bridge/build/ghost_nn_observed.cpp -o "$BIN.tmp" -lOpenCL
  mv "$BIN.tmp" "$BIN"
fi
flock -u 9
exec "$PYTHON" -B unified_live.py "$@"
