#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
ndk="${ANDROID_NDK_HOME:-${ANDROID_NDK_ROOT:-}}"
if [[ -z "$ndk" ]]; then echo "Aseta ANDROID_NDK_HOME Android NDK:n hakemistoon."; exit 1; fi
cxx="$ndk/toolchains/llvm/prebuilt/linux-x86_64/bin/aarch64-linux-android26-clang++"
[[ -x "$cxx" ]] || { echo "NDK compiler missing: $cxx"; exit 1; }
mkdir -p build
"$cxx" -std=c++17 -O2 -static-libstdc++ native/probe.cpp -lvulkan -ldl -o build/ai_engine_probe
file build/ai_engine_probe
