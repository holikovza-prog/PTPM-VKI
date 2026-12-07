# Лабораторная работа №5 — Парсинг и тестирование

## Состав

- `src/database.py` — `DatabaseRepository`, SQLite, таблица `comments`.
- `src/parser.py` — `ForumParser`, загрузка HTML через `requests`, разбор через `BeautifulSoup`.
- `tests/test_database.py` — минимум 2 теста на каждый метод БД.
- `tests/test_parser.py` — тесты парсера на локальной HTML-фикстуре (`tests/fixtures/comments.html`).
- `tests/fixtures/comments.html` — сохранённый HTML-слепок, чтобы тесты не зависели от интернета.

## База данных

Таблица `comments`:

| Поле | Тип | Ограничение |
|---|---|---|
| `id` | `INTEGER PRIMARY KEY` | уникальный id комментария |
| `name` | `TEXT NOT NULL` | логин, до 256 символов |
| `message` | `TEXT NOT NULL` | текст/HTML, до 8096 символов |

## Установка и запуск

```powershell
cd Lab_5
python -m pip install -r requirements.txt
python -m unittest discover -s tests -v
```
