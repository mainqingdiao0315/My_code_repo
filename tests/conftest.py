from __future__ import annotations

import os

import pytest


@pytest.fixture(scope="session", autouse=True)
def _isolated_inference_lock_dir(tmp_path_factory):
    lock_dir = tmp_path_factory.mktemp("accelerator-locks")
    previous = os.environ.get("MUSIC_TO_MIDI_INFERENCE_LOCK_DIR")
    os.environ["MUSIC_TO_MIDI_INFERENCE_LOCK_DIR"] = str(lock_dir)
    yield lock_dir
    if previous is None:
        os.environ.pop("MUSIC_TO_MIDI_INFERENCE_LOCK_DIR", None)
    else:
        os.environ["MUSIC_TO_MIDI_INFERENCE_LOCK_DIR"] = previous
