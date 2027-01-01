"""Config flow for the Wiki of the Day integration."""

from __future__ import annotations

from typing import Any

import voluptuous as vol

from homeassistant.config_entries import (
    SOURCE_USER,
    ConfigEntry,
    ConfigFlow,
    ConfigFlowResult,
    OptionsFlow,
    OptionsFlowResult,
)
from homeassistant.core import callback
from homeassistant.helpers.selector import (
    SelectSelector,
    SelectSelectorConfig,
    SelectSelectorMode,
)

from .const import CONF_LABEL, CONF_LANGUAGE, CONF_TOPICS, DOMAIN, LANGUAGES


def _parse_topics(raw: str) -> list[str]:
    """Parse a comma separated topic list into a clean list."""
    return [t.strip() for t in raw.split(",") if t.strip()]


class DailyWikiConfigFlow(ConfigFlow, domain=DOMAIN):
    """Handle a config flow for Wiki of the Day."""

    VERSION = 1

    async def async_step_user(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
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
                vol.Required(CONF_LANGUAGE, default="English"): SelectSelector(
                    SelectSelectorConfig(
                        options=LANGUAGES, mode=SelectSelectorMode.DROPDOWN
                    )
                ),
                vol.Required(
                    CONF_TOPICS, default="Finances, Technology, Fitness"
                ): str,
            }
        )
        return self.async_show_form(step_id="user", data_schema=schema, errors=errors)

    @staticmethod
    @callback
    def async_get_options_flow(
        config_entry: ConfigEntry,
    ) -> DailyWikiOptionsFlow:
        """Create the options flow handler for this entry."""
        return DailyWikiOptionsFlow()


class DailyWikiOptionsFlow(OptionsFlow):
    """Handle options for Wiki of the Day entries.

    Since 2024.11 the flow manager sets ``self.config_entry`` automatically;
    it must not be assigned in the constructor.
    """

    async def async_step_init(
        self, user_input: dict[str, Any] | None = None
    ) -> OptionsFlowResult:
        """Manage the options."""
        if user_input is not None:
            topics = _parse_topics(user_input[CONF_TOPICS])
            return self.async_create_entry(
                title="",
                data={CONF_LANGUAGE: user_input[CONF_LANGUAGE], CONF_TOPICS: topics},
            )

        entry = self.config_entry
        current_topics = entry.data.get(CONF_TOPICS, [])
        schema = vol.Schema(
            {
                vol.Required(
                    CONF_LANGUAGE,
                    default=entry.data.get(CONF_LANGUAGE, "English"),
                ): SelectSelector(
                    SelectSelectorConfig(
                        options=LANGUAGES, mode=SelectSelectorMode.DROPDOWN
                    )
                ),
                vol.Required(CONF_TOPICS, default=", ".join(current_topics)): str,
            }
        )
        return self.async_show_form(step_id="init", data_schema=schema)
