"""CLI для лабораторної роботи №6, варіант 18."""

import argparse
import sys
from pathlib import Path

from kzp_lab06.analysis import DEFAULT_WIND_THRESHOLD
from kzp_lab06.errors import DataError
from kzp_lab06.loader import load_records
from kzp_lab06.report import write_report


def build_parser() -> argparse.ArgumentParser:
    """Створює parser аргументів командного рядка."""
    parser = argparse.ArgumentParser(
        description=("Аналіз CSV-даних метеостанції для лабораторної роботи №6, варіант 18.")
    )

    parser.add_argument(
        "input",
        type=Path,
        help="шлях до вхідного CSV-файла",
    )

    parser.add_argument(
        "output",
        type=Path,
        help="шлях до вихідного текстового звіту",
    )

    parser.add_argument(
        "--threshold",
        type=float,
        default=DEFAULT_WIND_THRESHOLD,
        help=(f"поріг швидкості вітру для відбору (за замовчуванням {DEFAULT_WIND_THRESHOLD})"),
    )

    return parser


def _print_data_error(error: DataError) -> None:
    """Виводить помилку даних у stderr з UTF-8."""
    try:
        sys.stderr.reconfigure(encoding="utf-8")
    except (AttributeError, ValueError):
        pass

    print(
        f"Помилка: {error}",
        file=sys.stderr,
    )


def main(
    argv: list[str] | None = None,
) -> int:
    """Запускає завантаження, аналіз і формування звіту."""
    parser = build_parser()
    arguments = parser.parse_args(argv)

    try:
        records = load_records(arguments.input)

        write_report(
            records,
            arguments.output,
            threshold=arguments.threshold,
        )
    except DataError as error:
        _print_data_error(error)
        return 2

    print(f"Звіт записано у: {arguments.output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
