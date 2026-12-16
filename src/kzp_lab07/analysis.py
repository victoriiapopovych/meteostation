"""Аналіз об'єктів метеостанції Lab 7."""

from kzp_lab07.errors import DataError
from kzp_lab07.models import DangerSummary, DangerousReading, WeatherReading


DEFAULT_WIND_THRESHOLD = 5.0
DEFAULT_DANGER_THRESHOLD = 10.0


def filter_by_wind(
    records: list[WeatherReading],
    threshold: float = DEFAULT_WIND_THRESHOLD,
) -> list[WeatherReading]:
    """Повертає записи зі швидкістю вітру більшою за поріг."""
    return [record for record in records if record.wind > threshold]


def average_temperature_by_month(
    records: list[WeatherReading],
) -> dict[str, float]:
    """Обчислює середню температуру за місяцями."""
    temperatures: dict[str, list[float]] = {}

    for record in records:
        month = record.date.strftime("%Y-%m")
        temperatures.setdefault(month, []).append(record.temperature)

    return {month: sum(values) / len(values) for month, values in sorted(temperatures.items())}


def unique_months(records: list[WeatherReading]) -> set[str]:
    """Повертає множину місяців спостережень."""
    return {record.date.strftime("%Y-%m") for record in records}


def temperature_extremes(
    records: list[WeatherReading],
) -> tuple[float, float]:
    """Повертає мінімальну та максимальну температуру."""
    if not records:
        raise DataError(
            "Неможливо визначити мінімальну і максимальну температуру: список записів порожній"
        )

    temperatures = [record.temperature for record in records]

    return min(temperatures), max(temperatures)


def dangerous_days(
    records: list[DangerousReading],
    threshold: float = DEFAULT_DANGER_THRESHOLD,
) -> DangerSummary:
    """Формує підсумок днів, індекс небезпеки яких перевищує поріг."""
    dates = tuple(sorted(record.date for record in records if record.danger_index() > threshold))

    return DangerSummary(
        total_readings=len(records),
        dangerous_dates=dates,
    )


def summarize(
    records: list[WeatherReading],
    *metrics: str,
    threshold: float = DEFAULT_WIND_THRESHOLD,
    **labels: str,
) -> dict[str, float | int]:
    """Обчислює вибрані метрики з підтримкою власних назв."""
    available_metrics: dict[str, float | int] = {
        "record_count": len(records),
        "selected_count": len(filter_by_wind(records, threshold)),
    }

    if records:
        minimum, maximum = temperature_extremes(records)
        available_metrics["min_temperature"] = minimum
        available_metrics["max_temperature"] = maximum

    result: dict[str, float | int] = {}

    for metric in metrics:
        if metric not in available_metrics:
            raise ValueError(f"Невідома метрика: {metric}")

        result[labels.get(metric, metric)] = available_metrics[metric]

    return result
