"""Дополнительные тесты cli."""

import argparse

import pytest

from fileguard import cli


def test_build_parser():
    """Команда разбирается; без команды разбор завершается."""
    assert cli.build_parser().parse_args(["history"]).command == "history"
    with pytest.raises(SystemExit):
        cli.build_parser().parse_args([])


def test_collect_patterns(tmp_path):
    """Маски из параметра и файла объединяются."""
    (tmp_path / "i.txt").write_text("*.tmp", encoding="utf-8")
    args = argparse.Namespace(
        exclude="*.log", ignore_file=str(tmp_path / "i.txt")
    )
    assert cli.collect_patterns(args) == ["*.log", "*.tmp"]


def test_current_snapshot_exclude(tmp_path):
    """Файлы по маске не попадают в снимок."""
    (tmp_path / "a.log").write_text("1", encoding="utf-8")
    (tmp_path / "b.txt").write_text("1", encoding="utf-8")
    args = argparse.Namespace(
        directory=str(tmp_path), exclude="*.log", ignore_file=""
    )
    assert list(cli.current_snapshot(args)) == ["b.txt"]


def test_create_bad_directory(tmp_path):
    """Несуществующий каталог даёт код ошибки."""
    code = cli.run(["create", "--directory", str(tmp_path / "none")])
    assert code == cli.EXIT_ERROR


def test_duplicates(tmp_path, capsys):
    """Дубликаты находятся и выводятся."""
    (tmp_path / "a.txt").write_text("1", encoding="utf-8")
    (tmp_path / "b.txt").write_text("1", encoding="utf-8")
    assert cli.run(["duplicates", "--directory", str(tmp_path)]) == cli.EXIT_OK
    assert "a.txt = b.txt" in capsys.readouterr().out


def test_history_command(tmp_path, capsys):
    """Пустой журнал выводится; повреждённый даёт ошибку."""
    path = str(tmp_path / "h.json")
    assert cli.run(["history", "--history", path]) == cli.EXIT_OK
    assert "Журнал пуст" in capsys.readouterr().out
    (tmp_path / "h.json").write_text("{", encoding="utf-8")
    assert cli.run(["history", "--history", path]) == cli.EXIT_ERROR


def test_check_report_and_bad_ignore_file(tmp_path):
    """Отчёт сохраняется; неверный файл масок даёт ошибку."""
    data = tmp_path / "data"
    data.mkdir()
    base = ["--directory", str(data), "--snapshot", str(tmp_path / "s.json")]
    cli.run(["create", *base])
    report = tmp_path / "r.csv"
    log = str(tmp_path / "h.json")
    cli.run(["check", *base, "--report", str(report), "--history", log])
    assert report.exists()
    bad = ["--ignore-file", str(tmp_path / "none")]
    assert cli.run(["check", *base, *bad]) == cli.EXIT_ERROR
