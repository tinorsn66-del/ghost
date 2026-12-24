#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
r="$1"; l="$2"; io="$3"; stop="$4"
name=r$r-l$l-i$io
if [[ "$stop" = 1 ]];then name=stop;fi
root=$(awk -F '\t' -v r="$r" '$1==r{print $2}' fixtures/roots.tsv)
en=$(awk -F '\t' -v r="$r" '$1==r{print $3}' fixtures/roots.tsv)
loader=/run/host/usr/lib64/ld-linux-x86-64.so.2
"$loader" --library-path /run/host/usr/lib64 build/cpu_full "$root" "$en" "$l" "$io" "$stop" outputs/"$name"-cpu.bin outputs/"$name"-cpu.en
host-spawn --no-pty env VK_DRIVER_FILES=/usr/share/vulkan/icd.d/radeon_icd.x86_64.json timeout 40s "$PWD/build/vulkan_full" "$PWD/build" "$PWD/fixtures/$name.bin" "$PWD/outputs/$name-gpu.buf" >"logs/$name-vk.log" 2>&1
python3 src/reconstruct.py "$name" "$root" "$en"
# Independently pass reconstructed GPU checkpoint through original CPU load+save with STOP/no increment.
"$loader" --library-path /run/host/usr/lib64 build/cpu_full outputs/"$name"-gpu.bin outputs/"$name"-gpu.en "$l" "$io" 1 outputs/"$name"-restore.bin outputs/"$name"-restore.en
cmp outputs/"$name"-gpu.bin outputs/"$name"-restore.bin
cmp outputs/"$name"-gpu.en outputs/"$name"-restore.en
