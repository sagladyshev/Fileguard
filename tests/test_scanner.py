"""Тесты модуля scanner."""

import pytest

from fileguard import scanner
from fileguard.errors import ScanError


def test_file_hash(tmp_path):
    """Проверяет известный хеш.

    Args:
        tmp_path (Path): Временный каталог.
    """
    (tmp_path / "a.txt").write_bytes(b"abc")
    assert scanner.file_hash(tmp_path / "a.txt").startswith("ba7816bf")


def test_file_hash_missing(tmp_path):
    """Проверяет ошибку для отсутствующего файла.

    Args:
        tmp_path (Path): Временный каталог.
    """
    with pytest.raises(ScanError):
        scanner.file_hash(tmp_path / "none")


def test_create_snapshot(tmp_path):
    """Проверяет относительные пути и исключение файлов.

    Args:
        tmp_path (Path): Временный каталог.
    """
    (tmp_path / "sub").mkdir()
    (tmp_path / "sub" / "a.txt").write_text("1", encoding="utf-8")
    (tmp_path / "skip.json").write_text("[]", encoding="utf-8")
    result = scanner.create_snapshot(tmp_path, (tmp_path / "skip.json",))
    assert list(result) == ["sub/a.txt"]


@pytest.mark.parametrize("path", ["", "no_such_directory"])
def test_create_snapshot_bad_directory(path):
    """Проверяет ошибку для неверного каталога.

    Args:
        path (str): Неверный путь.
    """
    with pytest.raises(ScanError):
        scanner.create_snapshot(path)


def test_compare_snapshots():
    """Проверяет все три статуса."""
    old = {"a": "1", "b": "2"}
    new = {"b": "3", "c": "4"}
    assert scanner.compare_snapshots(old, new) == [
        ("a", scanner.DELETED),
        ("b", scanner.CHANGED),
        ("c", scanner.NEW),
    ]


def test_compare_snapshots_equal():
    """Проверяет отсутствие изменений."""
    assert scanner.compare_snapshots({"a": "1"}, {"a": "1"}) == []
