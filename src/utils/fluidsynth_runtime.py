"""FluidSynth runtime discovery for macOS."""

from __future__ import annotations

import os
import shutil
import subprocess
from pathlib import Path

FLUIDSYNTH_VERSION = "2.5.6"


def get_fluidsynth_subprocess_env(executable: Path) -> dict[str, str]:
    """Return the native-library environment for the selected runtime."""

    environment = os.environ.copy()
    bin_dir = executable.resolve().parent
    runtime_root = bin_dir.parent
    library_dir = runtime_root / "lib"
    path_entries = [str(bin_dir)]
    if library_dir.is_dir():
        current = environment.get("LD_LIBRARY_PATH", "")
        environment["LD_LIBRARY_PATH"] = (
            str(library_dir) if not current else str(library_dir) + os.pathsep + current
        )
    current_path = environment.get("PATH", "")
    environment["PATH"] = os.pathsep.join(path_entries + ([current_path] if current_path else []))
    return environment


def _validate_runtime(executable: Path, *, require_pinned_version: bool) -> Path:
    if not executable.is_file() or executable.stat().st_size <= 0:
        raise RuntimeError(f"FluidSynth executable is missing or empty: {executable}")
    completed = subprocess.run(
        [str(executable), "--version"],
        check=False,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
        encoding="utf-8",
        errors="replace",
        timeout=20,
        env=get_fluidsynth_subprocess_env(executable),
    )
    version_text = completed.stdout or ""
    if completed.returncode != 0 or (
        require_pinned_version and FLUIDSYNTH_VERSION not in version_text
    ):
        raise RuntimeError(
            "FluidSynth runtime identity mismatch: "
            f"expected {FLUIDSYNTH_VERSION}, executable={executable}, "
            f"output={version_text.strip()!r}"
        )
    return executable.resolve()


def get_fluidsynth_executable() -> Path:
    """Resolve only a verified runtime; never substitute another synthesizer."""

    configured = os.environ.get("MUSIC_TO_MIDI_FLUIDSYNTH", "").strip()
    candidates: list[Path] = []
    if configured:
        candidates.append(Path(configured))
    candidates.append(
        Path(__file__).resolve().parents[2]
        / "resources"
        / "fluidsynth"
        / "bin"
        / "fluidsynth"
    )
    discovered = shutil.which("fluidsynth")
    if discovered:
        candidates.append(Path(discovered))

    errors: list[str] = []
    for candidate in candidates:
        if not candidate.is_file():
            continue
        try:
            return _validate_runtime(
                candidate,
                require_pinned_version=False,
            )
        except RuntimeError as exc:
            errors.append(str(exc))

    detail = f" Runtime checks: {'; '.join(errors)}" if errors else ""
    raise RuntimeError(
        "A working FluidSynth runtime is required for the MuScriptor official playback/export "
        "workbench. Install the system `fluidsynth` package." + detail
    )
