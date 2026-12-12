"""Тести CSV loader-а для Lab 6."""

from datetime import date
from pathlib import Path

import pytest

from kzp_lab06.errors import DataError
from kzp_lab06.loader import load_records


HEADER = "date,temperature,humidity,pressure,wind\n"


def write_csv(
    tmp_path: Path,
    content: str,
) -> Path:
    """Створює тимчасовий UTF-8 CSV-файл."""
    path = tmp_path / "input.csv"
    path.write_text(content, encoding="utf-8")
    return path


def test_load_records_reads_valid_csv(tmp_path: Path) -> None:
    """Коректний CSV перетворюється на типізовані записи."""
    path = write_csv(
        tmp_path,
        HEADER + "2026-09-01,18.5,62.0,1013.2,3.4\n" + "2026-10-01,30.0,40.0,1015.0,6.2\n",
    )

    records = load_records(path)

    assert len(records) == 2

    assert records[0] == {
        "date": date(2026, 9, 1),
        "temperature": 18.5,
        "humidity": 62.0,
        "pressure": 1013.2,
        "wind": 3.4,
    }

    assert records[1]["date"] == date(2026, 10, 1)
    assert records[1]["temperature"] == 30.0


def test_header_only_returns_empty_list(tmp_path: Path) -> None:
    """CSV лише із заголовком повертає порожній список."""
    path = write_csv(
        tmp_path,
        HEADER,
    )

    assert load_records(path) == []


def test_empty_file_raises_data_error(tmp_path: Path) -> None:
    """Повністю порожній CSV має визначену помилку."""
    path = write_csv(
        tmp_path,
        "",
    )

    with pytest.raises(
        DataError,
        match="відсутній заголовок",
    ):
        load_records(path)


def test_wrong_header_raises_data_error(tmp_path: Path) -> None:
    """Неправильний CSV-заголовок відхиляється."""
    path = write_csv(
        tmp_path,
        "date,temperature,humidity,wind\n2026-09-01,18.5,62.0,3.4\n",
    )

    with pytest.raises(
        DataError,
        match="Неправильний заголовок CSV",
    ):
        load_records(path)


def test_invalid_date_contains_row_and_field(
    tmp_path: Path,
) -> None:
    """Помилка дати містить номер рядка, поле і cause."""
    path = write_csv(
        tmp_path,
        HEADER + "not-a-date,18.5,62.0,1013.2,3.4\n",
    )

    with pytest.raises(DataError) as caught:
        load_records(path)

    message = str(caught.value)

    assert "Рядок 2" in message
    assert "date" in message
    assert caught.value.__cause__ is not None


def test_invalid_number_contains_row_and_field(
    tmp_path: Path,
) -> None:
    """Хибне число повідомляє номер рядка та поле."""
    path = write_csv(
        tmp_path,
        HEADER + "2026-09-01,error,62.0,1013.2,3.4\n",
    )

    with pytest.raises(DataError) as caught:
        load_records(path)

    message = str(caught.value)

    assert "Рядок 2" in message
    assert "temperature" in message
    assert caught.value.__cause__ is not None


def test_missing_value_raises_data_error(tmp_path: Path) -> None:
    """Відсутнє значення обов'язкового поля відхиляється."""
    path = write_csv(
        tmp_path,
        HEADER + "2026-09-01,18.5,,1013.2,3.4\n",
    )

    with pytest.raises(DataError) as caught:
        load_records(path)

    assert "Рядок 2" in str(caught.value)
    assert "humidity" in str(caught.value)


def test_extra_value_raises_data_error(tmp_path: Path) -> None:
    """Зайва CSV-колонка у рядку відхиляється."""
    path = write_csv(
        tmp_path,
        HEADER + "2026-09-01,18.5,62.0,1013.2,3.4,extra\n",
    )

    with pytest.raises(
        DataError,
        match="зайві значення",
    ):
        load_records(path)


def test_humidity_out_of_range_raises_data_error(
    tmp_path: Path,
) -> None:
    """Вологість понад 100 відхиляється."""
    path = write_csv(
        tmp_path,
        HEADER + "2026-09-01,18.5,101.0,1013.2,3.4\n",
    )

    with pytest.raises(DataError) as caught:
        load_records(path)

    assert "humidity" in str(caught.value)
    assert caught.value.__cause__ is not None


def test_negative_wind_raises_data_error(tmp_path: Path) -> None:
    """Від'ємна швидкість вітру відхиляється."""
    path = write_csv(
        tmp_path,
        HEADER + "2026-09-01,18.5,62.0,1013.2,-0.1\n",
    )

    with pytest.raises(DataError) as caught:
        load_records(path)

    assert "wind" in str(caught.value)
    assert caught.value.__cause__ is not None


def test_boundary_values_are_accepted(tmp_path: Path) -> None:
    """Допустимі граничні значення приймаються."""
    path = write_csv(
        tmp_path,
        HEADER + "2026-09-01,-273.15,100.0,0.0,0.0\n",
    )

    records = load_records(path)

    assert len(records) == 1
    assert records[0]["temperature"] == -273.15
    assert records[0]["humidity"] == 100.0
    assert records[0]["pressure"] == 0.0
    assert records[0]["wind"] == 0.0


@pytest.mark.parametrize(
    "value",
    [
        "nan",
        "inf",
        "-inf",
    ],
)
def test_non_finite_number_raises_data_error(
    tmp_path: Path,
    value: str,
) -> None:
    """NaN та нескінченності не приймаються."""
    path = write_csv(
        tmp_path,
        HEADER + f"2026-09-01,{value},62.0,1013.2,3.4\n",
    )

    with pytest.raises(DataError) as caught:
        load_records(path)

    assert "temperature" in str(caught.value)
    assert caught.value.__cause__ is not None


def test_missing_file_preserves_cause(tmp_path: Path) -> None:
    """Файлова помилка обгортається у DataError з cause."""
    path = tmp_path / "missing.csv"

    with pytest.raises(DataError) as caught:
        load_records(path)

    assert "Не вдалося прочитати CSV-файл" in str(caught.value)
    assert caught.value.__cause__ is not None
