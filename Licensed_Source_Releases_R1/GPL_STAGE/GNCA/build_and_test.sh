#!/bin/bash
# SPDX-License-Identifier: GPL-3.0-only
# Copyright (c) 2026 Ray Mikael Puolakanaho
set -euo pipefail
cd "$(dirname "$0")"
B=${BUILD_DIR:-build}; mkdir -p "$B"
CC=${CC:-cc}; CXX=${CXX:-c++}
f=(-std=c99 -O0 -ffp-contract=off -DBN_FTZ -DBN_MODE=1 -Isrc -Ireference)
"$CC" "${f[@]}" -DPREFIX=ref_ -c reference/scale_kernel.c -o "$B/ref.o"
"$CC" "${f[@]}" -DBN_OPT -DBN_CREDIT -DPREFIX=credit_ -c reference/scale_kernel.c -o "$B/credit.o"
"$CC" "${f[@]}" -DBN_OPT -DBN_CREDIT -DPREFIX=causal_ -c reference/r15_causal_kernel.c -o "$B/causal.o"
"$CC" "${f[@]}" -DBN_OPT -DBN_CREDIT -DPREFIX=gcausal_ -c src/gnca_group_kernel.c -o "$B/gcausal.o"
"$CC" "${f[@]}" -DBN_OPT -DBN_CREDIT -DPREFIX=gnca_ -c src/gnca_trace_kernel.c -o "$B/trace.o"
"$CC" "${f[@]}" -c reference/scale_common.c -o "$B/common.o"
objs=("$B/ref.o" "$B/credit.o" "$B/causal.o" "$B/gcausal.o" "$B/trace.o" "$B/common.o")
"$CC" "${f[@]}" src/gnca.c "${objs[@]}" -lm -o "$B/gnca"
sed 's/^int main(/int gnca_cli_main(/' src/gnca.c > "$B/gnca_lib.c"
"$CC" "${f[@]}" -c "$B/gnca_lib.c" -o "$B/gnca_lib.o"
"$CC" "${f[@]}" tests/smoke.c "$B/gnca_lib.o" "${objs[@]}" -lm -o "$B/smoke"
${RUN:-} "$B/smoke"
set +e; ${RUN:-} "$B/gnca"; rc=$?; set -e; test "$rc" = 2
