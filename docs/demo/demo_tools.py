"""Подготовка демонстрации FileGuard.

Команды:
    python docs/demo/demo_tools.py reset
        создать чистую демо-папку и сбросить снимок
    python docs/demo/demo_tools.py change
        изменить, удалить и добавить файлы
"""

import shutil
import sys
from pathlib import Path

BASE = Path(__file__).resolve().parent / "workspace"
DATA = BASE / "data"
STATE = BASE / "state"

FILES = {
    "report.txt": "Квартальный отчёт\n",
    "config.ini": "[server]\nport = 8080\n",
    "notes.txt": "Важные заметки\n",
    "old.csv": "id;name\n1;test\n",
    "docs/readme.txt": "Инструкция\n",
    "docs/notes_copy.txt": "Важные заметки\n",
    "logs/app.log": "запуск 10:00\n",
}


def print_commands():
    """Печатает готовые команды для запуска из корня проекта."""
    data, state = DATA.as_posix(), STATE.as_posix()
    snap, log = f"{state}/snapshot.json", f"{state}/history.json"
    base = f'--directory "{data}" --snapshot "{snap}"'
    print("Демо-папка готова. Команды (запускать в папке проекта):\n")
    print(f'ОКНО:\n  python main.py --directory "{data}" '
          f'--snapshot "{snap}" --history "{log}"\n')
    print("КОНСОЛЬ:")
    print(f"  python main.py create {base}")
    print(f'  python main.py check {base} --history "{log}" '
          f'--report "{state}/report.csv"')
    print(f'  python main.py check {base} --history "{log}" '
          '--exclude "*.log"')
    print(f'  python main.py duplicates --directory "{data}"')
    print(f'  python main.py history --history "{log}"')
    print('  python main.py create --directory "нет_такой_папки"')


def reset():
    """Пересоздаёт демо-папку и очищает снимок, журнал и отчёты."""
    if BASE.exists():
        shutil.rmtree(BASE)
    STATE.mkdir(parents=True)
    for name, text in FILES.items():
        path = DATA / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
    print_commands()


def change():
    """Вносит четыре изменения в демо-папку."""
    (DATA / "config.ini").write_text(
        "[server]\nport = 9999\n", encoding="utf-8"
    )
    (DATA / "old.csv").unlink(missing_ok=True)
    (DATA / "docs" / "new_file.txt").write_text("Новый файл\n", "utf-8")
    with open(DATA / "logs" / "app.log", "a", encoding="utf-8") as stream:
        stream.write("ошибка 10:05\n")
    print("Изменено: config.ini, logs/app.log. Удалено: old.csv.")
    print("Добавлено: docs/new_file.txt")


def main():
    """Запускает команду из параметров."""
    actions = {"reset": reset, "change": change}
    if len(sys.argv) != 2 or sys.argv[1] not in actions:
        sys.exit("Использование: python docs/demo/demo_tools.py reset|change")
    actions[sys.argv[1]]()


if __name__ == "__main__":
    main()
