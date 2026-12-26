<p align="center">
  <img src="docs/images/banner_de.jpg" alt="Outfit — Smart Weather Clothing Advisor" width="100%">
</p>

[English](README.md) · [Русский](README.ru.md) · [Українська](README.uk.md) · [Română](README.ro.md) · **Deutsch**

# Outfit — Smart Weather Clothing Advisor

[![Downloads](https://img.shields.io/github/downloads/Lcky-13/outfit/total)](https://github.com/Lcky-13/outfit/releases)

**Outfit** ist eine Home-Assistant-Integration, die mit einer illustrierten Figur zeigt, was du jetzt und in 2, 4, 6 und 8 Stunden anziehen solltest. Sie arbeitet mit den Integrationen **Met.no**, **Open-Meteo** und **OpenWeatherMap**; alle Berechnungen laufen in deinem Home Assistant.

<p align="center">
  <img src="docs/images/card_de.jpg" alt="Lovelace-Karte" width="300">
</p>

## Funktionen

- Drei Figuren: Junge, Mädchen oder Paar (je 20 Szenen).
- Eigene Bilder, ohne die Integration zu ändern.
- Getrennte Wahl der Vorhersagequelle und der Quelle der gefühlten Temperatur.
- Fünf Sprachen (en, ru, uk, ro, de), passend zur Home-Assistant-Sprache.
- Temperaturgrenzen in °C oder °F.

## Installation

1. Drücke den Knopf unten oder füge `https://github.com/Lcky-13/outfit` in HACS als benutzerdefiniertes Repository vom Typ **Integration** hinzu.
2. Lade **Outfit** herunter und starte Home Assistant neu.
3. Öffne **Einstellungen → Geräte & Dienste → Integration hinzufügen** und wähle **Outfit**.

[![Open your Home Assistant instance and open a repository inside the Home Assistant Community Store.](https://my.home-assistant.io/badges/hacs_repository.svg)](https://my.home-assistant.io/redirect/hacs_repository/?owner=Lcky-13&repository=Outfit&category=integration)

[![Open your Home Assistant instance and show the dashboard of an app.](https://my.home-assistant.io/badges/supervisor_app.svg)](https://my.home-assistant.io/redirect/supervisor_app/?app=Outfit+%E2%80%94+Smart+Weather+Clothing+Advisor&repository_url=https%3A%2F%2Fgithub.com%2FLcky-13%2FOutfit)

Manuelle Installation: `outfit.zip` aus dem neuesten Release laden, nach `/homeassistant/custom_components/outfit/` entpacken und neu starten.

## Einstellungen

| Einstellung | Beschreibung |
|---|---|
| **Quelle der Wettervorhersage** | Entität von Met.no, Open-Meteo oder OpenWeatherMap mit stündlicher Vorhersage. |
| **Quelle der gefühlten Temperatur** | Liefert der Dienst eine gefühlte Temperatur, wird sie verwendet, sonst die Steadman-Formel mit den Vorhersagedaten. Met.no liefert keine. |
| **Figur** | Junge, Mädchen oder Paar. |
| **Grenzen** | Grenzen der sechs Kategorien in deinem Einheitensystem. |

Wähle bei OpenWeatherMap einen Modus mit stündlicher Vorhersage (`forecast` oder `v3.0`). Open-Meteo braucht eine aktuelle Home-Assistant-Version mit stündlicher Luftfeuchte und gefühlter Temperatur.

## Eigene Figuren

1. Erstelle PNG-Bilder mit transparentem Hintergrund, etwa 800 px hoch.
2. Lege sie in `/homeassistant/www/outfit_scenes/` ab (den Ordner legt die Integration an), genau mit den Dateinamen aus der Tabelle unten.
3. Lade die Integration neu oder warte bis zu 15 Minuten.

| Weather / category | cloudy | rain | snow | sun |
|---|---|---|---|---|
| hot | `scene_01_hot_cloudy.png` | `scene_02_hot_rain.png` | – | `scene_03_hot_sun.png` |
| warm | `scene_04_warm_cloudy.png` | `scene_05_warm_rain.png` | – | `scene_06_warm_sun.png` |
| cool | `scene_07_cool_cloudy.png` | `scene_08_cool_rain.png` | – | `scene_09_cool_sun.png` |
| cold | `scene_10_cold_cloudy.png` | `scene_11_cold_rain.png` | `scene_12_cold_snow.png` | `scene_13_cold_sun.png` |
| very_cold | `scene_14_v_cold_cloudy.png` | `scene_15_v_cold_rain.png` | `scene_16_v_cold_snow.png` | `scene_17_v_cold_sun.png` |
| frost | `scene_18_frost_cloudy.png` | – | `scene_19_frost_snow.png` | `scene_20_frost_sun.png` |

Deine Datei ersetzt das Standardbild mit demselben Namen. Für fehlende Dateien wird die in den Einstellungen gewählte Figur gezeigt, du kannst also auch nur einzelne Szenen ersetzen. Lösche die Dateien, um zum Standard zurückzukehren.

## Lovelace-Karte

Installiere **button-card** aus HACS, füge eine manuelle Karte hinzu und kopiere die Datei deiner Sprache hinein: [English](examples/outfit_card.en.yaml) · [Русский](examples/outfit_card.ru.yaml) · [Українська](examples/outfit_card.uk.yaml) · [Română](examples/outfit_card.ro.yaml) · [Deutsch](examples/outfit_card.de.yaml)

**Update von 1.0:** ersetze den Kartencode durch den neuen, sonst erscheinen keine Bilder.

## Projekt unterstützen

[https://ko-fi.com/lcky13](https://ko-fi.com/lcky13)
