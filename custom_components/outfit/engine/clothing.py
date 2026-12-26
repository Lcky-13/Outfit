"""Temperature categories, thresholds, accessories, clothing and advice texts."""
from __future__ import annotations

import math
from dataclasses import dataclass
from enum import StrEnum

from .scenes import SKY_RAIN, SKY_SNOW
from .weather import from_celsius, to_celsius


class Category(StrEnum):
    HOT = "hot"
    WARM = "warm"
    COOL = "cool"
    COLD = "cold"
    VERY_COLD = "very_cold"
    FROST = "frost"


@dataclass(frozen=True)
class Thresholds:
    """Whole-degree boundaries (in the user's temperature unit) applied to the ROUNDED feels-like.

    hot  : feels >= hot_min            (default 25)
    warm : warm_min <= feels < hot_min (default 18)
    cool : cool_min <= feels < warm_min (default 10)
    cold : cold_min <= feels < cool_min (default 0)
    very_cold: frost_max < feels < cold_min (default -5..-1)
    frost: feels <= frost_max          (default -6)
    """

    hot_min: int = 25
    warm_min: int = 18
    cool_min: int = 10
    cold_min: int = 0
    frost_max: int = -6

    def errors(self) -> list[str]:
        errs: list[str] = []
        if not (self.hot_min > self.warm_min > self.cool_min > self.cold_min):
            errs.append("hot_min > warm_min > cool_min > cold_min must hold")
        if self.frost_max > self.cold_min - 2:
            errs.append("frost_max must be at least 2 below cold_min (very_cold needs a range)")
        return errs

    def is_valid(self) -> bool:
        return not self.errors()


DEFAULT_THRESHOLDS = {
    "°C": (25, 18, 10, 0, -6),
    "°F": (77, 64, 50, 32, 21),   # same limits in whole °F (frost: -6 °C = 21.2 °F)
}


def default_thresholds(unit: str) -> Thresholds:
    return Thresholds(*DEFAULT_THRESHOLDS.get(unit, DEFAULT_THRESHOLDS["°C"]))


def convert_thresholds(t: Thresholds, from_unit: str, to_unit: str) -> Thresholds:
    """Re-express stored thresholds in another unit (whole degrees); defaults if that breaks them."""
    if from_unit == to_unit:
        return t
    values = [
        round_half_up(from_celsius(to_celsius(v, from_unit) or 0.0, to_unit))
        for v in (t.hot_min, t.warm_min, t.cool_min, t.cold_min, t.frost_max)
    ]
    converted = Thresholds(*values)
    return converted if converted.is_valid() else default_thresholds(to_unit)


def round_half_up(value: float) -> int:
    """Whole degrees, .5 rounds up (Python's round() is banker's rounding)."""
    return int(math.floor(value + 0.5))


def classify(feels: int, t: Thresholds) -> Category:
    if feels >= t.hot_min:
        return Category.HOT
    if feels >= t.warm_min:
        return Category.WARM
    if feels >= t.cool_min:
        return Category.COOL
    if feels >= t.cold_min:
        return Category.COLD
    if feels <= t.frost_max:
        return Category.FROST
    return Category.VERY_COLD


# Accessories per scene (ported from the YAML reference).
# NEW vs YAML: hot_rain, very_cold_rain.
SCENE_ACCESSORIES: dict[str, tuple[str, ...]] = {
    "hot_sun": ("sunglasses",), "hot_cloudy": (), "hot_rain": ("umbrella",),
    "warm_sun": ("sunglasses",), "warm_cloudy": (), "warm_rain": ("umbrella",),
    "cool_sun": ("cap",), "cool_cloudy": (), "cool_rain": ("umbrella",),
    "cold_sun": ("hat", "scarf", "sunglasses"), "cold_cloudy": ("hat", "scarf"),
    "cold_rain": ("scarf", "umbrella"), "cold_snow": ("hat", "scarf"),
    "very_cold_sun": ("hat", "scarf", "gloves", "sunglasses"),
    "very_cold_cloudy": ("hat", "scarf", "gloves"),
    "very_cold_rain": ("hat", "scarf", "gloves", "umbrella"),
    "very_cold_snow": ("hat", "scarf", "gloves"),
    "frost_sun": ("hat", "scarf", "gloves", "sunglasses"),
    "frost_cloudy": ("hat", "scarf", "gloves"),
    "frost_snow": ("hat", "scarf", "gloves"),
}

# Clothing key per category (YAML: light / tshirt / hoodie / jacket / winter).
CLOTHING: dict[Category, str] = {
    Category.HOT: "light",
    Category.WARM: "tshirt",
    Category.COOL: "hoodie",
    Category.COLD: "jacket",
    Category.VERY_COLD: "winter",
    Category.FROST: "winter",
}
CLOTHING_KEYS = ("light", "tshirt", "hoodie", "jacket", "winter")


def body_layer(feels: int, category: Category, sky: str) -> str:
    """YAML rule: raincoat for rain at 5..21 °C, otherwise the category's clothing."""
    if sky == SKY_RAIN and 5 <= feels < 22:
        return "raincoat"
    return CLOTHING[category]


def shoes(feels: int, sky: str) -> str:
    if feels < 0 or (feels <= 1 and sky in (SKY_RAIN, SKY_SNOW)):
        return "winterboots"
    if sky == SKY_RAIN:
        return "rainboots"
    if feels >= 25:
        return "sandals"
    if feels >= 12:
        return "sneakers"
    return "boots"


def wind_level(wind_ms: float | None) -> str:
    kmh = (wind_ms or 0.0) * 3.6
    return "calm" if kmh < 10 else "moderate" if kmh < 30 else "strong"


STRONG_WIND_KMH = 30.0

TEXTS = {
    "ru": {
        "feels": "Ощущается как {n}{u}.",
        "sky": {"sun": "Ясно", "cloudy": "Облачно", "rain": "Дождь", "snow": "Снег"},
        "wind": {"calm": "Безветренно", "moderate": "Умеренный ветер", "strong": "Сильный ветер"},
        "umbrella": "Возьми зонт.",
        "ice": "Возможна наледь, обувь с протектором.",
        "day_prefix": "В ближайшие 12 часов:",
        "day_rain": "Ожидается дождь, возьми зонт.",
        "day_snow": "Ожидается снег.",
        "day_ice": "Возможен гололёд, обувь с протектором.",
        "day_wind": "Ожидается сильный ветер.",
    },
    "uk": {
        "feels": "Відчувається як {n}{u}.",
        "sky": {"sun": "Ясно", "cloudy": "Хмарно", "rain": "Дощ", "snow": "Сніг"},
        "wind": {"calm": "Безвітряно", "moderate": "Помірний вітер", "strong": "Сильний вітер"},
        "umbrella": "Візьми парасольку.",
        "ice": "Можлива ожеледиця, взуття з протектором.",
        "day_prefix": "У найближчі 12 годин:",
        "day_rain": "Очікується дощ, візьми парасольку.",
        "day_snow": "Очікується сніг.",
        "day_ice": "Можлива ожеледь, взуття з протектором.",
        "day_wind": "Очікується сильний вітер.",
    },
    "en": {
        "feels": "Feels like {n}{u}.",
        "sky": {"sun": "Clear", "cloudy": "Cloudy", "rain": "Rain", "snow": "Snow"},
        "wind": {"calm": "Calm", "moderate": "Moderate wind", "strong": "Strong wind"},
        "umbrella": "Take an umbrella.",
        "ice": "Possible ice, wear shoes with good grip.",
        "day_prefix": "Next 12 hours:",
        "day_rain": "Rain expected, take an umbrella.",
        "day_snow": "Snow expected.",
        "day_ice": "Black ice possible, wear shoes with good grip.",
        "day_wind": "Strong wind expected.",
    },
    "ro": {
        "feels": "Se resimte ca {n}{u}.",
        "sky": {"sun": "Senin", "cloudy": "Înnorat", "rain": "Ploaie", "snow": "Zăpadă"},
        "wind": {"calm": "Fără vânt", "moderate": "Vânt moderat", "strong": "Vânt puternic"},
        "umbrella": "Ia o umbrelă.",
        "ice": "Posibil ghețuș, poartă încălțăminte cu aderență bună.",
        "day_prefix": "În următoarele 12 ore:",
        "day_rain": "Se așteaptă ploaie, ia o umbrelă.",
        "day_snow": "Se așteaptă ninsoare.",
        "day_ice": "Posibil polei, poartă încălțăminte cu aderență bună.",
        "day_wind": "Se așteaptă vânt puternic.",
    },
    "de": {
        "feels": "Gefühlt wie {n}{u}.",
        "sky": {"sun": "Klar", "cloudy": "Bewölkt", "rain": "Regen", "snow": "Schnee"},
        "wind": {"calm": "Windstill", "moderate": "Mäßiger Wind", "strong": "Starker Wind"},
        "umbrella": "Nimm einen Regenschirm mit.",
        "ice": "Glätte möglich, Schuhe mit gutem Profil tragen.",
        "day_prefix": "In den nächsten 12 Stunden:",
        "day_rain": "Regen erwartet, nimm einen Regenschirm mit.",
        "day_snow": "Schnee erwartet.",
        "day_ice": "Glatteis möglich, Schuhe mit gutem Profil tragen.",
        "day_wind": "Starker Wind erwartet.",
    },

}


def _texts(lang: str) -> dict:
    return TEXTS.get(lang, TEXTS["en"])


def build_advice(
    feels: int, sky: str, wind: str, accessories: tuple[str, ...], ice: bool, lang: str, unit: str = "°C"
) -> str:
    t = _texts(lang)
    parts = [t["feels"].format(n=feels, u=unit), f"{t['sky'][sky]}.", f"{t['wind'][wind]}."]
    if "umbrella" in accessories:
        parts.append(t["umbrella"])
    if ice:
        parts.append(t["ice"])
    return " ".join(parts)


def build_day_advice(rain: bool, snow: bool, ice: bool, wind: bool, lang: str) -> str:
    t = _texts(lang)
    parts = [t[k] for k, on in (("day_rain", rain), ("day_snow", snow), ("day_ice", ice), ("day_wind", wind)) if on]
    return f"{t['day_prefix']} {' '.join(parts)}" if parts else ""
