#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
cc="$HOME/Ghost_Micro_Lab/BioNeuron/BN09_R15_Adaptive_Cell/toolchain/gcc"
f=(-std=c99 -O2 -Wall -Wextra -Wno-unused-parameter -ffp-contract=off -DBN_FTZ -DBN_MODE=1 -DHAVE_PEPTIDES -I src -I modules)
"$cc" "${f[@]}" -DPREFIX=ref_ -c src/scale_kernel.c -o build/ref.o
"$cc" "${f[@]}" -DBN_OPT -DBN_CREDIT -DPREFIX=credit_ -c src/scale_kernel.c -o build/credit.o
"$cc" "${f[@]}" -DBN_OPT -DBN_CREDIT -DBN_EN -DPREFIX=en_ -c src/scale_kernel.c -o build/en.o
"$cc" "${f[@]}" -DBN_OPT -DBN_CREDIT -DBN_EN -DBN_PACKED -DPREFIX=enpack_ -c src/scale_kernel.c -o build/enpack.o
"$cc" "${f[@]}" -DBN_OPT -DBN_CREDIT -DBN_EN -DBN_PACK11 -DPREFIX=en11_ -c src/scale_kernel.c -o build/en11.o
"$cc" "${f[@]}" -DBN_OPT -DBN_CREDIT -DBN_EN -DBN_SOA21 -DPREFIX=ensoa21_ -c src/scale_kernel.c -o build/ensoa21.o
"$cc" "${f[@]}" -DBN_OPT -DBN_CREDIT -DBN_EN -DBN_SOAROW -DPREFIX=ensoarow_ -c src/scale_kernel.c -o build/ensoarow.o
"$cc" "${f[@]}" -DBN_OPT -DBN_CREDIT -DPREFIX=causal_ -c src/r15_causal_kernel.c -o build/causal.o
"$cc" "${f[@]}" -c src/scale_common.c -o build/common.o
"$cc" "${f[@]}" harness.c en_model.c modules/{fast,peptides,endocrine}.c build/{ref,credit,en,enpack,en11,ensoa21,ensoarow,causal,common}.o -lm -o build/harness
