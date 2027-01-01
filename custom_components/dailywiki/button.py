"""Button platform for the Wiki of the Day integration."""

from __future__ import annotations

from homeassistant.components.button import ButtonEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from . import DailyWikiConfigEntry
from .const import CONF_LABEL
from .wikipedia import slugify


async def async_setup_entry(
    hass: HomeAssistant,
    entry: DailyWikiConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up the Wiki of the Day buttons from a config entry."""
    coordinator = entry.runtime_data
    async_add_entities(
        [
            DailyWikiButton(coordinator, entry),
            RandomWikiButton(coordinator, entry),
        ]
    )


class DailyWikiButton(ButtonEntity):
    """Button triggering the get_daily_wiki action on demand."""

    _attr_icon = "mdi:calendar-today"
    _attr_has_entity_name = True

    def __init__(self, coordinator: DailyWikiCoordinator, entry: ConfigEntry) -> None:
        """Initialize the button."""
        self.coordinator = coordinator
        self._entry = entry
        label = entry.data[CONF_LABEL]
        slug = slugify(label)
        self._attr_name = f"{label} Daily Wiki"
        self._attr_unique_id = f"{entry.entry_id}_dailywiki_button"
        self.entity_id = f"button.dailywiki_{slug}_daily_wiki"

    async def async_press(self) -> None:
        """Fetch a fresh article of the day."""
        await self.coordinator.async_refresh()


class RandomWikiButton(ButtonEntity):
    """Button triggering the get_random_wiki action on demand."""

    _attr_icon = "mdi:dice-multiple"
    _attr_has_entity_name = True

    def __init__(self, coordinator: DailyWikiCoordinator, entry: ConfigEntry) -> None:
        """Initialize the button."""
        self.coordinator = coordinator
        self._entry = entry
        label = entry.data[CONF_LABEL]
        slug = slugify(label)
        self._attr_name = f"{label} Random Wiki"
        self._attr_unique_id = f"{entry.entry_id}_randomwiki_button"
        self.entity_id = f"button.dailywiki_{slug}_random_wiki"

    async def async_press(self) -> None:
        """Fetch a fresh random article."""
        await self.coordinator.async_refresh()
