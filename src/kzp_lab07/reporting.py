"""Формування текстового звіту Lab 7 із сумісністю Lab 6."""

from pathlib import Path

from kzp_lab07.analysis import (
    DEFAULT_WIND_THRESHOLD,
    average_temperature_by_month,
    filter_by_wind,
    temperature_extremes,
    unique_months,
)
from kzp_lab07.models import WeatherReading


def build_report(
    records: list[WeatherReading],
    threshold: float = DEFAULT_WIND_THRESHOLD,
) -> str:
    """Формує детермінований звіт у форматі Lab 6."""
    months = sorted(unique_months(records))
    averages = average_temperature_by_month(records)
    selected = filter_by_wind(records, threshold)

    lines = [
        "Метеостанція — лабораторна робота №6",
        "Варіант 18",
        "",
        f"Кількість записів: {len(records)}",
        f"Кількість унікальних місяців: {len(months)}",
    ]

    if records:
        minimum, maximum = temperature_extremes(records)
        lines.extend(
            [
                f"Мінімальна температура: {minimum:.2f}",
                f"Максимальна температура: {maximum:.2f}",
            ]
        )
    else:
        lines.extend(
            [
                "Мінімальна температура: немає даних",
                "Максимальна температура: немає даних",
            ]
        )

    lines.extend(["", "Середня температура за місяцями:"])

    if averages:
        for month in sorted(averages):
            lines.append(f"{month}: {averages[month]:.2f}")
    else:
        lines.append("немає даних")

    lines.extend(
        [
            "",
            f"Відбір: wind > {threshold:.2f}",
            f"Кількість відібраних записів: {len(selected)}",
        ]
    )

    for record in selected:
        lines.append(
            f"{record.date.isoformat()}: "
            f"temperature={record.temperature:.2f}, wind={record.wind:.2f}"
        )

    return "\n".join(lines) + "\n"


def write_report(
    records: list[WeatherReading],
    output_path: Path,
    threshold: float = DEFAULT_WIND_THRESHOLD,
) -> None:
    """Записує UTF-8 звіт із LF-роздільниками."""
    output_path.parent.mkdir(parents=True, exist_ok=True)

    with output_path.open("w", encoding="utf-8", newline="\n") as target:
        target.write(build_report(records, threshold))
