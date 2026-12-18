"""Дополнительные тесты filters."""

from fileguard import filters


def test_parse_patterns_empty():
    """Пустая строка даёт пустой список."""
    assert filters.parse_patterns("") == []


def test_load_patterns(tmp_path):
    """Маски читаются из файла; пустой путь означает «нет файла»."""
    (tmp_path / "ign.txt").write_text("*.tmp\n", encoding="utf-8")
    assert filters.load_patterns(tmp_path / "ign.txt") == ["*.tmp"]
    assert filters.load_patterns("") == []


def test_is_excluded():
    """Маска по имени подходит файлу в подкаталоге, чужое имя нет."""
    assert filters.is_excluded("dir/a.log", ["*.log"])
    assert not filters.is_excluded("dir/a.txt", ["*.log"])


def test_apply_patterns_empty():
    """Без масок снимок не меняется."""
    assert filters.apply_patterns({"a": "1"}, []) == {"a": "1"}
