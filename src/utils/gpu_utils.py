"""Apple Silicon Metal (MPS) runtime detection and management."""

from __future__ import annotations

import os
from functools import lru_cache
from typing import Any, Optional


@lru_cache(maxsize=1)
def _get_torch():
    try:
        import torch

        return torch
    except ImportError:
        return None


def _mps_available() -> bool:
    torch = _get_torch()
    backend = getattr(getattr(torch, "backends", None), "mps", None)
    return bool(backend and backend.is_available())


def rewrite_accelerator_runtime_error(error: BaseException, device: Optional[str] = None) -> str:
    """Add an actionable Apple Metal hint without hiding the original error."""
    target = device or "mps"
    return (
        f"Apple Metal (MPS) 推理失败（设备 {target}）：{error}\n"
        "请确认使用 Apple Silicon Mac、macOS 13 或更高版本，以及项目固定的 macOS 环境。"
    )


def ensure_mps_runtime_compatibility(device: str = "mps") -> None:
    if str(device).strip().lower() != "mps":
        raise RuntimeError(f"本项目仅支持 Apple Metal (MPS)，收到设备 {device!r}")
    torch = _get_torch()
    if torch is None:
        raise RuntimeError("未安装 PyTorch，无法使用 Apple Metal (MPS)")
    if not _mps_available():
        raise RuntimeError("Apple Metal (MPS) 不可用；本项目需要 Apple Silicon Mac")
    try:
        probe = torch.ones(1, device="mps")
        _ = probe.add(1).cpu()
        synchronize = getattr(torch.mps, "synchronize", None)
        if callable(synchronize):
            synchronize()
    except Exception as exc:
        raise RuntimeError(rewrite_accelerator_runtime_error(exc, "mps")) from exc


def ensure_accelerator_runtime_compatibility(device: str) -> None:
    ensure_mps_runtime_compatibility(device)


def ensure_module_on_device(module: Any, device: str, label: str = "model") -> None:
    ensure_mps_runtime_compatibility(device)
    parameters = getattr(module, "parameters", None)
    if not callable(parameters):
        named_parameters = getattr(module, "named_parameters", None)
        parameters = (
            lambda: (value for _name, value in named_parameters())
            if callable(named_parameters)
            else None
        )
    if not callable(parameters):
        raise RuntimeError(f"无法验证 {label} 的设备位置")
    first = next(iter(parameters()), None)
    if first is None:
        buffers = getattr(module, "buffers", None)
        if not callable(buffers):
            named_buffers = getattr(module, "named_buffers", None)
            buffers = (
                lambda: (value for _name, value in named_buffers())
                if callable(named_buffers)
                else None
            )
        first = next(iter(buffers()), None) if callable(buffers) else None
    actual_device = getattr(first, "device", None)
    actual_type = str(getattr(actual_device, "type", actual_device or ""))
    if first is None or actual_type != "mps":
        raise RuntimeError(
            f"{label} 未驻留在 Apple Metal (MPS)：actual={actual_type or '<unknown>'}"
        )


def get_accelerator_type() -> str:
    return "mps" if _mps_available() else "unavailable"


def is_gpu_available() -> bool:
    return _mps_available()


def get_device(prefer_gpu: bool = True, gpu_index: int = 0) -> str:
    del prefer_gpu, gpu_index
    return "mps"


def get_gpu_count() -> int:
    return 1 if _mps_available() else 0


def get_gpu_info() -> list[dict[str, Any]]:
    if not _mps_available():
        return []
    return [{"index": 0, "name": "Apple Silicon GPU", "type": "mps", "device": "mps"}]


def get_memory_info(device: Optional[str] = None) -> Optional[tuple[float, float]]:
    del device
    try:
        import psutil

        memory = psutil.virtual_memory()
        total = memory.total / 1024**3
        available = memory.available / 1024**3
        return total - available, total
    except Exception:
        return None


def clear_gpu_memory() -> None:
    torch = _get_torch()
    if torch is None or not _mps_available():
        return
    synchronize = getattr(torch.mps, "synchronize", None)
    empty_cache = getattr(torch.mps, "empty_cache", None)
    if callable(synchronize):
        synchronize()
    if callable(empty_cache):
        empty_cache()


def get_accelerator_label() -> str:
    return "Apple Metal (MPS)" if _mps_available() else "Apple Metal (MPS) 不可用"


def diagnose_gpu() -> dict[str, Any]:
    return {
        "accelerator": get_accelerator_type(),
        "mps_available": _mps_available(),
        "device": "mps" if _mps_available() else None,
        "gpus": get_gpu_info(),
    }


def print_gpu_diagnosis() -> None:
    info = diagnose_gpu()
    print(f"Apple Metal (MPS): {'可用' if info['mps_available'] else '不可用'}")


def get_available_memory_gb(device: Optional[str] = None) -> float:
    info = get_memory_info(device)
    return float(info[1] - info[0]) if info else 0.0


def get_optimal_thread_count() -> int:
    count = os.cpu_count() or 4
    return max(2, min(count, 12))


def get_system_performance_profile() -> dict[str, Any]:
    device = get_device()
    memory = get_memory_info()
    total = float(memory[1]) if memory else 0.0
    tier = "high" if total >= 32 else "medium" if total >= 16 else "conservative"
    return {"device": device, "accelerator": "mps", "memory_gb": total, "tier": tier}


def get_optimal_batch_size(
    audio_duration: float = 0.0,
    device: Optional[str] = None,
    override: Optional[int] = None,
    **_: Any,
) -> int:
    if override is not None:
        return max(1, int(override))
    ensure_mps_runtime_compatibility(device or "mps")
    if audio_duration >= 600:
        return 4
    if audio_duration >= 180:
        return 6
    return 8


__all__ = [
    "clear_gpu_memory",
    "diagnose_gpu",
    "ensure_accelerator_runtime_compatibility",
    "ensure_module_on_device",
    "ensure_mps_runtime_compatibility",
    "get_accelerator_label",
    "get_accelerator_type",
    "get_available_memory_gb",
    "get_device",
    "get_gpu_count",
    "get_gpu_info",
    "get_memory_info",
    "get_optimal_batch_size",
    "get_optimal_thread_count",
    "get_system_performance_profile",
    "is_gpu_available",
    "print_gpu_diagnosis",
    "rewrite_accelerator_runtime_error",
]
