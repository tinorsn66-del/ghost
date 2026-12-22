#!/usr/bin/env bash
set -euo pipefail
# Run on Bazzite host, not necessarily in distrobox. No downloads or modifications to GGUF.
umask 077
if [[ -e "$HOME/.config/ghost-ai/STOP" ]]; then echo 'External STOP active'; exit 1; fi
MODEL="${GHOST_QWEN_MODEL:-}"
if [[ -z "$MODEL" ]]; then
 mapfile -d '' -t MODELS < <(find "$HOME" -type f -iname '*qwen3*4b*q4_k_m*.gguf' ! -iname '*base*' -print0 2>/dev/null || true)
 if [[ ${#MODELS[@]} != 1 ]]; then printf 'Specify GHOST_QWEN_MODEL=/full/path/model.gguf. Candidates:\n'; printf '%s\n' "${MODELS[@]}"; exit 2; fi
 MODEL="${MODELS[0]}"
fi
[[ -f "$MODEL" ]] || { echo "Missing model: $MODEL"; exit 2; }
KCPP="${GHOST_KOBOLDCPP:-$(command -v koboldcpp || true)}"
if [[ -z "$KCPP" ]]; then
 mapfile -d '' -t BINS < <(find "$HOME" -type f \( -name 'koboldcpp' -o -name 'koboldcpp-linux-x64' -o -name 'koboldcpp-linux-x64-vulkan' -o -name 'koboldcpp.py' \) -print0 2>/dev/null || true)
 if [[ ${#BINS[@]} != 1 ]]; then printf 'Specify GHOST_KOBOLDCPP=/full/path/koboldcpp. Candidates:\n'; printf '%s\n' "${BINS[@]}"; exit 2; fi
 KCPP="${BINS[0]}"
fi
[[ -f "$KCPP" ]] || { echo "Missing KoboldCpp: $KCPP"; exit 2; }
RUN=("$KCPP"); if [[ "$KCPP" == *.py ]]; then RUN=(python3 "$KCPP"); fi
PORT="${GHOST_QWEN_PORT:-5002}"
LAYERS="${GHOST_QWEN_GPU_LAYERS:-0}"
[[ "$PORT" =~ ^[0-9]+$ && "$LAYERS" =~ ^[0-9]+$ ]] || exit 2
BACKEND=(--gpulayers "$LAYERS"); if (( LAYERS > 0 )); then BACKEND+=(--usevulkan); fi
printf 'Starting private Qwen language server, port %s, GPU layers %s\n' "$PORT" "$LAYERS"
exec "${RUN[@]}" --model "$MODEL" --host 127.0.0.1 --port "$PORT" --contextsize 4096 --threads 4 --noshift "${BACKEND[@]}"
