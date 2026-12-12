"""Тести текстового звіту для Lab 6."""

from datetime import date
from pathlib import Path

from kzp_lab06.loader import WeatherRecord
from kzp_lab06.report import build_report, write_report


def make_record(
    day: date,
    temperature: float,
    wind: float,
    humidity: float = 60.0,
    pressure: float = 1010.0,
) -> WeatherRecord:
    """Створює тестовий погодний запис."""
    return {
        "date": day,
        "temperature": temperature,
        "humidity": humidity,
        "pressure": pressure,
        "wind": wind,
    }


def sample_records() -> list[WeatherRecord]:
    """Повертає контрольний набір, що відповідає data/input.csv."""
    return [
        make_record(date(2026, 9, 1), 18.5, 3.4),
        make_record(date(2026, 9, 2), -2.0, 7.8),
        make_record(date(2026, 9, 3), 25.0, 1.2),
        make_record(date(2026, 9, 4), 12.0, 5.0),
        make_record(date(2026, 10, 1), 30.0, 6.2),
        make_record(date(2026, 10, 2), 10.0, 4.0),
        make_record(date(2026, 10, 3), 16.0, 8.0),
    ]


def test_build_report_contains_main_statistics() -> None:
    """Звіт містить показники варіанта 18."""
    report = build_report(sample_records())

    assert "Кількість записів: 7" in report
    assert "Кількість унікальних місяців: 2" in report
    assert "Мінімальна температура: -2.00" in report
    assert "Максимальна температура: 30.00" in report


def test_build_report_contains_monthly_averages() -> None:
    """Середні температури за місяцями форматуються до двох знаків."""
    report = build_report(sample_records())

    assert "2026-09: 13.38" in report
    assert "2026-10: 18.67" in report


def test_build_report_has_stable_month_order() -> None:
    """Місяці у звіті мають стабільний сортований порядок."""
    report = build_report(sample_records())

    september = report.index("2026-09: 13.38")
    october = report.index("2026-10: 18.67")

    assert september < october


def test_build_report_uses_default_wind_threshold() -> None:
    """Типовий поріг 5.0 дає три відібрані записи."""
    report = build_report(sample_records())

    assert "Відбір: wind > 5.00" in report
    assert "Кількість відібраних записів: 3" in report

    assert "2026-09-02: temperature=-2.00, wind=7.80" in report
    assert "2026-10-01: temperature=30.00, wind=6.20" in report
    assert "2026-10-03: temperature=16.00, wind=8.00" in report

    assert "2026-09-04: temperature=12.00, wind=5.00" not in report


def test_build_report_supports_custom_threshold() -> None:
    """Користувацький threshold змінює відбір."""
    report = build_report(
        sample_records(),
        threshold=7.0,
    )

    assert "Відбір: wind > 7.00" in report
    assert "Кількість відібраних записів: 2" in report

    assert "wind=7.80" in report
    assert "wind=8.00" in report
    assert "wind=6.20" not in report


def test_build_report_handles_empty_records() -> None:
    """Порожній набір обробляється без помилки."""
    report = build_report([])

    assert "Кількість записів: 0" in report
    assert "Кількість унікальних місяців: 0" in report
    assert "Мінімальна температура: немає даних" in report
    assert "Максимальна температура: немає даних" in report
    assert "Середня температура за місяцями:\nнемає даних" in report
    assert "Кількість відібраних записів: 0" in report


def test_write_report_creates_parent_directory(
    tmp_path: Path,
) -> None:
    """Каталог звіту створюється автоматично."""
    output = tmp_path / "reports" / "summary.txt"

    write_report(
        sample_records(),
        output,
    )

    assert output.exists()


def test_write_report_uses_utf8(
    tmp_path: Path,
) -> None:
    """Український текст записується у UTF-8."""
    output = tmp_path / "summary.txt"

    write_report(
        sample_records(),
        output,
    )

    text = output.read_text(encoding="utf-8")

    assert "Метеостанція" in text
    assert "Мінімальна температура" in text


def test_write_report_uses_lf_line_endings(
    tmp_path: Path,
) -> None:
    """Файл звіту використовує LF незалежно від ОС."""
    output = tmp_path / "summary.txt"

    write_report(
        sample_records(),
        output,
    )

    content = output.read_bytes()

    assert b"\n" in content
    assert b"\r\n" not in content


def test_write_report_overwrites_existing_file(
    tmp_path: Path,
) -> None:
    """Повторний запис не залишає старого вмісту."""
    output = tmp_path / "summary.txt"

    output.write_text(
        "OLD CONTENT THAT MUST DISAPPEAR",
        encoding="utf-8",
    )

    write_report(
        sample_records(),
        output,
    )

    text = output.read_text(encoding="utf-8")

    assert "OLD CONTENT" not in text
    assert "Метеостанція" in text
