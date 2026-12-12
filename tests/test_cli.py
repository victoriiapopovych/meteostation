"""Тести CLI лабораторної роботи №6."""

from pathlib import Path

from kzp_lab06.cli import build_parser, main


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
    )
    return path


def test_cli_success_returns_zero(
    tmp_path: Path,
) -> None:
    """Коректний CSV завершується кодом 0."""
    input_path = write_csv(
        tmp_path,
        HEADER + "2026-09-01,18.5,62.0,1013.2,3.4\n" + "2026-09-02,-2.0,80.0,1005.0,7.8\n",
    )
    output_path = tmp_path / "reports" / "summary.txt"

    exit_code = main(
        [
            str(input_path),
            str(output_path),
        ]
    )

    assert exit_code == 0
    assert output_path.exists()


def test_cli_creates_expected_report(
    tmp_path: Path,
) -> None:
    """CLI створює звіт із показниками метеостанції."""
    input_path = write_csv(
        tmp_path,
        HEADER + "2026-09-01,18.5,62.0,1013.2,3.4\n" + "2026-09-02,-2.0,80.0,1005.0,7.8\n",
    )
    output_path = tmp_path / "summary.txt"

    exit_code = main(
        [
            str(input_path),
            str(output_path),
        ]
    )

    report = output_path.read_text(encoding="utf-8")

    assert exit_code == 0
    assert "Кількість записів: 2" in report
    assert "Мінімальна температура: -2.00" in report
    assert "Максимальна температура: 18.50" in report


def test_cli_supports_custom_threshold(
    tmp_path: Path,
) -> None:
    """Параметр --threshold передається до аналізу."""
    input_path = write_csv(
        tmp_path,
        HEADER + "2026-09-01,18.5,62.0,1013.2,6.0\n" + "2026-09-02,20.0,60.0,1010.0,8.0\n",
    )
    output_path = tmp_path / "summary.txt"

    exit_code = main(
        [
            str(input_path),
            str(output_path),
            "--threshold",
            "7.0",
        ]
    )

    report = output_path.read_text(encoding="utf-8")

    assert exit_code == 0
    assert "Відбір: wind > 7.00" in report
    assert "Кількість відібраних записів: 1" in report


def test_cli_invalid_csv_returns_two(
    tmp_path: Path,
    capsys,
) -> None:
    """Пошкоджені дані завершуються кодом 2."""
    input_path = write_csv(
        tmp_path,
        HEADER + "2026-09-01,error,62.0,1013.2,3.4\n",
    )
    output_path = tmp_path / "summary.txt"

    exit_code = main(
        [
            str(input_path),
            str(output_path),
        ]
    )

    captured = capsys.readouterr()

    assert exit_code == 2
    assert "Помилка:" in captured.err
    assert "temperature" in captured.err
    assert not output_path.exists()


def test_cli_missing_file_returns_two(
    tmp_path: Path,
    capsys,
) -> None:
    """Відсутній CSV завершується кодом 2."""
    input_path = tmp_path / "missing.csv"
    output_path = tmp_path / "summary.txt"

    exit_code = main(
        [
            str(input_path),
            str(output_path),
        ]
    )

    captured = capsys.readouterr()

    assert exit_code == 2
    assert "Не вдалося прочитати CSV-файл" in captured.err
    assert not output_path.exists()


def test_cli_prints_output_path(
    tmp_path: Path,
    capsys,
) -> None:
    """Після успіху CLI повідомляє шлях до звіту."""
    input_path = write_csv(
        tmp_path,
        HEADER + "2026-09-01,18.5,62.0,1013.2,3.4\n",
    )
    output_path = tmp_path / "summary.txt"

    exit_code = main(
        [
            str(input_path),
            str(output_path),
        ]
    )

    captured = capsys.readouterr()

    assert exit_code == 0
    assert "Звіт записано у:" in captured.out
    assert str(output_path) in captured.out


def test_parser_uses_default_threshold() -> None:
    """Без --threshold використовується значення 5.0."""
    parser = build_parser()

    arguments = parser.parse_args(
        [
            "input.csv",
            "summary.txt",
        ]
    )

    assert arguments.threshold == 5.0
