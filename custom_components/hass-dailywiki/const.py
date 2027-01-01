"""Constants for the Wiki of the Day integration."""

DOMAIN = "hass-dailywiki"

CONF_LABEL = "label"
CONF_LANGUAGE = "language"
CONF_TOPICS = "topics"

# Human readable language names mapped to Wikipedia language codes.
LANGUAGE_CODES = {
    "English": "en",
    "French": "fr",
    "German": "de",
    "Spanish": "es",
    "Italian": "it",
    "Dutch": "nl",
}

LANGUAGES = list(LANGUAGE_CODES)

# Attribute keys exposed on the dailywiki sensor entities.
ATTR_LANGUAGE = "language"
ATTR_TOPICS = "topics"
ATTR_ARTICLE = "article"
ATTR_LAST_UPDATE = "last_update"
ATTR_ENTRY_ID = "entry_id"

SERVICE_GET_DAILY_WIKI = "get_daily_wiki"
SERVICE_GET_RANDOM_WIKI = "get_random_wiki"
