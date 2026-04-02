"""
Чеклист перед коммитом сабмит-ноутбука на Kaggle (Code Competition).
"""

from __future__ import annotations

from .alignment import KAGGLE_CPU_WALL_SEC, SUBMISSION_FILENAME


SUBMIT_CHECKLIST_ITEMS: tuple[str, ...] = (
    f"Время выполнения CPU-ноутбука ≤ {KAGGLE_CPU_WALL_SEC // 60} минут (90 мин).",
    "Интернет отключён: нет pip с PyPI, wget, API — только локальные wheel и Input datasets.",
    f"Выходной файл называется ровно {SUBMISSION_FILENAME!r}.",
    "Колонки submission совпадают с sample_submission.csv (row_id + 234 вида в нужном порядке).",
    "Все зависимости устанавливаются из /kaggle/input (например TF wheels), версия Python совместима с wheel (cp312 в публичных ноутбуках).",
    "Тест читает test_soundscapes из скрытого набора; локально — dry-run на train_soundscapes как в публичных ноутбуках.",
    "При ошибке сабмита: Code Competition FAQ и debugging doc на Kaggle.",
)


def format_checklist() -> str:
    lines = ["BirdCLEF 2026 — чеклист сабмита:", ""]
    for i, item in enumerate(SUBMIT_CHECKLIST_ITEMS, 1):
        lines.append(f"{i}. {item}")
    return "\n".join(lines)


if __name__ == "__main__":
    print(format_checklist())
