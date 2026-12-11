"""Sky classification, day/night logic and scene selection (20 SVG scenes)."""
from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime

RAIN_CONDITIONS = frozenset({"rainy", "pouring", "lightning-rainy"})
SNOW_CONDITIONS = frozenset({"snowy", "snowy-rainy"})
SUNNY_CONDITIONS = frozenset({"sunny", "partlycloudy"})

SKY_SUN, SKY_CLOUDY, SKY_RAIN, SKY_SNOW = "sun", "cloudy", "rain", "snow"

# scene id -> file name. Category ids are the technical ids used in code.
SCENE_FILES: dict[str, str] = {
    "hot_cloudy": "scene_01_hot_cloudy.svg",
    "hot_rain": "scene_02_hot_rain.svg",
    "hot_sun": "scene_03_hot_sun.svg",
    "warm_cloudy": "scene_04_warm_cloudy.svg",
    "warm_rain": "scene_05_warm_rain.svg",
    "warm_sun": "scene_06_warm_sun.svg",
    "cool_cloudy": "scene_07_cool_cloudy.svg",
    "cool_rain": "scene_08_cool_rain.svg",
    "cool_sun": "scene_09_cool_sun.svg",
    "cold_cloudy": "scene_10_cold_cloudy.svg",
    "cold_rain": "scene_11_cold_rain.svg",
    "cold_snow": "scene_12_cold_snow.svg",
    "cold_sun": "scene_13_cold_sun.svg",
    "very_cold_cloudy": "scene_14_v_cold_cloudy.svg",
    "very_cold_rain": "scene_15_v_cold_rain.svg",
    "very_cold_snow": "scene_16_v_cold_snow.svg",
    "very_cold_sun": "scene_17_v_cold_sun.svg",
    "frost_cloudy": "scene_18_frost_cloudy.svg",
    "frost_snow": "scene_19_frost_snow.svg",
    "frost_sun": "scene_20_frost_sun.svg",
}

# Combinations without their own scene (e.g. snow at +20 °C is a data glitch).
FALLBACKS: dict[str, str] = {
    "hot_snow": "hot_rain",
    "warm_snow": "cold_snow",
    "cool_snow": "cold_snow",
    "frost_rain": "frost_snow",
}
DEFAULT_SCENE = "cool_cloudy"


@dataclass(frozen=True)
class SunInfo:
    sun_up: bool
    next_rising: datetime | None = None
    next_setting: datetime | None = None


@dataclass(frozen=True)
class SceneChoice:
    scene_id: str
    file: str
    fallback_used: bool


def classify_sky(condition: str | None, is_day: bool) -> str:
    if condition in SNOW_CONDITIONS:
        return SKY_SNOW
    if condition in RAIN_CONDITIONS:
        return SKY_RAIN
    if condition in SUNNY_CONDITIONS and is_day:
        return SKY_SUN
    return SKY_CLOUDY


def is_daytime(target: datetime, now: datetime, sun: SunInfo) -> bool:
    """Daylight at `target`, using the nearest sunrise/sunset (not 'all future = day')."""
    if target <= now:
        return sun.sun_up
    if sun.sun_up:
        return sun.next_setting is not None and target < sun.next_setting
    return (
        sun.next_rising is not None
        and sun.next_setting is not None
        and sun.next_rising <= target < sun.next_setting
    )


def select_scene(category: str, sky: str) -> SceneChoice:
    key = f"{category}_{sky}"
    if key in SCENE_FILES:
        return SceneChoice(key, SCENE_FILES[key], False)
    fallback = FALLBACKS.get(key, DEFAULT_SCENE)
    return SceneChoice(fallback, SCENE_FILES[fallback], True)
