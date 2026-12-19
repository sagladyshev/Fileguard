# FileGuard — система контроля целостности файлов

FileGuard запоминает состояние каталога (путь и хеш SHA-256 каждого файла)
и при следующей проверке показывает, какие файлы **появились**,
**изменились** или **были удалены**. Так можно заметить подмену важных
файлов, случайную порчу данных или несанкционированные правки.

Программа работает в двух режимах: с графическим окном (Tkinter) и из
консоли. Сторонние библиотеки для работы не нужны.

## Авторы

Группа БИБ265:

- Гладышев Сергей
- Попов Антон
- Шаравова Анастасия
- Дьяконов Михаил

## Возможности

- создание снимка каталога со всеми вложенными папками;
- сравнение каталога со снимком: статусы «новый», «изменён», «удалён»;
- сохранение снимка и отчёта в JSON или CSV (формат по расширению файла);
- маски исключения файлов (`*.log`, `tmp/*`) и файл с масками;
- поиск файлов с одинаковым содержимым (дубликатов);
- журнал проверок (время, каталог, количество изменений);
- коды завершения для использования в скриптах.

## Установка

Нужен Python 3.9 или новее. Для окна нужен Tkinter (в Debian/Ubuntu:
`sudo apt install python3-tk`; в Windows и macOS он входит в установщик).

```
git clone https://github.com/sagladyshev/Fileguard.git
cd FileGuard
pip install -r requirements.txt
```

`requirements.txt` содержит только средства разработки: `pytest` для тестов
и `sphinx` для документации.

## Графический режим

```
python main.py
python main.py --directory data --snapshot snaps/data.csv --history log.json
```

Параметры необязательны: `--directory` задаёт начальный каталог,
`--snapshot` — файл снимка (`.json` или `.csv`, по умолчанию
`snapshot.json`), `--history` — файл журнала (по умолчанию `history.json`).
Папка для этих файлов должна существовать.

### Сценарий работы

1. Нажмите «Обзор» и выберите каталог. При необходимости впишите маски
   исключения через запятую в поле «Исключить».
2. Нажмите «Создать снимок». Состояние каталога сохранится в файл снимка.

   ![Снимок создан](docs/screenshots/snapshot.png)

3. После изменения файлов нажмите «Проверить». В таблице появятся пути и
   статусы, а в строке состояния — сводка.

   ![Результат проверки](docs/screenshots/check.png)

4. Нажмите «Сохранить отчёт» и выберите файл `.json` или `.csv`.

## Консольный режим

Команды: `create`, `check`, `duplicates`, `history`.

```
$ python main.py create --directory data
Снимок создан, файлов: 4

$ python main.py check --directory data --report report.csv
изменён: config.ini
новый: docs/new.txt
удалён: old.csv
новый: 1, изменён: 1, удалён: 1

$ python main.py check --directory data --exclude "*.log,tmp/*"
$ python main.py check --directory data --ignore-file ignore.txt
$ python main.py duplicates --directory data
$ python main.py history
```

| Параметр | Команды | Значение |
|---|---|---|
| `--directory` | create, check, duplicates | каталог (обязательный) |
| `--snapshot` | create, check | файл снимка, по умолчанию `snapshot.json` |
| `--report` | check | файл отчёта `.json` или `.csv` |
| `--history` | check, history | файл журнала, по умолчанию `history.json` |
| `--exclude` | create, check, duplicates | маски через запятую |
| `--ignore-file` | create, check, duplicates | файл масок, по одной на строку; строки с `#` — комментарии |

Код завершения `check`: `0` — изменений нет, `1` — есть изменения,
`2` — ошибка. Это удобно для автоматических проверок по расписанию.

## Форматы файлов

Снимок JSON:

```json
[
  {"path": "docs/report.txt", "sha256": "9f86d081884c7d65..."}
]
```

Снимок CSV имеет столбцы `path,sha256`, отчёт — `path,status`.
Пути в файлах всегда относительные и с разделителем `/`, поэтому снимок
можно переносить между системами. Служебные файлы (снимок, журнал, отчёт),
каталог `.git` и символические ссылки при проверке пропускаются.

## Использование как модуля

```python
from fileguard import scanner, storage

storage.save_snapshot(scanner.create_snapshot("data"), "snapshot.json")
# ... позже ...
old = storage.load_snapshot("snapshot.json")
changes = scanner.compare_snapshots(old, scanner.create_snapshot("data"))
for path, status in changes:
    print(status, path)
```

Все ошибки вызывают исключения, наследуемые от `FileGuardError`
(`ScanError`, `StorageError`, `FilterError`).

## Структура проекта

| Файл | Назначение |
|---|---|
| `main.py` | точка входа: окно или консольная команда |
| `fileguard/scanner.py` | обход каталога, SHA-256, сравнение снимков |
| `fileguard/filters.py` | маски исключения, дубликаты |
| `fileguard/storage.py` | снимки и отчёты в JSON и CSV |
| `fileguard/history.py` | журнал проверок |
| `fileguard/cli.py` | консольные команды |
| `fileguard/gui.py` | окно Tkinter |
| `tests/` | тесты pytest |
| `docs/` | документация Sphinx |

## Тесты и документация

```
pytest
sphinx-build -b html docs docs/html
```

Тесты запускаются из корня проекта. Тесты окна пропускаются, если нет
графического дисплея. Документация открывается из `docs/html/index.html`.
## Демонстрация

Скрипт подготовки тестовых данных и инструкция по показу в окне и консоли
лежат в папке [docs/demo](docs/demo/README.md).
