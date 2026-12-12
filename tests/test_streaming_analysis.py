"""Тести потокового аналізу Lab 6."""

from pathlib import Path

import pytest

from kzp_lab06.streaming import (
    DEFAULT_BATCH_SIZE,
    analyze_in_memory,
    analyze_streaming,
)


HEADER = "date,temperature,humidity,pressure,wind\n"


def write_csv(
    tmp_path: Path,
    content: str,
) -> Path:
    """Створює тимчасовий CSV."""
    path = tmp_path / "input.csv"
    path.write_text(
        content,
        encoding="utf-8",
        newline="\n",
    )
    return path


def sample_csv() -> str:
    """Повертає контрольні дані метеостанції."""
    return (
        HEADER
        + "2026-09-01,18.5,62.0,1013.2,3.4\n"
        + "2026-09-02,-2.0,80.0,1005.0,7.8\n"
        + "2026-09-03,25.0,45.0,1018.6,1.2\n"
        + "2026-09-04,12.0,55.0,1008.5,5.0\n"
        + "2026-10-01,30.0,40.0,1015.0,6.2\n"
        + "2026-10-02,10.0,70.0,1009.0,4.0\n"
        + "2026-10-03,16.0,65.0,1011.0,8.0\n"
    )


def test_default_batch_size() -> None:
    """Типовий batch має фіксований розмір."""
    assert DEFAULT_BATCH_SIZE == 1024


def test_streaming_matches_in_memory(
    tmp_path: Path,
) -> None:
    """Streaming і базовий аналіз дають однаковий результат."""
    path = write_csv(
        tmp_path,
        sample_csv(),
    )

    expected = analyze_in_memory(path)
    actual = analyze_streaming(path)

    assert actual == expected


@pytest.mark.parametrize(
    "batch_size",
    [
        1,
        2,
        3,
        1024,
    ],
)
def test_streaming_result_does_not_depend_on_batch_size(
    tmp_path: Path,
    batch_size: int,
) -> None:
    """Результат не залежить від розміру batch."""
    path = write_csv(
        tmp_path,
        sample_csv(),
    )

    result = analyze_streaming(
        path,
        batch_size=batch_size,
    )

    assert result == analyze_in_memory(path)


def test_streaming_has_expected_variant_results(
    tmp_path: Path,
) -> None:
    """Streaming правильно обчислює показники варіанта 18."""
    path = write_csv(
        tmp_path,
        sample_csv(),
    )

    result = analyze_streaming(path)

    assert result["record_count"] == 7
    assert result["selected_count"] == 3

    assert result["unique_months"] == [
        "2026-09",
        "2026-10",
    ]

    assert result["min_temperature"] == -2.0
    assert result["max_temperature"] == 30.0

    averages = result["average_temperature_by_month"]

    assert isinstance(averages, dict)
    assert averages["2026-09"] == pytest.approx(13.375)
    assert averages["2026-10"] == pytest.approx(18.6666666667)


def test_streaming_boundary_wind_is_not_selected(
    tmp_path: Path,
) -> None:
    """wind == threshold не входить до строгого відбору."""
    path = write_csv(
        tmp_path,
        HEADER + "2026-09-01,10.0,60.0,1010.0,5.0\n",
    )

    result = analyze_streaming(
        path,
        threshold=5.0,
    )

    assert result["record_count"] == 1
    assert result["selected_count"] == 0


def test_streaming_empty_header_file(
    tmp_path: Path,
) -> None:
    """CSV лише із заголовком дає коректний порожній результат."""
    path = write_csv(
        tmp_path,
        HEADER,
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


@pytest.mark.parametrize(
    "batch_size",
    [
        0,
        -1,
    ],
)
def test_streaming_rejects_invalid_batch_size(
    tmp_path: Path,
    batch_size: int,
) -> None:
    """Нульовий або від'ємний batch_size відхиляється."""
    path = write_csv(
        tmp_path,
        sample_csv(),
    )

    with pytest.raises(
        ValueError,
        match="batch_size",
    ):
        analyze_streaming(
            path,
            batch_size=batch_size,
        )
