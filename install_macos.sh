#!/usr/bin/env bash
# Set up the macOS Apple-Silicon runtime.  This script intentionally never
# downloads model weights: it only installs code/dependencies and verifies the
# model files the operator has already placed in their normal cache locations.

set -euo pipefail

REPO_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
VENV_DIR="${REPO_DIR}/.venv-macos"

info() { printf '\033[0;34m[INFO]\033[0m %s\n' "$*"; }
ok() { printf '\033[0;32m[ OK ]\033[0m %s\n' "$*"; }
fail() { printf '\033[0;31m[FAIL]\033[0m %s\n' "$*" >&2; exit 1; }

if [[ "$(uname -s)" != "Darwin" ]]; then
    fail "install_macos.sh can only run on macOS."
fi
if [[ "$(uname -m)" != "arm64" ]]; then
    fail "Apple Metal inference is supported here only on Apple Silicon (arm64)."
fi

PYTHON_BIN=""
for candidate in python3.12 python3.11; do
    if command -v "$candidate" >/dev/null 2>&1; then
        PYTHON_BIN="$(command -v "$candidate")"
        break
    fi
done
if [[ -z "$PYTHON_BIN" ]]; then
    fail "Python 3.11 or 3.12 is required. Install it first, for example: brew install python@3.12"
fi
"$PYTHON_BIN" - <<'PY'
import platform
import sys
if not ((3, 11) <= sys.version_info[:2] <= (3, 12)):
    raise SystemExit(f"Unsupported Python {platform.python_version()}; need 3.11 or 3.12")
PY

for command in ffmpeg fluidsynth; do
    if ! command -v "$command" >/dev/null 2>&1; then
        fail "Missing ${command}. Install it with: brew install ffmpeg fluidsynth"
    fi
done

if [[ ! -x "${VENV_DIR}/bin/python" ]]; then
    info "Creating isolated macOS environment: ${VENV_DIR}"
    "$PYTHON_BIN" -m venv "$VENV_DIR"
fi

PYTHON="${VENV_DIR}/bin/python"
PIP="${VENV_DIR}/bin/pip"
RUNTIME_CACHE_DIR="${REPO_DIR}/.runtime-macos"
mkdir -p "$RUNTIME_CACHE_DIR/matplotlib" "$RUNTIME_CACHE_DIR/huggingface"
export MPLCONFIGDIR="$RUNTIME_CACHE_DIR/matplotlib"
export HF_HOME="$RUNTIME_CACHE_DIR/huggingface"
"$PIP" install --upgrade pip setuptools wheel

info "Installing macOS 26-compatible PyTorch with Apple Metal (MPS) support..."
"$PIP" install --upgrade --force-reinstall \
    "torch==2.11.0" "torchaudio==2.11.0" "torchvision==0.26.0"

TMP_REQ="$(mktemp "${TMPDIR:-/tmp}/music-to-midi-macos-requirements.XXXXXX")"
trap 'rm -f -- "$TMP_REQ"' EXIT
# Torch is installed above. aria-amt and audio-separator are installed with the
# project's no-dependency policy below so they cannot replace that runtime.
grep -vE '^[[:space:]]*(torch|torchaudio|torchvision|aria-amt)[= <@!]' \
    "${REPO_DIR}/requirements.txt" > "$TMP_REQ"
"$PIP" install -r "$TMP_REQ"

info "Installing audio-separator runtime (CPU ONNX sidecar + MPS PyTorch models)..."
"$PIP" install \
    "numpy==1.26.4" "beartype==0.18.5" "onnx==1.17.0" \
    "onnx2torch==1.5.15" "onnxruntime==1.23.2" "rotary-embedding-torch==0.8.6" \
    "samplerate==0.1.0" "six==1.17.0"
"$PIP" install "audio-separator==0.44.1" --no-deps

info "Installing pinned source backends without changing the MPS PyTorch runtime..."
MUSCRIPTOR_REQUIREMENT="$(cd "$REPO_DIR" && "$PYTHON" -c 'from src.utils.muscriptor_source_identity import MUSCRIPTOR_SOURCE_REQUIREMENT; print(MUSCRIPTOR_SOURCE_REQUIREMENT)')"
"$PIP" install "$MUSCRIPTOR_REQUIREMENT" --no-deps --force-reinstall
"$PIP" install "aria-amt @ https://github.com/EleutherAI/aria-amt/archive/a1ab73fc901d1759ec3bc173c146b3c6a3040261.zip" --no-deps --force-reinstall

info "Verifying Apple Metal execution and the local project runtime..."
(cd "$REPO_DIR" && "$PYTHON" - <<'PY'
import torch
from src.utils.gpu_utils import ensure_mps_runtime_compatibility

ensure_mps_runtime_compatibility("mps")
print("torch:", torch.__version__)
print("MPS probe: passed")
PY
)

ok "Runtime installation complete. No model weights were downloaded or changed."
printf '\nStart the desktop app with:\n  %s\n' "${REPO_DIR}/run_macos.sh"
