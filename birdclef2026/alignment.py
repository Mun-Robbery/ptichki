"""
Зафиксированные цели и ограничения среды BirdCLEF / Pantanal 2026.

Редактируйте значения под ваш рабочий процесс; импортируются в ноутбуки и скрипты.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Literal

# --- Официальные ограничения Kaggle Code Competition (CPU submit) ---
KAGGLE_CPU_WALL_SEC = 90 * 60  # 5400
SUBMISSION_FILENAME = "submission.csv"
SEGMENT_SECONDS = 5
SEGMENT_END_TIMES = tuple(range(5, 65, 5))  # 5..60, 12 окон на минуту


@dataclass
class ProjectGoals:
    """Цели и предпочтения по среде (заполните сами)."""

    # Цель на лидерборде: qualitative target, например "stable submit then improve macro-AUC"
    lb_goal: str = "Стабильный валидируемый сабмит → итерации по публичным рецептам (ProtoSSM / артефакты)."

    # Где основные эксперименты: kaggle_cpu | local_gpu | both
    primary_environment: Literal["kaggle_cpu", "local_gpu", "both"] = "both"

    # Есть ли локальная GPU для обучения/Perch вне 90-минутного лимита
    local_gpu_available: bool = True

    # Готовность заводить отдельные Kaggle datasets под веса / кэш / артефакты
    kaggle_extra_datasets_ok: bool = True

    # Бюджет времени на сессию (человеко-часы), опционально
    weekly_time_budget_hours: float | None = None

    notes: str = field(
        default_factory=lambda: (
            "Локальные CSV и аудио — в каталоге data/ (переменная BIRDCLEF_DATA_DIR для переопределения). "
            "Сценарии запусков на Kaggle: модуль birdclef2026.kaggle_runbook."
        )
    )


DEFAULT_GOALS = ProjectGoals()
