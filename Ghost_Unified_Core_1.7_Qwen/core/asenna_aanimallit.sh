#!/usr/bin/env bash
set -euo pipefail
# Run inside Ubuntu 24.04 distrobox (Python 3.12). Downloads models, never sends recordings.
DIR="$HOME/GhostModels"; mkdir -p "$DIR"
python3 -m venv "$DIR/audio-venv"
source "$DIR/audio-venv/bin/activate"
python -m pip install --upgrade pip
python -m pip install torch --index-url https://download.pytorch.org/whl/cpu
python -m pip install 'transformers>=4.48,<5' faster-whisper huggingface_hub numpy
python - <<'PY'
from huggingface_hub import snapshot_download
from pathlib import Path
p=Path.home()/'GhostModels'
snapshot_download('MIT/ast-finetuned-audioset-10-10-0.4593',local_dir=str(p/'ast-audioset'),allow_patterns=['config.json','preprocessor_config.json','model.safetensors'])
snapshot_download('Systran/faster-whisper-base',local_dir=str(p/'whisper-base'),allow_patterns=['config.json','model.bin','tokenizer.json','vocabulary.*','preprocessor_config.json'])
PY
printf 'Äänimallit asennettu. Käynnistä audio_backend.py samalla virtuaaliympäristöllä.\n'
