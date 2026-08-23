#!/usr/bin/env bash
# Launch Music to MIDI on Apple Silicon.  Do not enable PyTorch's MPS CPU
# fallback: unsupported operations should be visible instead of silently
# defeating the requested Metal-only model execution.

set -euo pipefail

REPO_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PYTHON="${REPO_DIR}/.venv-macos/bin/python"

if [[ "$(uname -s)" != "Darwin" || "$(uname -m)" != "arm64" ]]; then
    printf 'run_macos.sh requires an Apple Silicon Mac.\n' >&2
    exit 1
fi
if [[ ! -x "$PYTHON" ]]; then
    printf 'The macOS runtime is not installed. Run ./install_macos.sh first.\n' >&2
    exit 1
fi

export MUSIC_TO_MIDI_ACCELERATOR=mps
export PYTORCH_ENABLE_MPS_FALLBACK=0
# Finder starts applications with a minimal PATH that normally omits Homebrew.
# Keep the normal shell entries but prepend both supported Homebrew locations so
# the GUI can find ffmpeg and FluidSynth just as it does from Terminal.
export PATH="/opt/homebrew/bin:/usr/local/bin:${PATH}"
RUNTIME_CACHE_DIR="${REPO_DIR}/.runtime-macos"
mkdir -p "$RUNTIME_CACHE_DIR/matplotlib" "$RUNTIME_CACHE_DIR/huggingface"
# Sandboxed/macOS desktop launches may not have write access to the user's
# conventional cache folders. Keep only transient framework caches beside this
# checkout; model lookup still prioritizes the repository's models/ directory.
export MPLCONFIGDIR="$RUNTIME_CACHE_DIR/matplotlib"
export HF_HOME="$RUNTIME_CACHE_DIR/huggingface"
cd "$REPO_DIR"
exec "$PYTHON" -m src.main "$@"
