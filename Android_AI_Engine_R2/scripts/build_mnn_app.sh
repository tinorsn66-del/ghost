#!/usr/bin/env bash
# Builds upstream MNN Chat locally, never installs it or modifies the ROM.
set -euo pipefail
cd "$(dirname "$0")/.."
root="$PWD"
: "${ANDROID_NDK_HOME:?Set ANDROID_NDK_HOME to NDK 27.2.12479018}"
export ANDROID_NDK="$ANDROID_NDK_HOME"
test -x "$ANDROID_NDK_HOME/toolchains/llvm/prebuilt/linux-x86_64/bin/clang++"
test -d upstream/MNN/.git
mkdir -p results
cd upstream/MNN/project/android
mkdir -p build_64; cd build_64
../build_64.sh "-DMNN_LOW_MEMORY=true -DMNN_CPU_WEIGHT_DEQUANT_GEMM=true -DMNN_BUILD_LLM=true -DMNN_SUPPORT_TRANSFORMER_FUSE=true -DMNN_ARM82=true -DMNN_USE_LOGCAT=true -DMNN_OPENCL=true -DMNN_VULKAN=true -DLLM_SUPPORT_VISION=true -DMNN_BUILD_OPENCV=true -DMNN_IMGCODECS=true -DLLM_SUPPORT_AUDIO=true -DMNN_BUILD_AUDIO=true -DMNN_BUILD_DIFFUSION=ON -DMNN_SEP_BUILD=OFF -DCMAKE_SHARED_LINKER_FLAGS='-Wl,-z,max-page-size=16384' -DCMAKE_INSTALL_PREFIX=." 2>&1 | tee "$root/results/build_native.log"
make install 2>&1 | tee -a "$root/results/build_native.log"
cd ../../../apps/Android/MnnLlmChat
./gradlew assembleStandardDebug 2>&1 | tee "$root/results/build_apk.log"
apk=app/build/outputs/apk/standard/debug/app-standard-debug.apk
test -f "$apk"
mkdir -p "$root/build"
cp "$apk" "$root/build/MNN_Chat_R2_upstream_debug.apk"
sha256sum "$root/build/MNN_Chat_R2_upstream_debug.apk"
echo "APK built; NOT installed. This is upstream MNN Chat, not Mobile-O."
