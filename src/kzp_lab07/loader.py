"""Завантаження CSV у об'єктну модель метеостанції Lab 7."""

import csv
from collections.abc import Iterator
from datetime import date
from pathlib import Path

from kzp_lab07.errors import DataError
from kzp_lab07.models import DailyReading, StormReading, WeatherReading


EXPECTED_FIELDS = [
    "date",
    "temperature",
    "humidity",
    "pressure",
    "wind",
]

STORM_WIND_THRESHOLD = 5.0


def iter_records(path: Path) -> Iterator[WeatherReading]:
    """Потоково читає CSV і повертає погодні об'єкти."""
    try:
        with path.open("r", encoding="utf-8", newline="") as source:
            reader = csv.DictReader(source, strict=True)

            if reader.fieldnames is None:
                raise DataError("CSV-файл порожній: відсутній заголовок")

            if reader.fieldnames != EXPECTED_FIELDS:
                raise DataError(
                    f"Неправильний заголовок CSV: очікується {','.join(EXPECTED_FIELDS)}"
                )

            try:
                for row_number, row in enumerate(reader, start=2):
                    yield _parse_row(row, row_number)
            except csv.Error as error:
                raise DataError(f"Некоректний формат CSV: {error}") from error

    except DataError:
        raise
    except (OSError, UnicodeError) as error:
        raise DataError(f"Не вдалося прочитати CSV-файл '{path}': {error}") from error


def load_records(path: Path) -> list[WeatherReading]:
    """Читає CSV і повертає всі погодні об'єкти."""
    return list(iter_records(path))


def _parse_row(
    row: dict[str | None, str | list[str] | None],
    row_number: int,
) -> WeatherReading:
    """Перетворює CSV-рядок на відповідний підтип WeatherReading."""
    if None in row:
        raise DataError(f"Рядок {row_number}: зайві значення CSV")

    reading_date = _parse_date(row.get("date"), row_number)
    temperature = _parse_float(row.get("temperature"), row_number, "temperature")
    humidity = _parse_float(row.get("humidity"), row_number, "humidity")
    pressure = _parse_float(row.get("pressure"), row_number, "pressure")
    wind = _parse_float(row.get("wind"), row_number, "wind")

    reading_type = StormReading if wind > STORM_WIND_THRESHOLD else DailyReading

    try:
        return reading_type(
            reading_date=reading_date,
            temperature=temperature,
            humidity=humidity,
            pressure=pressure,
            wind=wind,
        )
    except ValueError as error:
        raise DataError(f"Рядок {row_number}: {error}") from error


def _parse_date(value: object, row_number: int) -> date:
    """Перетворює ISO-дату на date."""
    if not isinstance(value, str) or not value.strip():
        raise DataError(f"Рядок {row_number}, поле 'date': значення відсутнє")

    try:
        return date.fromisoformat(value.strip())
    except ValueError as error:
        raise DataError(f"Рядок {row_number}, поле 'date': некоректна дата '{value}'") from error


def _parse_float(
    value: object,
    row_number: int,
    field_name: str,
) -> float:
    """Перетворює текстове числове поле на float."""
    if not isinstance(value, str) or not value.strip():
        raise DataError(f"Рядок {row_number}, поле '{field_name}': значення відсутнє")

    try:
        return float(value.strip())
    except ValueError as error:
        raise DataError(
            f"Рядок {row_number}, поле '{field_name}': некоректне число '{value}'"
        ) from error
