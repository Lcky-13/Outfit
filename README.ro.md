<p align="center">
  <img src="docs/images/banner_ro.jpg" alt="Outfit — Smart Weather Clothing Advisor" width="100%">
</p>

[English](README.md) · [Русский](README.ru.md) · [Українська](README.uk.md) · **Română** · [Deutsch](README.de.md)

# Outfit — Smart Weather Clothing Advisor

[![Downloads](https://img.shields.io/github/downloads/Lcky-13/outfit/total)](https://github.com/Lcky-13/outfit/releases)

**Outfit** este o integrare pentru Home Assistant care vă spune cu ce să vă îmbrăcați acum și peste 2, 4, 6 și 8 ore, cu un personaj ilustrat. Funcționează cu integrările **Met.no**, **Open-Meteo** și **OpenWeatherMap**; toate calculele se fac în Home Assistant.

<p align="center">
  <img src="docs/images/card_ro.jpg" alt="Card Lovelace" width="300">
</p>

## Funcții

- Trei personaje: băiat, fată sau cuplu (câte 20 de scene).
- Imagini proprii, fără a modifica integrarea.
- Alegere separată a sursei de prognoză și a sursei temperaturii resimțite.
- Cinci limbi (en, ru, uk, ro, de), după limba din Home Assistant.
- Praguri de temperatură în °C sau °F.

## Instalare

1. Apăsați butonul de mai jos sau adăugați `https://github.com/Lcky-13/outfit` în HACS ca depozit personalizat de tip **Integration**.
2. Descărcați **Outfit** și reporniți Home Assistant.
3. Deschideți **Setări → Dispozitive și servicii → Adaugă integrare** și alegeți **Outfit**.

[![Open your Home Assistant instance and open a repository inside the Home Assistant Community Store.](https://my.home-assistant.io/badges/hacs_repository.svg)](https://my.home-assistant.io/redirect/hacs_repository/?owner=Lcky-13&repository=Outfit&category=integration)

[![Open your Home Assistant instance and show the dashboard of an app.](https://my.home-assistant.io/badges/supervisor_app.svg)](https://my.home-assistant.io/redirect/supervisor_app/?app=Outfit+%E2%80%94+Smart+Weather+Clothing+Advisor&repository_url=https%3A%2F%2Fgithub.com%2FLcky-13%2FOutfit)

Instalare manuală: descărcați `outfit.zip` din ultima versiune publicată, dezarhivați în `/homeassistant/custom_components/outfit/` și reporniți.

## Setări

| Setare | Descriere |
|---|---|
| **Sursa prognozei meteo** | Entitate Met.no, Open-Meteo sau OpenWeatherMap cu prognoză orară. |
| **Sursa temperaturii resimțite** | Dacă serviciul oferă temperatura resimțită, este folosită aceasta, altfel formula Steadman pe datele prognozei. Met.no nu o oferă. |
| **Personaj** | Băiat, fată sau cuplu. |
| **Praguri** | Limitele celor șase categorii, în unitățile dumneavoastră. |

Pentru OpenWeatherMap alegeți un mod cu prognoză orară (`forecast` sau `v3.0`). Open-Meteo necesită o versiune recentă de Home Assistant, cu umiditate și temperatură resimțită orare.

## Personaje proprii

1. Pregătiți imagini PNG cu fundal transparent, de circa 800 px înălțime.
2. Puneți-le în `/homeassistant/www/outfit_scenes/` (dosarul este creat de integrare), exact cu numele din tabelul de mai jos.
3. Reîncărcați integrarea sau așteptați până la 15 minute.

| Weather / category | cloudy | rain | snow | sun |
|---|---|---|---|---|
| hot | `scene_01_hot_cloudy.png` | `scene_02_hot_rain.png` | – | `scene_03_hot_sun.png` |
| warm | `scene_04_warm_cloudy.png` | `scene_05_warm_rain.png` | – | `scene_06_warm_sun.png` |
| cool | `scene_07_cool_cloudy.png` | `scene_08_cool_rain.png` | – | `scene_09_cool_sun.png` |
| cold | `scene_10_cold_cloudy.png` | `scene_11_cold_rain.png` | `scene_12_cold_snow.png` | `scene_13_cold_sun.png` |
| very_cold | `scene_14_v_cold_cloudy.png` | `scene_15_v_cold_rain.png` | `scene_16_v_cold_snow.png` | `scene_17_v_cold_sun.png` |
| frost | `scene_18_frost_cloudy.png` | – | `scene_19_frost_snow.png` | `scene_20_frost_sun.png` |

Fișierul dumneavoastră înlocuiește imaginea standard cu același nume. Pentru fișierele lipsă se afișează personajul ales în setări, deci puteți înlocui doar unele scene. Ștergeți fișierele pentru a reveni la setul standard.

## Card Lovelace

Instalați **button-card** din HACS, adăugați un card manual și inserați fișierul pentru limba dumneavoastră: [English](examples/outfit_card.en.yaml) · [Русский](examples/outfit_card.ru.yaml) · [Українська](examples/outfit_card.uk.yaml) · [Română](examples/outfit_card.ro.yaml) · [Deutsch](examples/outfit_card.de.yaml)

**Actualizare de la 1.0:** înlocuiți codul cardului cu cel nou, altfel imaginile nu vor apărea.

## Susțineți proiectul

[https://ko-fi.com/lcky13](https://ko-fi.com/lcky13)
