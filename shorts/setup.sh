#!/usr/bin/env bash
# One-time setup: python venv, node deps, offline voice model. Safe to re-run.
set -euo pipefail
cd "$(dirname "$0")"
command -v ffmpeg >/dev/null || { apt-get update -qq && apt-get install -y -qq ffmpeg; }
[ -d .venv ] || python3 -m venv .venv
.venv/bin/pip -q install "kokoro-onnx==0.6.1" soundfile numpy scipy
npm install --no-audit --no-fund --silent
mkdir -p models/voices
B=https://huggingface.co/onnx-community/Kokoro-82M-v1.0-ONNX/resolve/main
get(){ [ -s "$2" ] || { curl -fsSL --retry 4 -o "$2.part" "$1" && mv "$2.part" "$2"; }; }
get $B/onnx/model.onnx models/model.onnx
for v in af_heart am_puck hf_alpha hf_beta hm_omega hm_psi; do get $B/voices/$v.bin models/voices/$v.bin; done
.venv/bin/python - <<'P'
import numpy as np, glob, os
np.savez("models/voices.npz", **{os.path.basename(f)[:-4]: np.fromfile(f, np.float32).reshape(-1,1,256) for f in glob.glob("models/voices/*.bin")})
P
echo "ready"
