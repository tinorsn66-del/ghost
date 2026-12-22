#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
mkdir -p results
{
  uname -a
  free -h
  df -h .
  python3 --version
  for x in git adb cmake clang++ rocminfo vulkaninfo; do command -v "$x" || true; done
  printf 'ANDROID_NDK_HOME=%s\n' "${ANDROID_NDK_HOME:-}"
  python3 - <<'PY'
try:
    import torch
    print("torch",torch.__version__,"HIP",torch.version.hip,"CUDA",torch.cuda.is_available())
    if torch.cuda.is_available(): print(torch.cuda.get_device_name(0))
except Exception as e: print("Torch unavailable:",e)
PY
} | tee results/host.txt
