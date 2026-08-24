from unittest.mock import patch

from src.utils.gpu_utils import get_optimal_batch_size


def test_mps_long_audio_uses_conservative_batch_size():
    with patch("src.utils.gpu_utils.ensure_mps_runtime_compatibility"):
        assert get_optimal_batch_size(700, "mps") == 4
        assert get_optimal_batch_size(300, "mps") == 6
        assert get_optimal_batch_size(60, "mps") == 8


def test_explicit_batch_size_override():
    assert get_optimal_batch_size(700, "mps", override=2) == 2
