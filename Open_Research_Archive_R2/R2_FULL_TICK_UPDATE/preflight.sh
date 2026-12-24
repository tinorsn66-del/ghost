#!/bin/bash
set -euo pipefail
name="$1"
{
 date -Is
 grep -E '^MemAvailable|^SwapTotal|^SwapFree' /proc/meminfo
 grep -E '^pswp(out|in)' /proc/vmstat
 df -B1 "$HOME"
 cat /sys/class/drm/card1/device/mem_info_{vram,gtt}_{total,used}
} >"logs/preflight-${name}-before.log"
a=$(awk '$1=="pswpout"{print $2}' /proc/vmstat);sleep 3;b=$(awk '$1=="pswpout"{print $2}' /proc/vmstat)
printf 'pswpout_before=%s after=%s delta=%s\n' "$a" "$b" "$((b-a))" >"logs/preflight-${name}-gate.log"
awk '/^MemAvailable:/{ram=$2}/^SwapTotal:/{st=$2}/^SwapFree:/{sf=$2}END{printf("available_kib=%d swap_free_fraction=%.6f\n",ram,sf/st);exit !(ram>=1212416&&st>0&&sf/st>=.5)}' /proc/meminfo >>"logs/preflight-${name}-gate.log"
test "$a" = "$b"
test "$(df -B1 --output=avail "$HOME"|tail -1)" -ge 1073741824
echo PASS >>"logs/preflight-${name}-gate.log"
