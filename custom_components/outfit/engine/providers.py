"""Knowledge about the supported weather services + runtime field detection.

Integration works with *weather entities* created by HA integrations, so what
matters at runtime is which attributes an entity actually exposes. The static
profiles below are informational (used by diagnostics/docs); detection is real.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Mapping, Sequence

SUPPORTED_PLATFORMS = ("met", "open_meteo", "openweathermap")


@dataclass(frozen=True)
class ProviderProfile:
    platform: str
    title: str
    notes: str


PROVIDERS: dict[str, ProviderProfile] = {
    "met": ProviderProfile("met", "Met.no", "No ready-made apparent temperature; Steadman is used."),
    "open_meteo": ProviderProfile(
        "open_meteo", "Open-Meteo", "Hourly forecast includes apparent temperature and humidity."
    ),
    "openweathermap": ProviderProfile(
        "openweathermap", "OpenWeatherMap", "Free mode: 3-hour forecast steps; hourly needs One Call 3.0."
    ),
}


def identify_provider(platform: str | None) -> ProviderProfile | None:
    return PROVIDERS.get(platform or "")


def detect_fields(attrs: Mapping[str, Any], forecast_items: Sequence[Mapping[str, Any]]) -> dict[str, bool]:
    """Which meteorological parameters the selected entity really provides."""

    def has(mapping: Mapping[str, Any], key: str) -> bool:
        return mapping.get(key) is not None

    first = forecast_items[0] if forecast_items else {}
    return {
        "current_temperature": has(attrs, "temperature"),
        "current_humidity": has(attrs, "humidity"),
        "current_wind_speed": has(attrs, "wind_speed"),
        "current_apparent_temperature": has(attrs, "apparent_temperature"),
        "forecast_available": bool(forecast_items),
        "forecast_temperature": has(first, "temperature"),
        "forecast_humidity": has(first, "humidity"),
        "forecast_wind_speed": has(first, "wind_speed"),
        "forecast_apparent_temperature": has(first, "apparent_temperature"),
        "forecast_precipitation_probability": has(first, "precipitation_probability"),
    }
