#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
# Prevent overwriting documented run; run from copied package with a fresh logs directory.
if [[ -e logs/summary.csv ]];then echo "Save existing logs; use new copy before run" >&2;exit 1;fi
mkdir -p logs build
bash build.sh >logs/build.log 2>&1
/run/host/usr/lib64/ld-linux-x86-64.so.2 --library-path /run/host/usr/lib64 build/harness >logs/run.log 2>&1
python3 derive.py >analysis.log
