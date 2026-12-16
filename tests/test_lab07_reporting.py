"""Тести reporting Lab 7 та сумісності зі звітом Lab 6."""

from pathlib import Path

from kzp_lab07.loader import load_records
from kzp_lab07.reporting import build_report, write_report


def test_build_report_matches_lab6_baseline() -> None:
    records = load_records(Path("data/input.csv"))

    actual = build_report(records)
    expected = Path("reports/lab6-baseline.txt").read_text(encoding="utf-8")

    assert actual == expected


def test_report_preserves_lab6_values() -> None:
    records = load_records(Path("data/input.csv"))

    report = build_report(records)

    assert "Кількість записів: 7" in report
    assert "Кількість унікальних місяців: 2" in report
    assert "Мінімальна температура: -2.00" in report
    assert "Максимальна температура: 30.00" in report
    assert "2026-09: 13.38" in report
    assert "2026-10: 18.67" in report
    assert "Кількість відібраних записів: 3" in report


def test_write_report_creates_parent_directory(tmp_path: Path) -> None:
    records = load_records(Path("data/input.csv"))
    output = tmp_path / "nested" / "summary.txt"

    write_report(records, output)

    assert output.exists()
    assert output.read_text(encoding="utf-8") == build_report(records)


def test_write_report_uses_lf_line_endings(tmp_path: Path) -> None:
    records = load_records(Path("data/input.csv"))
    output = tmp_path / "summary.txt"

    write_report(records, output)

    content = output.read_bytes()

    assert b"\r\n" not in content
    assert b"\n" in content


def test_empty_records_report_is_deterministic() -> None:
    report = build_report([])

    assert "Кількість записів: 0" in report
    assert "Кількість унікальних місяців: 0" in report
    assert "Мінімальна температура: немає даних" in report
    assert "Максимальна температура: немає даних" in report
    assert "Кількість відібраних записів: 0" in report
