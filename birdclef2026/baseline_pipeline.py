"""
Минимальный end-to-end: список тестовых .ogg → row_id по 5-секундным окнам → submission.csv.

Без нейросети: равномерные вероятности (или константа), чтобы проверить формат и пайплайн путей.
"""

from __future__ import annotations

import argparse
import time
from pathlib import Path

import numpy as np
import pandas as pd

from .alignment import SUBMISSION_FILENAME
from .paths import DATA_DIR, require_competition_csvs
from .validation import iter_segment_row_ids, load_submission_species_columns, verify_taxonomy_vs_submission


def _resolve_competition_dir(explicit: Path | None) -> Path:
    root = (explicit or DATA_DIR).resolve()
    return require_competition_csvs(root)


def row_ids_for_test_directory(test_soundscapes_dir: Path) -> list[str]:
    rows: list[str] = []
    for path in sorted(test_soundscapes_dir.glob("*.ogg")):
        stem = path.stem
        rows.extend(iter_segment_row_ids(stem))
    return rows


def build_submission_dataframe(
    row_ids: list[str],
    species_columns: list[str],
    fill: float = 0.5,
) -> pd.DataFrame:
    n = len(row_ids)
    k = len(species_columns)
    data = {c: np.full(n, fill, dtype=np.float32) for c in species_columns}
    data["row_id"] = row_ids
    return pd.DataFrame(data, columns=["row_id"] + species_columns)


def run_baseline(
    competition_dir: Path,
    test_soundscapes_dir: Path | None = None,
    output_path: Path | None = None,
) -> Path:
    """
    competition_dir: каталог с sample_submission.csv, taxonomy.csv (как в Kaggle input).
    test_soundscapes_dir: по умолчанию competition_dir / test_soundscapes.
    """
    sample_path = competition_dir / "sample_submission.csv"
    tax_path = competition_dir / "taxonomy.csv"
    if not sample_path.is_file():
        raise FileNotFoundError(sample_path)
    if not tax_path.is_file():
        raise FileNotFoundError(tax_path)

    verify_taxonomy_vs_submission(tax_path, sample_path)
    species = load_submission_species_columns(sample_path)

    tdir = test_soundscapes_dir or (competition_dir / "test_soundscapes")
    if not tdir.is_dir():
        raise FileNotFoundError(
            f"test_soundscapes not found: {tdir}. For dry-run use --dry-run with no data."
        )

    row_ids = row_ids_for_test_directory(tdir)
    if not row_ids:
        raise RuntimeError(f"No .ogg files under {tdir}")

    sub = build_submission_dataframe(row_ids, species)
    out = output_path or (Path.cwd() / SUBMISSION_FILENAME)
    sub.to_csv(out, index=False)
    return out


def dry_run_with_synthetic_files(competition_dir: Path, workdir: Path) -> Path:
    """Создаёт один фиктивный .ogg и пишет submission.csv в workdir (для теста без полного датасета)."""
    fake_test = workdir / "test_soundscapes"
    fake_test.mkdir(parents=True, exist_ok=True)
    name = "BC2026_Test_0001_S05_20250227_010002.ogg"
    (fake_test / name).write_bytes(b"")

    return run_baseline(competition_dir, fake_test, workdir / SUBMISSION_FILENAME)


def main() -> None:
    p = argparse.ArgumentParser(description="BirdCLEF baseline: dummy probabilities, valid CSV shape.")
    p.add_argument(
        "--competition-dir",
        type=Path,
        default=None,
        help=f"Корень данных (sample_submission, taxonomy, …). По умолчанию: {DATA_DIR}",
    )
    p.add_argument("--test-dir", type=Path, default=None, help="test_soundscapes (optional).")
    p.add_argument("-o", "--output", type=Path, default=None)
    p.add_argument(
        "--dry-run",
        action="store_true",
        help="Создать временный test_soundscapes с одним пустым .ogg и записать submission.",
    )
    args = p.parse_args()
    cdir = _resolve_competition_dir(args.competition_dir)

    t0 = time.perf_counter()
    if args.dry_run:
        import tempfile

        with tempfile.TemporaryDirectory() as tmp:
            wd = Path(tmp)
            out = dry_run_with_synthetic_files(cdir, wd)
            # copy to cwd if output not set
            final = args.output or (Path.cwd() / SUBMISSION_FILENAME)
            final.write_bytes(out.read_bytes())
            print(f"Wrote {final} ({final.stat().st_size} bytes) [dry-run]")
    else:
        out = run_baseline(cdir, args.test_dir, args.output)
        print(f"Wrote {out} ({out.stat().st_size} bytes)")

    print(f"Elapsed {time.perf_counter() - t0:.2f}s")


if __name__ == "__main__":
    main()
