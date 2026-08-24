"""
运行时路径与外部工具解析。

项目源码、模型、日志和外部工具的统一路径解析。
"""
from __future__ import annotations

import os
import shutil
import sys
import importlib
from pathlib import Path
from typing import Iterable, List, Optional


APP_DATA_DIRNAME = ".music-to-midi"


def get_project_root() -> Path:
    return Path(__file__).resolve().parents[2]


def get_bundle_roots() -> List[Path]:
    """Return the source checkout root used for project-local assets."""
    return [get_project_root()]


def get_legacy_app_data_dir() -> Path:
    return Path.home() / APP_DATA_DIRNAME


def get_runtime_data_dir() -> Path:
    return get_legacy_app_data_dir()


def ensure_dir(path: Path) -> Path:
    path.mkdir(parents=True, exist_ok=True)
    return path


def get_logs_dir() -> Path:
    return ensure_dir(get_runtime_data_dir() / "logs")


def _find_existing_relative_path(relative_paths: Iterable[str]) -> Optional[Path]:
    for root in get_bundle_roots():
        for rel in relative_paths:
            candidate = root / rel
            if candidate.exists():
                return candidate
    return None


def get_resource_path(relative_path: str) -> Path:
    bundled = _find_existing_relative_path([relative_path])
    if bundled is not None:
        return bundled
    return get_project_root() / relative_path


def get_audio_separator_model_dir() -> Path:
    bundled = _find_existing_relative_path(
        [
            "models/audio-separator",
            "assets/models/audio-separator",
        ]
    )
    if bundled is not None:
        return bundled
    return ensure_dir(get_runtime_data_dir() / "models" / "audio-separator")


def get_yourmt3_source_dir() -> Optional[Path]:
    candidates = [
        "YourMT3/amt/src",
        "external/YourMT3/amt/src",
    ]
    bundled = _find_existing_relative_path(candidates)
    if bundled is not None:
        return bundled

    for base in (
        Path("YourMT3"),
        get_project_root() / "YourMT3",
        Path("external/YourMT3"),
        get_project_root() / "external/YourMT3",
    ):
        candidate = base / "amt" / "src"
        if candidate.exists():
            return candidate
    return None


def get_aria_amt_dir() -> Path:
    bundled = _find_existing_relative_path(
        [
            "models/aria_amt",
            "assets/models/aria_amt",
        ]
    )
    if bundled is not None:
        return bundled
    return ensure_dir(Path.home() / ".cache" / "music_ai_models" / "aria_amt")


def get_bytedance_piano_dir() -> Path:
    bundled = _find_existing_relative_path(
        [
            "models/bytedance_piano",
            "assets/models/bytedance_piano",
        ]
    )
    if bundled is not None:
        return bundled
    return ensure_dir(Path.home() / ".cache" / "music_ai_models" / "bytedance_piano")


def get_yourmt3_search_roots() -> List[Path]:
    roots: List[Path] = []

    for candidate in (
        _find_existing_relative_path(["models/yourmt3_all"]),
        _find_existing_relative_path(["models/yourmt3"]),
    ):
        if candidate is not None:
            roots.append(candidate)

    roots.append(get_runtime_data_dir() / "models" / "yourmt3_all")
    roots.append(Path.home() / ".cache" / "music_ai_models" / "yourmt3_all")

    unique: List[Path] = []
    seen: set[str] = set()
    for root in roots:
        key = str(root)
        if key not in seen:
            unique.append(root)
            seen.add(key)
    return unique


def get_yourmt3_download_root() -> Path:
    return ensure_dir(Path.home() / ".cache" / "music_ai_models" / "yourmt3_all")


def get_ffmpeg_bin_dir() -> Optional[Path]:
    candidate = _find_existing_relative_path(
        [
            "tools/ffmpeg/bin",
            "tools/ffmpeg",
            "ffmpeg/bin",
            "ffmpeg",
        ]
    )
    if candidate is not None:
        return candidate

    found = shutil.which("ffmpeg")
    if found:
        return Path(found).resolve().parent
    return None


def get_ffmpeg_executable() -> str:
    exe_name = "ffmpeg"
    bin_dir = get_ffmpeg_bin_dir()
    if bin_dir is not None:
        candidate = bin_dir / exe_name
        if candidate.exists():
            return str(candidate)

    found = shutil.which("ffmpeg")
    return found or "ffmpeg"


def get_ffprobe_executable() -> str:
    exe_name = "ffprobe"
    bin_dir = get_ffmpeg_bin_dir()
    if bin_dir is not None:
        candidate = bin_dir / exe_name
        if candidate.exists():
            return str(candidate)

    found = shutil.which("ffprobe")
    return found or "ffprobe"


def _get_existing_bundle_dirs(relative_dirs: Iterable[str]) -> List[Path]:
    candidates: List[Path] = []
    for root in get_bundle_roots():
        for relative_dir in relative_dirs:
            candidate = root / relative_dir
            if candidate.is_dir():
                candidates.append(candidate)

    unique: List[Path] = []
    seen: set[str] = set()
    for candidate in candidates:
        resolved = candidate.resolve()
        key = str(resolved)
        if key not in seen:
            unique.append(resolved)
            seen.add(key)
    return unique


def get_native_library_dirs() -> List[Path]:
    return _get_existing_bundle_dirs(("torch/lib",))


def get_audio_separator_native_library_dirs() -> List[Path]:
    return _get_existing_bundle_dirs(("onnxruntime/capi",))


def _prepend_path_entries(entries: Iterable[Path]) -> None:
    current_entries = [entry for entry in os.environ.get("PATH", "").split(os.pathsep) if entry]
    merged: List[str] = []
    seen: set[str] = set()

    for entry in [str(path) for path in entries] + current_entries:
        if entry and entry not in seen:
            merged.append(entry)
            seen.add(entry)

    if merged:
        os.environ["PATH"] = os.pathsep.join(merged)


def _preload_bundled_onnxruntime_libraries(entries: Iterable[Path]) -> None:
    capi_dirs = [
        entry for entry in entries
        if entry.name == "capi" and entry.parent.name == "onnxruntime"
    ]
    if not capi_dirs:
        return

    try:
        import ctypes
    except Exception:
        return

    rtld_global = getattr(ctypes, "RTLD_GLOBAL", 0)
    for capi_dir in capi_dirs:
        for pattern in ("libonnxruntime.so*", "libonnxruntime_providers_shared.so*"):
            for candidate in sorted(capi_dir.glob(pattern)):
                if not candidate.is_file():
                    continue
                try:
                    ctypes.CDLL(str(candidate), mode=rtld_global)
                except OSError:
                    continue


def _ensure_torch_loaded_before_onnxruntime() -> None:
    if "torch" in sys.modules:
        return
    try:
        importlib.import_module("torch")
    except Exception:
        return


def _bootstrap_ffmpeg_environment() -> None:
    ffmpeg_bin = get_ffmpeg_bin_dir()
    if ffmpeg_bin is not None:
        current_path = os.environ.get("PATH", "")
        ffmpeg_bin_str = str(ffmpeg_bin)
        if ffmpeg_bin_str not in current_path.split(os.pathsep):
            os.environ["PATH"] = ffmpeg_bin_str + os.pathsep + current_path

        ffmpeg_path = Path(ffmpeg_bin) / "ffmpeg"
        ffprobe_path = Path(ffmpeg_bin) / "ffprobe"
        if ffmpeg_path.exists():
            os.environ.setdefault("FFMPEG_BINARY", str(ffmpeg_path))
            os.environ.setdefault("IMAGEIO_FFMPEG_EXE", str(ffmpeg_path))
        if ffprobe_path.exists():
            os.environ.setdefault("FFPROBE_BINARY", str(ffprobe_path))


def bootstrap_runtime_environment() -> None:
    native_library_dirs = get_native_library_dirs()
    if native_library_dirs:
        _prepend_path_entries(native_library_dirs)

    _bootstrap_ffmpeg_environment()


def activate_audio_separator_runtime() -> None:
    # Load PyTorch before ONNX Runtime so both native stacks initialize in a
    # deterministic order when they coexist in the same process.
    torch_library_dirs = get_native_library_dirs()
    if torch_library_dirs:
        _prepend_path_entries(torch_library_dirs)

    _ensure_torch_loaded_before_onnxruntime()

    onnxruntime_library_dirs = get_audio_separator_native_library_dirs()
    if onnxruntime_library_dirs:
        _prepend_path_entries(onnxruntime_library_dirs)
        _preload_bundled_onnxruntime_libraries(onnxruntime_library_dirs)

    _bootstrap_ffmpeg_environment()
