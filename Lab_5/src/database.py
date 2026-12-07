"""Работа с базой данных SQLite для хранения комментариев форума.

Таблица comments создаётся автоматически при инициализации репозитория.
Ограничения полей взяты из задания:
- id      INTEGER PRIMARY KEY  — уникальный идентификатор сообщения с форума
- name    TEXT NOT NULL        — логин пользователя, до 256 символов
- message TEXT NOT NULL        — текст сообщения (может содержать HTML), до 8096 символов
"""

from __future__ import annotations

import sqlite3
from typing import Any


class DatabaseRepository:
    """Репозиторий для CRUD-операций с таблицей comments."""

    MAX_NAME_LENGTH = 256
    MAX_MESSAGE_LENGTH = 8096

    def __init__(self, db_path: str = ":memory:") -> None:
        """Открывает соединение с БД и создаёт таблицу при необходимости.

        Args:
            db_path: Путь к файлу SQLite или ":memory:" для БД в памяти.
                     В тестах удобно использовать ":memory:", чтобы не создавать файлы.
        """
        self.db_path = db_path
        # check_same_thread=False позволяет использовать соединение аккуратно в простых сценариях;
        # для учебного проекта и unittest этого достаточно.
        self.connection = sqlite3.connect(self.db_path)
        self.connection.row_factory = sqlite3.Row
        self._create_table()

    def _create_table(self) -> None:
        """Создаёт таблицу comments, если её ещё нет."""
        self.connection.execute(
            """
            CREATE TABLE IF NOT EXISTS comments (
                id INTEGER PRIMARY KEY,
                name TEXT NOT NULL,
                message TEXT NOT NULL
            )
            """
        )
        self.connection.commit()

    def close(self) -> None:
        """Закрывает соединение с БД."""
        self.connection.close()

    def _validate_id(self, comment_id: Any) -> None:
        if isinstance(comment_id, bool) or not isinstance(comment_id, int):
            raise TypeError("comment_id должен быть целым числом (int)")
        if comment_id <= 0:
            raise ValueError("comment_id должен быть положительным целым числом")

    def _validate_name(self, username: Any) -> None:
        if not isinstance(username, str):
            raise TypeError("name должен быть строкой (str)")
        if not username.strip():
            raise ValueError("name не может быть пустым")
        if len(username) > self.MAX_NAME_LENGTH:
            raise ValueError(f"name не может быть длиннее {self.MAX_NAME_LENGTH} символов")

    def _validate_message(self, message: Any) -> None:
        if not isinstance(message, str):
            raise TypeError("message должен быть строкой (str)")
        if not message:
            raise ValueError("message не может быть пустым")
        if len(message) > self.MAX_MESSAGE_LENGTH:
            raise ValueError(
                f"message не может быть длиннее {self.MAX_MESSAGE_LENGTH} символов"
            )

    @staticmethod
    def _row_to_dict(row: sqlite3.Row | None) -> dict[str, Any] | None:
        if row is None:
            return None
        return {"id": row["id"], "name": row["name"], "message": row["message"]}

    def get_by_id(self, comment_id: int) -> dict[str, Any] | None:
        """Возвращает одну запись по id или None, если записи нет."""
        self._validate_id(comment_id)
        row = self.connection.execute(
            "SELECT id, name, message FROM comments WHERE id = ?",
            (comment_id,),
        ).fetchone()
        return self._row_to_dict(row)

    def get_by_name(self, username: str) -> list[dict[str, Any]]:
        """Возвращает список всех записей пользователя с заданным name."""
        self._validate_name(username)
        rows = self.connection.execute(
            "SELECT id, name, message FROM comments WHERE name = ? ORDER BY id",
            (username,),
        ).fetchall()
        return [self._row_to_dict(row) for row in rows if row is not None]

    def add(self, comment_id: int, username: str, message: str) -> bool:
        """Добавляет новую запись. Возвращает True при успехе.

        Валидация выполняется до вставки. При дублировании id SQLite
        выбрасывает IntegrityError из-за PRIMARY KEY — это ожидаемое поведение.
        """
        self._validate_id(comment_id)
        self._validate_name(username)
        self._validate_message(message)

        self.connection.execute(
            "INSERT INTO comments (id, name, message) VALUES (?, ?, ?)",
            (comment_id, username, message),
        )
        self.connection.commit()
        return True

    def update(self, comment_id: int, new_message: str) -> bool:
        """Изменяет message у существующей записи по id.

        Returns:
            True, если запись обновлена.

        Raises:
            ValueError: если записи с таким id нет.
        """
        self._validate_id(comment_id)
        self._validate_message(new_message)

        cursor = self.connection.execute(
            "UPDATE comments SET message = ? WHERE id = ?",
            (new_message, comment_id),
        )
        self.connection.commit()
        if cursor.rowcount == 0:
            raise ValueError(f"Запись с id={comment_id} не найдена")
        return True

    def delete(self, comment_id: int) -> bool:
        """Удаляет запись по id.

        Returns:
            True, если запись удалена.

        Raises:
            ValueError: если записи с таким id нет.
        """
        self._validate_id(comment_id)
        cursor = self.connection.execute(
            "DELETE FROM comments WHERE id = ?",
            (comment_id,),
        )
        self.connection.commit()
        if cursor.rowcount == 0:
            raise ValueError(f"Запись с id={comment_id} не найдена")
        return True
