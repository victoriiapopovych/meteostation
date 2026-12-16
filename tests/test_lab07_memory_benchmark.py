"""Тести порівняння пам'яті словникової та об'єктної моделей."""

from pathlib import Path

from kzp_lab07.memory_benchmark import compare_memory


def test_memory_benchmark_uses_equal_results() -> None:
    result = compare_memory(Path("data/input.csv"))

    assert result["results_equal"] is True
    assert result["dict_peak_bytes"] > 0
    assert result["object_peak_bytes"] > 0


def test_memory_benchmark_works_with_large_control_csv() -> None:
    result = compare_memory(Path("data/benchmark-input.csv"))

    assert result["results_equal"] is True
