"""Sensor platform for the Wiki of the Day integration."""

from __future__ import annotations

from datetime import datetime
from typing import Any

from homeassistant.components.sensor import SensorEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.update_coordinator import CoordinatorEntity
from homeassistant.util import dt as dt_util

from . import DailyWikiCoordinator
from .const import (
    ATTR_ARTICLE,
    ATTR_ENTRY_ID,
    ATTR_LANGUAGE,
    ATTR_LAST_UPDATE,
    ATTR_TOPICS,
    CONF_LABEL,
    CONF_LANGUAGE,
    CONF_TOPICS,
    DOMAIN,
)
from .wikipedia import slugify


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up the Wiki of the Day sensor from a config entry."""
    coordinator: DailyWikiCoordinator = hass.data[DOMAIN][entry.entry_id]
    async_add_entities([DailyWikiSensor(coordinator, entry)])


class DailyWikiSensor(CoordinatorEntity[DailyWikiCoordinator], SensorEntity):
    """Sensor holding the article of the day in its attributes.

    The state holds the last update date (states are limited to 256
    characters), the article itself is exposed as an attribute.
    """

    _attr_icon = "mdi:book-open-variant"
    _attr_has_entity_name = True

    def __init__(self, coordinator: DailyWikiCoordinator, entry: ConfigEntry) -> None:
        """Initialize the sensor."""
        super().__init__(coordinator)
        label = entry.data[CONF_LABEL]
        slug = slugify(label)
        self._attr_name = label
        self._attr_unique_id = f"{entry.entry_id}_dailywiki"
        self.entity_id = f"sensor.dailywiki_{slug}"
        self._label = label
        self._language = entry.data[CONF_LANGUAGE]
        self._topics = entry.data.get(CONF_TOPICS, [])
        self._last_update: datetime | None = None
        self._article: dict[str, Any] | None = None

    @property
    def native_value(self) -> str | None:
        """State is the last update date, not the article (256 char limit)."""
        return self._last_update.date().isoformat() if self._last_update else None

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        """Expose article and configuration as attributes."""
        attrs: dict[str, Any] = {
            ATTR_LANGUAGE: self._language,
            ATTR_TOPICS: self._topics,
            ATTR_ENTRY_ID: self.coordinator.entry.entry_id,
        }
        if self._article is not None:
            attrs[ATTR_ARTICLE] = self._article
        if self._last_update is not None:
            attrs[ATTR_LAST_UPDATE] = self._last_update.isoformat()
        return attrs

    @property
    def available(self) -> bool:
        """Sensor is available once an article was fetched."""
        return self._article is not None

    def _handle_coordinator_update(self) -> None:
        """Handle updated data from the coordinator."""
        data = self.coordinator.data or {}
        self._article = data.get("article")
        self._last_update = dt_util.now()
        self.async_write_ha_state()
