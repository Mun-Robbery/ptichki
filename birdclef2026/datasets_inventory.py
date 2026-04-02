"""
Инвентаризация Kaggle Input datasets, на которые опираются ноутбуки в best_solutions/.

Имена в столбце `hint` — подстроки путей или slug из HINT-переменных в ноутбуках;
на Kaggle UI датасеты могут называться иначе — ищите по содержимому (wheels, perch, artifacts).
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Sequence


@dataclass(frozen=True)
class KaggleInputRecord:
    role: str
    description: str
    path_or_hint: str
    source_notebooks: tuple[str, ...]


# Порядок: сначала обязательные для большинства пайплайнов, затем опциональные.
KAGGLE_INPUTS: Sequence[KaggleInputRecord] = (
    KaggleInputRecord(
        role="competition_data",
        description="Данные соревнования BirdCLEF+ 2026 (train_audio, train_soundscapes, sample_submission, taxonomy, …).",
        path_or_hint="birdclef-2026 или /kaggle/input/competitions/birdclef-2026",
        source_notebooks=("pantanal-distill-birdclef2026-improvement-a4dc68.ipynb", "protossm-v18-maximum-ensemble-artifact.ipynb", "birdclef-26-protossm-v5-resboosting-0-927-lb.ipynb"),
    ),
    KaggleInputRecord(
        role="tensorflow_2_20_wheels",
        description="Локальные wheel TensorFlow 2.20 + TensorBoard (Perch v2 StableHLO).",
        path_or_hint="notebooks/ashok205/tf-wheels/.../tensorflow-2.20.0-*.whl; HINT: bc26-tensorflow-2-20-0",
        source_notebooks=("pantanal-distill-birdclef2026-improvement-a4dc68.ipynb", "protossm-v18-maximum-ensemble-artifact.ipynb", "birdclef-26-protossm-v5-resboosting-0-927-lb.ipynb"),
    ),
    KaggleInputRecord(
        role="perch_v2_cpu",
        description="SavedModel Google bird vocalization classifier (Perch v2) для CPU.",
        path_or_hint="/kaggle/input/models/google/bird-vocalization-classifier/tensorflow2/perch_v2_cpu/1; HINT: perch_v2_cpu",
        source_notebooks=("pantanal-distill-birdclef2026-improvement-a4dc68.ipynb", "protossm-v18-maximum-ensemble-artifact.ipynb"),
    ),
    KaggleInputRecord(
        role="perch_cache_optional",
        description="Кэш полнофайловых выходов Perch: full_perch_meta.parquet, full_perch_arrays.npz (ускоряет повторные прогоны).",
        path_or_hint="/kaggle/input/perch-meta или jaejohn/perch-meta; HINT: PERCH_CACHE_HINT",
        source_notebooks=("pantanal-distill-birdclef2026-improvement-a4dc68.ipynb", "protossm-v18-maximum-ensemble-artifact.ipynb"),
    ),
    KaggleInputRecord(
        role="v18_artifacts_optional",
        description="Предэкспортированные веса/манифест ансамбля для thin-submit (artifacts_manifest.json и др.).",
        path_or_hint="yaroslavkholmirzayev/artifact-export-for-exp-015d/exp_015c_v18_artifacts; ARTIFACTS_HINT",
        source_notebooks=("protossm-v18-maximum-ensemble-artifact.ipynb",),
    ),
    KaggleInputRecord(
        role="kernel_dependency_note",
        description="Некоторые ноутбуки ссылаются на другой kernel/notebook как datasource (Kaggle metadata) — проверьте вкладку Input на копии ноутбука.",
        path_or_hint="(см. kaggle metadata в .ipynb)",
        source_notebooks=("birdclef-26-protossm-v5-resboosting-0-927-lb.ipynb",),
    ),
)


def format_inventory_markdown() -> str:
    lines = ["| Роль | Описание | Путь / hint | Источник |\n|---|---|---|---|"]
    for r in KAGGLE_INPUTS:
        nb = ", ".join(f"`{n}`" for n in r.source_notebooks)
        lines.append(f"| {r.role} | {r.description} | `{r.path_or_hint}` | {nb} |")
    return "\n".join(lines)


if __name__ == "__main__":
    print(format_inventory_markdown())
