"""Тести потокового читання CSV для Lab 6."""

from datetime import date
from itertools import islice
from pathlib import Path
from types import GeneratorType

import pytest

from kzp_lab06.errors import DataError
from kzp_lab06.loader import iter_records, load_records


HEADER = "date,temperature,humidity,pressure,wind\n"


def write_csv(
    tmp_path: Path,
    content: str,
) -> Path:
    """Створює тимчасовий CSV."""
    path = tmp_path / "input.csv"
    path.write_text(
        content,
        encoding="utf-8",
        newline="\n",
    )
    return path


def test_iter_records_returns_generator(
    tmp_path: Path,
) -> None:
    """iter_records повертає генератор."""
    path = write_csv(
        tmp_path,
        HEADER + "2026-09-01,18.5,62.0,1013.2,3.4\n",
    )

    records = iter_records(path)

    assert isinstance(records, GeneratorType)


def test_iter_records_yields_typed_record(
    tmp_path: Path,
) -> None:
    """Потоковий loader повертає типізований запис."""
    path = write_csv(
        tmp_path,
        HEADER + "2026-09-01,18.5,62.0,1013.2,3.4\n",
    )

    record = next(iter_records(path))

    assert record == {
        "date": date(2026, 9, 1),
        "temperature": 18.5,
        "humidity": 62.0,
        "pressure": 1013.2,
        "wind": 3.4,
    }


def test_iter_records_matches_load_records(
    tmp_path: Path,
) -> None:
    """Streaming і базове завантаження дають однакові записи."""
    path = write_csv(
        tmp_path,
        HEADER
        + "2026-09-01,18.5,62.0,1013.2,3.4\n"
        + "2026-09-02,-2.0,80.0,1005.0,7.8\n"
        + "2026-10-01,30.0,40.0,1015.0,6.2\n",
    )

    streamed = list(iter_records(path))
    loaded = load_records(path)

    assert streamed == loaded


def test_iter_records_can_be_partially_consumed(
    tmp_path: Path,
) -> None:
    """Генератор дозволяє прочитати лише частину великого CSV."""
    rows = "".join(f"2026-09-{day:02d},18.5,62.0,1013.2,3.4\n" for day in range(1, 21))

    path = write_csv(
        tmp_path,
        HEADER + rows,
    )

    first_three = list(
        islice(
            iter_records(path),
            3,
        )
    )

    assert len(first_three) == 3
    assert first_three[0]["date"] == date(2026, 9, 1)
    assert first_three[2]["date"] == date(2026, 9, 3)


def test_iter_records_preserves_order(
    tmp_path: Path,
) -> None:
    """Порядок записів під час streaming не змінюється."""
    path = write_csv(
        tmp_path,
        HEADER
        + "2026-09-01,18.5,62.0,1013.2,3.4\n"
        + "2026-09-02,20.0,60.0,1010.0,4.0\n"
        + "2026-09-03,22.0,55.0,1008.0,5.0\n",
    )

    records = list(iter_records(path))

    assert [record["date"] for record in records] == [
        date(2026, 9, 1),
        date(2026, 9, 2),
        date(2026, 9, 3),
    ]


def test_iter_records_keeps_data_error(
    tmp_path: Path,
) -> None:
    """Streaming зберігає DataError для хибного запису."""
    path = write_csv(
        tmp_path,
        HEADER + "2026-09-01,18.5,62.0,1013.2,3.4\n" + "2026-09-02,error,80.0,1005.0,7.8\n",
    )

    records = iter_records(path)

    first = next(records)

    assert first["date"] == date(2026, 9, 1)

    with pytest.raises(DataError) as caught:
        next(records)

    assert "Рядок 3" in str(caught.value)
    assert "temperature" in str(caught.value)
    assert caught.value.__cause__ is not None


def test_iter_records_header_only_is_empty(
    tmp_path: Path,
) -> None:
    """Файл лише із заголовком дає порожній генератор."""
    path = write_csv(
        tmp_path,
        HEADER,
    )

    assert list(iter_records(path)) == []


def test_iter_records_rejects_empty_file(
    tmp_path: Path,
) -> None:
    """Порожній файл зберігає контракт DataError."""
    path = write_csv(
        tmp_path,
        "",
    )

    with pytest.raises(
        DataError,
        match="відсутній заголовок",
    ):
        list(iter_records(path))
