"""Unit tests без полного датасета Kaggle."""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from birdclef2026.alignment import SEGMENT_END_TIMES
from birdclef2026.validation import (
    iter_segment_row_ids,
    make_group_kfold_indices,
    parse_row_id,
    parse_soundscape_filename,
)


def test_parse_soundscape_filename():
    m = parse_soundscape_filename("BC2026_Train_0001_S08_20250606_030007.ogg")
    assert m["file_id"] == 1
    assert m["site"] == "S08"
    assert m["group_id"] == "S08_1"


def test_iter_segment_row_ids():
    stem = "BC2026_Test_0001_S05_20250227_010002"
    r = iter_segment_row_ids(stem)
    assert len(r) == 12
    assert r[0].endswith("_5")
    assert r[-1].endswith("_60")
    assert SEGMENT_END_TIMES == tuple(range(5, 65, 5))


def test_parse_row_id_roundtrip():
    rid = "BC2026_Train_0001_S08_20250606_030007_20"
    stem, end = parse_row_id(rid)
    assert end == 20
    assert stem == "BC2026_Train_0001_S08_20250606_030007"


def test_group_kfold_deterministic():
    # три «файла», два сайта
    groups = np.array(["S01_1", "S01_2", "S02_1", "S02_2", "S02_3"])
    folds = make_group_kfold_indices(groups, n_splits=5)
    assert len(folds) == 5
    for tr, va in folds:
        assert set(tr) & set(va) == set()
        assert len(tr) + len(va) == len(groups)


def test_verify_taxonomy_submission_with_minimal_csvs(tmp_path):
    from birdclef2026.validation import verify_taxonomy_vs_submission

    tax = tmp_path / "taxonomy.csv"
    sub = tmp_path / "sample_submission.csv"
    labels = ["sp_a", "sp_b", "sp_c"]
    pd.DataFrame({"primary_label": labels}).to_csv(tax, index=False)
    pd.DataFrame({"row_id": ["x_5"], **{c: [0.0] for c in labels}}).to_csv(sub, index=False)

    verify_taxonomy_vs_submission(tax, sub)


def test_verify_taxonomy_mismatch_raises(tmp_path):
    from birdclef2026.validation import verify_taxonomy_vs_submission

    tax = tmp_path / "taxonomy.csv"
    sub = tmp_path / "sample_submission.csv"
    pd.DataFrame({"primary_label": ["a", "b"]}).to_csv(tax, index=False)
    pd.DataFrame({"row_id": ["x"], "a": [0.0], "c": [0.0]}).to_csv(sub, index=False)

    with pytest.raises(AssertionError):
        verify_taxonomy_vs_submission(tax, sub)
