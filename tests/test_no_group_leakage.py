from __future__ import annotations

from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]


def test_source_labels_not_in_feature_list_used_by_code():
    from paper_b_rebuild.validation_core import CATEGORICAL_FEATURES, NUMERIC_FEATURES

    feats = set(NUMERIC_FEATURES + CATEGORICAL_FEATURES)
    assert "source" not in feats
    assert "reference_group" not in feats


def test_split_files_exist():
    sp = ROOT / "data" / "splits"
    assert (sp / "random_kfold_splits.csv").is_file()
    assert (sp / "reference_group_kfold_splits.csv").is_file()
    assert (sp / "leave_one_source_out_splits.csv").is_file()
