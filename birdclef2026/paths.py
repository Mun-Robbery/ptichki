"""
Пути к локальным данным соревнования.

Ожидаемая структура `data/` — как в разделе Files в описании конкурса
(`competiton_description.md` в корне репозитория):

- train_audio/
- train_soundscapes/
- test_soundscapes/  (может отсутствовать локально до сабмита)
- train.csv, train_soundscapes_labels.csv, taxonomy.csv, sample_submission.csv
- recording_location.txt (опционально)
"""

from __future__ import annotations

import os
from pathlib import Path

_REPO_ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = Path(os.environ.get("BIRDCLEF_DATA_DIR", _REPO_ROOT / "data")).resolve()


def competition_dir() -> Path:
    """Корень с train.csv, taxonomy.csv, sample_submission.csv."""
    return DATA_DIR


def require_competition_csvs(base: Path | None = None) -> Path:
    """Проверяет наличие ключевых CSV; возвращает base."""
    root = base or DATA_DIR
    need = ("sample_submission.csv", "taxonomy.csv")
    for name in need:
        p = root / name
        if not p.is_file():
            raise FileNotFoundError(f"Ожидался файл данных: {p}")
    return root
