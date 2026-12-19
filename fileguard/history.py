"""Журнал выполненных проверок."""

import json
from datetime import datetime
from pathlib import Path

from fileguard.errors import StorageError
from fileguard.scanner import CHANGED, DELETED, NEW

COUNT_KEYS = {NEW: "new", CHANGED: "changed", DELETED: "deleted"}
RECORD_KEYS = ("time", "directory", "new", "changed", "deleted")
MAX_RECORDS = 100


def make_record(directory, changes, moment=None):
    """Формирует запись о проверке.

    Args:
        directory (str): Проверенный каталог.
        changes (list[tuple[str, str]]): Пары (путь, статус).
        moment (datetime | None): Время проверки, по умолчанию текущее.

    Returns:
        dict: Поля time, directory, new, changed, deleted.
    """
    moment = moment or datetime.now()
    record = {
        "time": moment.isoformat(sep=" ", timespec="seconds"),
        "directory": Path(directory).as_posix(),
        "new": 0,
        "changed": 0,
        "deleted": 0,
    }
    for _, status in changes:
        record[COUNT_KEYS[status]] += 1
    return record


def is_valid_record(record):
    """Проверяет структуру записи журнала.

    Args:
        record (object): Элемент, прочитанный из JSON.

    Returns:
        bool: True, если все поля на месте.
    """
    return isinstance(record, dict) and all(
        key in record for key in RECORD_KEYS
    )


def load_history(path):
    """Читает журнал.

    Args:
        path (str): Путь к файлу журнала.

    Returns:
        list[dict]: Записи; пустой список, если файла ещё нет.

    Raises:
        StorageError: Журнал повреждён или недоступен.
    """
    try:
        with open(path, encoding="utf-8") as stream:
            records = json.load(stream)
    except FileNotFoundError:
        return []
    except (OSError, ValueError) as error:
        raise StorageError(f"Не прочитан журнал {path}: {error}") from error
    if not isinstance(records, list):
        raise StorageError(f"Неверный формат журнала: {path}")
    if not all(is_valid_record(record) for record in records):
        raise StorageError(f"Повреждённые записи в журнале: {path}")
    return records


def add_record(path, record):
    """Добавляет запись, сохраняя только последние MAX_RECORDS.

    Args:
        path (str): Путь к файлу журнала.
        record (dict): Новая запись.

    Raises:
        StorageError: Журнал не удалось прочитать или записать.
    """
    records = (load_history(path) + [record])[-MAX_RECORDS:]
    try:
        with open(path, "w", encoding="utf-8") as stream:
            json.dump(records, stream, ensure_ascii=False, indent=2)
    except (OSError, UnicodeError) as error:
        raise StorageError(f"Не записан журнал {path}: {error}") from error


def format_history(records):
    """Преобразует журнал в текст.

    Args:
        records (list[dict]): Записи журнала.

    Returns:
        str: По одной строке на проверку.
    """
    if not records:
        return "Журнал пуст"
    lines = []
    for item in records:
        lines.append(
            f"{item['time']}  {item['directory']}  "
            f"новых: {item['new']}, изменённых: {item['changed']}, "
            f"удалённых: {item['deleted']}"
        )
    return "\n".join(lines)
