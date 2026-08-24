from __future__ import annotations

import os

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

import pytest
from PyQt6.QtWidgets import QApplication

from src.gui.widgets.track_panel import TrackPanel
from src.models.data_models import Config, MultiInstrumentModel, ProcessingMode


@pytest.fixture(scope="module")
def app():
    return QApplication.instance() or QApplication([])


def test_track_panel_lists_only_mps_capable_multi_instrument_backends(app):
    panel = TrackPanel()
    values = [panel.model_combo.itemData(i) for i in range(panel.model_combo.count())]
    assert values == [MultiInstrumentModel.YOURMT3.value, MultiInstrumentModel.MUSCRIPTOR.value]


def test_smart_mode_defaults_to_yourmt3(app):
    panel = TrackPanel()
    assert panel.get_processing_mode() == ProcessingMode.SMART.value
    assert panel.get_transcription_backend() == MultiInstrumentModel.YOURMT3.value


def test_muscriptor_hides_yourmt3_checkpoint_controls(app):
    panel = TrackPanel()
    panel.set_transcription_backend(MultiInstrumentModel.MUSCRIPTOR.value)
    assert panel._yourmt3_model_row.isHidden()
    assert not panel._muscriptor_model_row.isHidden()


def test_unknown_backend_is_rejected(app):
    panel = TrackPanel()
    with pytest.raises(ValueError):
        panel.set_transcription_backend("unknown")


def test_all_seven_product_modes_remain_available(app):
    panel = TrackPanel()
    values = [panel.mode_combo.itemData(i) for i in range(panel.mode_combo.count())]
    assert values == [
        ProcessingMode.SMART.value,
        ProcessingMode.VOCAL_SPLIT.value,
        ProcessingMode.SIX_STEM_SPLIT.value,
        ProcessingMode.PIANO_TRANSKUN.value,
        ProcessingMode.PIANO_TRANSKUN_V2_AUG.value,
        ProcessingMode.PIANO_ARIA_AMT.value,
        ProcessingMode.PIANO_BYTEDANCE_PEDAL.value,
    ]
