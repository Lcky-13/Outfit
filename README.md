# Outfit — Smart Weather Clothing Advisor

Home Assistant integration that tells you what to wear: it takes the Met.no weather entity, calculates the
**feels-like temperature (Steadman)** and recommends clothing and accessories for **now, +2, +4, +6 and +8 hours**.
Runs fully locally — no cloud, no registration. Русская версия: [README.ru.md](README.ru.md).

## Install
- **HACS** (public repo): Custom repositories → add the repo URL as *Integration* → install → restart HA.
- **Manual / private repo**: copy `custom_components/outfit` to `/config/custom_components/`, restart HA.

Then *Settings → Devices & services → Add integration → Outfit*.

## Settings (changeable later via *Configure*, no restart needed)
| Setting | Meaning |
|---|---|
| Met.no weather entity | v1 supports the standard Home Assistant **Met.no** integration only. Needs an hourly forecast. |
| Language of advice texts | `ru` or `en` (defaults to the HA language). |
| Six category thresholds | Whole degrees, **in your HA temperature unit** (°C or °F). |

## Feels-like temperature
Always calculated from the entity's temperature, humidity and wind with the Steadman formula
`T + 0.33·e − 0.70·V − 4` (V in m/s). If an input is missing the value is **unavailable** — nothing is invented.
Units of the weather entity (°C/°F, km/h / mph / m/s …) are converted automatically.
The result is converted to **your unit**, rounded to whole degrees (0.5 rounds up) and that one value is used both
for the category and for display.

| Category | id | Default °C | Default °F |
|---|---|---|---|
| Hot | `hot` | ≥ 25 | ≥ 77 |
| Warm | `warm` | 18…24 | 64…76 |
| Cool | `cool` | 10…17 | 50…63 |
| Cold | `cold` | 0…9 | 32…49 |
| Very cold | `very_cold` | −5…−1 | 22…31 |
| Frost | `frost` | ≤ −6 | ≤ 21 |

If you change the HA unit system later, stored thresholds are converted automatically.

## Entities
Entity ids are **fixed** and do not depend on the Home Assistant language:
`sensor.outfit_recommendation` (main, attribute `forecast`), `_temperature`, `_feels_like`, `_category`, `_condition`,
`_scene`, `_accessories`, `_feels_2h/4h/6h/8h`, `_category_2h/4h/6h/8h`, diagnostics `_sources`, `_feels_method`,
`_data_availability`. Display names follow the HA server language when the entity is first created.
Upgrading from an older build renames existing entities to these ids once (later manual renames are kept).

## Lovelace card
`examples/outfit_card.en.yaml` (English) or `examples/outfit_card.ru.yaml` (Russian) — requires HACS `button-card` and the helper from
`examples/outfit_offset_helper.yaml` (`input_select.outfit_offset`, options `now/2h/4h/6h/8h`, shared by both cards).
Replace `weather.forecast_home_assistant` in the last card with your Met.no entity.

## Scenes
20 SVG scenes in `custom_components/outfit/scenes/`, served at `/outfit/scenes/<file>.svg`.
File names must not contain spaces (a test enforces this). Missing combinations (e.g. snow at +20 °C) fall back to the nearest scene.

## Development
`pip install pytest && pytest` — the engine (`engine/`) does not import Home Assistant.
