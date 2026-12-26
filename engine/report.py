"""Pure-Python orchestration: weather points in, recommendations out (no HA imports)."""
from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timedelta
from typing import Any, Sequence

from .apparent_temperature import FeelsMethod, resolve_apparent
from .clothing import (
    CLOTHING,
    SCENE_ACCESSORIES,
    STRONG_WIND_KMH,
    Category,
    Thresholds,
    body_layer,
    build_advice,
    build_day_advice,
    classify,
    round_half_up,
    shoes,
    wind_level,
)
from .scenes import (
    RAIN_CONDITIONS,
    SKY_RAIN,
    SKY_SNOW,
    SNOW_CONDITIONS,
    SunInfo,
    classify_sky,
    is_daytime,
    select_scene,
)
from .weather import DEFAULT_TOLERANCE, WeatherPoint, from_celsius, select_nearest

HORIZONS: tuple[tuple[str, int], ...] = (("now", 0), ("2h", 2), ("4h", 4), ("6h", 6), ("8h", 8))
WARNING_WINDOW_HOURS = 12


@dataclass(frozen=True)
class OutfitSlot:
    key: str
    hours: int
    target_time: datetime
    available: bool
    point_time: datetime | None = None
    temperature_c: float | None = None
    feels: int | None = None          # whole degrees in `unit` (what the user sees)
    unit: str = "°C"
    feels_method: FeelsMethod = FeelsMethod.UNAVAILABLE
    category: Category | None = None
    sky: str | None = None
    raw_condition: str | None = None
    scene_id: str | None = None
    scene_file: str | None = None
    scene_url: str | None = None
    scene_fallback: bool = False
    accessories: tuple[str, ...] = ()
    clothing: str | None = None
    body: str | None = None
    shoes: str | None = None
    wind_level: str | None = None
    ice: bool = False
    windy: bool = False
    advice: str | None = None

    def as_dict(self) -> dict[str, Any]:
        """JSON-friendly form used for the `forecast` attribute (card-friendly)."""
        return {
            "available": self.available,
            "time": self.point_time.isoformat() if self.point_time else None,
            "temperature": None if self.temperature_c is None else round(self.temperature_c, 1),
            "feels": self.feels,
            "unit": self.unit,
            "feels_method": str(self.feels_method),
            "category": str(self.category) if self.category else None,
            "sky": self.sky,
            "scene": self.scene_id,
            "scene_file": self.scene_file,
            "scene_url": self.scene_url,
            "acc": list(self.accessories),
            "clothing": self.clothing,
            "body": self.body,
            "shoes": self.shoes,
            "wind_level": self.wind_level,
            "ice": self.ice,
            "windy": self.windy,
            "advice": self.advice,
        }


@dataclass(frozen=True)
class OutfitReport:
    slots: dict[str, OutfitSlot]
    day_advice: str
    fields: dict[str, bool] = field(default_factory=dict)


def _compute_slot(
    key: str,
    hours: int,
    now: datetime,
    point: WeatherPoint | None,
    provided_override: float | None,
    sun: SunInfo,
    thresholds: Thresholds,
    lang: str,
    unit: str,
    use_provided: bool,
) -> OutfitSlot:
    target = now + timedelta(hours=hours)
    if point is None:
        return OutfitSlot(key, hours, target, False)

    provided = None
    if use_provided:
        provided = provided_override if provided_override is not None else point.apparent_c
    result = resolve_apparent(provided, point.temperature_c, point.humidity, point.wind_ms)
    if result.value is None:
        return OutfitSlot(
            key, hours, target, False, point.time, point.temperature_c, feels_method=FeelsMethod.UNAVAILABLE
        )

    # ONE value for classification and display: whole degrees in the USER's unit.
    feels = round_half_up(from_celsius(result.value, unit))
    # Clothing/shoe/ice rules are defined in whole °C regardless of display unit.
    feels_c = round_half_up(result.value)
    category = classify(feels, thresholds)
    sky = classify_sky(point.condition, is_daytime(target, now, sun))
    scene = select_scene(str(category), sky)
    acc = SCENE_ACCESSORIES[scene.scene_id]
    wind_kmh = (point.wind_ms or 0.0) * 3.6
    wlevel = wind_level(point.wind_ms)
    ice = feels_c <= 1 and sky in (SKY_RAIN, SKY_SNOW)
    return OutfitSlot(
        key=key,
        hours=hours,
        target_time=target,
        available=True,
        point_time=point.time,
        temperature_c=point.temperature_c,
        feels=feels,
        unit=unit,
        feels_method=result.method,
        category=category,
        sky=sky,
        raw_condition=point.condition,
        scene_id=scene.scene_id,
        scene_file=scene.file,
        scene_fallback=scene.fallback_used,
        accessories=acc,
        clothing=CLOTHING[category],
        body=body_layer(feels_c, category, sky),
        shoes=shoes(feels_c, sky),
        wind_level=wlevel,
        ice=ice,
        windy=wind_kmh >= STRONG_WIND_KMH,
        advice=build_advice(feels, sky, wlevel, acc, ice, lang, unit),
    )


def _day_advice(now: datetime, forecast: Sequence[WeatherPoint], lang: str) -> str:
    """Warnings for the next 12 h, selected by timestamp (rain and snow independent)."""
    rain = snow = wind = ice = False
    end = now + timedelta(hours=WARNING_WINDOW_HOURS)
    for p in forecast:
        if p.time is None or not (now - timedelta(hours=1) < p.time <= end):
            continue
        precip = p.condition in RAIN_CONDITIONS or p.condition in SNOW_CONDITIONS or (
            p.precipitation_probability is not None and p.precipitation_probability >= 40
        )
        if p.condition in SNOW_CONDITIONS:
            snow = True
        if p.condition in RAIN_CONDITIONS or (p.precipitation_probability or 0) >= 40:
            rain = True
        if p.wind_ms is not None and p.wind_ms * 3.6 >= STRONG_WIND_KMH:
            wind = True
        # Warning only: fall back to air temperature when feels-like is unknown.
        res = resolve_apparent(p.apparent_c, p.temperature_c, p.humidity, p.wind_ms)
        t = res.value if res.value is not None else p.temperature_c
        if t is not None and t <= 1 and precip:
            ice = True
    return build_day_advice(rain, snow, ice, wind, lang)


def build_report(
    *,
    now: datetime,
    current: WeatherPoint | None,
    current_feels_provided: float | None,
    forecast: Sequence[WeatherPoint],
    sun: SunInfo,
    thresholds: Thresholds,
    language: str = "ru",
    tolerance: timedelta = DEFAULT_TOLERANCE,
    fields: dict[str, bool] | None = None,
    unit: str = "°C",
    use_provided: bool = True,
) -> OutfitReport:
    """`thresholds` must be expressed in `unit`. use_provided=False forces Steadman."""
    slots: dict[str, OutfitSlot] = {}
    for key, hours in HORIZONS:
        if hours == 0:
            point, override = current, current_feels_provided
        else:
            point = select_nearest(forecast, now + timedelta(hours=hours), tolerance)
            override = None
        slots[key] = _compute_slot(
            key, hours, now, point, override, sun, thresholds, language, unit, use_provided
        )
    return OutfitReport(slots, _day_advice(now, forecast, language), fields or {})
