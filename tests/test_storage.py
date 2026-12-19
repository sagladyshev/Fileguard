"""Тесты модуля storage."""

import pytest

from fileguard import storage
from fileguard.errors import StorageError


@pytest.mark.parametrize("name", ["s.json", "s.csv"])
def test_snapshot_roundtrip(tmp_path, name):
    """Проверяет сохранение и загрузку снимка.

    Args:
        tmp_path (Path): Временный каталог.
        name (str): Имя файла.
    """
    snapshot = {"папка/файл.txt": "0" * 64}
    storage.save_snapshot(snapshot, tmp_path / name)
    assert storage.load_snapshot(tmp_path / name) == snapshot


@pytest.mark.parametrize("text", ["{", '{"a": 1}', '[{"path": "a"}]'])
def test_load_damaged_snapshot(tmp_path, text):
    """Проверяет ошибку для повреждённого снимка.

    Args:
        tmp_path (Path): Временный каталог.
        text (str): Содержимое файла.
    """
    (tmp_path / "s.json").write_text(text, encoding="utf-8")
    with pytest.raises(StorageError):
        storage.load_snapshot(tmp_path / "s.json")


def test_save_report(tmp_path):
    """Проверяет запись отчёта.

    Args:
        tmp_path (Path): Временный каталог.
    """
    storage.save_report([("a", "новый")], tmp_path / "r.csv")
    assert "a,новый" in (tmp_path / "r.csv").read_text(encoding="utf-8")


def test_save_report_bad_format(tmp_path):
    """Проверяет отказ от неизвестного расширения.

    Args:
        tmp_path (Path): Временный каталог.
    """
    with pytest.raises(StorageError):
        storage.save_report([], tmp_path / "r.txt")
