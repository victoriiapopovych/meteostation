"""CLI для лабораторної роботи №7, варіант 18."""

import argparse
import sys
from pathlib import Path

from kzp_lab07.analysis import DEFAULT_WIND_THRESHOLD
from kzp_lab07.errors import DataError
from kzp_lab07.loader import load_records
from kzp_lab07.reporting import write_report


def build_parser() -> argparse.ArgumentParser:
    """Створює parser аргументів командного рядка."""
    parser = argparse.ArgumentParser(
        description="Об'єктний аналіз CSV-даних метеостанції Lab 7, варіант 18."
    )

    parser.add_argument("input", type=Path)
    parser.add_argument("output", type=Path)

    parser.add_argument(
        "--threshold",
        type=float,
        default=DEFAULT_WIND_THRESHOLD,
    )

    return parser


def _print_data_error(error: DataError) -> None:
    """Виводить помилку даних у stderr."""
    try:
        sys.stderr.reconfigure(encoding="utf-8")
    except (AttributeError, ValueError):
        pass

    print(f"Помилка: {error}", file=sys.stderr)


def main(argv: list[str] | None = None) -> int:
    """Запускає Lab 7 CLI."""
    arguments = build_parser().parse_args(argv)

    try:
        records = load_records(arguments.input)
        write_report(records, arguments.output, arguments.threshold)
    except DataError as error:
        _print_data_error(error)
        return 2

    print(f"Звіт записано у: {arguments.output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
