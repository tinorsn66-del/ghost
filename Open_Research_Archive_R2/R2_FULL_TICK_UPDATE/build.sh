#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
for name in init en_begin gather cell en_before native en_after plastic_prep learn diff commit;do
 host-spawn --no-pty glslc --target-env=vulkan1.2 -O0 -I"$PWD/src" "$PWD/src/$name.comp" -o "$PWD/build/${name}_base.spv" >"logs/$name-glslc.log" 2>&1
 host-spawn --no-pty spirv-dis "$PWD/build/${name}_base.spv" -o "$PWD/build/${name}_base.spvasm"
 python3 src/precise_spirv.py "$name" >"logs/$name-precise.log"
 host-spawn --no-pty spirv-as --target-env vulkan1.2 "$PWD/build/${name}_precise.spvasm" -o "$PWD/build/$name.spv"
 host-spawn --no-pty spirv-val --target-env vulkan1.2 "$PWD/build/$name.spv" >"logs/$name-val.log" 2>&1
done
cc="$HOME/Ghost_Micro_Lab/BioNeuron/BN09_R15_Adaptive_Cell/toolchain/gcc"
f=(-std=c99 -O2 -Wall -Wextra -Wno-unused-parameter -ffp-contract=off -DBN_FTZ -DBN_MODE=1 -DHAVE_PEPTIDES -I src -I modules -I .)
"$cc" "${f[@]}" -DPREFIX=ref_ -c src/scale_kernel.c -o build/ref.o
"$cc" "${f[@]}" -DBN_OPT -DBN_CREDIT -DPREFIX=credit_ -c src/scale_kernel.c -o build/credit.o
"$cc" "${f[@]}" -DBN_OPT -DBN_CREDIT -DBN_EN -DPREFIX=en_ -c src/scale_kernel.c -o build/en.o
"$cc" "${f[@]}" -DBN_OPT -DBN_CREDIT -DPREFIX=causal_ -c src/r15_causal_kernel.c -o build/causal.o
"$cc" "${f[@]}" -c src/scale_common.c -o build/common.o
"$cc" "${f[@]}" src/cpu_full.c en_model.c modules/{fast,peptides,endocrine}.c build/{ref,credit,en,causal,common}.o -lm -o build/cpu_full >logs/cpu_build.log 2>&1
