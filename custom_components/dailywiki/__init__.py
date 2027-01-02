"""The Wiki of the Day integration."""

from __future__ import annotations

import logging
from datetime import timedelta
from typing import Any

from homeassistant.config_entries import ConfigEntry
from homeassistant.const import Platform
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import ConfigEntryNotReady
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator
from homeassistant.helpers.importlib import async_import_module

from .const import (
    CONF_LANGUAGE,
    CONF_TOPICS,
    DOMAIN,
    SERVICE_GET_DAILY_WIKI,
)
from .services import async_setup_services

_LOGGER = logging.getLogger(__name__)

PLATFORMS: list[Platform] = [Platform.SENSOR, Platform.BUTTON]

type DailyWikiConfigEntry = ConfigEntry[DailyWikiCoordinator]


class DailyWikiCoordinator(DataUpdateCoordinator[dict[str, Any]]):
    """Coordinator fetching a random Wikipedia article for the day."""

    config_entry: DailyWikiConfigEntry

    def __init__(self, hass: HomeAssistant, entry: DailyWikiConfigEntry) -> None:
        """Initialize the coordinator."""
        self._session = async_get_clientsession(hass)
        super().__init__(
            hass,
            _LOGGER,
            name=f"dailywiki_{entry.entry_id}",
            update_interval=timedelta(hours=24),
        )

    async def _async_update_data(self) -> dict[str, Any]:
        """Fetch articles for the configured topics and pick one at random."""
        wikipedia = await async_import_module(
            self.hass, f"homeassistant.components.dailywiki.wikipedia"
        )

        language = self.config_entry.data[CONF_LANGUAGE]
        topics = self.config_entry.data.get(CONF_TOPICS, [])
        articles = await wikipedia.fetch_articles(self._session, language, topics)
        article = wikipedia.pick_random_article(articles)
        if article is None:
            _LOGGER.warning(
                "No Wikipedia articles found for topics %s (%s)", topics, language
            )
        return {"article": article, "articles": articles}


async def async_setup_entry(
    hass: HomeAssistant, entry: DailyWikiConfigEntry
) -> bool:
    """Set up Wiki of the Day from a config entry."""
    hass.data.setdefault(DOMAIN, {})
    if not hass.services.has_service(DOMAIN, SERVICE_GET_DAILY_WIKI):
        await async_setup_services(hass)

    coordinator = DailyWikiCoordinator(hass, entry)
    await coordinator.async_config_entry_first_refresh()
    entry.runtime_data = coordinator
    entry.async_on_unload(entry.add_update_listener(async_reload_entry))
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    return True


async def async_unload_entry(
    hass: HomeAssistant, entry: DailyWikiConfigEntry
) -> bool:
    """Unload a config entry."""
    unload_ok = await hass.config_entries.async_unload_platforms(entry, PLATFORMS)
    return unload_ok


async def async_reload_entry(
    hass: HomeAssistant, entry: DailyWikiConfigEntry
) -> None:
    """Reload the entry when its options change."""
    await hass.config_entries.async_reload(entry.entry_id)
