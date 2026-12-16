"""Тести CSV loader об'єктної моделі Lab 7."""

from pathlib import Path

import pytest

from kzp_lab07.errors import DataError
from kzp_lab07.loader import load_records
from kzp_lab07.models import DailyReading, StormReading


def write_csv(tmp_path: Path, content: str) -> Path:
    """Створює тимчасовий CSV-файл."""
    path = tmp_path / "input.csv"
    path.write_text(content, encoding="utf-8", newline="")
    return path


def test_load_records_creates_weather_objects(tmp_path: Path) -> None:
    path = write_csv(
        tmp_path,
        "date,temperature,humidity,pressure,wind\n"
        "2026-09-01,18.5,62.0,1013.2,3.4\n"
        "2026-09-02,-2.0,80.0,1005.0,7.8\n",
    )

    records = load_records(path)

    assert len(records) == 2
    assert isinstance(records[0], DailyReading)
    assert isinstance(records[1], StormReading)


def test_wind_equal_to_threshold_creates_daily_reading(tmp_path: Path) -> None:
    path = write_csv(
        tmp_path,
        "date,temperature,humidity,pressure,wind\n2026-09-04,12.0,55.0,1008.5,5.0\n",
    )

    records = load_records(path)

    assert isinstance(records[0], DailyReading)


def test_header_only_returns_empty_list(tmp_path: Path) -> None:
    path = write_csv(
        tmp_path,
        "date,temperature,humidity,pressure,wind\n",
    )

    assert load_records(path) == []


def test_empty_file_raises_data_error(tmp_path: Path) -> None:
    path = write_csv(tmp_path, "")

    with pytest.raises(DataError, match="відсутній заголовок"):
        load_records(path)


def test_wrong_header_raises_data_error(tmp_path: Path) -> None:
    path = write_csv(
        tmp_path,
        "date,temperature,humidity,wind\n",
    )

    with pytest.raises(DataError, match="Неправильний заголовок"):
        load_records(path)


def test_missing_value_raises_data_error_with_row_number(tmp_path: Path) -> None:
    path = write_csv(
        tmp_path,
        "date,temperature,humidity,pressure,wind\n2026-09-01,18.5,62.0,,3.4\n",
    )

    with pytest.raises(DataError, match="Рядок 2.*pressure"):
        load_records(path)


def test_extra_value_raises_data_error(tmp_path: Path) -> None:
    path = write_csv(
        tmp_path,
        "date,temperature,humidity,pressure,wind\n2026-09-01,18.5,62.0,1013.2,3.4,extra\n",
    )

    with pytest.raises(DataError, match="Рядок 2: зайві значення"):
        load_records(path)


def test_invalid_number_preserves_cause(tmp_path: Path) -> None:
    path = write_csv(
        tmp_path,
        "date,temperature,humidity,pressure,wind\n2026-09-01,error,62.0,1013.2,3.4\n",
    )

    with pytest.raises(DataError) as captured:
        load_records(path)

    assert "Рядок 2" in str(captured.value)
    assert "temperature" in str(captured.value)
    assert isinstance(captured.value.__cause__, ValueError)


def test_model_validation_error_preserves_cause(tmp_path: Path) -> None:
    path = write_csv(
        tmp_path,
        "date,temperature,humidity,pressure,wind\n2026-09-01,18.5,101.0,1013.2,3.4\n",
    )

    with pytest.raises(DataError) as captured:
        load_records(path)

    assert "Рядок 2" in str(captured.value)
    assert isinstance(captured.value.__cause__, ValueError)


def test_invalid_date_preserves_cause(tmp_path: Path) -> None:
    path = write_csv(
        tmp_path,
        "date,temperature,humidity,pressure,wind\nwrong-date,18.5,62.0,1013.2,3.4\n",
    )

    with pytest.raises(DataError) as captured:
        load_records(path)

    assert "Рядок 2" in str(captured.value)
    assert "date" in str(captured.value)
    assert isinstance(captured.value.__cause__, ValueError)
