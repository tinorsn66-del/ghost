#!/usr/bin/env bash
set -euo pipefail
export LC_ALL=C
cd "$(dirname "$0")"
mkdir -p build logs
if command -v zig >/dev/null 2>&1; then CC=(zig cc)
elif command -v gcc >/dev/null 2>&1; then CC=(gcc)
else echo "Tarvitaan Zig tai GCC" >&2; exit 1; fi
echo "Kääntäjä: ${CC[*]}"
flags=(-std=c99 -O2 -Wall -Wextra -Werror -ffp-contract=off -DBN_FTZ -DBN_MODE=1 -I src)
for mode in ref wide credit; do
    defs=()
    if [[ "$mode" != ref ]]; then defs=(-DBN_OPT); fi
    if [[ "$mode" == credit ]]; then defs+=(-DBN_CREDIT); fi
    "${CC[@]}" "${flags[@]}" "${defs[@]}" -Wdouble-promotion "-DPREFIX=${mode}_" -c src/scale_kernel.c -o "build/$mode.o"
done
"${CC[@]}" "${flags[@]}" -c src/scale_common.c -o build/common.o
"${CC[@]}" "${flags[@]}" src/course.c build/common.o build/ref.o build/wide.o build/credit.o -lm -o build/bn14
logdir=$(mktemp -d "logs/R14-$(date +%Y%m%d-%H%M%S)-XXXXXX")
run=()
if command -v taskset >/dev/null 2>&1 && taskset -c "${BN_CPU:-2}" true 2>/dev/null; then run=(taskset -c "${BN_CPU:-2}"); fi
args=()
if [[ "${BN_SHORT:-0}" == 1 ]]; then args=(--short); fi
"${run[@]}" ./build/bn14 "$logdir" "${args[@]}" | tee "$logdir/result.txt"
echo "Tulokset: $PWD/$logdir"
