"""Потоковий аналіз великого CSV для Lab 6."""

from itertools import islice
from pathlib import Path

from kzp_lab06.analysis import DEFAULT_WIND_THRESHOLD
from kzp_lab06.errors import DataError
from kzp_lab06.loader import WeatherRecord, iter_records, load_records


DEFAULT_BATCH_SIZE = 1024


def analyze_in_memory(
    path: Path,
    threshold: float = DEFAULT_WIND_THRESHOLD,
) -> dict[str, object]:
    """Аналізує CSV після повного завантаження записів у пам'ять."""
    records = load_records(path)

    return _aggregate_records(
        records,
        threshold,
    )


def analyze_streaming(
    path: Path,
    threshold: float = DEFAULT_WIND_THRESHOLD,
    batch_size: int = DEFAULT_BATCH_SIZE,
) -> dict[str, object]:
    """Аналізує CSV потоково, обмежуючи кількість записів у пам'яті."""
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
        batch = list(
            islice(
                records,
                batch_size,
            )
        )

        if not batch:
            break

        for record in batch:
            total_count += 1

            temperature = _number(
                record,
                "temperature",
            )
            wind = _number(
                record,
                "wind",
            )
            month = _month(record)

            months.add(month)

            month_sums[month] = month_sums.get(month, 0.0) + temperature
            month_counts[month] = month_counts.get(month, 0) + 1

            if wind > threshold:
                selected_count += 1

            if minimum_temperature is None or temperature < minimum_temperature:
                minimum_temperature = temperature

            if maximum_temperature is None or temperature > maximum_temperature:
                maximum_temperature = temperature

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
    records: list[WeatherRecord],
    threshold: float,
) -> dict[str, object]:
    """Обчислює ті самі показники для повністю завантаженого списку."""
    month_sums: dict[str, float] = {}
    month_counts: dict[str, int] = {}
    months: set[str] = set()

    selected_count = 0
    minimum_temperature: float | None = None
    maximum_temperature: float | None = None

    for record in records:
        temperature = _number(
            record,
            "temperature",
        )
        wind = _number(
            record,
            "wind",
        )
        month = _month(record)

        months.add(month)

        month_sums[month] = month_sums.get(month, 0.0) + temperature
        month_counts[month] = month_counts.get(month, 0) + 1

        if wind > threshold:
            selected_count += 1

        if minimum_temperature is None or temperature < minimum_temperature:
            minimum_temperature = temperature

        if maximum_temperature is None or temperature > maximum_temperature:
            maximum_temperature = temperature

    averages = {month: month_sums[month] / month_counts[month] for month in sorted(month_sums)}

    return {
        "record_count": len(records),
        "selected_count": selected_count,
        "unique_months": sorted(months),
        "average_temperature_by_month": averages,
        "min_temperature": minimum_temperature,
        "max_temperature": maximum_temperature,
    }


def _number(
    record: WeatherRecord,
    field_name: str,
) -> float:
    """Повертає числове поле запису."""
    value = record.get(field_name)

    if not isinstance(value, (int, float)):
        raise DataError(f"Поле '{field_name}' повинно бути числовим")

    return float(value)


def _month(
    record: WeatherRecord,
) -> str:
    """Повертає місяць запису у форматі YYYY-MM."""
    value = record.get("date")

    if value is None:
        raise DataError("Поле 'date' відсутнє")

    try:
        return value.strftime("%Y-%m")
    except AttributeError as error:
        raise DataError("Поле 'date' повинно підтримувати strftime") from error
