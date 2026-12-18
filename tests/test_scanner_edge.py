"""Дополнительные тесты scanner."""

import pytest

from fileguard import scanner
from fileguard.errors import ScanError


def test_check_directory_ok(tmp_path):
    """Каталог принимается и приводится к абсолютному пути."""
    assert scanner.check_directory(tmp_path) == tmp_path.resolve()


def test_check_directory_is_file(tmp_path):
    """Файл вместо каталога вызывает ошибку."""
    (tmp_path / "f").write_text("1", encoding="utf-8")
    with pytest.raises(ScanError):
        scanner.check_directory(tmp_path / "f")


def test_raise_walk_error():
    """Ошибка обхода превращается в ScanError."""
    with pytest.raises(ScanError):
        scanner.raise_walk_error(OSError("нет доступа"))


def test_list_files_skips_git(tmp_path):
    """Каталог .git пропускается, остальные файлы находятся."""
    (tmp_path / ".git").mkdir()
    (tmp_path / ".git" / "x").write_text("1", encoding="utf-8")
    (tmp_path / "a.txt").write_text("1", encoding="utf-8")
    assert [p.name for p in scanner.list_files(tmp_path)] == ["a.txt"]


def test_list_files_missing(tmp_path):
    """Отсутствующий каталог вызывает ошибку."""
    with pytest.raises(ScanError):
        scanner.list_files(tmp_path / "none")


def test_summarize():
    """Сводка для отсутствия и наличия изменений."""
    assert scanner.summarize([]) == "Изменений нет"
    assert scanner.summarize([("a", scanner.NEW)]) == (
        "новый: 1, изменён: 0, удалён: 0"
    )
