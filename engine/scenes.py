"""Sky classification, day/night logic and scene selection (20 PNG scenes per character)."""
from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from pathlib import Path

CHARACTERS = ("male", "female", "couple")
DEFAULT_CHARACTER = "male"
SCENES_URL = "/outfit/scenes"   # bundled scenes: <url>/<character>/<file>
CUSTOM_URL = "/outfit/custom"   # the user's own scenes: <url>/<file>

RAIN_CONDITIONS = frozenset({"rainy", "pouring", "lightning-rainy"})
SNOW_CONDITIONS = frozenset({"snowy", "snowy-rainy"})
SUNNY_CONDITIONS = frozenset({"sunny", "partlycloudy"})

SKY_SUN, SKY_CLOUDY, SKY_RAIN, SKY_SNOW = "sun", "cloudy", "rain", "snow"

# scene id -> file name. Category ids are the technical ids used in code.
SCENE_FILES: dict[str, str] = {
    "hot_cloudy": "scene_01_hot_cloudy.png",
    "hot_rain": "scene_02_hot_rain.png",
    "hot_sun": "scene_03_hot_sun.png",
    "warm_cloudy": "scene_04_warm_cloudy.png",
    "warm_rain": "scene_05_warm_rain.png",
    "warm_sun": "scene_06_warm_sun.png",
    "cool_cloudy": "scene_07_cool_cloudy.png",
    "cool_rain": "scene_08_cool_rain.png",
    "cool_sun": "scene_09_cool_sun.png",
    "cold_cloudy": "scene_10_cold_cloudy.png",
    "cold_rain": "scene_11_cold_rain.png",
    "cold_snow": "scene_12_cold_snow.png",
    "cold_sun": "scene_13_cold_sun.png",
    "very_cold_cloudy": "scene_14_v_cold_cloudy.png",
    "very_cold_rain": "scene_15_v_cold_rain.png",
    "very_cold_snow": "scene_16_v_cold_snow.png",
    "very_cold_sun": "scene_17_v_cold_sun.png",
    "frost_cloudy": "scene_18_frost_cloudy.png",
    "frost_snow": "scene_19_frost_snow.png",
    "frost_sun": "scene_20_frost_sun.png",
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


def resolve_scene_url(file: str, character: str, standard_dir: Path, custom_dir: Path) -> str:
    """A user's file with the same name wins, otherwise the bundled one of `character`.

    `?v=<mtime>` makes browsers reload a picture that was replaced. Does disk I/O.
    """
    for path, url in (
        (custom_dir / file, f"{CUSTOM_URL}/{file}"),
        (standard_dir / character / file, f"{SCENES_URL}/{character}/{file}"),
    ):
        try:
            return f"{url}?v={int(path.stat().st_mtime)}"
        except OSError:
            continue
    return f"{SCENES_URL}/{character}/{file}"
