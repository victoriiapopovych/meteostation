"""Тести аналізу об'єктної моделі Lab 7."""

from datetime import date

import pytest

from kzp_lab07.analysis import (
    average_temperature_by_month,
    dangerous_days,
    filter_by_wind,
    summarize,
    temperature_extremes,
    unique_months,
)
from kzp_lab07.errors import DataError
from kzp_lab07.models import DailyReading, StormReading


def sample_records() -> list[DailyReading | StormReading]:
    """Повертає контрольні записи метеостанції."""
    return [
        DailyReading(date(2026, 9, 1), 18.5, 62.0, 1013.2, 3.4),
        StormReading(date(2026, 9, 2), -2.0, 80.0, 1005.0, 7.8),
        DailyReading(date(2026, 9, 3), 25.0, 45.0, 1018.6, 1.2),
        DailyReading(date(2026, 9, 4), 12.0, 55.0, 1008.5, 5.0),
        StormReading(date(2026, 10, 1), 30.0, 40.0, 1015.0, 6.2),
        DailyReading(date(2026, 10, 2), 10.0, 70.0, 1009.0, 4.0),
        StormReading(date(2026, 10, 3), 16.0, 65.0, 1011.0, 8.0),
    ]


def test_filter_by_wind_preserves_lab6_result() -> None:
    selected = filter_by_wind(sample_records())

    assert len(selected) == 3
    assert [record.date for record in selected] == [
        date(2026, 9, 2),
        date(2026, 10, 1),
        date(2026, 10, 3),
    ]


def test_wind_equal_to_threshold_is_not_selected() -> None:
    records = sample_records()

    selected = filter_by_wind(records)

    assert date(2026, 9, 4) not in {record.date for record in selected}


def test_average_temperature_by_month_preserves_lab6_values() -> None:
    result = average_temperature_by_month(sample_records())

    assert result["2026-09"] == pytest.approx(13.375)
    assert result["2026-10"] == pytest.approx(18.6666666667)


def test_unique_months_preserves_lab6_values() -> None:
    assert unique_months(sample_records()) == {"2026-09", "2026-10"}


def test_temperature_extremes_preserve_lab6_values() -> None:
    assert temperature_extremes(sample_records()) == (-2.0, 30.0)


def test_temperature_extremes_reject_empty_input() -> None:
    with pytest.raises(DataError, match="список записів порожній"):
        temperature_extremes([])


def test_dangerous_days_uses_polymorphic_danger_index() -> None:
    summary = dangerous_days(sample_records())

    assert summary.total_readings == 7
    assert summary.dangerous_dates == (
        date(2026, 9, 2),
        date(2026, 10, 3),
    )


def test_dangerous_days_handles_empty_input() -> None:
    summary = dangerous_days([])

    assert summary.total_readings == 0
    assert summary.dangerous_dates == ()


def test_summarize_preserves_existing_metrics() -> None:
    result = summarize(
        sample_records(),
        "record_count",
        "selected_count",
        "min_temperature",
        "max_temperature",
    )

    assert result == {
        "record_count": 7,
        "selected_count": 3,
        "min_temperature": -2.0,
        "max_temperature": 30.0,
    }


def test_summarize_supports_custom_labels() -> None:
    result = summarize(
        sample_records(),
        "min_temperature",
        min_temperature="minimum",
    )

    assert result == {"minimum": -2.0}


def test_summarize_rejects_unknown_metric() -> None:
    with pytest.raises(ValueError, match="Невідома метрика"):
        summarize(sample_records(), "unknown")
