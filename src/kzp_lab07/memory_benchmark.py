"""Порівняння пам'яті словникової та об'єктної моделей."""

import argparse
import csv
import tracemalloc
from collections.abc import Callable
from datetime import date
from pathlib import Path
from typing import TypeVar

from kzp_lab07.loader import load_records as load_object_records
from kzp_lab07.models import WeatherReading


T = TypeVar("T")


def measure_peak_memory(operation: Callable[[], T]) -> tuple[T, int]:
    """Виконує операцію та повертає результат і пікову пам'ять у байтах."""
    tracemalloc.start()

    try:
        result = operation()
        _, peak = tracemalloc.get_traced_memory()
    finally:
        tracemalloc.stop()

    return result, peak


def load_dict_records(path: Path) -> list[dict[str, object]]:
    """Завантажує CSV у словникову модель для контрольного порівняння."""
    records: list[dict[str, object]] = []

    with path.open("r", encoding="utf-8", newline="") as source:
        reader = csv.DictReader(source, strict=True)

        for row in reader:
            records.append(
                {
                    "date": date.fromisoformat(row["date"]),
                    "temperature": float(row["temperature"]),
                    "humidity": float(row["humidity"]),
                    "pressure": float(row["pressure"]),
                    "wind": float(row["wind"]),
                }
            )

    return records


def normalize_dict_records(
    records: list[dict[str, object]],
) -> list[tuple[object, ...]]:
    """Перетворює словникові записи у стабільне представлення."""
    return [
        (
            record["date"],
            record["temperature"],
            record["humidity"],
            record["pressure"],
            record["wind"],
        )
        for record in records
    ]


def normalize_object_records(
    records: list[WeatherReading],
) -> list[tuple[object, ...]]:
    """Перетворює об'єктні записи у стабільне представлення."""
    return [
        (
            record.date,
            record.temperature,
            record.humidity,
            record.pressure,
            record.wind,
        )
        for record in records
    ]


def compare_memory(path: Path) -> dict[str, int | bool]:
    """Порівнює пікову пам'ять двох моделей на однаковому CSV."""
    dict_records, dict_peak = measure_peak_memory(lambda: load_dict_records(path))
    object_records, object_peak = measure_peak_memory(lambda: load_object_records(path))

    return {
        "dict_peak_bytes": dict_peak,
        "object_peak_bytes": object_peak,
        "results_equal": normalize_dict_records(dict_records)
        == normalize_object_records(object_records),
    }


def main() -> int:
    """Запускає memory benchmark із командного рядка."""
    parser = argparse.ArgumentParser(description="Порівняння пам'яті dict та object models Lab 7.")
    parser.add_argument("input", type=Path)
    arguments = parser.parse_args()

    result = compare_memory(arguments.input)

    print(f"Dict peak: {result['dict_peak_bytes'] / 1024 / 1024:.3f} MiB")
    print(f"Object peak: {result['object_peak_bytes'] / 1024 / 1024:.3f} MiB")
    print(f"Results equal: {result['results_equal']}")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
