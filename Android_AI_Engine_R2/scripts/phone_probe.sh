#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
mkdir -p results
command -v adb >/dev/null || { echo "ADB puuttuu"; exit 1; }
adb get-state >/dev/null
out="results/phone_$(date +%Y%m%d_%H%M%S).txt"
{
  for key in ro.product.device ro.product.model ro.build.version.release ro.build.version.sdk ro.product.cpu.abilist ro.soc.model ro.build.display.id; do
    printf '%s: ' "$key"; adb shell getprop "$key"
  done
  for cmd in 'uname -a' 'cat /proc/meminfo' 'df -h /data' 'cmd gpu vkjson' 'ls -l /vendor/lib64/libOpenCL.so /vendor/lib64/hw/vulkan.*' 'dumpsys thermalservice'; do
    echo "=== $cmd ==="; adb shell "$cmd" 2>&1 || true
  done
} | tee "$out"
echo "Tallennettu: $out"
