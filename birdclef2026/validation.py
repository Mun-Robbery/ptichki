"""
Схема валидации и проверки согласованности таксономии с сабмитом.

Группировка: по `site` из имени soundscape (и при необходимости по file_id), чтобы не смешивать
сегменты одного файла между train и val при group split.
"""

from __future__ import annotations

import re
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.model_selection import GroupKFold

# Как в pantanal-distill notebook
SOUNDSCAPE_FNAME_RE = re.compile(
    r"BC2026_(?:Train|Test)_(\d+)_(S\d+)_(\d{8})_(\d{6})\.ogg",
    re.IGNORECASE,
)


def parse_soundscape_filename(name: str | Path) -> dict[str, str | int]:
    """
    Разбор имени файла soundscape.

    Пример: BC2026_Test_0001_S05_20250227_010002.ogg
    """
    stem = Path(name).name
    m = SOUNDSCAPE_FNAME_RE.fullmatch(stem)
    if not m:
        raise ValueError(f"Unexpected soundscape filename: {stem!r}")
    file_id_s, site, date_utc, time_utc = m.groups()
    file_id = int(file_id_s)
    return {
        "file_id": file_id,
        "site": site,
        "date_utc": date_utc,
        "time_utc": time_utc,
        "group_id": f"{site}_{file_id}",  # одна запись = один файл; int снимает ведущие нули
    }


def parse_row_id(row_id: str) -> tuple[str, int]:
    """row_id = <stem_without_ogg>_<end_sec> -> (stem, end_sec)."""
    if "_" not in row_id:
        raise ValueError(f"Bad row_id: {row_id!r}")
    last = row_id.rsplit("_", 1)[-1]
    if not last.isdigit():
        raise ValueError(f"Bad row_id suffix: {row_id!r}")
    stem = row_id[: -len(last) - 1]
    return stem, int(last)


def iter_segment_row_ids(stem: str, ends: tuple[int, ...] | None = None) -> list[str]:
    """12 row_id для одной минуты записи (концы окон 5..60)."""
    from .alignment import SEGMENT_END_TIMES

    e = ends if ends is not None else SEGMENT_END_TIMES
    return [f"{stem}_{t}" for t in e]


def load_taxonomy_primary_labels(taxonomy_csv: Path | str) -> list[str]:
    df = pd.read_csv(taxonomy_csv)
    if "primary_label" not in df.columns:
        raise ValueError("taxonomy.csv must contain primary_label")
    return df["primary_label"].astype(str).tolist()


def load_submission_species_columns(sample_submission_csv: Path | str) -> list[str]:
    df = pd.read_csv(sample_submission_csv, nrows=0)
    cols = [c for c in df.columns if c != "row_id"]
    return cols


def verify_taxonomy_vs_submission(
    taxonomy_csv: Path | str,
    sample_submission_csv: Path | str,
) -> None:
    """Проверяет, что порядок 234 классов в sample_submission совпадает с taxonomy."""
    tax_labels = load_taxonomy_primary_labels(taxonomy_csv)
    sub_cols = load_submission_species_columns(sample_submission_csv)
    if len(tax_labels) != len(sub_cols):
        raise AssertionError(
            f"Length mismatch: taxonomy {len(tax_labels)} vs submission {len(sub_cols)}"
        )
    if tax_labels != sub_cols:
        raise AssertionError("taxonomy primary_label order != sample_submission species columns")


def labels_csv_to_multihot_row(
    primary_label_cell: str,
    species_to_idx: dict[str, int],
    n_species: int,
) -> np.ndarray:
    """Одна строка разметки: semicolon-separated primary_label -> multihot."""
    out = np.zeros(n_species, dtype=np.float32)
    if pd.isna(primary_label_cell) or str(primary_label_cell).strip() == "":
        return out
    for part in str(primary_label_cell).split(";"):
        part = part.strip()
        if not part:
            continue
        if part not in species_to_idx:
            raise KeyError(f"Unknown label {part!r} — check taxonomy alignment")
        out[species_to_idx[part]] = 1.0
    return out


def soundscape_labels_dataframe_with_groups(
    train_soundscapes_labels_csv: Path | str,
) -> pd.DataFrame:
    """Добавляет колонки group_id, site, file_id из filename."""
    df = pd.read_csv(train_soundscapes_labels_csv)
    meta = df["filename"].apply(lambda fn: parse_soundscape_filename(fn))
    meta_df = pd.DataFrame(meta.tolist(), index=df.index)
    return pd.concat([df, meta_df], axis=1)


def make_group_kfold_indices(
    groups: np.ndarray,
    n_splits: int = 5,
    seed: int = 42,
) -> list[tuple[np.ndarray, np.ndarray]]:
    """Возвращает списки индексов (train_idx, val_idx) для каждого фолда."""
    gkf = GroupKFold(n_splits=n_splits)
    # GroupKFold не использует seed; детерминирован порядком групп
    out: list[tuple[np.ndarray, np.ndarray]] = []
    for train_idx, val_idx in gkf.split(np.zeros(len(groups)), groups=groups):
        out.append((train_idx, val_idx))
    return out


def competition_metric_note() -> str:
    return (
        "Метрика на лидерборде: уточните на странице соревнования Kaggle "
        "(для BirdCLEF обычно усреднение по видам / column-wise ROC-AUC). "
        "Локальную валидацию сверяйте с официальным описанием метрики."
    )
