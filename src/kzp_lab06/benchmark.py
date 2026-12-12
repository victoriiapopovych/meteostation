"""Benchmark in-memory і streaming підходів для Lab 6."""

import gc
import tracemalloc
from collections.abc import Callable
from itertools import cycle, islice
from pathlib import Path
from time import perf_counter

from kzp_lab06.streaming import (
    analyze_in_memory,
    analyze_streaming,
)


DEFAULT_RECORD_COUNT = 100_000


SAMPLE_ROWS = (
    "2026-09-01,18.5,62.0,1013.2,3.4",
    "2026-09-02,-2.0,80.0,1005.0,7.8",
    "2026-09-03,25.0,45.0,1018.6,1.2",
    "2026-09-04,12.0,55.0,1008.5,5.0",
    "2026-10-01,30.0,40.0,1015.0,6.2",
    "2026-10-02,10.0,70.0,1009.0,4.0",
    "2026-10-03,16.0,65.0,1011.0,8.0",
)

HEADER = "date,temperature,humidity,pressure,wind"


def generate_large_csv(
    path: Path,
    record_count: int = DEFAULT_RECORD_COUNT,
) -> None:
    """Генерує великий CSV для benchmark."""
    if record_count <= 0:
        raise ValueError("record_count повинен бути додатним")

    path.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    rows = islice(
        cycle(SAMPLE_ROWS),
        record_count,
    )

    with path.open(
        "w",
        encoding="utf-8",
        newline="\n",
    ) as target:
        target.write(HEADER)
        target.write("\n")

        for row in rows:
            target.write(row)
            target.write("\n")


def measure(
    operation: Callable[[], dict[str, object]],
) -> dict[str, object]:
    """Вимірює час і peak memory однієї операції."""
    gc.collect()

    tracemalloc.start()

    start = perf_counter()
    result = operation()
    elapsed_seconds = perf_counter() - start

    _, peak_bytes = tracemalloc.get_traced_memory()

    tracemalloc.stop()

    return {
        "result": result,
        "elapsed_seconds": elapsed_seconds,
        "peak_bytes": peak_bytes,
    }


def run_benchmark(
    path: Path,
) -> dict[str, object]:
    """Порівнює in-memory і streaming аналіз одного CSV."""
    in_memory = measure(lambda: analyze_in_memory(path))

    streaming = measure(lambda: analyze_streaming(path))

    results_equal = in_memory["result"] == streaming["result"]

    return {
        "in_memory": in_memory,
        "streaming": streaming,
        "results_equal": results_equal,
    }


def format_megabytes(byte_count: int) -> float:
    """Перетворює байти в MiB."""
    return byte_count / (1024 * 1024)


def main() -> None:
    """Генерує великий CSV та запускає benchmark."""
    path = Path(
        "data",
        "benchmark-input.csv",
    )

    generate_large_csv(
        path,
        DEFAULT_RECORD_COUNT,
    )

    benchmark = run_benchmark(path)

    in_memory = benchmark["in_memory"]
    streaming = benchmark["streaming"]

    if not isinstance(in_memory, dict):
        raise RuntimeError("Некоректний результат in-memory benchmark")

    if not isinstance(streaming, dict):
        raise RuntimeError("Некоректний результат streaming benchmark")

    print("Benchmark Lab 6")
    print(f"Records: {DEFAULT_RECORD_COUNT}")
    print()

    print("In-memory:")
    print(f"  time: {float(in_memory['elapsed_seconds']):.6f} s")
    print(f"  peak memory: {format_megabytes(int(in_memory['peak_bytes'])):.3f} MiB")

    print()

    print("Streaming:")
    print(f"  time: {float(streaming['elapsed_seconds']):.6f} s")
    print(f"  peak memory: {format_megabytes(int(streaming['peak_bytes'])):.3f} MiB")

    print()
    print(f"Results equal: {benchmark['results_equal']}")


if __name__ == "__main__":
    main()
