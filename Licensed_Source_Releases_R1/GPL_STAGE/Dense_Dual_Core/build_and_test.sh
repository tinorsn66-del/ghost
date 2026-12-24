#!/bin/bash
# SPDX-License-Identifier: GPL-3.0-only
# Copyright (c) 2026 Ray Mikael Puolakanaho
set -euo pipefail
cd "$(dirname "$0")"
B=${BUILD_DIR:-build}; mkdir -p "$B"
CC=${CC:-cc}; CXX=${CXX:-c++}
f=(-std=c99 -O0 -ffp-contract=off -DBN_FTZ -DBN_MODE=1 -DHAVE_PEPTIDES -Isrc -Imodules -I.)
"$CC" -std=c99 -O0 tests/pack11.c -o "$B/pack11"
"$CC" "${f[@]}" -DPREFIX=ref_ -c src/scale_kernel.c -o "$B/ref.o"
"$CC" "${f[@]}" -DBN_OPT -DBN_CREDIT -DPREFIX=credit_ -c src/scale_kernel.c -o "$B/credit.o"
"$CC" "${f[@]}" -DBN_OPT -DBN_CREDIT -DBN_EN -DPREFIX=en_ -c src/scale_kernel.c -o "$B/en.o"
"$CC" "${f[@]}" -DBN_OPT -DBN_CREDIT -DPREFIX=causal_ -c src/r15_causal_kernel.c -o "$B/causal.o"
"$CC" "${f[@]}" -c src/scale_common.c -o "$B/common.o"
"$CC" "${f[@]}" src/cpu_full.c en_model.c modules/{fast,peptides,endocrine}.c "$B"/{ref,credit,en,causal,common}.o -lm -o "$B/cpu_full"
${RUN:-} "$B/pack11"
# Shader compile/validation optional; no dispatch. precise_spirv.py expects ./build.
if [ "${BUILD_GPU:-0}" = 1 ]; then
  test "$B" = build
  for s in init en_begin gather cell en_before native en_after plastic_prep learn diff commit; do
    glslc --target-env=vulkan1.2 -O0 -Isrc src/$s.comp -o build/${s}_base.spv
    spirv-dis build/${s}_base.spv -o build/${s}_base.spvasm
    python3 src/precise_spirv.py "$s"
    spirv-as --target-env vulkan1.2 build/${s}_precise.spvasm -o build/$s.spv
    spirv-val --target-env vulkan1.2 build/$s.spv
  done
  "$CC" "${f[@]}" src/vulkan_full.c -lvulkan -o "$B/vulkan_full"
fi
