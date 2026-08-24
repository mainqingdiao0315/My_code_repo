"""Small compatibility layer for running audio-separator on Apple Metal."""

from __future__ import annotations

import inspect
import logging
from typing import Any, Callable, Optional, TypeVar

from src.utils.gpu_utils import (
    ensure_accelerator_runtime_compatibility,
    ensure_module_on_device,
    get_device,
)
from src.utils.runtime_paths import activate_audio_separator_runtime

_ENSEMBLE_PRESET_PREFIX = "ensemble:"
T = TypeVar("T")


def get_separator_cls():
    activate_audio_separator_runtime()
    from audio_separator.separator import Separator

    return Separator


def _force_separator_device(separator: Any, target_device: Optional[str]) -> Any:
    import torch

    device = str(target_device or get_device()).strip().lower()
    ensure_accelerator_runtime_compatibility(device)
    separator.torch_device = torch.device("mps")
    # ONNX Runtime has no Metal execution provider. ONNX-only helper models use
    # its CPU provider, while all PyTorch separation models are forced to MPS.
    separator.onnx_execution_provider = ["CPUExecutionProvider"]
    return separator


def _validate_loaded_separator_device(separator: Any) -> None:
    model_instance = getattr(separator, "model_instance", None)
    model = getattr(model_instance, "model_run", None)
    if model is not None:
        ensure_module_on_device(model, "mps", "audio-separator model")


def _parse_ensemble_preset(model_name: str) -> Optional[str]:
    spec = str(model_name or "").strip()
    if not spec.lower().startswith(_ENSEMBLE_PRESET_PREFIX):
        return None
    preset = spec[len(_ENSEMBLE_PRESET_PREFIX) :].strip()
    return preset or None


def _separator_supports_kwarg(separator_cls: Any, kwarg: str) -> bool:
    try:
        signature = inspect.signature(separator_cls.__init__)
    except (TypeError, ValueError):
        return False
    return any(
        parameter.kind == inspect.Parameter.VAR_KEYWORD or parameter.name == kwarg
        for parameter in signature.parameters.values()
    )


def _separator_kwargs_for_model(
    separator_cls: Any,
    separator_kwargs: dict[str, Any],
    model_name: str,
) -> dict[str, Any]:
    preset = _parse_ensemble_preset(model_name)
    if preset is None:
        return dict(separator_kwargs)
    if not _separator_supports_kwarg(separator_cls, "ensemble_preset"):
        raise RuntimeError(
            "audio-separator runtime does not support ensemble_preset; "
            "install audio-separator >= 0.44.x for quality-first RoFormer ensembles"
        )
    kwargs = dict(separator_kwargs)
    kwargs["ensemble_preset"] = preset
    return kwargs


def _load_separator_model(separator: Any, model_name: str) -> None:
    if _parse_ensemble_preset(model_name) is not None:
        separator.load_model()
    else:
        separator.load_model(model_name)


def execute_audio_separator_job(
    separator_cls: Any,
    *,
    separator_kwargs: dict[str, Any],
    model_name: str,
    action: Callable[[Any], T],
    logger: logging.Logger,
    progress_callback: Optional[Callable[[float, str], None]] = None,
    fallback_progress: Optional[tuple[float, str]] = None,
    allow_cpu_fallback: bool = False,
    target_device: Optional[str] = None,
    prepare_separator: Optional[Callable[[Any], None]] = None,
    after_load: Optional[Callable[[Any], None]] = None,
) -> tuple[Any, T, bool, Optional[str]]:
    del logger, progress_callback, fallback_progress, allow_cpu_fallback
    separator = separator_cls(
        **_separator_kwargs_for_model(separator_cls, separator_kwargs, model_name)
    )
    _force_separator_device(separator, target_device)
    if prepare_separator is not None:
        prepare_separator(separator)
    _load_separator_model(separator, model_name)
    _validate_loaded_separator_device(separator)
    if after_load is not None:
        after_load(separator)
    result = action(separator)
    return separator, result, False, None


__all__ = ["execute_audio_separator_job", "get_separator_cls"]
