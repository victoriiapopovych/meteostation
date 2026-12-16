"""Потоковий аналіз об'єктної моделі Lab 7."""

from itertools import islice
from pathlib import Path

from kzp_lab07.analysis import DEFAULT_WIND_THRESHOLD
from kzp_lab07.loader import iter_records, load_records
from kzp_lab07.models import WeatherReading


DEFAULT_BATCH_SIZE = 1024


def analyze_in_memory(
    path: Path,
    threshold: float = DEFAULT_WIND_THRESHOLD,
) -> dict[str, object]:
    """Аналізує повністю завантажений CSV."""
    return _aggregate_records(load_records(path), threshold)


def analyze_streaming(
    path: Path,
    threshold: float = DEFAULT_WIND_THRESHOLD,
    batch_size: int = DEFAULT_BATCH_SIZE,
) -> dict[str, object]:
    """Аналізує CSV пакетами без повного завантаження."""
    if batch_size <= 0:
        raise ValueError("batch_size повинен бути додатним")

    records = iter_records(path)

    total_count = 0
    selected_count = 0
    minimum_temperature: float | None = None
    maximum_temperature: float | None = None
    month_sums: dict[str, float] = {}
    month_counts: dict[str, int] = {}
    months: set[str] = set()

    while True:
        batch = list(islice(records, batch_size))

        if not batch:
            break

        for record in batch:
            total_count += 1
            month = record.date.strftime("%Y-%m")

            months.add(month)
            month_sums[month] = month_sums.get(month, 0.0) + record.temperature
            month_counts[month] = month_counts.get(month, 0) + 1

            if record.wind > threshold:
                selected_count += 1

            if minimum_temperature is None or record.temperature < minimum_temperature:
                minimum_temperature = record.temperature

            if maximum_temperature is None or record.temperature > maximum_temperature:
                maximum_temperature = record.temperature

    averages = {month: month_sums[month] / month_counts[month] for month in sorted(month_sums)}

    return {
        "record_count": total_count,
        "selected_count": selected_count,
        "unique_months": sorted(months),
        "average_temperature_by_month": averages,
        "min_temperature": minimum_temperature,
        "max_temperature": maximum_temperature,
    }


def _aggregate_records(
    records: list[WeatherReading],
    threshold: float,
) -> dict[str, object]:
    """Обчислює показники для списку об'єктів."""
    month_sums: dict[str, float] = {}
    month_counts: dict[str, int] = {}
    months: set[str] = set()
    selected_count = 0
    minimum_temperature: float | None = None
    maximum_temperature: float | None = None

    for record in records:
        month = record.date.strftime("%Y-%m")

        months.add(month)
        month_sums[month] = month_sums.get(month, 0.0) + record.temperature
        month_counts[month] = month_counts.get(month, 0) + 1

        if record.wind > threshold:
            selected_count += 1

        if minimum_temperature is None or record.temperature < minimum_temperature:
            minimum_temperature = record.temperature

        if maximum_temperature is None or record.temperature > maximum_temperature:
            maximum_temperature = record.temperature

    averages = {month: month_sums[month] / month_counts[month] for month in sorted(month_sums)}

    return {
        "record_count": len(records),
        "selected_count": selected_count,
        "unique_months": sorted(months),
        "average_temperature_by_month": averages,
        "min_temperature": minimum_temperature,
        "max_temperature": maximum_temperature,
    }
