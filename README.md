<p align="center">
  <img src="docs/images/banner_en.jpg" alt="Outfit — Smart Weather Clothing Advisor" width="100%">
</p>

# Outfit — Smart Weather Clothing Advisor

**Home Assistant Custom Integration • HACS Ready • 100% Local (No Cloud)**

**Outfit** is a local Home Assistant integration that tells you what to wear based on the current and upcoming weather. It reads your **Met.no** weather entity, calculates the **feels-like temperature using the Steadman formula**, and recommends clothing and accessories **now, as well as in 2, 4, 6, and 8 hours**.

Runs completely locally — no cloud services, API keys, or registration required.

> 🇷🇺 **Русская версия:** [README.ru.md](README.ru.md)

## Lovelace card preview

<p align="center">
  <img src="docs/images/card_en.jpg" alt="Outfit Lovelace card" width="300">
</p>

## Features

- **Steadman feels-like calculation:** based on air temperature, relative humidity, and wind speed.
- **8-hour forecast horizon:** instant recommendations for now, +2h, +4h, +6h, and +8h intervals via the built-in `select.outfit_offset` selector entity.
- **20 dynamic SVG scenes:** automatic illustration matching for weather conditions and temperature categories.
- **Bilingual support:** full support for Russian (`ru`) and English (`en`) with automatic detection of your Home Assistant language.
- **Zero-restart configuration:** adjust temperature thresholds and weather entity on the fly through the integration UI.

## Installation

### Option 1: via Marketplace / HACS (recommended)

**Home Assistant 2026.11 or newer** (HACS is built in as the *Marketplace*):

1. Open **Settings → Marketplace**.
2. Select **Add from link** and enter this repository URL.
3. Find **Outfit — Smart Weather Clothing Advisor**, click **Install**, and restart Home Assistant.

**Home Assistant 2026.10 or older** (HACS):

1. Open **HACS → Integrations**.
2. Click the three dots in the top-right corner and select **Custom repositories**.
3. Add this repository URL and choose the **Integration** category.
4. Search for **Outfit — Smart Weather Clothing Advisor**, click **Download**, and restart Home Assistant.

### Option 2: manual / private repository

1. Copy the `custom_components/outfit` folder into your `/config/custom_components/` directory.
2. Restart Home Assistant.

## Setup

Go to **Settings → Devices & services → Add integration**, search for **Outfit**, and complete the setup.

### Lovelace card

After installation and configuration, create a Lovelace card and paste the contents of `examples/outfit_card.en.yaml` into it.

## Settings

All settings can be changed later via **Settings → Devices & services → Outfit → Configure** (no Home Assistant restart required):

| Setting | Description |
|---|---|
| **Met.no weather entity** | The standard **Met.no** entity is pre-selected automatically. Only Met.no is supported in v1. Requires an hourly forecast. |
| **Six category thresholds** | Whole degrees **in your HA unit system** (°C or °F). |

The language of the advice texts is not a setting: it follows your Home Assistant language (`ru` / `en`).

## Feels-Like Temperature and Categories

The feels-like temperature is always calculated from the weather entity's temperature, humidity, and wind speed using the **Steadman formula**:

```
T_feels = T + 0.33 · e − 0.70 · V − 4      (V — wind speed in m/s, e — water vapor pressure)
```

- **Honest data:** if any required input is missing, the sensor state becomes **unavailable** — nothing is guessed or fabricated.
- **Automatic unit conversion:** source entity units (°C/°F, km/h, mph, m/s, etc.) are converted automatically. The result is converted to **your HA units** and rounded to a whole degree (0.5 rounds up), and that single value is used both to determine the category and for display.

| Category | Sensor value | Default °C | Default °F |
|---|---|---|---|
| **Hot** | `hot` | ≥ 25 | ≥ 77 |
| **Warm** | `warm` | 18 … 24 | 64 … 76 |
| **Cool** | `cool` | 10 … 17 | 50 … 63 |
| **Cold** | `cold` | 0 … 9 | 32 … 49 |
| **Very cold** | `very_cold` | −5 … −1 | 22 … 31 |
| **Frost** | `frost` | ≤ −6 | ≤ 21 |

> **Note:** if you change your Home Assistant unit system later (°C ↔ °F), stored thresholds are converted automatically.

## Entities

Entity IDs (`entity_id`) are fixed and do not depend on the Home Assistant language. Display names follow the server language when first created (upgrading from an older version renames existing entities to these IDs once; subsequent manual renames are kept).

- **Main sensor:** `sensor.outfit_recommendation` (contains the full `forecast` attribute)
- **Current weather and advice:** `sensor.outfit_temperature`, `_feels_like`, `_category`, `_condition`, `_scene`, `_accessories`
- **Forecast (+2h / +4h / +6h / +8h):** `sensor.outfit_feels_2h`, `_4h`, `_6h`, `_8h` and `sensor.outfit_category_2h`, `_4h`, `_6h`, `_8h`
- **Time offset selector:** `select.outfit_offset` (switches between now, +2h, +4h, +6h, +8h; selection persists across restarts)
- **Diagnostics:** `sensor.outfit_sources`, `sensor.outfit_feels_method`, `sensor.outfit_data_availability`

## Lovelace Card

Ready-to-use card configuration examples are included in the repository:

- **In English:** [`examples/outfit_card.en.yaml`](examples/outfit_card.en.yaml)
- **In Russian:** [`examples/outfit_card.ru.yaml`](examples/outfit_card.ru.yaml)

**Setup notes**

1. The card requires **button-card** installed via HACS / Marketplace.
2. If needed, replace `weather.forecast_home_assistant` in the bottom forecast card with your **Met.no** entity.

## Scenes

The integration includes **20 SVG scenes** in the `custom_components/outfit/scenes/` directory, served locally at `/outfit/scenes/<file>.svg`.

- Uncommon or missing weather and temperature combinations (for example, snow at +20 °C) automatically fall back to the nearest matching scene.

## Development

```bash
pip install pytest
pytest
```

The calculation engine (`custom_components/outfit/engine/`) does not import Home Assistant, so it is fully unit-tested.

## Support the Project

> **☕ Support Development on Ko-fi**
>
> Outfit is a free, open-source integration built and maintained in spare time. If it helps you pick the right outfit every morning, consider supporting further development:
>
> **Support page on Ko-fi: [https://ko-fi.com/lcky13](https://ko-fi.com/lcky13)**
