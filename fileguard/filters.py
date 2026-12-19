"""Маски исключения файлов и поиск дубликатов."""

from fnmatch import fnmatch

from fileguard.errors import FilterError


def parse_patterns(text):
    """Разбирает строку с масками через запятую или с новой строки.

    Args:
        text (str): Например, "*.log, temp/*".

    Returns:
        list[str]: Маски без пустых значений и комментариев.
    """
    patterns = []
    for part in text.replace(",", "\n").splitlines():
        part = part.strip()
        if part and not part.startswith("#"):
            patterns.append(part)
    return patterns


def load_patterns(path):
    """Читает маски из файла.

    Args:
        path (str): Путь к файлу; пустая строка означает «нет файла».

    Returns:
        list[str]: Список масок.

    Raises:
        FilterError: Файл не удалось прочитать.
    """
    if not path:
        return []
    try:
        with open(path, encoding="utf-8") as stream:
            return parse_patterns(stream.read())
    except (OSError, UnicodeError) as error:
        raise FilterError(f"Не прочитан файл масок {path}: {error}") from error


def is_excluded(relative_path, patterns):
    """Проверяет, подходит ли путь под одну из масок.

    Args:
        relative_path (str): Путь относительно каталога.
        patterns (list[str]): Маски.

    Returns:
        bool: True, если файл нужно пропустить.
    """
    name = relative_path.rsplit("/", 1)[-1]
    return any(
        fnmatch(relative_path, pattern) or fnmatch(name, pattern)
        for pattern in patterns
    )


def apply_patterns(snapshot, patterns):
    """Убирает из снимка исключённые файлы.

    Args:
        snapshot (dict[str, str]): Пути и хеши.
        patterns (list[str]): Маски.

    Returns:
        dict[str, str]: Отфильтрованный снимок.
    """
    return {
        path: digest
        for path, digest in snapshot.items()
        if not is_excluded(path, patterns)
    }


def find_duplicates(snapshot):
    """Находит файлы с одинаковым содержимым.

    Args:
        snapshot (dict[str, str]): Пути и хеши.

    Returns:
        list[list[str]]: Группы путей одинаковых файлов.
    """
    groups = {}
    for path, digest in sorted(snapshot.items()):
        groups.setdefault(digest, []).append(path)
    return [paths for paths in groups.values() if len(paths) > 1]
