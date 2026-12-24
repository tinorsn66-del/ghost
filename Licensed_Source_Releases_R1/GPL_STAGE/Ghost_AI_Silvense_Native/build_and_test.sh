#!/bin/bash
# SPDX-License-Identifier: GPL-3.0-only
# Copyright (c) 2026 Ray Mikael Puolakanaho
set -euo pipefail
cd "$(dirname "$0")"
B=${BUILD_DIR:-build}; mkdir -p "$B"
CC=${CC:-cc}; CXX=${CXX:-c++}
"$CXX" -std=c++17 -O0 -Isrc tests/smoke.cpp -o "$B/smoke"
"$CXX" -std=c++17 -O0 src/count.cpp -o "$B/count"
"$CXX" -std=c++17 -O0 -Isrc src/callosal_audit.cpp -o "$B/callosal_audit"
# Native GPU application needs OpenCL SDK; optional build only, never auto-run.
if [ "${BUILD_GPU:-0}" = 1 ]; then "$CXX" -std=c++17 -O0 -DGHOST_N=3000000 -Isrc src/ghost_nn_live.cpp -lOpenCL -o "$B/mega"; fi
${RUN:-} "$B/smoke"
