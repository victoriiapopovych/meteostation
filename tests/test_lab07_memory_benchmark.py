"""Тести порівняння пам'яті словникової та об'єктної моделей."""

from pathlib import Path

from kzp_lab07.memory_benchmark import compare_memory


def test_memory_benchmark_uses_equal_results() -> None:
    result = compare_memory(Path("data/input.csv"))

    assert result["results_equal"] is True
    assert result["dict_peak_bytes"] > 0
    assert result["object_peak_bytes"] > 0


def test_memory_benchmark_works_with_large_control_csv(tmp_path: Path) -> None:
    path = tmp_path / "benchmark.csv"

    rows = [
        "date,temperature,humidity,pressure,wind",
    ]

    for index in range(10_000):
        day = index % 28 + 1
        rows.append(f"2026-09-{day:02d},18.5,62.0,1013.2,3.4")

    path.write_text("\n".join(rows) + "\n", encoding="utf-8")

    result = compare_memory(path)

    assert result["results_equal"] is True
    assert result["dict_peak_bytes"] > 0
    assert result["object_peak_bytes"] > 0
