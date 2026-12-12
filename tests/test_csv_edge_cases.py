"""Додаткові CSV edge-case тести для Lab 6."""

import csv
from datetime import date
from io import StringIO
from pathlib import Path

import pytest

from kzp_lab06.errors import DataError
from kzp_lab06.loader import load_records


HEADER = "date,temperature,humidity,pressure,wind"


def write_bytes(
    tmp_path: Path,
    content: bytes,
) -> Path:
    """Створює тимчасовий CSV із заданими байтами."""
    path = tmp_path / "input.csv"
    path.write_bytes(content)
    return path


def test_loader_supports_lf(tmp_path: Path) -> None:
    """CSV із LF правильно читається."""
    path = write_bytes(
        tmp_path,
        (HEADER + "\n" + "2026-09-01,18.5,62.0,1013.2,3.4\n").encode("utf-8"),
    )

    records = load_records(path)

    assert len(records) == 1
    assert records[0]["date"] == date(2026, 9, 1)


def test_loader_supports_crlf(tmp_path: Path) -> None:
    """CSV із CRLF правильно читається."""
    path = write_bytes(
        tmp_path,
        (HEADER + "\r\n" + "2026-09-01,18.5,62.0,1013.2,3.4\r\n").encode("utf-8"),
    )

    records = load_records(path)

    assert len(records) == 1
    assert records[0]["temperature"] == 18.5


def test_loader_accepts_quoted_fields(tmp_path: Path) -> None:
    """Стандартні quoted CSV-поля правильно обробляються."""
    path = write_bytes(
        tmp_path,
        (HEADER + "\n" + '"2026-09-01","18.5","62.0","1013.2","3.4"\n').encode("utf-8"),
    )

    records = load_records(path)

    assert len(records) == 1
    assert records[0]["date"] == date(2026, 9, 1)
    assert records[0]["wind"] == 3.4


def test_standard_csv_handles_text_with_comma() -> None:
    """Стандартний csv-модуль не ділить кому всередині лапок."""
    content = 'name,description\nstation-1,"Львів, Україна"\n'

    reader = csv.DictReader(
        StringIO(content),
        strict=True,
    )

    rows = list(reader)

    assert len(rows) == 1
    assert rows[0]["name"] == "station-1"
    assert rows[0]["description"] == "Львів, Україна"


def test_standard_csv_restores_double_quotes() -> None:
    """Подвоєні лапки всередині quoted-поля відновлюються."""
    content = 'name,description\nstation-1,"Станція ""Північ"""\n'

    reader = csv.DictReader(
        StringIO(content),
        strict=True,
    )

    rows = list(reader)

    assert rows[0]["description"] == 'Станція "Північ"'


def test_malformed_quotes_raise_data_error(
    tmp_path: Path,
) -> None:
    """Пошкоджені CSV-лапки перетворюються на DataError."""
    path = write_bytes(
        tmp_path,
        (HEADER + "\n" + '2026-09-01,"18.5,62.0,1013.2,3.4\n').encode("utf-8"),
    )

    with pytest.raises(DataError) as caught:
        load_records(path)

    assert "Некоректний формат CSV" in str(caught.value)
    assert caught.value.__cause__ is not None


def test_duplicate_records_are_preserved(
    tmp_path: Path,
) -> None:
    """Loader не видаляє дублікати самостійно."""
    row = "2026-09-01,18.5,62.0,1013.2,3.4"

    path = write_bytes(
        tmp_path,
        (HEADER + "\n" + row + "\n" + row + "\n").encode("utf-8"),
    )

    records = load_records(path)

    assert len(records) == 2
    assert records[0] == records[1]


def test_loader_does_not_modify_input_file(
    tmp_path: Path,
) -> None:
    """Читання не змінює байти вхідного CSV."""
    content = (HEADER + "\n" + "2026-09-01,18.5,62.0,1013.2,3.4\n").encode("utf-8")

    path = write_bytes(
        tmp_path,
        content,
    )

    before = path.read_bytes()

    load_records(path)

    after = path.read_bytes()

    assert after == before


def test_invalid_date_preserves_original_cause(
    tmp_path: Path,
) -> None:
    """DataError зберігає початкову причину хибної дати."""
    path = write_bytes(
        tmp_path,
        (HEADER + "\n" + "2026-99-99,18.5,62.0,1013.2,3.4\n").encode("utf-8"),
    )

    with pytest.raises(DataError) as caught:
        load_records(path)

    assert isinstance(
        caught.value.__cause__,
        ValueError,
    )


def test_invalid_number_preserves_original_cause(
    tmp_path: Path,
) -> None:
    """DataError зберігає причину хибного числа."""
    path = write_bytes(
        tmp_path,
        (HEADER + "\n" + "2026-09-01,wrong,62.0,1013.2,3.4\n").encode("utf-8"),
    )

    with pytest.raises(DataError) as caught:
        load_records(path)

    assert isinstance(
        caught.value.__cause__,
        ValueError,
    )
