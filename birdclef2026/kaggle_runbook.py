"""
Что запускать на Kaggle vs локально (GPU дома / GPU Kaggle / CPU сабмит).

Сабмит засчитывается только с **CPU-ноутбука ≤ 90 минут** и без интернета.
GPU-ноутбук на Kaggle даёт **~1 минуту** при отправке — для зачёта LB не подходит,
но его можно использовать для **долгих прогонов** (обучение, кэш Perch, экспорт весов),
потом скачать артефакты и подключить как Input dataset к сабмит-ноутбуку.
"""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class KagglePlaybookItem:
    where: str  # local_gpu | kaggle_gpu | kaggle_cpu_submit
    title: str
    steps: tuple[str, ...]


PLAYBOOK: tuple[KagglePlaybookItem, ...] = (
    KagglePlaybookItem(
        "local_gpu",
        "Локальная GPU — основная площадка для экспериментов",
        (
            "Обучение голов (MLP / ProtoSSM), дистилляция, прототипы постобработки.",
            "Прогон Perch / экстракция эмбеддингов по train_audio и train_soundscapes (если хватает VRAM/диска).",
            "Локальная валидация по GroupKFold (см. birdclef2026.validation).",
            "Сохраняйте веса и конфиги в формате, совместимом с последующей загрузкой на Kaggle.",
        ),
    ),
    KagglePlaybookItem(
        "kaggle_gpu",
        "Kaggle Notebook с GPU — длительные задачи без привязки к домашней машине",
        (
            "Создайте Notebook, подключите Inputs: данные соревнования + TF 2.20 wheels + perch_v2_cpu (+ опционально кэш).",
            "Включите Accelerator: GPU, при необходимости High RAM.",
            "Запустите обучение или полный прогон Perch по soundscapes; сохраняйте в /kaggle/working/ (чекпойнты, .npz, .parquet).",
            "После прогона: Download outputs или оформите новый Dataset из /kaggle/working/ и подключите его к сабмит-ноутбуку.",
            "Не рассчитывайте на этот же GPU-ноутбук для финального Submit — см. kaggle_cpu_submit.",
        ),
    ),
    KagglePlaybookItem(
        "kaggle_cpu_submit",
        "Kaggle CPU — единственный путь к зачётному сабмиту",
        (
            "Notebook: Accelerator **None** (CPU), Internet **Off**.",
            "Подключите все Inputs: competition data, wheels, модель Perch, свои артефакты/кэш если нужны.",
            "Проверьте время end-to-end < 90 минут (лучше с запасом).",
            "Файл результата: submission.csv в корне вывода.",
            "Кнопка Submit активна только при выполнении правил Code Competition.",
        ),
    ),
)


def format_playbook_text() -> str:
    lines: list[str] = ["BirdCLEF 2026 — сценарии Kaggle / локально", ""]
    for item in PLAYBOOK:
        lines.append(f"## {item.where}: {item.title}")
        lines.append("")
        for s in item.steps:
            lines.append(f"- {s}")
        lines.append("")
    return "\n".join(lines).rstrip() + "\n"


if __name__ == "__main__":
    print(format_playbook_text())
