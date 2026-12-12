"""Тести benchmark і генерації великого CSV."""

from pathlib import Path

import pytest

from kzp_lab06.benchmark import (
    format_megabytes,
    generate_large_csv,
    run_benchmark,
)
from kzp_lab06.loader import load_records


def test_generate_large_csv_creates_requested_record_count(
    tmp_path: Path,
) -> None:
    """Генератор створює задану кількість CSV-записів."""
    path = tmp_path / "benchmark.csv"

    generate_large_csv(
        path,
        record_count=100,
    )

    records = load_records(path)

    assert len(records) == 100


def test_generate_large_csv_rejects_zero_records(
    tmp_path: Path,
) -> None:
    """Нульова кількість записів відхиляється."""
    path = tmp_path / "benchmark.csv"

    with pytest.raises(
        ValueError,
        match="record_count",
    ):
        generate_large_csv(
            path,
            record_count=0,
        )


def test_generate_large_csv_rejects_negative_records(
    tmp_path: Path,
) -> None:
    """Від'ємна кількість записів відхиляється."""
    path = tmp_path / "benchmark.csv"

    with pytest.raises(
        ValueError,
        match="record_count",
    ):
        generate_large_csv(
            path,
            record_count=-1,
        )


def test_benchmark_results_are_equal(
    tmp_path: Path,
) -> None:
    """In-memory і streaming аналіз дають однаковий результат."""
    path = tmp_path / "benchmark.csv"

    generate_large_csv(
        path,
        record_count=1000,
    )

    benchmark = run_benchmark(path)

    assert benchmark["results_equal"] is True


def test_benchmark_contains_measurements(
    tmp_path: Path,
) -> None:
    """Benchmark повертає час і peak memory для обох підходів."""
    path = tmp_path / "benchmark.csv"

    generate_large_csv(
        path,
        record_count=1000,
    )

    benchmark = run_benchmark(path)

    for key in (
        "in_memory",
        "streaming",
    ):
        measurement = benchmark[key]

        assert isinstance(
            measurement,
            dict,
        )

        assert measurement["elapsed_seconds"] >= 0
        assert measurement["peak_bytes"] > 0


def test_format_megabytes() -> None:
    """Байти коректно переводяться в MiB."""
    assert format_megabytes(1024 * 1024) == pytest.approx(1.0)
