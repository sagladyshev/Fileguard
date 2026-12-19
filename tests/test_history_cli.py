"""Тесты журнала и консольного режима."""

import pytest

from fileguard import cli, history
from fileguard.errors import StorageError


def test_history_roundtrip(tmp_path):
    """Проверяет запись и чтение журнала.

    Args:
        tmp_path (Path): Временный каталог.
    """
    path = tmp_path / "h.json"
    assert history.load_history(path) == []
    record = history.make_record("data", [("a", "новый")])
    history.add_record(path, record)
    assert history.load_history(path)[0]["new"] == 1


def test_history_damaged(tmp_path):
    """Проверяет ошибку для повреждённого журнала.

    Args:
        tmp_path (Path): Временный каталог.
    """
    (tmp_path / "h.json").write_text("{}", encoding="utf-8")
    with pytest.raises(StorageError):
        history.load_history(tmp_path / "h.json")


def test_cli_check(tmp_path):
    """Проверяет коды завершения: без изменений, с ними, при ошибке.

    Args:
        tmp_path (Path): Временный каталог.
    """
    base = ["--directory", str(tmp_path), "--snapshot"]
    base.append(str(tmp_path / "s.json"))
    log = ["--history", str(tmp_path / "h.json")]
    assert cli.run(["check", *base, *log]) == cli.EXIT_ERROR
    assert cli.run(["create", *base]) == cli.EXIT_OK
    assert cli.run(["check", *base, *log]) == cli.EXIT_OK
    (tmp_path / "new.txt").write_text("1", encoding="utf-8")
    assert cli.run(["check", *base, *log]) == cli.EXIT_CHANGES
