"""Формування текстового звіту для Lab 6, варіант 18."""

from pathlib import Path

from kzp_lab06.analysis import (
    DEFAULT_WIND_THRESHOLD,
    average_temperature_by_month,
    filter_by_wind,
    temperature_extremes,
    unique_months,
)
from kzp_lab06.loader import WeatherRecord


def build_report(
    records: list[WeatherRecord],
    threshold: float = DEFAULT_WIND_THRESHOLD,
) -> str:
    """Формує детермінований текстовий звіт."""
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

    lines.extend(
        [
            "",
            "Середня температура за місяцями:",
        ]
    )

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
            "{date}: temperature={temperature:.2f}, wind={wind:.2f}".format(
                date=record["date"],
                temperature=record["temperature"],
                wind=record["wind"],
            )
        )

    return "\n".join(lines) + "\n"


def write_report(
    records: list[WeatherRecord],
    output_path: Path,
    threshold: float = DEFAULT_WIND_THRESHOLD,
) -> None:
    """Записує звіт у UTF-8 файл із LF-роздільниками."""
    report = build_report(
        records,
        threshold,
    )

    output_path.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    with output_path.open(
        "w",
        encoding="utf-8",
        newline="\n",
    ) as target:
        target.write(report)
