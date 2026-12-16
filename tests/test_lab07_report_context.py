"""Тести власного контекстного менеджера Lab 7."""

from pathlib import Path

import pytest

from kzp_lab07.report_context import ReportFile


def test_report_file_closes_after_normal_exit(tmp_path: Path) -> None:
    path = tmp_path / "report.txt"

    manager = ReportFile(path)

    with manager as target:
        target.write("test")
        assert not target.closed

    assert manager.file is not None
    assert manager.file.closed
    assert path.read_text(encoding="utf-8") == "test"


def test_report_file_closes_after_exception(tmp_path: Path) -> None:
    path = tmp_path / "report.txt"
    manager = ReportFile(path)

    with pytest.raises(RuntimeError, match="test failure"):
        with manager as target:
            target.write("before error")
            raise RuntimeError("test failure")

    assert manager.file is not None
    assert manager.file.closed


def test_report_file_creates_parent_directory(tmp_path: Path) -> None:
    path = tmp_path / "nested" / "report.txt"

    with ReportFile(path) as target:
        target.write("created")

    assert path.read_text(encoding="utf-8") == "created"
