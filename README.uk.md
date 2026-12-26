<p align="center">
  <img src="docs/images/banner_uk.jpg" alt="Outfit — Smart Weather Clothing Advisor" width="100%">
</p>

[English](README.md) · [Русский](README.ru.md) · **Українська** · [Română](README.ro.md) · [Deutsch](README.de.md)

# Outfit — Smart Weather Clothing Advisor

[![Downloads](https://img.shields.io/github/downloads/Lcky-13/outfit/total)](https://github.com/Lcky-13/outfit/releases)

**Outfit** — інтеграція для Home Assistant, яка підказує, що вдягнути зараз і через 2, 4, 6 та 8 годин, і показує це на персонажі. Працює з інтеграціями **Met.no**, **Open-Meteo** та **OpenWeatherMap**; усі обчислення виконуються у вашому Home Assistant.

<p align="center">
  <img src="docs/images/card_uk.jpg" alt="Картка Lovelace" width="300">
</p>

## Можливості

- Три персонажі: хлопець, дівчина або пара (по 20 сцен).
- Власні зображення без редагування інтеграції.
- Окремий вибір джерела прогнозу та джерела відчутної температури.
- П’ять мов (en, ru, uk, ro, de) відповідно до мови Home Assistant.
- Пороги температури в °C або °F.

## Встановлення

1. Натисніть кнопку нижче або додайте `https://github.com/Lcky-13/outfit` у HACS як власний репозиторій типу **Integration**.
2. Завантажте **Outfit** і перезапустіть Home Assistant.
3. Відкрийте **Налаштування → Пристрої та служби → Додати інтеграцію** та виберіть **Outfit**.

[![Open your Home Assistant instance and open a repository inside the Home Assistant Community Store.](https://my.home-assistant.io/badges/hacs_repository.svg)](https://my.home-assistant.io/redirect/hacs_repository/?owner=Lcky-13&repository=Outfit&category=integration)

[![Open your Home Assistant instance and show the dashboard of an app.](https://my.home-assistant.io/badges/supervisor_app.svg)](https://my.home-assistant.io/redirect/supervisor_app/?app=Outfit+%E2%80%94+Smart+Weather+Clothing+Advisor&repository_url=https%3A%2F%2Fgithub.com%2FLcky-13%2FOutfit)

Встановлення вручну: завантажте `outfit.zip` з останнього релізу, розпакуйте в `/homeassistant/custom_components/outfit/` і перезапустіть.

## Налаштування

| Параметр | Опис |
|---|---|
| **Джерело прогнозу погоди** | Сутність Met.no, Open-Meteo або OpenWeatherMap з погодинним прогнозом. |
| **Джерело відчутної температури** | Якщо сервіс надає відчутну температуру, використовується вона, інакше формула Стедмана за даними прогнозу. Met.no її не надає. |
| **Персонаж** | Хлопець, дівчина або пара. |
| **Пороги** | Межі шести категорій у вашій системі одиниць. |

Для OpenWeatherMap виберіть режим з погодинним прогнозом (`forecast` або `v3.0`). Для Open-Meteo потрібна свіжа версія Home Assistant з погодинними вологістю та відчутною температурою.

## Власні персонажі

1. Підготуйте PNG з прозорим тлом, висотою близько 800 px.
2. Покладіть їх у `/homeassistant/www/outfit_scenes/` (папку створює інтеграція), точно з назвами з таблиці нижче.
3. Перезавантажте інтеграцію або зачекайте до 15 хвилин.

| Weather / category | cloudy | rain | snow | sun |
|---|---|---|---|---|
| hot | `scene_01_hot_cloudy.png` | `scene_02_hot_rain.png` | – | `scene_03_hot_sun.png` |
| warm | `scene_04_warm_cloudy.png` | `scene_05_warm_rain.png` | – | `scene_06_warm_sun.png` |
| cool | `scene_07_cool_cloudy.png` | `scene_08_cool_rain.png` | – | `scene_09_cool_sun.png` |
| cold | `scene_10_cold_cloudy.png` | `scene_11_cold_rain.png` | `scene_12_cold_snow.png` | `scene_13_cold_sun.png` |
| very_cold | `scene_14_v_cold_cloudy.png` | `scene_15_v_cold_rain.png` | `scene_16_v_cold_snow.png` | `scene_17_v_cold_sun.png` |
| frost | `scene_18_frost_cloudy.png` | – | `scene_19_frost_snow.png` | `scene_20_frost_sun.png` |

Ваш файл замінює стандартне зображення з такою самою назвою. Для відсутніх файлів показується персонаж з налаштувань, тож можна замінити лише частину сцен. Видаліть файли, щоб повернутися до стандартних.

## Картка Lovelace

Встановіть **button-card** з HACS, додайте картку вручну та вставте файл для своєї мови: [English](examples/outfit_card.en.yaml) · [Русский](examples/outfit_card.ru.yaml) · [Українська](examples/outfit_card.uk.yaml) · [Română](examples/outfit_card.ro.yaml) · [Deutsch](examples/outfit_card.de.yaml)

**Оновлення з 1.0:** замініть код картки на новий, інакше зображення не з’являться.

## Підтримати проєкт

[https://ko-fi.com/lcky13](https://ko-fi.com/lcky13)
