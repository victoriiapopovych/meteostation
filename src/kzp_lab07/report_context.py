"""Власний контекстний менеджер для безпечного запису звітів."""

from pathlib import Path
from types import TracebackType
from typing import TextIO


class ReportFile:
    """Керує відкриттям і гарантованим закриттям UTF-8 файла звіту."""

    def __init__(self, path: Path) -> None:
        self.path = path
        self.file: TextIO | None = None

    def __enter__(self) -> TextIO:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.file = self.path.open("w", encoding="utf-8", newline="\n")
        return self.file

    def __exit__(
        self,
        exc_type: type[BaseException] | None,
        exc_value: BaseException | None,
        traceback: TracebackType | None,
    ) -> bool:
        if self.file is not None:
            self.file.close()

        return False
