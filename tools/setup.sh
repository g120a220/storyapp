#!/bin/bash
# One-time setup for a new workspace: voice model + speech checker (~420 MB, from GitHub releases).
set -e
M=${STORY_MODELS:-$HOME/story-models}; mkdir -p "$M"; cd "$M"
pip install --break-system-packages -q kokoro-onnx soundfile "misaki[zh]" sherpa-onnx opencc-python-reimplemented 2>&1 | grep -i error || true
B=https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0
for f in kokoro-v1.0.int8.onnx voices-v1.0.bin; do [ -s $f ] || { curl -fsSL -o $f.tmp $B/$f && mv $f.tmp $f; }; done
A=sherpa-onnx-sense-voice-zh-en-ja-ko-yue-int8-2024-07-17
[ -s $A/model.int8.onnx ] || { curl -fsSL -o a.tar.bz2 https://github.com/k2-fsa/sherpa-onnx/releases/download/asr-models/$A.tar.bz2; tar xjf a.tar.bz2; rm a.tar.bz2; }
which ffmpeg >/dev/null || echo "ffmpeg missing"
echo "setup ok: $M"
