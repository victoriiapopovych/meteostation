"""Тести CLI лабораторної роботи №7."""

from pathlib import Path

from kzp_lab07.cli import main


def test_cli_success_returns_zero(
    tmp_path: Path,
    capsys,
) -> None:
    output = tmp_path / "summary.txt"

    exit_code = main(
        [
            "data/input.csv",
            str(output),
        ]
    )

    captured = capsys.readouterr()

    assert exit_code == 0
    assert output.exists()
    assert "Звіт записано у:" in captured.out
    assert captured.err == ""


def test_cli_success_preserves_baseline_report(tmp_path: Path) -> None:
    output = tmp_path / "summary.txt"

    exit_code = main(
        [
            "data/input.csv",
            str(output),
        ]
    )

    expected = Path("reports/lab6-baseline.txt").read_text(encoding="utf-8")
    actual = output.read_text(encoding="utf-8")

    assert exit_code == 0
    assert actual == expected


def test_cli_missing_input_returns_two(
    tmp_path: Path,
    capsys,
) -> None:
    output = tmp_path / "summary.txt"

    exit_code = main(
        [
            str(tmp_path / "missing.csv"),
            str(output),
        ]
    )

    captured = capsys.readouterr()

    assert exit_code == 2
    assert "Помилка:" in captured.err
    assert not output.exists()


def test_cli_invalid_csv_returns_two(
    tmp_path: Path,
    capsys,
) -> None:
    source = tmp_path / "invalid.csv"
    output = tmp_path / "summary.txt"

    source.write_text(
        "date,temperature,humidity,pressure,wind\n2026-09-01,error,62.0,1013.2,3.4\n",
        encoding="utf-8",
    )

    exit_code = main([str(source), str(output)])

    captured = capsys.readouterr()

    assert exit_code == 2
    assert "Помилка:" in captured.err
    assert "Рядок 2" in captured.err
    assert not output.exists()


def test_cli_custom_threshold_changes_selection(tmp_path: Path) -> None:
    output = tmp_path / "summary.txt"

    exit_code = main(
        [
            "data/input.csv",
            str(output),
            "--threshold",
            "7.0",
        ]
    )

    report = output.read_text(encoding="utf-8")

    assert exit_code == 0
    assert "Відбір: wind > 7.00" in report
    assert "Кількість відібраних записів: 2" in report


def test_cli_corrupted_csv_returns_two(
    tmp_path: Path,
    capsys,
) -> None:
    source = tmp_path / "corrupted.csv"
    output = tmp_path / "summary.txt"

    source.write_text(
        'date,temperature,humidity,pressure,wind\n"2026-09-01,18.5,62.0,1013.2,3.4\n',
        encoding="utf-8",
    )

    exit_code = main([str(source), str(output)])

    captured = capsys.readouterr()

    assert exit_code == 2
    assert "Помилка:" in captured.err
    assert not output.exists()
