#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
mkdir -p upstream results
case "${1:-all}" in
  all) names=(MNN Mobile-O);;
  mnn) names=(MNN);;
  mobileo) names=(Mobile-O);;
  *) echo "usage: $0 [all|mnn|mobileo]"; exit 2;;
esac
for name in "${names[@]}"; do
  case "$name" in
    MNN) url=https://github.com/alibaba/MNN.git;;
    Mobile-O) url=https://github.com/Amshaker/Mobile-O.git;;
  esac
  dest="upstream/$name"
  if [[ ! -d "$dest/.git" ]]; then git clone --depth 1 "$url" "$dest"; fi
  [[ "$(git -C "$dest" remote get-url origin)" == "$url" ]] || { echo "Unexpected origin: $dest"; exit 1; }
  git -C "$dest" rev-parse HEAD | tee "results/$name.commit"
done
