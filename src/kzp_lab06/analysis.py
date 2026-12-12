"""Аналіз погодних даних для Lab 6, варіант 18."""

from datetime import date

from kzp_lab06.errors import DataError
from kzp_lab06.loader import WeatherRecord


DEFAULT_WIND_THRESHOLD = 5.0


def filter_by_wind(
    records: list[WeatherRecord],
    threshold: float = DEFAULT_WIND_THRESHOLD,
) -> list[WeatherRecord]:
    """Повертає записи, у яких швидкість вітру більша за поріг."""
    return [record for record in records if _number(record, "wind") > threshold]


def average_temperature_by_month(
    records: list[WeatherRecord],
) -> dict[str, float]:
    """Обчислює середню температуру для кожного місяця."""
    temperatures: dict[str, list[float]] = {}

    for record in records:
        month = _month(record)

        temperatures.setdefault(
            month,
            [],
        ).append(_number(record, "temperature"))

    return {
        month: sum(temperatures[month]) / len(temperatures[month]) for month in sorted(temperatures)
    }


def unique_months(
    records: list[WeatherRecord],
) -> set[str]:
    """Повертає множину унікальних місяців."""
    return {_month(record) for record in records}


def temperature_extremes(
    records: list[WeatherRecord],
) -> tuple[float, float]:
    """Повертає мінімальну та максимальну температуру."""
    if not records:
        raise DataError(
            "Неможливо визначити мінімальну і максимальну температуру: список записів порожній"
        )

    temperatures = [_number(record, "temperature") for record in records]

    return (
        min(temperatures),
        max(temperatures),
    )


def summarize(
    records: list[WeatherRecord],
    *metrics: str,
    threshold: float = DEFAULT_WIND_THRESHOLD,
    **labels: str,
) -> dict[str, float | int]:
    """Обчислює вибрані метрики та підтримує власні назви результатів."""
    available_metrics: dict[str, float | int] = {
        "record_count": len(records),
        "selected_count": len(
            filter_by_wind(
                records,
                threshold,
            )
        ),
    }

    if records:
        minimum, maximum = temperature_extremes(records)

        available_metrics["min_temperature"] = minimum
        available_metrics["max_temperature"] = maximum

    result: dict[str, float | int] = {}

    for metric in metrics:
        if metric not in available_metrics:
            raise ValueError(f"Невідома метрика: {metric}")

        output_name = labels.get(
            metric,
            metric,
        )

        result[output_name] = available_metrics[metric]

    return result


def _month(record: WeatherRecord) -> str:
    """Повертає місяць запису у форматі YYYY-MM."""
    value = record.get("date")

    if not isinstance(value, date):
        raise DataError("Поле 'date' повинно мати тип datetime.date")

    return value.strftime("%Y-%m")


def _number(
    record: WeatherRecord,
    field_name: str,
) -> float:
    """Повертає числове поле запису як float."""
    value = record.get(field_name)

    if not isinstance(value, (int, float)):
        raise DataError(f"Поле '{field_name}' повинно бути числовим")

    return float(value)
