"""Apparent ("feels like") temperature: provided by the weather service, or Steadman."""
from __future__ import annotations

import math
from dataclasses import dataclass
from enum import StrEnum


class FeelsMethod(StrEnum):
    PROVIDED = "provided"
    CALCULATED = "calculated"
    UNAVAILABLE = "unavailable"


@dataclass(frozen=True)
class ApparentResult:
    value: float | None
    method: FeelsMethod


def vapour_pressure(temp_c: float, humidity: float) -> float:
    """Partial water vapour pressure e (hPa) for air temperature in °C and RH in %."""
    return (humidity / 100.0) * 6.105 * math.exp(17.27 * temp_c / (237.7 + temp_c))


def steadman(temp_c: float, humidity: float, wind_ms: float) -> float:
    """T_apparent = T + 0.33 * e - 0.70 * V - 4  (V in m/s)."""
    return temp_c + 0.33 * vapour_pressure(temp_c, humidity) - 0.70 * wind_ms - 4.0


def resolve_apparent(
    provided: float | None,
    temp_c: float | None,
    humidity: float | None,
    wind_ms: float | None,
) -> ApparentResult:
    """Provided value first, then Steadman, otherwise unavailable (no fake values)."""
    if provided is not None:
        return ApparentResult(provided, FeelsMethod.PROVIDED)
    if (
        temp_c is not None
        and humidity is not None
        and 0 <= humidity <= 100
        and wind_ms is not None
        and wind_ms >= 0
    ):
        return ApparentResult(steadman(temp_c, humidity, wind_ms), FeelsMethod.CALCULATED)
    return ApparentResult(None, FeelsMethod.UNAVAILABLE)
