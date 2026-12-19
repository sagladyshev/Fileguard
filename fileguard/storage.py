"""Сохранение и загрузка снимков и отчётов в JSON и CSV."""

import csv
import json
from pathlib import Path

from fileguard.errors import StorageError

SNAPSHOT_FIELDS = ("path", "sha256")
REPORT_FIELDS = ("path", "status")
HASH_LENGTH = 64


def get_format(path):
    """Определяет формат файла по расширению.

    Args:
        path (str): Путь к файлу.

    Returns:
        str: "json" или "csv".

    Raises:
        StorageError: Расширение не поддерживается.
    """
    suffix = Path(path).suffix.lower().lstrip(".")
    if suffix not in ("json", "csv"):
        raise StorageError(f"Нужен файл .json или .csv: {path}")
    return suffix


def write_rows(path, fields, rows):
    """Записывает таблицу в JSON или CSV.

    Args:
        path (str): Путь к файлу.
        fields (tuple[str, str]): Названия двух столбцов.
        rows (list[tuple[str, str]]): Строки таблицы.

    Raises:
        StorageError: Файл не удалось записать.
    """
    file_format = get_format(path)
    try:
        with open(path, "w", encoding="utf-8", newline="") as stream:
            if file_format == "json":
                records = [dict(zip(fields, row)) for row in rows]
                json.dump(records, stream, ensure_ascii=False, indent=2)
            else:
                writer = csv.writer(stream)
                writer.writerow(fields)
                writer.writerows(rows)
    except (OSError, UnicodeError) as error:
        raise StorageError(f"Не удалось записать {path}: {error}") from error


def read_rows(path, fields):
    """Читает таблицу из JSON или CSV.

    Args:
        path (str): Путь к файлу.
        fields (tuple[str, str]): Ожидаемые названия столбцов.

    Returns:
        list[tuple[str, str]]: Строки таблицы.

    Raises:
        StorageError: Файл отсутствует или повреждён.
    """
    file_format = get_format(path)
    try:
        with open(path, encoding="utf-8", newline="") as stream:
            if file_format == "json":
                records = json.load(stream)
            else:
                reader = csv.DictReader(stream)
                if tuple(reader.fieldnames or ()) != fields:
                    raise StorageError(f"Неверный заголовок CSV: {path}")
                records = list(reader)
        rows = [tuple(record[field] for field in fields) for record in records]
    except FileNotFoundError as error:
        raise StorageError(f"Файл не найден: {path}") from error
    except (OSError, ValueError, KeyError, TypeError, csv.Error) as error:
        raise StorageError(f"Файл повреждён: {path} ({error})") from error
    if not all(isinstance(value, str) for row in rows for value in row):
        raise StorageError(f"Неверные типы данных в файле: {path}")
    return rows


def save_snapshot(snapshot, path):
    """Сохраняет снимок.

    Args:
        snapshot (dict[str, str]): Пути и хеши файлов.
        path (str): Путь к файлу снимка.

    Raises:
        StorageError: Снимок не удалось записать.
    """
    write_rows(path, SNAPSHOT_FIELDS, sorted(snapshot.items()))


def load_snapshot(path):
    """Загружает снимок.

    Args:
        path (str): Путь к файлу снимка.

    Returns:
        dict[str, str]: Пути и хеши файлов.

    Raises:
        StorageError: Снимок отсутствует или повреждён.
    """
    rows = read_rows(path, SNAPSHOT_FIELDS)
    if any(len(digest) != HASH_LENGTH for _, digest in rows):
        raise StorageError(f"Неверная длина хеша в снимке: {path}")
    return dict(rows)


def save_report(changes, path):
    """Сохраняет отчёт о проверке.

    Args:
        changes (list[tuple[str, str]]): Пары (путь, статус).
        path (str): Путь к файлу отчёта.

    Raises:
        StorageError: Отчёт не удалось записать.
    """
    write_rows(path, REPORT_FIELDS, changes)
