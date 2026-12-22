#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
duration="${1:-60}"
[[ "$duration" =~ ^[0-9]+$ ]] && ((duration>=5 && duration<=300)) || { echo "5..300 seconds"; exit 2; }
adb get-state >/dev/null
mkdir -p results
out="results/mnn_runtime_$(date +%Y%m%d_%H%M%S).txt"
{
  adb shell getprop ro.product.device
  adb shell getprop ro.build.version.release
  adb shell dumpsys package com.alibaba.mnnllm.android.release | grep -E 'version(Name|Code)=' || true
  adb shell dumpsys package com.alibaba.mnnllm.android | grep -E 'version(Name|Code)=' || true
  end=$((SECONDS+duration))
  while ((SECONDS<end)); do
    echo "=== $(date -Iseconds) ==="
    adb shell 'grep -E "MemAvailable|MemTotal|SwapFree" /proc/meminfo'
    adb shell dumpsys battery | grep -E 'level:|temperature:'
    for pkg in com.alibaba.mnnllm.android.release com.alibaba.mnnllm.android; do
      if adb shell pidof "$pkg" >/dev/null 2>&1; then
        echo "$pkg"
        adb shell dumpsys meminfo "$pkg" | grep -E 'TOTAL PSS|TOTAL RSS|TOTAL +' || true
      fi
    done
    sleep 5
  done
} | tee "$out"
