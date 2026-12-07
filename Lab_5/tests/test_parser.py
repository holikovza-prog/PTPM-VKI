"""Тесты для ForumParser.

Парсинг проверяется на локальной HTML-фикстуре, поэтому интернет не нужен.
Сетевой запрос parse_page тестируется через mock requests.get.
"""

import unittest
from pathlib import Path
from unittest.mock import Mock, patch

from src.database import DatabaseRepository
from src.parser import ForumParser


FIXTURE_PATH = Path(__file__).parent / "fixtures" / "comments.html"


class TestForumParser(unittest.TestCase):
    """Минимум 2 тест-кейса для парсера."""

    def setUp(self):
        self.parser = ForumParser()
        self.html = FIXTURE_PATH.read_text(encoding="utf-8")

    def test_parse_html_extracts_comments_from_fixture(self):
        comments = self.parser.parse_html(self.html)

        self.assertEqual(len(comments), 3)
        self.assertEqual(comments[0]["id"], 101)
        self.assertEqual(comments[0]["name"], "alice")
        self.assertIn("<b>первый</b>", comments[0]["message"])

        self.assertEqual(comments[1]["id"], 102)
        self.assertEqual(comments[1]["name"], "bob")
        self.assertIn("href=\"https://example.com\"", comments[1]["message"])

    def test_parse_html_returns_ids_as_int_and_names_as_strings(self):
        comments = self.parser.parse_html(self.html)
        for comment in comments:
            self.assertIsInstance(comment["id"], int)
            self.assertIsInstance(comment["name"], str)
            self.assertIsInstance(comment["message"], str)
            self.assertTrue(comment["name"])
            self.assertTrue(comment["message"])

    def test_save_to_db_persists_parsed_comments(self):
        repo = DatabaseRepository(":memory:")
        try:
            comments = self.parser.parse_html(self.html)
            saved = self.parser.save_to_db(comments, repo)

            self.assertEqual(saved, 3)
            self.assertEqual(repo.get_by_id(101)["name"], "alice")
            self.assertEqual(len(repo.get_by_name("alice")), 2)
        finally:
            repo.close()

    def test_parse_page_uses_requests_with_user_agent(self):
        mock_response = Mock()
        mock_response.text = self.html
        mock_response.encoding = "utf-8"
        mock_response.raise_for_status = Mock()

        with patch("src.parser.requests.get", return_value=mock_response) as mock_get:
            comments = self.parser.parse_page("https://example.com/forum/topic")

        mock_get.assert_called_once()
        args, kwargs = mock_get.call_args
        self.assertEqual(args[0], "https://example.com/forum/topic")
        self.assertIn("headers", kwargs)
        self.assertIn("User-Agent", kwargs["headers"])
        self.assertEqual(len(comments), 3)


if __name__ == "__main__":
    unittest.main()
