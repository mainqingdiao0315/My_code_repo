from __future__ import annotations

import io
import os
import sys
from types import SimpleNamespace
from unittest.mock import patch

import pytest

from src import main as main_module


def test_gui_runtime_self_test_requires_mps_and_cpu_onnx_sidecar():
    fake_ort = SimpleNamespace(get_available_providers=lambda: ["CPUExecutionProvider"])
    with (
        patch.object(main_module, "_prepare_torch_runtime_before_pyqt"),
        patch.dict(sys.modules, {"onnxruntime": fake_ort}),
        patch("src.utils.gpu_utils.get_accelerator_type", return_value="mps"),
        patch("src.utils.gpu_utils.get_device", return_value="mps"),
        patch("src.utils.gpu_utils.ensure_accelerator_runtime_compatibility") as ensure,
        patch.object(main_module, "setup_logger", return_value=SimpleNamespace(info=lambda *_a: None, error=lambda *_a, **_k: None)),
        patch.object(main_module, "setup_chinese_environment"),
        patch("sys.stdout", new_callable=io.StringIO) as stdout,
    ):
        assert main_module._run_gui_runtime_self_test() == 0
    ensure.assert_called_once_with("mps")
    assert "Apple MPS" in stdout.getvalue()


def test_help_lists_only_supported_local_switches():
    with (
        patch.object(sys, "argv", ["MusicToMidi", "--help"]),
        patch("sys.stdout", new_callable=io.StringIO) as stdout,
        pytest.raises(SystemExit) as raised,
    ):
        main_module.main()
    assert raised.value.code == 0
    text = stdout.getvalue()
    assert "--self-test-gui-runtime" in text
    assert "--web-api" in text
    assert "removed_backend" not in text.lower()


def test_self_test_no_load_dispatches_before_gui_preload():
    with (
        patch.object(sys, "argv", ["MusicToMidi", "--self-test-no-load"]),
        patch.object(main_module, "_run_self_test", return_value=0) as run,
        patch.object(main_module, "_prepare_torch_runtime_before_pyqt") as preload,
        pytest.raises(SystemExit) as raised,
    ):
        main_module.main()
    assert raised.value.code == 0
    run.assert_called_once_with(
        success_message="SELF-TEST OK: YourMT3+ available without model load",
        load_model=False,
    )
    preload.assert_not_called()


def test_prepare_torch_runtime_loads_required_separator_runtime():
    fake_torch = SimpleNamespace()
    fake_torchaudio = SimpleNamespace()
    fake_ort = SimpleNamespace()
    separator_module = SimpleNamespace(Separator=object)
    with (
        patch.dict(
            sys.modules,
            {
                "torch": fake_torch,
                "torchaudio": fake_torchaudio,
                "onnxruntime": fake_ort,
                "audio_separator.separator": separator_module,
            },
        ),
        patch.object(main_module, "activate_audio_separator_runtime") as activate,
    ):
        main_module._prepare_torch_runtime_before_pyqt()
    activate.assert_called_once_with()
