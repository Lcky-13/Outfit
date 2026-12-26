<p align="center">
  <img src="docs/images/banner_en.jpg" alt="Outfit — Smart Weather Clothing Advisor" width="100%">
</p>

**English** · [Русский](README.ru.md) · [Українська](README.uk.md) · [Română](README.ro.md) · [Deutsch](README.de.md)

# Outfit — Smart Weather Clothing Advisor

[![Downloads](https://img.shields.io/github/downloads/Lcky-13/outfit/total)](https://github.com/Lcky-13/outfit/releases)

**Outfit** is a Home Assistant integration that tells you what to wear now and in 2, 4, 6 and 8 hours, with an illustrated character. It works with the **Met.no**, **Open-Meteo** and **OpenWeatherMap** integrations; all calculations run inside your Home Assistant.

<p align="center">
  <img src="docs/images/card_en.jpg" alt="Lovelace card" width="300">
</p>

## Features

- Three characters: guy, girl or couple (20 scenes each).
- Your own pictures, without editing the integration.
- Separate choice of the forecast source and the feels-like source.
- Five languages (en, ru, uk, ro, de), following the Home Assistant language.
- Temperature thresholds in °C or °F.

## Installation

1. Press the button below, or add `https://github.com/Lcky-13/outfit` to HACS as a custom repository of type **Integration**.
2. Download **Outfit** and restart Home Assistant.
3. Open **Settings → Devices & services → Add integration** and choose **Outfit**.

[![Open your Home Assistant instance and open a repository inside the Home Assistant Community Store.](https://my.home-assistant.io/badges/hacs_repository.svg)](https://my.home-assistant.io/redirect/hacs_repository/?owner=Lcky-13&repository=Outfit&category=integration)

[![Open your Home Assistant instance and show the dashboard of an app.](https://my.home-assistant.io/badges/supervisor_app.svg)](https://my.home-assistant.io/redirect/supervisor_app/?app=Outfit+%E2%80%94+Smart+Weather+Clothing+Advisor&repository_url=https%3A%2F%2Fgithub.com%2FLcky-13%2FOutfit)

Manual installation: download `outfit.zip` from the latest release, unpack it into `/homeassistant/custom_components/outfit/` and restart.

## Settings

| Setting | Description |
|---|---|
| **Weather forecast source** | Met.no, Open-Meteo or OpenWeatherMap entity with an hourly forecast. |
| **Feels-like source** | Its feels-like value is used when available, otherwise the Steadman formula is applied to the forecast data. Met.no has no feels-like value. |
| **Character** | Guy, girl or couple. |
| **Thresholds** | Borders of the six categories, in your unit system. |

For OpenWeatherMap choose a mode with an hourly forecast (`forecast` or `v3.0`). Open-Meteo needs a recent Home Assistant version that provides hourly humidity and apparent temperature.

## Your own characters

1. Create PNG pictures with a transparent background, about 800 px high.
2. Put them into `/homeassistant/www/outfit_scenes/` (the folder is created by the integration), using exactly the file names below.
3. Reload the integration or wait up to 15 minutes.

| Weather / category | cloudy | rain | snow | sun |
|---|---|---|---|---|
| hot | `scene_01_hot_cloudy.png` | `scene_02_hot_rain.png` | – | `scene_03_hot_sun.png` |
| warm | `scene_04_warm_cloudy.png` | `scene_05_warm_rain.png` | – | `scene_06_warm_sun.png` |
| cool | `scene_07_cool_cloudy.png` | `scene_08_cool_rain.png` | – | `scene_09_cool_sun.png` |
| cold | `scene_10_cold_cloudy.png` | `scene_11_cold_rain.png` | `scene_12_cold_snow.png` | `scene_13_cold_sun.png` |
| very_cold | `scene_14_v_cold_cloudy.png` | `scene_15_v_cold_rain.png` | `scene_16_v_cold_snow.png` | `scene_17_v_cold_sun.png` |
| frost | `scene_18_frost_cloudy.png` | – | `scene_19_frost_snow.png` | `scene_20_frost_sun.png` |

Your file replaces the standard picture with the same name. For missing files the character chosen in the settings is shown, so you can replace only some scenes. Delete the files to return to the standard set.

## Lovelace card

Install **button-card** from HACS, add a manual card and paste the file for your language: [English](examples/outfit_card.en.yaml) · [Русский](examples/outfit_card.ru.yaml) · [Українська](examples/outfit_card.uk.yaml) · [Română](examples/outfit_card.ro.yaml) · [Deutsch](examples/outfit_card.de.yaml)

**Updating from 1.0:** replace your card code with the new one, otherwise the pictures will not show.

## Support the project

[https://ko-fi.com/lcky13](https://ko-fi.com/lcky13)
