"""Тесты графического интерфейса."""

import tkinter as tk

import pytest

from fileguard.gui import App


@pytest.fixture
def app(tmp_path):
    """Создаёт скрытое окно.

    Args:
        tmp_path (Path): Временный каталог.

    Yields:
        App: Приложение для теста.
    """
    try:
        root = tk.Tk()
    except tk.TclError:
        pytest.skip("Нет графического дисплея")
    root.withdraw()
    data = tmp_path / "data"
    data.mkdir()
    snapshot = str(tmp_path / "s.json")
    yield App(root, str(data), snapshot, str(tmp_path / "h.json"))
    root.destroy()


def test_check(app, tmp_path):
    """Проверяет обнаружение нового файла.

    Args:
        app (App): Приложение.
        tmp_path (Path): Временный каталог.
    """
    app.make_snapshot()
    (tmp_path / "data" / "a.txt").write_text("1", encoding="utf-8")
    app.check()
    assert app.changes == [("a.txt", "новый")]
    assert len(app.table.get_children()) == 1


def test_check_without_snapshot(app, monkeypatch):
    """Проверяет сообщение об ошибке без снимка.

    Args:
        app (App): Приложение.
        monkeypatch (pytest.MonkeyPatch): Подмена диалога.
    """
    messages = []
    monkeypatch.setattr(
        "tkinter.messagebox.showerror", lambda *args: messages.append(args)
    )
    app.check()
    assert app.changes is None
    assert len(messages) == 1


def test_export_before_check(app):
    """Проверяет отказ сохранять отчёт до проверки.

    Args:
        app (App): Приложение.
    """
    app.export_report()
    assert app.status.get() == "Сначала выполните проверку"


def test_browse(app, monkeypatch):
    """Выбранный каталог записывается в поле; отмена оставляет прежний."""
    before = app.directory.get()
    monkeypatch.setattr("tkinter.filedialog.askdirectory", lambda: "")
    app.browse()
    assert app.directory.get() == before
    monkeypatch.setattr("tkinter.filedialog.askdirectory", lambda: "new")
    app.browse()
    assert app.directory.get() == "new"


def test_make_snapshot(app):
    """Снимок создаётся и сохраняется в файл."""
    app.make_snapshot()
    assert app.status.get().startswith("Снимок создан")


def test_make_snapshot_bad_directory(app, monkeypatch):
    """Пустой каталог даёт сообщение об ошибке."""
    shown = []
    monkeypatch.setattr(
        "tkinter.messagebox.showerror", lambda *args: shown.append(args)
    )
    app.directory.set("")
    app.make_snapshot()
    assert shown and app.status.get() == "Ошибка"


def test_check_no_changes(app):
    """Без изменений таблица пуста."""
    app.make_snapshot()
    app.check()
    assert app.changes == []
    assert app.status.get() == "Изменений нет"


def test_export_report(app, tmp_path, monkeypatch):
    """Отчёт сохраняется; при отмене диалога файл не создаётся."""
    app.make_snapshot()
    app.check()
    report = tmp_path / "r.csv"
    monkeypatch.setattr(
        "tkinter.filedialog.asksaveasfilename", lambda **kwargs: ""
    )
    app.export_report()
    assert not report.exists()
    monkeypatch.setattr(
        "tkinter.filedialog.asksaveasfilename", lambda **kwargs: str(report)
    )
    app.export_report()
    assert report.exists()


def test_reset_results(app):
    """Сброс очищает результаты."""
    app.changes = [("a", "новый")]
    app.reset_results()
    assert app.changes is None
