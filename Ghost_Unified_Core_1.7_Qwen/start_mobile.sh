#!/usr/bin/env bash
set -euo pipefail
cd -- "$(dirname -- "$0")"
BASE="${GHOST_OLD_ROOT:-$HOME/Lataukset/Ghost_Unified_Core_1.1_Mega}"
RUN="$BASE/runs/continuity_01"
LANGUAGE="${GHOST_LANGUAGE_05:-$HOME/Lataukset/Ghost_Koulupaiva_05/school_day_05/latest.pt}"
BACKUP="${GHOST_BACKUP_DIR:-$BASE/backups/before_1.7_qwen}"
ACADEMY="${GHOST_ACADEMY_06:-$HOME/Lataukset/Ghost_Academy_06_Mega500K/runs/ylioppilas_20261213_195745}"
for f in sanasto/lexical.pt nako/vision.pt korpus/corpus_decoder.pt; do test -f "$ACADEMY/$f" || { echo "Missing $ACADEMY/$f" >&2; exit 1; }; done
for f in "$RUN/manifest.json" "$RUN/ghost_test.db" "$RUN/gpu.ckpt" "$LANGUAGE"; do test -f "$f" || { echo "Missing $f" >&2; exit 1; }; done
# Never initialize or select a different GPU checkpoint. Optional raw media explicitly via --media.
if [[ $# -gt 1 || ( $# -eq 1 && "$1" != --media ) ]]; then echo 'Usage: start_mobile.sh [--media]' >&2; exit 2; fi
QWEN_ARGS=()
if [[ "${GHOST_QWEN:-1}" == 1 ]]; then QWEN_ARGS=(--qwen-port "${GHOST_QWEN_PORT:-5002}"); fi
exec bash run_live.sh --source "$RUN/ghost_test.db" --run "$RUN" --language "$LANGUAGE" --backup-dir "$BACKUP" --threads 4 --academy06 "$ACADEMY" --mobile "${QWEN_ARGS[@]}" "$@"
