"""Консольный режим."""

import argparse
import sys

from fileguard import filters, history, scanner, storage
from fileguard.errors import FileGuardError

COMMANDS = ("create", "check", "history", "duplicates")
EXIT_OK = 0
EXIT_CHANGES = 1
EXIT_ERROR = 2


def build_parser():
    """Описывает команды и параметры.

    Returns:
        argparse.ArgumentParser: Готовый разборщик.
    """
    parser = argparse.ArgumentParser(
        prog="main.py", description="FileGuard: контроль целостности файлов"
    )
    commands = parser.add_subparsers(dest="command", required=True)
    for name in ("create", "check", "duplicates"):
        command = commands.add_parser(name)
        command.add_argument("--directory", required=True, help="каталог")
        command.add_argument("--exclude", default="", help="маски через ,")
        command.add_argument("--ignore-file", default="", help="файл масок")
        if name != "duplicates":
            command.add_argument("--snapshot", default="snapshot.json")
        if name == "check":
            command.add_argument("--report", default="", help="json/csv")
            command.add_argument("--history", default="history.json")
    log = commands.add_parser("history")
    log.add_argument("--history", default="history.json")
    return parser


def collect_patterns(args):
    """Объединяет маски из параметра и файла.

    Args:
        args (argparse.Namespace): Поля exclude и ignore_file.

    Returns:
        list[str]: Все маски.

    Raises:
        FilterError: Файл масок не прочитан.
    """
    from_file = filters.load_patterns(args.ignore_file)
    return filters.parse_patterns(args.exclude) + from_file


def current_snapshot(args, excluded=()):
    """Создаёт снимок с учётом масок.

    Args:
        args (argparse.Namespace): Поле directory и маски.
        excluded (tuple): Служебные файлы.

    Returns:
        dict[str, str]: Пути и хеши.

    Raises:
        FileGuardError: Ошибка чтения.
    """
    snapshot = scanner.create_snapshot(args.directory, excluded)
    return filters.apply_patterns(snapshot, collect_patterns(args))


def run_create(args):
    """Выполняет команду create.

    Args:
        args (argparse.Namespace): Параметры команды.

    Returns:
        int: Код завершения.
    """
    snapshot = current_snapshot(args, (args.snapshot,))
    storage.save_snapshot(snapshot, args.snapshot)
    print(f"Снимок создан, файлов: {len(snapshot)}")
    return EXIT_OK


def run_check(args):
    """Выполняет команду check.

    Args:
        args (argparse.Namespace): Параметры команды.

    Returns:
        int: 0, если изменений нет, иначе 1.
    """
    patterns = collect_patterns(args)
    old = filters.apply_patterns(
        storage.load_snapshot(args.snapshot), patterns
    )
    service = [args.snapshot, args.history]
    if args.report:
        service.append(args.report)
    changes = scanner.compare_snapshots(old, current_snapshot(args, service))
    for path, status in changes:
        print(f"{status}: {path}")
    print(scanner.summarize(changes))
    if args.report:
        storage.save_report(changes, args.report)
    record = history.make_record(args.directory, changes)
    history.add_record(args.history, record)
    return EXIT_CHANGES if changes else EXIT_OK


def run_duplicates(args):
    """Выполняет команду duplicates.

    Args:
        args (argparse.Namespace): Параметры команды.

    Returns:
        int: Код завершения.
    """
    groups = filters.find_duplicates(current_snapshot(args))
    for group in groups:
        print(" = ".join(group))
    print(f"Групп дубликатов: {len(groups)}")
    return EXIT_OK


def run_history(args):
    """Выполняет команду history.

    Args:
        args (argparse.Namespace): Поле history.

    Returns:
        int: Код завершения.
    """
    print(history.format_history(history.load_history(args.history)))
    return EXIT_OK


def run(argv):
    """Разбирает аргументы и запускает команду.

    Args:
        argv (list[str]): Аргументы без имени программы.

    Returns:
        int: Код завершения.
    """
    args = build_parser().parse_args(argv)
    handlers = {
        "create": run_create,
        "check": run_check,
        "duplicates": run_duplicates,
        "history": run_history,
    }
    try:
        return handlers[args.command](args)
    except FileGuardError as error:
        print(f"Ошибка: {error}", file=sys.stderr)
        return EXIT_ERROR
