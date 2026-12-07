"""Парсер комментариев форума.

Использует requests для загрузки HTML и BeautifulSoup4 для разбора.
Метод parse_page скачивает страницу по URL, parse_html разбирает уже
полученный HTML (удобно для тестов на фикстуре без сети).
"""

from __future__ import annotations

import re
from typing import Any

import requests
from bs4 import BeautifulSoup


class ForumParser:
    """Извлекает комментарии (id, автор, текст) из HTML страницы форума."""

    # Заголовки отправляются вместе с запросом. User-Agent нужен, чтобы сервер
    # не принимал запрос за простого бота и не отдавал 403/пустую страницу.
    DEFAULT_HEADERS = {
        "User-Agent": (
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
            "AppleWebKit/537.36 (KHTML, like Gecko) "
            "Chrome/124.0.0.0 Safari/537.36"
        ),
        "Accept-Language": "ru-RU,ru;q=0.9,en-US;q=0.8,en;q=0.7",
        "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
    }

    def __init__(self, timeout: int = 15) -> None:
        self.timeout = timeout

    def parse_page(self, url: str) -> list[dict[str, Any]]:
        """Скачивает страницу по URL и возвращает список комментариев.

        Args:
            url: Адрес страницы форума.

        Returns:
            Список словарей вида {"id": int, "name": str, "message": str}.
        """
        response = requests.get(url, headers=self.DEFAULT_HEADERS, timeout=self.timeout)
        response.raise_for_status()
        # Если сервер не указал кодировку, requests пытается угадать; для кириллицы
        # иногда полезно довериться apparent_encoding.
        if not response.encoding or response.encoding.lower() == "iso-8859-1":
            response.encoding = response.apparent_encoding
        return self.parse_html(response.text)

    def parse_html(self, html: str) -> list[dict[str, Any]]:
        """Разбирает HTML-строку и извлекает комментарии.

        Логика поиска намеренно гибкая: поддерживаются несколько распространённых
        паттернов разметки форумов. Для учебной фикстуры используется структура
        с data-comment-id / классами author и message.
        """
        soup = BeautifulSoup(html, "lxml")
        containers = self._find_comment_containers(soup)

        results: list[dict[str, Any]] = []
        seen_ids: set[int] = set()

        for container in containers:
            comment_id = self._extract_id(container)
            name = self._extract_name(container)
            message = self._extract_message(container)

            # Пропускаем неполные записи, чтобы не записывать мусор в БД.
            if comment_id is None or not name or not message:
                continue
            if comment_id in seen_ids:
                continue

            seen_ids.add(comment_id)
            results.append({"id": comment_id, "name": name, "message": message})

        return results

    def save_to_db(self, parsed_data: list[dict[str, Any]], repository: Any) -> int:
        """Сохраняет разобранные комментарии в БД через репозиторий.

        Args:
            parsed_data: Результат parse_page/parse_html.
            repository: Объект с методом add(comment_id, username, message).

        Returns:
            Количество успешно сохранённых записей.
        """
        saved = 0
        for item in parsed_data:
            repository.add(item["id"], item["name"], item["message"])
            saved += 1
        return saved

    def _find_comment_containers(self, soup: BeautifulSoup):
        # 1) Явные data-атрибуты — самый надёжный признак.
        containers = soup.select("[data-comment-id], [data-post-id], [data-id]")
        if containers:
            return containers

        # 2) Элементы с id вида comment-123 / post-123.
        id_containers = []
        for tag in soup.find_all(id=re.compile(r"(comment|post|msg)[-_]?(\d+)", re.I)):
            id_containers.append(tag)
        if id_containers:
            return id_containers

        # 3) Частые классы комментариев.
        class_containers = soup.select(".comment, .post, .message-item, article")
        return class_containers

    def _extract_id(self, container) -> int | None:
        # Сначала проверяем data-атрибуты, потом id, потом ссылки/текст.
        for attr in ("data-comment-id", "data-post-id", "data-id"):
            value = container.get(attr)
            if value and str(value).strip().isdigit():
                return int(str(value).strip())

        element_id = container.get("id", "")
        match = re.search(r"(\d+)", str(element_id))
        if match:
            return int(match.group(1))

        anchor = container.find("a", href=re.compile(r"#?comment[-_]?(\d+)|post[-_]?(\d+)", re.I))
        if anchor and anchor.get("href"):
            match = re.search(r"(\d+)", anchor["href"])
            if match:
                return int(match.group(1))

        return None

    def _extract_name(self, container) -> str:
        selectors = [
            ".author",
            ".username",
            ".user-name",
            ".nickname",
            "[itemprop='author']",
            ".post-author",
            ".comment-author",
        ]
        for selector in selectors:
            tag = container.select_one(selector)
            if tag:
                text = tag.get_text(" ", strip=True)
                if text:
                    return text

        # Запасной вариант: ссылка на профиль.
        profile_link = container.find("a", href=re.compile(r"/user|/profile|/member", re.I))
        if profile_link:
            text = profile_link.get_text(" ", strip=True)
            if text:
                return text

        return ""

    def _extract_message(self, container) -> str:
        selectors = [
            ".message",
            ".comment-text",
            ".post-content",
            ".content",
            "[itemprop='text']",
            ".text",
        ]
        for selector in selectors:
            tag = container.select_one(selector)
            if tag:
                # decode_contents сохраняет внутреннюю HTML-разметку, как допускает задание.
                html = tag.decode_contents().strip()
                if html:
                    return html

        # Запасной вариант: весь текст контейнера, если специализированный блок не найден.
        text = container.get_text(" ", strip=True)
        return text
