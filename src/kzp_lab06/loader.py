"""Завантаження та перевірка CSV для метеостанції."""

import csv
import math
from collections.abc import Iterator
from datetime import date
from pathlib import Path

from kzp_lab06.errors import DataError


EXPECTED_FIELDS = [
    "date",
    "temperature",
    "humidity",
    "pressure",
    "wind",
]

WeatherRecord = dict[str, object]


def iter_records(path: Path) -> Iterator[WeatherRecord]:
    """Потоково читає CSV-файл і повертає погодні записи по одному."""
    try:
        with path.open(
            "r",
            encoding="utf-8",
            newline="",
        ) as source:
            reader = csv.DictReader(source, strict=True)

            if reader.fieldnames is None:
                raise DataError("CSV-файл порожній: відсутній заголовок")

            if reader.fieldnames != EXPECTED_FIELDS:
                raise DataError(
                    f"Неправильний заголовок CSV: очікується {','.join(EXPECTED_FIELDS)}"
                )

            try:
                for row_number, row in enumerate(
                    reader,
                    start=2,
                ):
                    yield _parse_row(
                        row,
                        row_number,
                    )
            except csv.Error as error:
                raise DataError(f"Некоректний формат CSV: {error}") from error

    except DataError:
        raise
    except (OSError, UnicodeError) as error:
        raise DataError(f"Не вдалося прочитати CSV-файл '{path}': {error}") from error


def load_records(path: Path) -> list[WeatherRecord]:
    """Читає CSV-файл і повертає всі записи як список."""
    return list(iter_records(path))


def _parse_row(
    row: dict[str | None, str | list[str] | None],
    row_number: int,
) -> WeatherRecord:
    """Перетворює один CSV-рядок на типізований запис."""
    if None in row:
        raise DataError(f"Рядок {row_number}: зайві значення CSV")

    parsed_date = _parse_date(
        row.get("date"),
        row_number,
    )
    temperature = _parse_float(
        row.get("temperature"),
        row_number,
        "temperature",
    )
    humidity = _parse_float(
        row.get("humidity"),
        row_number,
        "humidity",
    )
    pressure = _parse_float(
        row.get("pressure"),
        row_number,
        "pressure",
    )
    wind = _parse_float(
        row.get("wind"),
        row_number,
        "wind",
    )

    _validate_temperature(
        temperature,
        row_number,
    )
    _validate_humidity(
        humidity,
        row_number,
    )
    _validate_non_negative(
        pressure,
        row_number,
        "pressure",
    )
    _validate_non_negative(
        wind,
        row_number,
        "wind",
    )

    return {
        "date": parsed_date,
        "temperature": temperature,
        "humidity": humidity,
        "pressure": pressure,
        "wind": wind,
    }


def _parse_date(
    value: object,
    row_number: int,
) -> date:
    """Перетворює ISO-дату YYYY-MM-DD на date."""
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
    """Перетворює числове поле CSV на float."""
    if not isinstance(value, str) or not value.strip():
        raise DataError(f"Рядок {row_number}, поле '{field_name}': значення відсутнє")

    try:
        number = float(value.strip())
    except ValueError as error:
        raise DataError(
            f"Рядок {row_number}, поле '{field_name}': некоректне число '{value}'"
        ) from error

    if not math.isfinite(number):
        error = ValueError("число повинно бути скінченним")
        raise DataError(
            f"Рядок {row_number}, поле '{field_name}': значення повинно бути скінченним"
        ) from error

    return number


def _validate_temperature(
    value: float,
    row_number: int,
) -> None:
    """Перевіряє фізично допустиму нижню межу температури."""
    if value < -273.15:
        error = ValueError("температура нижча за абсолютний нуль")
        raise DataError(
            f"Рядок {row_number}, поле 'temperature': значення не може бути нижчим за -273.15"
        ) from error


def _validate_humidity(
    value: float,
    row_number: int,
) -> None:
    """Перевіряє межі відносної вологості."""
    if value < 0.0 or value > 100.0:
        error = ValueError("вологість поза межами 0..100")
        raise DataError(
            f"Рядок {row_number}, поле 'humidity': значення повинно бути в межах від 0 до 100"
        ) from error


def _validate_non_negative(
    value: float,
    row_number: int,
    field_name: str,
) -> None:
    """Перевіряє, що числове поле не є від'ємним."""
    if value < 0.0:
        error = ValueError("від'ємне значення")
        raise DataError(
            f"Рядок {row_number}, поле '{field_name}': значення не може бути від'ємним"
        ) from error
