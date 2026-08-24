from __future__ import annotations

import compileall
from pathlib import Path

from src.utils.yourmt3_source_identity import (
    PATCHED_YOURMT3_MANIFEST_FILE_COUNT,
    PATCHED_YOURMT3_MANIFEST_SHA256,
    validate_patched_yourmt3_source,
)


def test_controlled_yourmt3_inference_tree_has_exact_identity():
    digest, count = validate_patched_yourmt3_source("YourMT3/amt/src")
    assert digest == PATCHED_YOURMT3_MANIFEST_SHA256
    assert count == PATCHED_YOURMT3_MANIFEST_FILE_COUNT == 40


def test_controlled_yourmt3_inference_tree_is_syntax_valid_and_training_code_is_absent():
    root = Path("YourMT3/amt/src")
    assert compileall.compile_dir(root, quiet=1)
    assert not (root / "train.py").exists()
    assert not (root / "install_dataset.py").exists()
