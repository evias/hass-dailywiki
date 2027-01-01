# Wiki of the Day for Home Assistant

<div align="center">

<!-- Replace with your cover image, e.g. ./images/hass-dailywiki-cover.png -->
[![Wiki of the Day](https://img.shields.io/badge/Wiki%20of%20the%20Day-Home%20Assistant%20Integration-00a3e0)](https://buymeacoffee.com/evias)

[![Marketplace (HACS)](https://img.shields.io/badge/Marketplace%20(HACS)-Custom-41BDF5.svg)](https://github.com/hacs/integration)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Version](https://img.shields.io/github/v/tag/evias/hass-dailywiki)](https://github.com/evias/hass-dailywiki)
[![Maintainer](https://img.shields.io/badge/Maintainer-%40evias-41BDF5.svg)](https://github.com/evias)

</div>

A [Home Assistant](https://www.home-assistant.io) custom integration that serves you a **Wikipedia article of the day**, selected from the topics and categories *you* care about, in the language *you* prefer. 📚

Each configured entry creates a `sensor.dailywiki_xxx` entity. The sensor **state** holds the last update date, while the selected article and its metadata are stored in attributes (states are limited to 256 characters).

## Features

- ✅ Config flow setup — no YAML required
- ✅ One or many configuration entries, each with its own **label**, **language** and **topics**
- ✅ Six supported languages: English 🇬🇧, French 🇫🇷, German 🇩🇪, Spanish 🇪🇸, Italian 🇮🇹 and Dutch 🇳🇱
- ✅ Free-form topic categories, e.g. `Finances, Technology, Fitness`
- ✅ `hass-dailywiki.get_daily_wiki` **action** — picks one article for the day (no parameters)
- ✅ `hass-dailywiki.get_random_wiki` **action** — picks a random article from an optional `category`
- ✅ Companion **button** entities to trigger the actions on demand
- ✅ No API key required — uses the public MediaWiki API

## Installation

### Add to my HomeAssistant

[![Open your Home Assistant instance and open a repository in the Marketplace.](https://my.home-assistant.io/badges/marketplace_repository.svg)](https://my.home-assistant.io/redirect/marketplace_repository/?owner=evias&repository=hass-dailywiki)

### Marketplace (HACS) — recommended

1. Make sure [Marketplace (HACS)](https://hacs.xyz) is installed.
2. Add this repository to Marketplace (HACS) as a **custom repository** (category: *Integration*):
   `https://github.com/evias/hass-dailywiki`
3. Click **Download** on *Wiki of the Day*.
4. Restart Home Assistant.

### Manual

1. Copy the `custom_components/hass-dailywiki` folder into the `custom_components` directory of your Home Assistant configuration.
2. Restart Home Assistant.

## Configuration

1. Go to **Settings → Devices & Services → Add Integration**.
2. Search for **Wiki of the Day**.
3. Fill in:
   - **Label** — a friendly name (used to slugify the entity id, e.g. `Morning Reading` → `sensor.dailywiki_morning_reading`)
   - **Language** — one of `English`, `French`, `German`, `Spanish`, `Italian`, `Dutch`
   - **Topics** — a comma separated list of categories, e.g. `Finances, Technology, Fitness`

You can create as many entries as you like — one entity set is created per entry. The language and topics can be changed later via the integration **Configure** (options) dialog.

## Entities

For each config entry you get:

| Entity | Purpose |
|---|---|
| `sensor.dailywiki_xxx` | Holds the last update date as state; the selected article, language, topics and last update timestamp are exposed as attributes |
| `button.dailywiki_xxx_daily_wiki` | Triggers the `get_daily_wiki` action on demand |
| `button.dailywiki_xxx_random_wiki` | Triggers the `get_random_wiki` action on demand |

`xxx` is the slugified version of your configured label.

## Actions

### `hass-dailywiki.get_daily_wiki`

Fetches relevant Wikipedia articles from the topics configured on every entry and randomly selects **one article for the day**. Accepts no parameters.

```yaml
action: hass-dailywiki.get_daily_wiki
```

### `hass-dailywiki.get_random_wiki`

Fetches relevant Wikipedia articles from the requested category and randomly selects **one article** from it.

```yaml
action: hass-dailywiki.get_random_wiki
data:
  category: Technology
```

When `category` is omitted, the topics configured on the entry are used.

## Example: morning news automation

```yaml
automation:
  - alias: "Morning wiki reading"
    trigger:
      - platform: time
        at: "08:00:00"
    action:
      - action: hass-dailywiki.get_daily_wiki
```

## Support the project

If this integration is useful to you, consider [buying me a coffee](https://buymeacoffee.com/evias) ☕

<a href="https://buymeacoffee.com/evias">
  <img src="https://cdn.buymeacoffee.com/buttons/v2/default-yellow.png" alt="Buy Me A Coffee" width="160">
</a>

## License

This project is licensed under the [MIT License](LICENSE) — © 2027 Grégory Saive for re:Software S.L.
