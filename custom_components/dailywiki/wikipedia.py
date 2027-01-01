"""Wikipedia article fetching for the Wiki of the Day integration.

Uses the public MediaWiki API (no API key required). The API host follows the
configured language, e.g. English -> en.wikipedia.org.
"""

from __future__ import annotations

import asyncio
import logging
import random
from typing import Any
from urllib.parse import quote

from .const import LANGUAGE_CODES

_LOGGER = logging.getLogger(__name__)

API_TIMEOUT = 30

HEADERS = {
    "User-Agent": "WikiOfTheDay-HomeAssistant/0.1 (https://github.com/evias/hass-dailywiki)"
}


def _api_url(language: str) -> str:
    """Build the MediaWiki API URL for the configured language."""
    code = LANGUAGE_CODES.get(language, "en")
    return f"https://{code}.wikipedia.org/w/api.php"


async def _fetch_json(session: Any, url: str, params: dict[str, Any]) -> dict[str, Any]:
    """Perform a GET request and return the parsed JSON response."""
    async with session.get(url, params=params, headers=HEADERS, timeout=API_TIMEOUT) as resp:
        resp.raise_for_status()
        return await resp.json()


async def fetch_articles(
    session: Any,
    language: str,
    topics: list[str],
    limit_per_topic: int = 10,
) -> list[dict[str, Any]]:
    """Fetch relevant articles for each configured topic/category.

    Returns a list of ``{"title", "topic", "url", "extract"}`` dicts, one entry
    per matching article, merged across all topics (duplicates removed).
    """
    url = _api_url(language)
    results: list[dict[str, Any]] = []
    seen: set[str] = set()

    for topic in topics:
        topic = topic.strip()
        if not topic:
            continue
        params = {
            "action": "query",
            "format": "json",
            "list": "search",
            "srsearch": topic,
            "srlimit": limit_per_topic,
            "origin": "*",
        }
        try:
            data = await _fetch_json(session, url, params)
        except (asyncio.TimeoutError, Exception) as err:  # noqa: BLE001
            _LOGGER.warning("Wikipedia search failed for topic '%s': %s", topic, err)
            continue
        for hit in data.get("query", {}).get("search", []):
            title = hit.get("title")
            if not title or title in seen:
                continue
            seen.add(title)
            results.append(
                {
                    "title": title,
                    "topic": topic,
                    "url": f"https://{LANGUAGE_CODES.get(language, 'en')}.wikipedia.org/wiki/{quote(title.replace(' ', '_'))}",
                    "snippet": hit.get("snippet", ""),
                }
            )
    return results


async def fetch_article_extract(session: Any, language: str, title: str) -> str | None:
    """Fetch the intro extract of a single article by title."""
    url = _api_url(language)
    params = {
        "action": "query",
        "format": "json",
        "prop": "extracts",
        "exintro": "1",
        "explaintext": "1",
        "titles": title,
        "origin": "*",
    }
    try:
        data = await _fetch_json(session, url, params)
    except (asyncio.TimeoutError, Exception) as err:  # noqa: BLE001
        _LOGGER.warning("Wikipedia extract fetch failed for '%s': %s", title, err)
        return None
    pages = data.get("query", {}).get("pages", {})
    for page in pages.values():
        extract = page.get("extract")
        if extract:
            return extract
    return None


def pick_random_article(articles: list[dict[str, Any]]) -> dict[str, Any] | None:
    """Randomly select one article from a list."""
    if not articles:
        return None
    return random.choice(articles)


def slugify(label: str) -> str:
    """Slugify a label for entity ids."""
    slug = "".join(c if c.isalnum() else "_" for c in label.lower())
    while "__" in slug:
        slug = slug.replace("__", "_")
    return slug.strip("_")
