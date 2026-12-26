<p align="center">
  <img src="docs/images/banner_ru.jpg" alt="Outfit — Smart Weather Clothing Advisor" width="100%">
</p>

[English](README.md) · **Русский** · [Українська](README.uk.md) · [Română](README.ro.md) · [Deutsch](README.de.md)

# Outfit — Smart Weather Clothing Advisor

[![Downloads](https://img.shields.io/github/downloads/Lcky-13/outfit/total)](https://github.com/Lcky-13/outfit/releases)

**Outfit** — интеграция для Home Assistant, которая подсказывает, что надеть сейчас и через 2, 4, 6 и 8 часов, и показывает это на персонаже. Работает с интеграциями **Met.no**, **Open-Meteo** и **OpenWeatherMap**; все расчёты выполняются внутри вашего Home Assistant.

<p align="center">
  <img src="docs/images/card_ru.jpg" alt="Карточка Lovelace" width="300">
</p>

## Возможности

- Три персонажа: парень, девушка или пара (по 20 сцен).
- Свои картинки без правки интеграции.
- Отдельный выбор источника прогноза и источника ощущаемой температуры.
- Пять языков (en, ru, uk, ro, de) в соответствии с языком Home Assistant.
- Пороги температуры в °C или °F.

## Установка

1. Нажмите кнопку ниже или добавьте `https://github.com/Lcky-13/outfit` в HACS как пользовательский репозиторий типа **Integration**.
2. Скачайте **Outfit** и перезапустите Home Assistant.
3. Откройте **Настройки → Устройства и службы → Добавить интеграцию** и выберите **Outfit**.

[![Open your Home Assistant instance and open a repository inside the Home Assistant Community Store.](https://my.home-assistant.io/badges/hacs_repository.svg)](https://my.home-assistant.io/redirect/hacs_repository/?owner=Lcky-13&repository=Outfit&category=integration)

[![Open your Home Assistant instance and show the dashboard of an app.](https://my.home-assistant.io/badges/supervisor_app.svg)](https://my.home-assistant.io/redirect/supervisor_app/?app=Outfit+%E2%80%94+Smart+Weather+Clothing+Advisor&repository_url=https%3A%2F%2Fgithub.com%2FLcky-13%2FOutfit)

Ручная установка: скачайте `outfit.zip` из последнего релиза, распакуйте в `/homeassistant/custom_components/outfit/` и перезапустите.

## Настройки

| Настройка | Описание |
|---|---|
| **Источник прогноза погоды** | Сущность Met.no, Open-Meteo или OpenWeatherMap с почасовым прогнозом. |
| **Источник ощущаемой температуры** | Если сервис отдаёт ощущаемую температуру, используется она, иначе формула Стедмана по данным прогноза. Met.no её не отдаёт. |
| **Персонаж** | Парень, девушка или пара. |
| **Пороги** | Границы шести категорий в вашей системе единиц. |

Для OpenWeatherMap выберите режим с почасовым прогнозом (`forecast` или `v3.0`). Для Open-Meteo нужна свежая версия Home Assistant, где есть почасовые влажность и ощущаемая температура.

## Свои персонажи

1. Подготовьте PNG с прозрачным фоном, высотой около 800 px.
2. Положите их в `/homeassistant/www/outfit_scenes/` (папку создаёт интеграция), строго с именами из таблицы ниже.
3. Перезагрузите интеграцию или подождите до 15 минут.

| Weather / category | cloudy | rain | snow | sun |
|---|---|---|---|---|
| hot | `scene_01_hot_cloudy.png` | `scene_02_hot_rain.png` | – | `scene_03_hot_sun.png` |
| warm | `scene_04_warm_cloudy.png` | `scene_05_warm_rain.png` | – | `scene_06_warm_sun.png` |
| cool | `scene_07_cool_cloudy.png` | `scene_08_cool_rain.png` | – | `scene_09_cool_sun.png` |
| cold | `scene_10_cold_cloudy.png` | `scene_11_cold_rain.png` | `scene_12_cold_snow.png` | `scene_13_cold_sun.png` |
| very_cold | `scene_14_v_cold_cloudy.png` | `scene_15_v_cold_rain.png` | `scene_16_v_cold_snow.png` | `scene_17_v_cold_sun.png` |
| frost | `scene_18_frost_cloudy.png` | – | `scene_19_frost_snow.png` | `scene_20_frost_sun.png` |

Ваш файл заменяет стандартную картинку с тем же именем. Для отсутствующих файлов показывается персонаж из настроек, поэтому можно заменить только часть сцен. Удалите файлы, чтобы вернуться к стандартным.

## Карточка Lovelace

Установите **button-card** из HACS, добавьте карточку вручную и вставьте файл для своего языка: [English](examples/outfit_card.en.yaml) · [Русский](examples/outfit_card.ru.yaml) · [Українська](examples/outfit_card.uk.yaml) · [Română](examples/outfit_card.ro.yaml) · [Deutsch](examples/outfit_card.de.yaml)

**Обновление с 1.0:** замените код карточки на новый, иначе картинки не появятся.

## Поддержать проект

[https://ko-fi.com/lcky13](https://ko-fi.com/lcky13)
