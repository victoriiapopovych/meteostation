"""Об'єктна модель метеостанції для лабораторної роботи №7."""

from abc import ABC, abstractmethod
from dataclasses import dataclass
from datetime import date
import math
from typing import Protocol, runtime_checkable


STANDARD_PRESSURE = 1013.25


@runtime_checkable
class DangerousReading(Protocol):
    """Описує погодний запис, для якого можна визначити індекс небезпеки."""

    @property
    def date(self) -> date:
        """Повертає дату спостереження."""
        ...

    @property
    def temperature(self) -> float:
        """Повертає температуру."""
        ...

    @property
    def pressure(self) -> float:
        """Повертає атмосферний тиск."""
        ...

    @property
    def wind(self) -> float:
        """Повертає швидкість вітру."""
        ...

    def danger_index(self) -> float:
        """Повертає індекс небезпеки."""
        ...


@dataclass(frozen=True)
class DangerSummary:
    """Зберігає незмінний підсумок небезпечних днів."""

    total_readings: int
    dangerous_dates: tuple[date, ...]


class WeatherReading(ABC):
    """Базовий погодний запис метеостанції."""

    def __init__(
        self,
        reading_date: date,
        temperature: float,
        humidity: float,
        pressure: float,
        wind: float,
    ) -> None:
        self._date = reading_date
        self._temperature = self._validate_temperature(temperature)
        self.humidity = humidity
        self._pressure = self._validate_non_negative("pressure", pressure)
        self._wind = self._validate_non_negative("wind", wind)

    @property
    def date(self) -> date:
        """Повертає дату спостереження."""
        return self._date

    @property
    def temperature(self) -> float:
        """Повертає температуру."""
        return self._temperature

    @property
    def humidity(self) -> float:
        """Повертає відносну вологість."""
        return self._humidity

    @humidity.setter
    def humidity(self, value: float) -> None:
        """Встановлює вологість у межах від 0 до 100 відсотків."""
        value = self._validate_finite("humidity", value)
        if not 0.0 <= value <= 100.0:
            raise ValueError("humidity має бути в межах 0..100")
        self._humidity = value

    @property
    def pressure(self) -> float:
        """Повертає атмосферний тиск."""
        return self._pressure

    @property
    def wind(self) -> float:
        """Повертає швидкість вітру."""
        return self._wind

    @abstractmethod
    def danger_index(self) -> float:
        """Обчислює індекс небезпеки для конкретного підтипу."""
        raise NotImplementedError

    def sort_key(self) -> date:
        """Повертає ключ упорядкування за датою."""
        return self.date

    def __str__(self) -> str:
        """Повертає коротке представлення погодного запису."""
        return f"{self.date.isoformat()}: temperature={self.temperature:.2f}, wind={self.wind:.2f}"

    def __repr__(self) -> str:
        """Повертає діагностичне представлення погодного запису."""
        return (
            f"{type(self).__name__}("
            f"reading_date={self.date!r}, "
            f"temperature={self.temperature!r}, "
            f"humidity={self.humidity!r}, "
            f"pressure={self.pressure!r}, "
            f"wind={self.wind!r})"
        )

    def __eq__(self, other: object) -> bool:
        """Порівнює записи одного конкретного підтипу за повним станом."""
        if not isinstance(other, WeatherReading):
            return NotImplemented

        return type(self) is type(other) and (
            self.date,
            self.temperature,
            self.humidity,
            self.pressure,
            self.wind,
        ) == (
            other.date,
            other.temperature,
            other.humidity,
            other.pressure,
            other.wind,
        )

    @staticmethod
    def _validate_finite(field: str, value: float) -> float:
        value = float(value)
        if not math.isfinite(value):
            raise ValueError(f"{field} має бути скінченним числом")
        return value

    @classmethod
    def _validate_temperature(cls, value: float) -> float:
        value = cls._validate_finite("temperature", value)
        if value < -273.15:
            raise ValueError("temperature не може бути нижчою за -273.15")
        return value

    @classmethod
    def _validate_non_negative(cls, field: str, value: float) -> float:
        value = cls._validate_finite(field, value)
        if value < 0:
            raise ValueError(f"{field} не може бути від'ємним")
        return value


class DailyReading(WeatherReading):
    """Описує звичайне погодне спостереження."""

    def danger_index(self) -> float:
        """Обчислює індекс небезпеки звичайного спостереження."""
        pressure_deficit = max(0.0, STANDARD_PRESSURE - self.pressure)
        return self.wind + pressure_deficit / 10.0


class StormReading(WeatherReading):
    """Описує штормове погодне спостереження."""

    def danger_index(self) -> float:
        """Обчислює посилений індекс небезпеки штормового спостереження."""
        pressure_deficit = max(0.0, STANDARD_PRESSURE - self.pressure)
        return 1.5 * self.wind + pressure_deficit / 5.0
