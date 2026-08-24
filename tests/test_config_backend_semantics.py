from __future__ import annotations

import pytest

from src.models.data_models import Config, MultiInstrumentModel, ProcessingMode


def test_default_backend_is_yourmt3():
    config = Config()
    assert config.transcription_backend == MultiInstrumentModel.YOURMT3.value
    assert config.multi_instrument_model == MultiInstrumentModel.YOURMT3.value


@pytest.mark.parametrize("backend", ("yourmt3", "muscriptor"))
def test_supported_multi_instrument_backends_round_trip(backend):
    config = Config.from_dict(
        {"transcription_backend": backend, "multi_instrument_model": backend}
    )
    assert config.transcription_backend == backend
    assert config.multi_instrument_model == backend


def test_removed_backend_is_rejected():
    with pytest.raises(ValueError, match="invalid transcription_backend"):
        Config.from_dict(
            {
                "transcription_backend": "removed_backend",
                "multi_instrument_model": "removed_backend",
            }
        )


def test_dedicated_piano_mode_preserves_supported_multi_backend():
    config = Config.from_dict(
        {
            "processing_mode": ProcessingMode.PIANO_ARIA_AMT.value,
            "transcription_backend": "aria_amt",
            "multi_instrument_model": MultiInstrumentModel.MUSCRIPTOR.value,
        }
    )
    assert config.processing_mode == ProcessingMode.PIANO_ARIA_AMT.value
    assert config.transcription_backend == MultiInstrumentModel.MUSCRIPTOR.value
