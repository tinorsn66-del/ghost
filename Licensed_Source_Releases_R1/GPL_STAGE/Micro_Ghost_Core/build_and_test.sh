#!/bin/bash
# SPDX-License-Identifier: GPL-3.0-only
# Copyright (c) 2026 Ray Mikael Puolakanaho
set -euo pipefail
cd "$(dirname "$0")"
B=${BUILD_DIR:-build}; mkdir -p "$B"
CC=${CC:-cc}; CXX=${CXX:-c++}
f=(-std=c99 -O0 -ffp-contract=off -DBN_FTZ -DBN_MODE=1 -DHAVE_PEPTIDES -Isrc -I. -Imodules/fast -Imodules/peptides -Imodules/endocrine)
"$CC" "${f[@]}" -DPREFIX=ref_ -c src/scale_kernel.c -o "$B/ref.o"
"$CC" "${f[@]}" -DBN_OPT -DBN_CREDIT -DBN_EN -DPREFIX=en_ -c src/scale_kernel.c -o "$B/en.o"
"$CC" "${f[@]}" tests/smoke.c "$B/ref.o" "$B/en.o" src/scale_common.c en_model.c modules/fast/fast.c modules/peptides/peptides.c modules/endocrine/endocrine.c -lm -o "$B/micro_smoke"
${RUN:-} "$B/micro_smoke"
