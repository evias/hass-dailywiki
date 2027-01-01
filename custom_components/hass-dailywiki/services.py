"""Actions for the Wiki of the Day integration."""

from __future__ import annotations

import logging
from typing import Any

import voluptuous as vol

from homeassistant.const import ATTR_ENTITY_ID
from homeassistant.core import HomeAssistant, ServiceCall
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers import config_validation as cv
from homeassistant.helpers.aiohttp_client import async_get_clientsession

from .const import (
    CONF_LANGUAGE,
    CONF_TOPICS,
    DOMAIN,
    SERVICE_GET_DAILY_WIKI,
    SERVICE_GET_RANDOM_WIKI,
)
from .wikipedia import fetch_article_extract, fetch_articles, pick_random_article

_LOGGER = logging.getLogger(__name__)

GET_DAILY_WIKI_SCHEMA = vol.Schema({})

GET_RANDOM_WIKI_SCHEMA = vol.Schema(
    {
        vol.Optional("category"): str,
    }
)


async def async_setup_services(hass: HomeAssistant) -> None:
    """Set up the Wiki of the Day actions."""

    async def _article_for_entry(entry_id: str, category: str | None) -> dict[str, Any] | None:
        """Fetch a random article for the entry owning the target entity."""
        coordinator = hass.data[DOMAIN].get(entry_id)
        if coordinator is None:
            return None
        entry = coordinator.entry
        language = entry.data[CONF_LANGUAGE]
        topics = entry.data.get(CONF_TOPICS, [])
        if category:
            topics = [category]
        session = async_get_clientsession(hass)
        articles = await fetch_articles(session, language, topics)
        article = pick_random_article(articles)
        if article is not None:
            extract = await fetch_article_extract(session, language, article["title"])
            if extract:
                article["extract"] = extract
        return article

    async def handle_get_daily_wiki(call: ServiceCall) -> None:
        """Handle a get_daily_wiki action call (no parameters)."""
        for entry_id, coordinator in list(hass.data[DOMAIN].items()):
            article = await _article_for_entry(entry_id, None)
            if article is not None:
                coordinator.async_set_updated_data(
                    {"article": article, "articles": [article]}
                )
                _LOGGER.info(
                    "get_daily_wiki selected '%s' for entry %s",
                    article.get("title"),
                    entry_id,
                )

    async def handle_get_random_wiki(call: ServiceCall) -> None:
        """Handle a get_random_wiki action call with an optional category."""
        category = call.data.get("category")
        for entry_id, coordinator in list(hass.data[DOMAIN].items()):
            article = await _article_for_entry(entry_id, category)
            if article is not None:
                coordinator.async_set_updated_data(
                    {"article": article, "articles": [article]}
                )
                _LOGGER.info(
                    "get_random_wiki selected '%s' (category=%s) for entry %s",
                    article.get("title"),
                    category,
                    entry_id,
                )

    hass.services.async_register(
        DOMAIN,
        SERVICE_GET_DAILY_WIKI,
        handle_get_daily_wiki,
        schema=GET_DAILY_WIKI_SCHEMA,
    )
    hass.services.async_register(
        DOMAIN,
        SERVICE_GET_RANDOM_WIKI,
        handle_get_random_wiki,
        schema=GET_RANDOM_WIKI_SCHEMA,
    )
