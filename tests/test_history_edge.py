"""Дополнительные тесты history."""

from datetime import datetime

import pytest

from fileguard import history
from fileguard.errors import StorageError


def test_make_record():
    """Запись содержит время и счётчики."""
    moment = datetime(2026, 1, 2, 3, 4, 5)
    changes = [("a", "новый"), ("b", "удалён")]
    record = history.make_record("data", changes, moment)
    assert record["time"] == "2026-01-02 03:04:05"
    assert (record["new"], record["changed"], record["deleted"]) == (1, 0, 1)


def test_is_valid_record():
    """Полная запись корректна, неполная и не словарь нет."""
    assert history.is_valid_record(history.make_record("d", []))
    assert not history.is_valid_record({"time": "x"})
    assert not history.is_valid_record("text")


def test_add_record_limit(tmp_path):
    """В журнале остаются только последние записи."""
    path = tmp_path / "h.json"
    for _ in range(history.MAX_RECORDS + 1):
        history.add_record(path, history.make_record("d", []))
    assert len(history.load_history(path)) == history.MAX_RECORDS


def test_add_record_bad_path(tmp_path):
    """Запись в несуществующую папку вызывает ошибку."""
    with pytest.raises(StorageError):
        history.add_record(tmp_path / "no" / "h.json", {})


def test_format_history():
    """Пустой и непустой журнал."""
    assert history.format_history([]) == "Журнал пуст"
    record = history.make_record("d", [("a", "новый")])
    assert "новых: 1" in history.format_history([record])
