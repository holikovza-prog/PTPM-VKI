"""Тесты для DatabaseRepository.

Используется БД в памяти (:memory:), поэтому тесты не создают файлы на диске
и не зависят друг от друга.
"""

import sqlite3
import unittest

from src.database import DatabaseRepository


class TestDatabaseRepository(unittest.TestCase):
    """Минимум 2 тест-кейса на каждый метод репозитория."""

    def setUp(self):
        self.repo = DatabaseRepository(":memory:")

    def tearDown(self):
        self.repo.close()

    # --- add ---

    def test_add_inserts_record_and_returns_true(self):
        result = self.repo.add(1, "alice", "<p>Hello</p>")
        self.assertTrue(result)
        stored = self.repo.get_by_id(1)
        self.assertEqual(stored, {"id": 1, "name": "alice", "message": "<p>Hello</p>"})

    def test_add_duplicate_id_raises_integrity_error(self):
        self.repo.add(1, "alice", "first")
        with self.assertRaises(sqlite3.IntegrityError):
            self.repo.add(1, "bob", "second")

    # --- get_by_id ---

    def test_get_by_id_returns_existing_record(self):
        self.repo.add(10, "bob", "text")
        record = self.repo.get_by_id(10)
        self.assertIsNotNone(record)
        self.assertEqual(record["name"], "bob")

    def test_get_by_id_returns_none_for_missing_record(self):
        self.assertIsNone(self.repo.get_by_id(999))

    # --- get_by_name ---

    def test_get_by_name_returns_all_user_records(self):
        self.repo.add(1, "alice", "one")
        self.repo.add(2, "bob", "two")
        self.repo.add(3, "alice", "three")
        records = self.repo.get_by_name("alice")
        self.assertEqual(len(records), 2)
        self.assertEqual([r["id"] for r in records], [1, 3])

    def test_get_by_name_returns_empty_list_for_unknown_user(self):
        self.repo.add(1, "alice", "one")
        self.assertEqual(self.repo.get_by_name("nobody"), [])

    # --- update ---

    def test_update_changes_message_for_existing_record(self):
        self.repo.add(1, "alice", "old")
        result = self.repo.update(1, "new <b>html</b>")
        self.assertTrue(result)
        self.assertEqual(self.repo.get_by_id(1)["message"], "new <b>html</b>")

    def test_update_nonexistent_id_raises_value_error(self):
        with self.assertRaises(ValueError):
            self.repo.update(404, "new")

    # --- delete ---

    def test_delete_removes_existing_record(self):
        self.repo.add(1, "alice", "text")
        result = self.repo.delete(1)
        self.assertTrue(result)
        self.assertIsNone(self.repo.get_by_id(1))

    def test_delete_nonexistent_id_raises_value_error(self):
        with self.assertRaises(ValueError):
            self.repo.delete(404)

    # --- Валидация (полезные дополнительные проверки) ---

    def test_add_rejects_too_long_name(self):
        long_name = "a" * 257  # лимит по заданию — 256
        with self.assertRaises(ValueError):
            self.repo.add(1, long_name, "text")

    def test_add_rejects_too_long_message(self):
        long_message = "x" * 8097  # лимит по заданию — 8096
        with self.assertRaises(ValueError):
            self.repo.add(1, "alice", long_message)


if __name__ == "__main__":
    unittest.main()
