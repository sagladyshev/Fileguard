"""Тесты модуля filters."""

import pytest

from fileguard import filters
from fileguard.errors import FilterError


def test_patterns():
    """Проверяет разбор и применение масок."""
    patterns = filters.parse_patterns("*.log, tmp/*\n# комментарий")
    assert patterns == ["*.log", "tmp/*"]
    snapshot = {"a/x.log": "1", "tmp/y": "2", "z.txt": "3"}
    assert filters.apply_patterns(snapshot, patterns) == {"z.txt": "3"}
    assert not filters.is_excluded("z.txt", patterns)


def test_load_patterns_missing(tmp_path):
    """Проверяет ошибку для отсутствующего файла.

    Args:
        tmp_path (Path): Временный каталог.
    """
    with pytest.raises(FilterError):
        filters.load_patterns(tmp_path / "none")


def test_find_duplicates():
    """Проверяет наличие и отсутствие дубликатов."""
    assert filters.find_duplicates({"a": "1", "b": "1"}) == [["a", "b"]]
    assert filters.find_duplicates({"a": "1", "b": "2"}) == []
