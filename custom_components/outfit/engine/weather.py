"""Normalisation of weather-entity data: units, timestamps, forecast selection."""
from __future__ import annotations

import math
from dataclasses import dataclass, replace
from datetime import datetime, timedelta, timezone
from typing import Any, Mapping, Sequence

# metres per second per one unit
_WIND_TO_MS = {
    "m/s": 1.0,
    "km/h": 1 / 3.6,
    "mph": 0.44704,
    "kn": 0.514444,
    "ft/s": 0.3048,
}
DEFAULT_TEMP_UNIT = "°C"  # assumed only when the entity exposes no unit attribute
DEFAULT_WIND_UNIT = "km/h"  # HA metric default, same caveat
DEFAULT_TOLERANCE = timedelta(minutes=90)


def to_float(value: Any) -> float | None:
    if value is None or isinstance(value, bool):
        return None
    try:
        number = float(value)
    except (TypeError, ValueError):
        return None
    return number if math.isfinite(number) else None


def to_celsius(value: Any, unit: str | None) -> float | None:
    number = to_float(value)
    if number is None:
        return None
    unit = unit or DEFAULT_TEMP_UNIT
    if unit in ("°C", "C"):
        return number
    if unit in ("°F", "F"):
        return (number - 32.0) * 5.0 / 9.0
    if unit == "K":
        return number - 273.15
    return None


def from_celsius(value: float, unit: str | None) -> float:
    """°C -> the user's display unit (°C or °F)."""
    return value * 9.0 / 5.0 + 32.0 if unit in ("°F", "F") else value


def to_ms(value: Any, unit: str | None) -> float | None:
    number = to_float(value)
    if number is None:
        return None
    factor = _WIND_TO_MS.get(unit or DEFAULT_WIND_UNIT)
    return None if factor is None else number * factor


def parse_time(value: Any) -> datetime | None:
    if isinstance(value, datetime):
        parsed = value
    elif isinstance(value, str):
        try:
            parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
        except ValueError:
            return None
    else:
        return None
    return parsed.replace(tzinfo=timezone.utc) if parsed.tzinfo is None else parsed


@dataclass(frozen=True)
class WeatherUnits:
    temperature: str | None = None
    wind: str | None = None

    @classmethod
    def from_attributes(cls, attrs: Mapping[str, Any]) -> "WeatherUnits":
        return cls(attrs.get("temperature_unit"), attrs.get("wind_speed_unit"))


@dataclass(frozen=True)
class WeatherPoint:
    """One normalised weather observation or forecast step (°C, m/s, %)."""

    time: datetime | None
    temperature_c: float | None
    humidity: float | None
    wind_ms: float | None
    condition: str | None
    apparent_c: float | None  # ready-made value from the service, if any
    precipitation_probability: float | None = None


def point_from_state(state: str | None, attrs: Mapping[str, Any], now: datetime) -> WeatherPoint:
    units = WeatherUnits.from_attributes(attrs)
    cond = state if state not in (None, "unavailable", "unknown") else None
    return WeatherPoint(
        time=now,
        temperature_c=to_celsius(attrs.get("temperature"), units.temperature),
        humidity=to_float(attrs.get("humidity")),
        wind_ms=to_ms(attrs.get("wind_speed"), units.wind),
        condition=cond,
        apparent_c=to_celsius(attrs.get("apparent_temperature"), units.temperature),
    )


def point_from_forecast_item(item: Mapping[str, Any], units: WeatherUnits) -> WeatherPoint:
    return WeatherPoint(
        time=parse_time(item.get("datetime")),
        temperature_c=to_celsius(item.get("temperature"), units.temperature),
        humidity=to_float(item.get("humidity")),
        wind_ms=to_ms(item.get("wind_speed"), units.wind),
        condition=item.get("condition"),
        apparent_c=to_celsius(item.get("apparent_temperature"), units.temperature),
        precipitation_probability=to_float(item.get("precipitation_probability")),
    )


def select_nearest(
    points: Sequence[WeatherPoint], target: datetime, tolerance: timedelta = DEFAULT_TOLERANCE
) -> WeatherPoint | None:
    """Nearest forecast step by timestamp (never by index); None if too far away."""
    best: WeatherPoint | None = None
    best_diff: timedelta | None = None
    for point in points:
        if point.time is None:
            continue
        diff = abs(point.time - target)
        if best_diff is None or diff < best_diff:
            best, best_diff = point, diff
    if best is None or best_diff is None or best_diff > tolerance:
        return None
    return best


def fill_current(current: WeatherPoint, forecast: Sequence[WeatherPoint], now: datetime) -> WeatherPoint:
    """Take values the current state lacks from the nearest forecast step.

    Open-Meteo, for example, reports no current humidity, only an hourly one.
    """
    near = select_nearest(forecast, now)
    if near is None:
        return current
    names = ("temperature_c", "humidity", "wind_ms", "condition")
    return replace(current, **{n: getattr(near, n) for n in names if getattr(current, n) is None})


def apply_feels_source(
    current: WeatherPoint,
    forecast: Sequence[WeatherPoint],
    feels_current: WeatherPoint | None,
    feels_forecast: Sequence[WeatherPoint],
    now: datetime,
) -> tuple[WeatherPoint, list[WeatherPoint]]:
    """Attach the feels-like value of the chosen source (None -> Steadman is used later)."""

    def at(when: datetime | None) -> float | None:
        near = None if when is None else select_nearest(feels_forecast, when)
        return None if near is None else near.apparent_c

    value = None if feels_current is None else feels_current.apparent_c
    if value is None:
        value = at(now)
    return replace(current, apparent_c=value), [replace(p, apparent_c=at(p.time)) for p in forecast]
