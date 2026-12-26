"""Supported weather services and runtime field detection."""
from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Mapping, Sequence

# HA core integrations, in auto-detection order.
SUPPORTED_PLATFORMS = ("met", "open_meteo", "openweathermap")


def detect_fields(attrs: Mapping[str, Any], forecast_items: Sequence[Mapping[str, Any]]) -> dict[str, bool]:
    """Which meteorological parameters the selected entity really provides."""

    def has(mapping: Mapping[str, Any], key: str) -> bool:
        return mapping.get(key) is not None

    first = forecast_items[0] if forecast_items else {}
    return {
        "current_temperature": has(attrs, "temperature"),
        "current_humidity": has(attrs, "humidity"),
        "current_wind_speed": has(attrs, "wind_speed"),
        "forecast_available": bool(forecast_items),
        "forecast_temperature": has(first, "temperature"),
        "forecast_humidity": has(first, "humidity"),
        "forecast_wind_speed": has(first, "wind_speed"),
        "forecast_precipitation_probability": has(first, "precipitation_probability"),
    }


@dataclass(frozen=True)
class WeatherCandidate:
    """A weather entity registered by one of the supported integrations."""

    entity_id: str
    unique_id: str | None = None
    enabled: bool = True
    platform: str = "met"


def _is_hourly_variant(c: WeatherCandidate) -> bool:
    return "hourly" in (c.unique_id or "").lower() or c.entity_id.endswith("_hourly")


def choose_source(candidates: Sequence[WeatherCandidate], legacy: str | None = None) -> str | None:
    """Pick a weather entity automatically (Met.no first).

    Enabled entities only; the main (non-"hourly" variant) entity first, then alphabetical,
    so the choice is deterministic. `legacy` (an id stored by older versions) is used only
    when no supported entity can be found.
    """
    pool = sorted(
        (c for c in candidates if c.enabled and c.platform in SUPPORTED_PLATFORMS),
        key=lambda c: (SUPPORTED_PLATFORMS.index(c.platform), _is_hourly_variant(c), c.entity_id),
    )
    return pool[0].entity_id if pool else legacy
