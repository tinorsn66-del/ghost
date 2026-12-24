#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
cc="$HOME/Ghost_Micro_Lab/BioNeuron/BN09_R15_Adaptive_Cell/toolchain/gcc"
flags=(-std=c11 -O0 -Wall -Wextra -Werror -pedantic -DBN_MODE=1 -DHAVE_PEPTIDES -I src -I modules -I drafts)
mkdir -p build
for source in drafts/{dual_topology_draft,shared_tick_draft,dimension_checkpoint_plan,static_invariants}.c;do
 echo "SYNTAX $source"
 "$cc" "${flags[@]}" -fsyntax-only "$source"
 echo "OBJECT $source"
 "$cc" "${flags[@]}" -c "$source" -o "build/$(basename "$source" .c).o"
done
sha256sum build/*.o
echo COMPILE_ONLY_PASS
