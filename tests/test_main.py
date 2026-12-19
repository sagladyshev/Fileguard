"""Тесты main.py."""

import sys
import tkinter as tk

import pytest

import main


def test_parse_args_defaults():
    """Значения по умолчанию."""
    args = main.parse_args([])
    assert (args.directory, args.snapshot) == ("", "snapshot.json")


def test_parse_args_values():
    """Заданные значения читаются."""
    assert main.parse_args(["--directory", "d"]).directory == "d"


def test_main_runs_cli(tmp_path, monkeypatch):
    """Команда из консоли выполняется без окна."""
    path = str(tmp_path / "h.json")
    monkeypatch.setattr(sys, "argv", ["main.py", "history", "--history", path])
    with pytest.raises(SystemExit) as info:
        main.main()
    assert info.value.code == 0


def test_main_no_display(monkeypatch):
    """Без дисплея выводится сообщение об ошибке."""
    def broken():
        raise tk.TclError("нет дисплея")

    monkeypatch.setattr(sys, "argv", ["main.py"])
    monkeypatch.setattr(main.tk, "Tk", broken)
    with pytest.raises(SystemExit) as info:
        main.main()
    assert "нет дисплея" in str(info.value.code)
