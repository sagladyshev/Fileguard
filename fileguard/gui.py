"""Графический интерфейс на Tkinter."""

import tkinter as tk
from tkinter import filedialog, messagebox, ttk

from fileguard import filters, history, scanner, storage
from fileguard.errors import FileGuardError

FILE_TYPES = [("JSON", "*.json"), ("CSV", "*.csv")]


class App:
    """Главное окно приложения.

    Attributes:
        root (tk.Tk): Корневое окно.
        snapshot_path (str): Путь к файлу снимка.
        directory (tk.StringVar): Выбранный каталог.
        status (tk.StringVar): Текст строки состояния.
        history_path (str): Путь к журналу проверок.
        exclude (tk.StringVar): Маски исключения.
        changes (list | None): Результат последней проверки.
        table (ttk.Treeview): Таблица результатов.
    """

    def __init__(self, root, directory, snapshot_path, history_path):
        """Настраивает окно.

        Args:
            root (tk.Tk): Корневое окно.
            directory (str): Начальный каталог.
            snapshot_path (str): Путь к файлу снимка.
            history_path (str): Путь к журналу проверок.
        """
        self.root = root
        self.snapshot_path = snapshot_path
        self.history_path = history_path
        self.exclude = tk.StringVar()
        self.directory = tk.StringVar(value=directory)
        self.status = tk.StringVar(value="Выберите каталог")
        self.changes = None
        root.title("Контроль целостности файлов")
        root.geometry("700x450")
        self.build_path_row()
        self.build_exclude_row()
        self.build_buttons()
        self.table = self.build_table()
        self.build_status_bar()
        self.directory.trace_add("write", self.reset_results)

    def build_path_row(self):
        """Создаёт поле выбора каталога и кнопку «Обзор»."""
        row = ttk.Frame(self.root, padding=8)
        row.pack(fill="x")
        ttk.Label(row, text="Каталог:").pack(side="left")
        entry = ttk.Entry(row, textvariable=self.directory)
        entry.pack(side="left", fill="x", expand=True, padx=8)
        button = ttk.Button(row, text="Обзор", command=self.browse)
        button.pack(side="left")

    def build_exclude_row(self):
        """Создаёт поле для масок исключения."""
        row = ttk.Frame(self.root, padding=(8, 0, 8, 8))
        row.pack(fill="x")
        ttk.Label(row, text="Исключить:").pack(side="left")
        entry = ttk.Entry(row, textvariable=self.exclude)
        entry.pack(side="left", fill="x", expand=True, padx=8)

    def build_buttons(self):
        """Создаёт кнопки действий."""
        row = ttk.Frame(self.root, padding=(8, 0))
        row.pack(fill="x")
        actions = (
            ("Создать снимок", self.make_snapshot),
            ("Проверить", self.check),
            ("Сохранить отчёт", self.export_report),
        )
        for text, command in actions:
            button = ttk.Button(row, text=text, command=command)
            button.pack(side="left", padx=(0, 8))

    def build_table(self):
        """Создаёт таблицу результатов с полосой прокрутки.

        Returns:
            ttk.Treeview: Созданная таблица.
        """
        frame = ttk.Frame(self.root, padding=8)
        frame.pack(fill="both", expand=True)
        table = ttk.Treeview(
            frame, columns=("path", "status"), show="headings"
        )
        table.heading("path", text="Путь к файлу")
        table.heading("status", text="Статус")
        table.column("path", width=520)
        table.column("status", width=120, stretch=False)
        scroll = ttk.Scrollbar(frame, orient="vertical", command=table.yview)
        table.configure(yscrollcommand=scroll.set)
        table.pack(side="left", fill="both", expand=True)
        scroll.pack(side="right", fill="y")
        return table

    def build_status_bar(self):
        """Создаёт строку состояния."""
        label = ttk.Label(
            self.root, textvariable=self.status, relief="sunken", padding=4
        )
        first = self.root.winfo_children()[0]
        label.pack(fill="x", side="bottom", before=first)

    def browse(self):
        """Открывает диалог выбора каталога."""
        chosen = filedialog.askdirectory()
        if chosen:
            self.directory.set(chosen)

    def reset_results(self, *_args):
        """Очищает устаревшие результаты.

        Args:
            *_args: Служебные аргументы Tkinter.
        """
        self.changes = None
        self.table.delete(*self.table.get_children())

    def show_error(self, error):
        """Показывает сообщение об ошибке.

        Args:
            error (FileGuardError): Перехваченное исключение.
        """
        self.status.set("Ошибка")
        messagebox.showerror("Ошибка", str(error))

    def take_snapshot(self):
        """Снимает текущее состояние выбранного каталога.

        Returns:
            dict[str, str]: Пути и хеши файлов.

        Raises:
            FileGuardError: Каталог или файл недоступен.
        """
        self.status.set("Идёт сканирование…")
        self.root.update_idletasks()
        snapshot = scanner.create_snapshot(
            self.directory.get(),
            excluded=(self.snapshot_path, self.history_path),
        )
        patterns = filters.parse_patterns(self.exclude.get())
        return filters.apply_patterns(snapshot, patterns)

    def make_snapshot(self):
        """Создаёт и сохраняет снимок."""
        try:
            snapshot = self.take_snapshot()
            storage.save_snapshot(snapshot, self.snapshot_path)
        except FileGuardError as error:
            self.show_error(error)
            return
        self.reset_results()
        self.status.set(f"Снимок создан, файлов: {len(snapshot)}")

    def check(self):
        """Сравнивает каталог с сохранённым снимком."""
        self.reset_results()
        try:
            old = storage.load_snapshot(self.snapshot_path)
            patterns = filters.parse_patterns(self.exclude.get())
            old = filters.apply_patterns(old, patterns)
            changes = scanner.compare_snapshots(old, self.take_snapshot())
            record = history.make_record(self.directory.get(), changes)
            history.add_record(self.history_path, record)
        except FileGuardError as error:
            self.show_error(error)
            return
        self.changes = changes
        for row in changes:
            self.table.insert("", "end", values=row)
        self.status.set(scanner.summarize(changes))

    def export_report(self):
        """Сохраняет результат последней проверки."""
        if self.changes is None:
            self.status.set("Сначала выполните проверку")
            return
        path = filedialog.asksaveasfilename(
            defaultextension=".json", filetypes=FILE_TYPES
        )
        if not path:
            return
        try:
            storage.save_report(self.changes, path)
        except FileGuardError as error:
            self.show_error(error)
            return
        self.status.set(f"Отчёт сохранён: {path}")
