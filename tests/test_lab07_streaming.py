"""Тести потокового аналізу об'єктної моделі Lab 7."""

from pathlib import Path

import pytest

from kzp_lab07.streaming import analyze_in_memory, analyze_streaming


INPUT_PATH = Path("data/input.csv")


def test_streaming_equals_in_memory() -> None:
    assert analyze_streaming(INPUT_PATH) == analyze_in_memory(INPUT_PATH)


@pytest.mark.parametrize("batch_size", [1, 2, 3, 100])
def test_streaming_result_is_independent_of_batch_size(
    batch_size: int,
) -> None:
    result = analyze_streaming(INPUT_PATH, batch_size=batch_size)

    assert result == analyze_in_memory(INPUT_PATH)


def test_streaming_preserves_lab6_values() -> None:
    result = analyze_streaming(INPUT_PATH)

    assert result["record_count"] == 7
    assert result["selected_count"] == 3
    assert result["unique_months"] == ["2026-09", "2026-10"]
    assert result["min_temperature"] == -2.0
    assert result["max_temperature"] == 30.0

    averages = result["average_temperature_by_month"]

    assert averages["2026-09"] == pytest.approx(13.375)
    assert averages["2026-10"] == pytest.approx(18.6666666667)


def test_streaming_custom_threshold() -> None:
    result = analyze_streaming(INPUT_PATH, threshold=7.0)

    assert result["selected_count"] == 2


def test_streaming_rejects_non_positive_batch_size() -> None:
    with pytest.raises(ValueError, match="batch_size"):
        analyze_streaming(INPUT_PATH, batch_size=0)


def test_streaming_handles_header_only_file(tmp_path: Path) -> None:
    path = tmp_path / "empty.csv"
    path.write_text(
        "date,temperature,humidity,pressure,wind\n",
        encoding="utf-8",
    )

    result = analyze_streaming(path)

    assert result == {
        "record_count": 0,
        "selected_count": 0,
        "unique_months": [],
        "average_temperature_by_month": {},
        "min_temperature": None,
        "max_temperature": None,
    }
