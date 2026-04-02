# BirdCLEF / Pantanal 2026 — рабочие материалы

Реализация пунктов плана совместной работы: конфигурация целей, инвентарь Kaggle inputs, валидация, базовый сабмит, рецепт итераций, чеклист.

## Локальные данные (`data/`)

Структура должна соответствовать разделу **Files** в [competiton_description.md](../competiton_description.md):

| Путь | Содержимое |
|------|------------|
| `train_audio/` | Короткие записи видов (XC/iNat), 32 kHz, ogg |
| `train_soundscapes/` | Минутные записи с тех же площадок, что и тест |
| `test_soundscapes/` | ~600 минутных ogg (на Kaggle подставляется при скоринге; локально может не быть) |
| `train.csv` | Метаданные train_audio |
| `train_soundscapes_labels.csv` | Разметка сегментов 5 с для части train_soundscapes |
| `taxonomy.csv` | 234 класса → колонки сабмита |
| `sample_submission.csv` | Формат `submission.csv` |

Переопределение каталога: переменная окружения `BIRDCLEF_DATA_DIR`. В коде: `birdclef2026.paths.DATA_DIR`.

## Где что запускать (локальная GPU / Kaggle)

Кратко: **зачётный сабмит** — только **CPU-ноутбук Kaggle ≤ 90 мин**, без интернета. **GPU на Kaggle** удобен для долгих прогонов (обучение, кэш Perch), но при отправке GPU-ноутбука лимит времени для LB не подходит — артефакты скачиваете и подключаете как отдельный Input к CPU-сабмиту.

Полный текст сценариев:

```text
python -m birdclef2026.kaggle_runbook
```

## Установка

Из корня репозитория `jarvis_vault`:

```text
pip install -r requirements.txt
```

Импорт пакета (добавьте корень проекта в `PYTHONPATH` или установите в editable mode):

```text
set PYTHONPATH=%CD%
python -m birdclef2026.datasets_inventory
python -m birdclef2026.recipe_iteration
python -m birdclef2026.submit_checklist
```

## Модули

| Модуль | Назначение |
|--------|------------|
| `alignment.py` | Цели проекта (`ProjectGoals`), лимиты Kaggle, шаг окна 5 с |
| `datasets_inventory.py` | Таблица входных датасетов из `best_solutions/` |
| `validation.py` | Разбор имён soundscape, `row_id`, сверка taxonomy ↔ sample_submission, GroupKFold по `group_id` |
| `baseline_pipeline.py` | Минимальный CSV: все тестовые `.ogg` → 12 сегментов → константные вероятности |
| `recipe_iteration.py` | Этапы Perch → голова → постпроцесс → residual → ансамбль |
| `submit_checklist.py` | Чеклист перед сабмитом |
| `paths.py` | Корень данных `data/`, `BIRDCLEF_DATA_DIR` |
| `kaggle_runbook.py` | Сценарии: локальная GPU, Kaggle GPU, Kaggle CPU-сабмит |

## Базовый сабмит

Если `sample_submission.csv` и `taxonomy.csv` лежат в `data/`:

```text
python -m birdclef2026.baseline_pipeline
```

Или явный путь:

```text
python -m birdclef2026.baseline_pipeline --competition-dir "C:\path\to\birdclef-2026"
```

Сухой прогон с одним фиктивным `.ogg` (нужны те же CSV в `--competition-dir` или в `data/`):

```text
python -m birdclef2026.baseline_pipeline --dry-run
```

Публичные ноутбуки остаются в [`../best_solutions/`](../best_solutions/).
