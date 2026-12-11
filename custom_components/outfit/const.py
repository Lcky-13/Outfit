"""Constants for the Outfit integration."""
from __future__ import annotations

from datetime import timedelta

DOMAIN = "outfit"

CONF_WEATHER_SOURCE = "weather_source"        # source 1: current weather + forecast
CONF_FEELS_SOURCE = "feels_source"            # source 2: current apparent temperature
CONF_FORECAST_SOURCE = "forecast_source"      # which entity supplies the +2/+4/+6 h forecast
CONF_HOT_MIN = "hot_min"
CONF_WARM_MIN = "warm_min"
CONF_COOL_MIN = "cool_min"
CONF_COLD_MIN = "cold_min"
CONF_FROST_MAX = "frost_max"

FORECAST_PRIMARY = "primary"
FORECAST_FEELS = "feels_source"

DEFAULTS = {
    CONF_FORECAST_SOURCE: FORECAST_PRIMARY,
    CONF_HOT_MIN: 25,
    CONF_WARM_MIN: 18,
    CONF_COOL_MIN: 10,
    CONF_COLD_MIN: 0,
    CONF_FROST_MAX: -6,
}

UPDATE_INTERVAL = timedelta(minutes=15)
SCENES_URL = "/outfit/scenes"
