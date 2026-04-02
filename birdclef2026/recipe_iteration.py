"""
Пошаговое усиление пайплайна (как в плане) с контролем рантайма сабмита.

Используйте как чеклист при интеграции кода из best_solutions/*.ipynb.
"""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class RecipeStep:
    step_id: int
    name: str
    description: str
    runtime_risk: str  # low | medium | high


RECIPE_STEPS: tuple[RecipeStep, ...] = (
    RecipeStep(
        1,
        "Perch embeddings",
        "Загрузка SavedModel perch_v2_cpu, извлечение эмбеддингов по окнам или по полному файлу с кэшем.",
        "high",
    ),
    RecipeStep(
        2,
        "Head (MLP / ProtoSSM)",
        "Классификация 234 классов по последовательности окон; обучение офлайн или загрузка артефактов.",
        "high",
    ),
    RecipeStep(
        3,
        "Postprocess",
        "Сглаживание по времени, rank-aware suppression, калибровка — дешёвые операции над матрицей предсказаний.",
        "low",
    ),
    RecipeStep(
        4,
        "Residual / second pass",
        "Второй проход SSM по остаткам (как в v5) — добавляет forward pass; замерять на полном тесте.",
        "medium",
    ),
    RecipeStep(
        5,
        "Ensemble + artifacts",
        "Несколько голов или чекпойнтов; thin-submit через предэкспортированные веса (v18).",
        "medium",
    ),
)


def estimate_submission_budget_note() -> str:
    from .alignment import KAGGLE_CPU_WALL_SEC

    return (
        f"Лимит Kaggle CPU: {KAGGLE_CPU_WALL_SEC}s. "
        "Загрузка ~600 файлов — порядка нескольких минут; оставьте запас на Perch+голову. "
        "Профилируйте один полный прогон перед сабмитом."
    )


def print_recipe() -> None:
    print(estimate_submission_budget_note())
    print()
    for s in RECIPE_STEPS:
        print(f"{s.step_id}. [{s.runtime_risk}] {s.name}: {s.description}")


if __name__ == "__main__":
    print_recipe()
