#!/usr/bin/env bash
# Explicitly invoked by user. Writes only a temporary executable under /data/local/tmp.
set -euo pipefail
cd "$(dirname "$0")/.."
test -x build/ai_engine_probe
adb get-state >/dev/null
remote="/data/local/tmp/ai_engine_r1_probe_$$"
trap 'adb shell rm -f "$remote" >/dev/null 2>&1 || true' EXIT
mkdir -p results
adb push build/ai_engine_probe "$remote"
adb shell chmod 700 "$remote"
adb shell "$remote" | tee "results/native_$(date +%Y%m%d_%H%M%S).txt"
