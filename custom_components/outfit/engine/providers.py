"""Supported weather source (v1: Met.no) and runtime field detection."""
from __future__ import annotations

from typing import Any, Mapping, Sequence

SUPPORTED_PLATFORM = "met"  # HA core Met.no integration; feels-like is always calculated (Steadman)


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
