"""Точка входа приложения."""

import argparse
import sys
import tkinter as tk

from fileguard import cli
from fileguard.gui import App


def parse_args(argv=None):
    """Разбирает аргументы командной строки.

    Args:
        argv (list[str] | None): Аргументы без имени программы.

    Returns:
        argparse.Namespace: Поля directory, snapshot, history.
    """
    parser = argparse.ArgumentParser(description="Контроль целостности файлов")
    parser.add_argument("--directory", default="", help="каталог для проверки")
    parser.add_argument(
        "--snapshot", default="snapshot.json", help="файл снимка (json/csv)"
    )
    parser.add_argument("--history", default="history.json", help="журнал")
    return parser.parse_args(argv)


def main():
    """Запускает консольный режим или окно."""
    if sys.argv[1:] and sys.argv[1] in cli.COMMANDS:
        sys.exit(cli.run(sys.argv[1:]))
    args = parse_args()
    try:
        root = tk.Tk()
    except tk.TclError as error:
        sys.exit(f"Не удалось открыть окно: {error}")
    App(root, args.directory, args.snapshot, args.history)
    root.mainloop()


if __name__ == "__main__":
    main()
