from __future__ import annotations

import inspect
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

import src.utils.gpu_utils as gpu_utils
from src.core.aria_amt_transcriber import AriaAmtTranscriber
from src.core.bytedance_piano_transcriber import ByteDancePianoTranscriber
from src.core.miros_transcriber import MirosTranscriber
from src.core.beat_this_tracker import get_beat_this_checkpoint_path
from src.core.transkun_transcriber import TranskunTranscriber
from src.core.vocal_separator import _resolve_onnx_providers
from src.models.data_models import Config


class _FakeMpsTensor:
    device = SimpleNamespace(type="mps", index=None)

    def add(self, value: float):
        assert value == 1
        return self

    def cpu(self):
        return self

    @staticmethod
    def item():
        return 2.0


class _FakeMpsTorch:
    backends = SimpleNamespace(mps=SimpleNamespace(is_available=lambda: True))
    mps = SimpleNamespace(synchronize=lambda: None)

    @staticmethod
    def ones(_size, *, device):
        assert device == "mps"
        return _FakeMpsTensor()


def test_mps_runtime_probe_executes_kernel_reads_back_and_synchronizes(monkeypatch):
    calls = []
    fake_torch = _FakeMpsTorch()
    fake_torch.mps = SimpleNamespace(synchronize=lambda: calls.append("synchronize"))
    monkeypatch.setattr(gpu_utils, "_get_torch", lambda: fake_torch)

    gpu_utils.ensure_mps_runtime_compatibility("mps")

    assert calls == ["synchronize"]


def test_accelerator_validator_routes_mps_to_its_runtime_probe(monkeypatch):
    calls = []
    monkeypatch.setattr(
        gpu_utils,
        "ensure_mps_runtime_compatibility",
        lambda device: calls.append(device),
    )

    gpu_utils.ensure_accelerator_runtime_compatibility("mps")

    assert calls == ["mps"]


def test_piano_wrappers_select_an_explicit_mps_device():
    config = Config(use_gpu=True)
    with patch("src.core.transkun_transcriber.get_device", return_value="mps"), patch(
        "src.core.transkun_transcriber.ensure_accelerator_runtime_compatibility"
    ) as transkun_runtime:
        assert TranskunTranscriber(config)._resolve_runtime_device() == "mps"
        transkun_runtime.assert_called_once_with("mps")

    with patch("src.core.bytedance_piano_transcriber.get_device", return_value="mps"), patch(
        "src.core.bytedance_piano_transcriber.ensure_accelerator_runtime_compatibility"
    ) as bytedance_runtime:
        assert ByteDancePianoTranscriber(config)._resolve_runtime_device() == "mps"
        bytedance_runtime.assert_called_once_with("mps")

    with patch("src.core.aria_amt_transcriber.get_device", return_value="mps"), patch(
        "src.core.aria_amt_transcriber.ensure_accelerator_runtime_compatibility"
    ) as aria_runtime:
        assert AriaAmtTranscriber(config=config)._resolve_runtime_device() == "mps"
        aria_runtime.assert_called_once_with("mps")


def test_aria_non_cuda_path_accepts_mps_and_keeps_explicit_cache_setup():
    source = inspect.getsource(__import__("src.core.aria_amt_transcriber", fromlist=["*"]))
    assert 'target.type not in {"xpu", "mps"}' in source
    assert "_setup_aria_decoder_cache_on_accelerator(" in source


def test_polarformer_mps_request_is_an_explicit_cpu_onnx_boundary():
    ort = SimpleNamespace(get_available_providers=lambda: ["CPUExecutionProvider"])

    assert _resolve_onnx_providers("mps", ort) == ["CPUExecutionProvider"]


def test_miros_rejects_unvalidated_mps_instead_of_falling_back_to_cpu():
    source = inspect.getsource(MirosTranscriber.transcribe_to_midi)
    assert 'if device == "mps"' in source
    assert "请选择 YourMT3+ 或 MuScriptor 以使用 Metal 推理" in source


def test_macos_scripts_keep_models_untouched_and_disable_mps_cpu_fallback():
    root = Path(__file__).resolve().parents[1]
    installer = (root / "install_macos.sh").read_text(encoding="utf-8")
    launcher = (root / "run_macos.sh").read_text(encoding="utf-8")

    assert "download_" not in installer
    assert "MUSIC_TO_MIDI_ACCELERATOR=mps" in launcher
    assert "PYTORCH_ENABLE_MPS_FALLBACK=0" in launcher


def test_repository_models_directory_is_used_for_beat_this(monkeypatch, tmp_path):
    model_path = tmp_path / "models" / "beat_this" / "final0.ckpt"
    model_path.parent.mkdir(parents=True)
    model_path.write_bytes(b"checkpoint")
    monkeypatch.setattr("src.core.beat_this_tracker.is_frozen_app", lambda: False)
    monkeypatch.setattr("src.core.beat_this_tracker.get_project_root", lambda: tmp_path)

    assert get_beat_this_checkpoint_path() == model_path


def test_mps_model_residency_accepts_pytorchs_mps_zero_tensor_index(monkeypatch):
    class FakeTensor:
        device = SimpleNamespace(type="mps", index=0)

    class FakeModule:
        @staticmethod
        def named_parameters():
            return [("weight", FakeTensor())]

        @staticmethod
        def named_buffers():
            return []

    monkeypatch.setattr(
        gpu_utils,
        "_get_torch",
        lambda: SimpleNamespace(device=lambda name: SimpleNamespace(type=name, index=None)),
    )

    gpu_utils.ensure_module_on_device(FakeModule(), "mps", "Beat This model")
