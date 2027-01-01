"""The Wiki of the Day integration."""

from __future__ import annotations

import logging
from datetime import timedelta
from typing import Any

from homeassistant.config_entries import ConfigEntry
from homeassistant.const import Platform
from homeassistant.core import HomeAssistant
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator

from .const import (
    CONF_LANGUAGE,
    CONF_TOPICS,
    DOMAIN,
    SERVICE_GET_DAILY_WIKI,
)
from .services import async_setup_services

_LOGGER = logging.getLogger(__name__)

PLATFORMS: list[Platform] = [Platform.SENSOR, Platform.BUTTON]


class DailyWikiCoordinator(DataUpdateCoordinator[dict[str, Any]]):
    """Coordinator fetching a random Wikipedia article for the day."""

    def __init__(self, hass: HomeAssistant, entry: ConfigEntry) -> None:
        """Initialize the coordinator."""
        self.entry = entry
        self._session = async_get_clientsession(hass)
        super().__init__(
            hass,
            _LOGGER,
            name=f"hass-dailywiki_{entry.entry_id}",
            update_interval=timedelta(hours=24),
        )

    async def _async_update_data(self) -> dict[str, Any]:
        """Fetch articles for the configured topics and pick one at random."""
        from .wikipedia import fetch_articles, pick_random_article

        language = self.entry.data[CONF_LANGUAGE]
        topics = self.entry.data.get(CONF_TOPICS, [])
        articles = await fetch_articles(self._session, language, topics)
        article = pick_random_article(articles)
        if article is None:
            _LOGGER.warning(
                "No Wikipedia articles found for topics %s (%s)", topics, language
            )
        return {"article": article, "articles": articles}


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Set up Wiki of the Day from a config entry."""
    hass.data.setdefault(DOMAIN, {})
    if not hass.services.has_service(DOMAIN, SERVICE_GET_DAILY_WIKI):
        await async_setup_services(hass)

    coordinator = DailyWikiCoordinator(hass, entry)
    await coordinator.async_config_entry_first_refresh()
    hass.data[DOMAIN][entry.entry_id] = coordinator
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    return True


async def async_unload_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Unload a config entry."""
    unload_ok = await hass.config_entries.async_unload_platforms(entry, PLATFORMS)
    if unload_ok:
        hass.data[DOMAIN].pop(entry.entry_id)
    return unload_ok
