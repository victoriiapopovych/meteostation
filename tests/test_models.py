"""Тести об'єктної моделі метеостанції Lab 7."""

from dataclasses import FrozenInstanceError
from datetime import date

import pytest

from kzp_lab07.models import (
    DangerSummary,
    DangerousReading,
    DailyReading,
    StormReading,
)


def make_daily(**changes: object) -> DailyReading:
    """Створює типовий DailyReading для тестів."""
    values = {
        "reading_date": date(2026, 9, 1),
        "temperature": 18.5,
        "humidity": 62.0,
        "pressure": 1013.2,
        "wind": 3.4,
    }
    values.update(changes)
    return DailyReading(**values)


def make_storm(**changes: object) -> StormReading:
    """Створює типовий StormReading для тестів."""
    values = {
        "reading_date": date(2026, 9, 2),
        "temperature": -2.0,
        "humidity": 80.0,
        "pressure": 1005.0,
        "wind": 7.8,
    }
    values.update(changes)
    return StormReading(**values)


@pytest.mark.parametrize("value", [50.0, 0.0, 100.0])
def test_humidity_accepts_valid_values(value: float) -> None:
    reading = make_daily(humidity=value)

    assert reading.humidity == value


@pytest.mark.parametrize("value", [-0.1, 100.1])
def test_humidity_rejects_invalid_values(value: float) -> None:
    with pytest.raises(ValueError):
        make_daily(humidity=value)


@pytest.mark.parametrize("value", [float("nan"), float("inf"), float("-inf")])
def test_humidity_rejects_non_finite_values(value: float) -> None:
    with pytest.raises(ValueError):
        make_daily(humidity=value)


def test_temperature_rejects_value_below_absolute_zero() -> None:
    with pytest.raises(ValueError):
        make_daily(temperature=-273.16)


@pytest.mark.parametrize(
    ("field", "value"),
    [
        ("pressure", -0.1),
        ("wind", -0.1),
    ],
)
def test_non_negative_fields_reject_negative_values(
    field: str,
    value: float,
) -> None:
    with pytest.raises(ValueError):
        make_daily(**{field: value})


def test_daily_danger_index_uses_wind_and_pressure() -> None:
    reading = make_daily(pressure=1003.25, wind=4.0)

    assert reading.danger_index() == pytest.approx(5.0)


def test_storm_danger_index_uses_stronger_formula() -> None:
    reading = make_storm(pressure=1003.25, wind=4.0)

    assert reading.danger_index() == pytest.approx(8.0)


def test_subtypes_use_different_danger_formulas() -> None:
    daily = make_daily(pressure=1000.0, wind=7.0)
    storm = make_storm(pressure=1000.0, wind=7.0)

    assert storm.danger_index() > daily.danger_index()


def test_equal_objects_of_same_subtype_are_equal() -> None:
    first = make_daily()
    second = make_daily()

    assert first == second


def test_objects_of_different_subtypes_are_not_equal() -> None:
    daily = make_daily()
    storm = StormReading(
        daily.date,
        daily.temperature,
        daily.humidity,
        daily.pressure,
        daily.wind,
    )

    assert daily != storm


def test_weather_reading_is_not_equal_to_unrelated_object() -> None:
    assert make_daily() != object()


def test_str_contains_human_readable_values() -> None:
    text = str(make_daily())

    assert "2026-09-01" in text
    assert "temperature=18.50" in text
    assert "wind=3.40" in text


def test_repr_contains_concrete_type_and_fields() -> None:
    text = repr(make_storm())

    assert text.startswith("StormReading(")
    assert "pressure=1005.0" in text
    assert "wind=7.8" in text


def test_sort_key_orders_readings_by_date() -> None:
    later = make_daily(reading_date=date(2026, 10, 1))
    earlier = make_daily(reading_date=date(2026, 9, 1))

    result = sorted([later, earlier], key=lambda reading: reading.sort_key())

    assert result == [earlier, later]


def test_danger_summary_is_value_object() -> None:
    dates = (date(2026, 9, 2), date(2026, 10, 3))

    first = DangerSummary(total_readings=7, dangerous_dates=dates)
    second = DangerSummary(total_readings=7, dangerous_dates=dates)

    assert first == second


def test_danger_summary_is_frozen() -> None:
    summary = DangerSummary(total_readings=7, dangerous_dates=())

    with pytest.raises(FrozenInstanceError):
        summary.total_readings = 8


def test_daily_reading_matches_protocol() -> None:
    assert isinstance(make_daily(), DangerousReading)


def test_storm_reading_matches_protocol() -> None:
    assert isinstance(make_storm(), DangerousReading)
