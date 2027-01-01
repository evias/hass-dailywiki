"""Config flow for the Wiki of the Day integration."""

from __future__ import annotations

from typing import Any

import voluptuous as vol

from homeassistant import config_entries
from homeassistant.core import callback
from homeassistant.data_entry_flow import FlowResult

from .const import CONF_LABEL, CONF_LANGUAGE, CONF_TOPICS, DOMAIN, LANGUAGES


def _parse_topics(raw: str) -> list[str]:
    """Parse a comma separated topic list into a clean list."""
    return [t.strip() for t in raw.split(",") if t.strip()]


class DailyWikiConfigFlow(config_entries.ConfigFlow, domain=DOMAIN):
    """Handle a config flow for Wiki of the Day."""

    VERSION = 1

    async def async_step_user(
        self, user_input: dict[str, Any] | None = None
    ) -> FlowResult:
        """Handle the initial step."""
        errors: dict[str, str] = {}

        if user_input is not None:
            label = user_input[CONF_LABEL].strip()
            topics = _parse_topics(user_input[CONF_TOPICS])
            if not topics:
                errors[CONF_TOPICS] = "no_topics"
            else:
                self._async_abort_entries_match({CONF_LABEL: label})
                return self.async_create_entry(
                    title=label,
                    data={
                        CONF_LABEL: label,
                        CONF_LANGUAGE: user_input[CONF_LANGUAGE],
                        CONF_TOPICS: topics,
                    },
                )

        schema = vol.Schema(
            {
                vol.Required(CONF_LABEL, default="Wiki of the Day"): str,
                vol.Required(CONF_LANGUAGE, default="English"): vol.In(LANGUAGES),
                vol.Required(
                    CONF_TOPICS,
                    default="Finances, Technology, Fitness",
                ): str,
            }
        )
        return self.async_show_form(step_id="user", data_schema=schema, errors=errors)

    @staticmethod
    @callback
    def async_get_options_flow(
        config_entry: config_entries.ConfigEntry,
    ) -> DailyWikiOptionsFlow:
        """Get the options flow for this handler."""
        return DailyWikiOptionsFlow(config_entry)


class DailyWikiOptionsFlow(config_entries.OptionsFlow):
    """Handle options for Wiki of the Day entries."""

    def __init__(self, config_entry: config_entries.ConfigEntry) -> None:
        """Initialize options flow."""
        self.config_entry = config_entry

    async def async_step_init(
        self, user_input: dict[str, Any] | None = None
    ) -> FlowResult:
        """Manage the options."""
        if user_input is not None:
            topics = _parse_topics(user_input[CONF_TOPICS])
            return self.async_create_entry(
                title="",
                data={CONF_LANGUAGE: user_input[CONF_LANGUAGE], CONF_TOPICS: topics},
            )

        current_topics = self.config_entry.data.get(CONF_TOPICS, [])
        schema = vol.Schema(
            {
                vol.Required(
                    CONF_LANGUAGE,
                    default=self.config_entry.data.get(CONF_LANGUAGE, "English"),
                ): vol.In(LANGUAGES),
                vol.Required(CONF_TOPICS, default=", ".join(current_topics)): str,
            }
        )
        return self.async_show_form(step_id="init", data_schema=schema)
