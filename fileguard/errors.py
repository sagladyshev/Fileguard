"""Исключения приложения."""


class FileGuardError(Exception):
    """Базовое исключение приложения."""


class ScanError(FileGuardError):
    """Ошибка чтения каталога или файла."""


class StorageError(FileGuardError):
    """Ошибка чтения или записи снимка и отчёта."""


class FilterError(FileGuardError):
    """Ошибка чтения файла масок."""
