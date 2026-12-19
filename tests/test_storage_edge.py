"""Дополнительные тесты storage."""

import pytest

from fileguard import storage
from fileguard.errors import StorageError


def test_get_format():
    """Расширение определяется без учёта регистра."""
    assert storage.get_format("a.JSON") == "json"
    assert storage.get_format("a.csv") == "csv"


def test_get_format_bad():
    """Неизвестное расширение вызывает ошибку."""
    with pytest.raises(StorageError):
        storage.get_format("a.txt")


def test_write_rows_bad_path(tmp_path):
    """Запись в каталог вместо файла вызывает ошибку."""
    (tmp_path / "x.json").mkdir()
    with pytest.raises(StorageError):
        storage.write_rows(tmp_path / "x.json", storage.REPORT_FIELDS, [])


def test_read_rows_json(tmp_path):
    """Отчёт JSON читается обратно."""
    storage.save_report([("a", "новый")], tmp_path / "r.json")
    rows = storage.read_rows(tmp_path / "r.json", storage.REPORT_FIELDS)
    assert rows == [("a", "новый")]


def test_read_rows_missing(tmp_path):
    """Отсутствующий файл вызывает ошибку."""
    with pytest.raises(StorageError):
        storage.read_rows(tmp_path / "no.json", storage.REPORT_FIELDS)


def test_read_rows_bad_header(tmp_path):
    """Неверный заголовок CSV вызывает ошибку."""
    (tmp_path / "s.csv").write_text("a,b\n1,2\n", encoding="utf-8")
    with pytest.raises(StorageError):
        storage.read_rows(tmp_path / "s.csv", storage.SNAPSHOT_FIELDS)


def test_load_snapshot_short_hash(tmp_path):
    """Хеш неверной длины отвергается."""
    text = '[{"path": "a", "sha256": "1"}]'
    (tmp_path / "s.json").write_text(text, encoding="utf-8")
    with pytest.raises(StorageError):
        storage.load_snapshot(tmp_path / "s.json")


def test_save_snapshot_bad_directory(tmp_path):
    """Запись в несуществующую папку вызывает ошибку."""
    with pytest.raises(StorageError):
        storage.save_snapshot({}, tmp_path / "no" / "s.json")
