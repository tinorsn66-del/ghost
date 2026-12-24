#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
if [[ -e logs/parity.csv ]];then echo "Use a fresh separate copy; existing logs preserved." >&2;exit 1;fi
mkdir -p logs build
awk '/MemAvailable/{if($2<1130496)exit 1}' /proc/meminfo
nice -n 10 bash build.sh >logs/build.log 2>&1
nice -n 10 /run/host/usr/lib64/ld-linux-x86-64.so.2 --library-path /run/host/usr/lib64 build/harness >logs/run.log 2>&1
python3 derive.py >analysis.log
