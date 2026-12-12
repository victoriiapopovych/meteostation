"""Тести аналізу погодних даних для Lab 6."""

from datetime import date

import pytest

from kzp_lab06.analysis import (
    DEFAULT_WIND_THRESHOLD,
    average_temperature_by_month,
    filter_by_wind,
    summarize,
    temperature_extremes,
    unique_months,
)
from kzp_lab06.errors import DataError
from kzp_lab06.loader import WeatherRecord


def make_record(
    day: date,
    temperature: float,
    wind: float,
    humidity: float = 60.0,
    pressure: float = 1010.0,
) -> WeatherRecord:
    """Створює тестовий погодний запис."""
    return {
        "date": day,
        "temperature": temperature,
        "humidity": humidity,
        "pressure": pressure,
        "wind": wind,
    }


@pytest.fixture
def records() -> list[WeatherRecord]:
    """Повертає контрольний набір погодних записів."""
    return [
        make_record(date(2026, 9, 1), 18.5, 3.4),
        make_record(date(2026, 9, 2), -2.0, 7.8),
        make_record(date(2026, 9, 3), 25.0, 1.2),
        make_record(date(2026, 9, 4), 12.0, 5.0),
        make_record(date(2026, 10, 1), 30.0, 6.2),
        make_record(date(2026, 10, 2), 10.0, 4.0),
        make_record(date(2026, 10, 3), 16.0, 8.0),
    ]


def test_default_wind_threshold_is_five() -> None:
    """Типовий поріг швидкості вітру дорівнює 5.0."""
    assert DEFAULT_WIND_THRESHOLD == 5.0


def test_filter_by_wind_uses_default_threshold(
    records: list[WeatherRecord],
) -> None:
    """Відбір залишає лише записи з wind > 5.0."""
    selected = filter_by_wind(records)

    assert len(selected) == 3
    assert [record["wind"] for record in selected] == [
        7.8,
        6.2,
        8.0,
    ]


def test_filter_by_wind_excludes_boundary(
    records: list[WeatherRecord],
) -> None:
    """Запис із wind == threshold не проходить строгий відбір."""
    selected = filter_by_wind(records, 5.0)

    assert all(record["wind"] != 5.0 for record in selected)


def test_filter_by_wind_supports_custom_threshold(
    records: list[WeatherRecord],
) -> None:
    """Користувацький поріг змінює результат відбору."""
    selected = filter_by_wind(records, 7.0)

    assert len(selected) == 2
    assert [record["wind"] for record in selected] == [
        7.8,
        8.0,
    ]


def test_filter_by_wind_can_return_empty_list(
    records: list[WeatherRecord],
) -> None:
    """Для великого порога результат відбору може бути порожнім."""
    assert filter_by_wind(records, 100.0) == []


def test_filter_by_wind_does_not_mutate_input(
    records: list[WeatherRecord],
) -> None:
    """Відбір не змінює початкову колекцію."""
    original = list(records)

    filter_by_wind(records)

    assert records == original


def test_average_temperature_by_month(
    records: list[WeatherRecord],
) -> None:
    """Середня температура правильно групується за місяцем."""
    averages = average_temperature_by_month(records)

    assert list(averages) == [
        "2026-09",
        "2026-10",
    ]

    assert averages["2026-09"] == pytest.approx(13.375)
    assert averages["2026-10"] == pytest.approx(18.6666666667)


def test_average_temperature_by_month_empty_input() -> None:
    """Для порожнього списку повертається порожній словник."""
    assert average_temperature_by_month([]) == {}


def test_unique_months_removes_duplicates(
    records: list[WeatherRecord],
) -> None:
    """Множина містить лише унікальні місяці."""
    months = unique_months(records)

    assert months == {
        "2026-09",
        "2026-10",
    }


def test_unique_months_empty_input() -> None:
    """Для порожнього списку повертається порожня множина."""
    assert unique_months([]) == set()


def test_temperature_extremes(
    records: list[WeatherRecord],
) -> None:
    """Визначаються мінімальна та максимальна температури."""
    minimum, maximum = temperature_extremes(records)

    assert minimum == -2.0
    assert maximum == 30.0


def test_temperature_extremes_rejects_empty_input() -> None:
    """Для порожнього списку min/max не визначаються."""
    with pytest.raises(
        DataError,
        match="список записів порожній",
    ):
        temperature_extremes([])


def test_summarize_uses_args(
    records: list[WeatherRecord],
) -> None:
    """Метрики передаються через *args."""
    result = summarize(
        records,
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


def test_summarize_uses_kwargs_for_labels(
    records: list[WeatherRecord],
) -> None:
    """Назви результатів можна передавати через **kwargs."""
    result = summarize(
        records,
        "min_temperature",
        "max_temperature",
        min_temperature="minimum",
        max_temperature="maximum",
    )

    assert result == {
        "minimum": -2.0,
        "maximum": 30.0,
    }


def test_summarize_supports_custom_threshold(
    records: list[WeatherRecord],
) -> None:
    """Типовий параметр threshold можна перевизначити."""
    result = summarize(
        records,
        "selected_count",
        threshold=7.0,
    )

    assert result == {
        "selected_count": 2,
    }


def test_summarize_rejects_unknown_metric(
    records: list[WeatherRecord],
) -> None:
    """Невідома метрика завершується зрозумілою помилкою."""
    with pytest.raises(
        ValueError,
        match="Невідома метрика",
    ):
        summarize(
            records,
            "unknown_metric",
        )


def test_analysis_rejects_invalid_date_type() -> None:
    """Analysis не приймає нетипізовану дату."""
    record: WeatherRecord = {
        "date": "2026-09-01",
        "temperature": 18.5,
        "humidity": 62.0,
        "pressure": 1013.2,
        "wind": 3.4,
    }

    with pytest.raises(
        DataError,
        match="datetime.date",
    ):
        unique_months([record])


def test_analysis_rejects_non_numeric_wind() -> None:
    """Analysis перевіряє числовий тип wind."""
    record: WeatherRecord = {
        "date": date(2026, 9, 1),
        "temperature": 18.5,
        "humidity": 62.0,
        "pressure": 1013.2,
        "wind": "strong",
    }

    with pytest.raises(
        DataError,
        match="wind",
    ):
        filter_by_wind([record])
