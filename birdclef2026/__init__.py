"""Утилиты и заготовки пайплайна BirdCLEF / Pantanal 2026."""

from .alignment import DEFAULT_GOALS, KAGGLE_CPU_WALL_SEC, ProjectGoals, SEGMENT_END_TIMES
from .datasets_inventory import KAGGLE_INPUTS, format_inventory_markdown
from .kaggle_runbook import PLAYBOOK, format_playbook_text
from .paths import DATA_DIR, competition_dir, require_competition_csvs
from .recipe_iteration import RECIPE_STEPS, estimate_submission_budget_note
from .submit_checklist import SUBMIT_CHECKLIST_ITEMS, format_checklist
from .validation import competition_metric_note, verify_taxonomy_vs_submission

__all__ = [
    "DATA_DIR",
    "DEFAULT_GOALS",
    "KAGGLE_CPU_WALL_SEC",
    "KAGGLE_INPUTS",
    "PLAYBOOK",
    "ProjectGoals",
    "RECIPE_STEPS",
    "SEGMENT_END_TIMES",
    "SUBMIT_CHECKLIST_ITEMS",
    "competition_dir",
    "competition_metric_note",
    "estimate_submission_budget_note",
    "format_checklist",
    "format_inventory_markdown",
    "format_playbook_text",
    "require_competition_csvs",
    "verify_taxonomy_vs_submission",
]
