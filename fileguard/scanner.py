"""Обход каталога, расчёт хешей и сравнение снимков."""

import hashlib
import os
from pathlib import Path

from fileguard.errors import ScanError

CHUNK_SIZE = 65536
NEW = "новый"
CHANGED = "изменён"
DELETED = "удалён"


def file_hash(path):
    """Вычисляет SHA-256 файла.

    Args:
        path (str | Path): Путь к файлу.

    Returns:
        str: Хеш в виде шестнадцатеричной строки.

    Raises:
        ScanError: Файл не удалось прочитать.
    """
    digest = hashlib.sha256()
    try:
        with open(path, "rb") as stream:
            # Чтение блоками, чтобы не загружать большой файл в память
            while chunk := stream.read(CHUNK_SIZE):
                digest.update(chunk)
    except OSError as error:
        message = f"Не удалось прочитать файл {path}: {error}"
        raise ScanError(message) from error
    return digest.hexdigest()


def check_directory(directory):
    """Проверяет, что путь указывает на существующий каталог.

    Args:
        directory (str): Путь, заданный пользователем.

    Returns:
        Path: Абсолютный путь к каталогу.

    Raises:
        ScanError: Путь пуст или не является каталогом.
    """
    if not str(directory).strip():
        raise ScanError("Каталог не выбран")
    path = Path(directory)
    if not path.is_dir():
        raise ScanError(f"Каталог не найден: {directory}")
    return path.resolve()


def raise_walk_error(error):
    """Прерывает обход, если подкаталог недоступен.

    Args:
        error (OSError): Ошибка, полученная от os.walk.

    Raises:
        ScanError: Всегда.
    """
    raise ScanError(f"Нет доступа к каталогу: {error}") from error


def list_files(directory, excluded=()):
    """Возвращает все обычные файлы каталога и его подкаталогов.

    Args:
        directory (str): Путь к каталогу.
        excluded (tuple): Пути к файлам, которые нужно пропустить.

    Returns:
        list[Path]: Отсортированные пути к файлам.

    Raises:
        ScanError: Каталог недоступен.
    """
    root = check_directory(directory)
    skip = {Path(item).resolve() for item in excluded}
    found = []
    for current, folders, names in os.walk(root, onerror=raise_walk_error):
        folders[:] = [name for name in folders if name != ".git"]
        for name in names:
            path = Path(current) / name
            if path.is_symlink() or not path.is_file():
                continue
            if path.resolve() not in skip:
                found.append(path)
    return sorted(found)


def create_snapshot(directory, excluded=()):
    """Создаёт снимок каталога.

    Args:
        directory (str): Путь к каталогу.
        excluded (tuple): Пути к файлам, которые нужно пропустить.

    Returns:
        dict[str, str]: Относительный путь файла и его SHA-256.

    Raises:
        ScanError: Каталог или файл недоступен.
    """
    root = check_directory(directory)
    return {
        path.relative_to(root).as_posix(): file_hash(path)
        for path in list_files(root, excluded)
    }


def compare_snapshots(old, new):
    """Сравнивает два снимка.

    Args:
        old (dict[str, str]): Сохранённый снимок.
        new (dict[str, str]): Текущий снимок.

    Returns:
        list[tuple[str, str]]: Пары (путь, статус) по алфавиту.
    """
    result = [(path, NEW) for path in new.keys() - old.keys()]
    result += [(path, DELETED) for path in old.keys() - new.keys()]
    result += [
        (path, CHANGED)
        for path in old.keys() & new.keys()
        if old[path] != new[path]
    ]
    return sorted(result)


def summarize(changes):
    """Формирует краткую сводку об изменениях.

    Args:
        changes (list[tuple[str, str]]): Пары (путь, статус).

    Returns:
        str: Текст для строки состояния.
    """
    if not changes:
        return "Изменений нет"
    statuses = [status for _, status in changes]
    parts = [
        f"{status}: {statuses.count(status)}"
        for status in (NEW, CHANGED, DELETED)
    ]
    return ", ".join(parts)
