#!/usr/bin/env bash
set -euo pipefail
cd -- "$(dirname -- "$0")"
PYTHON="${GHOST_PYTHON:-$HOME/GhostAI/venvs/fingpt/bin/python}"
tmp=$(mktemp -d); trap 'rm -rf -- "$tmp"' EXIT
export GHOST_ACADEMY_06="${GHOST_ACADEMY_06:-$HOME/Lataukset/Ghost_Academy_06_Mega500K/runs/ylioppilas_20261213_195745}"
"$PYTHON" -B bridge/build_observed.py "$tmp/observed.cpp"
g++ -std=c++17 -Itests/mock -Icore/neural tests/test_continuity.cpp -o "$tmp/continuity"
"$tmp/continuity" "$tmp"
g++ -std=c++17 -fsyntax-only -Itests/mock -Icore/neural -Ibridge "$tmp/observed.cpp"
printf 'PASS: observed C++ syntax with mock OpenCL (not physical hardware)\n'
g++ -std=c++17 -Ibridge tests/test_readout140.cpp -o "$tmp/readout"
"$tmp/readout"
"$PYTHON" -B -m unittest discover -s tests -p 'test_*.py' -v
