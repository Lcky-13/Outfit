"""Constants for the Outfit integration."""
from __future__ import annotations

from datetime import timedelta

DOMAIN = "outfit"

CONF_WEATHER_SOURCE = "weather_source"   # weather entity: current conditions and forecast
CONF_FEELS_SOURCE = "feels_source"       # weather entity whose feels-like value is preferred
CONF_CHARACTER = "character"             # standard scene set: male | female | couple
CONF_LANGUAGE = "language"               # texts of advice / day advice
CONF_THRESHOLD_UNIT = "threshold_unit"   # unit the stored thresholds are expressed in
CONF_HOT_MIN = "hot_min"
CONF_WARM_MIN = "warm_min"
CONF_COOL_MIN = "cool_min"
CONF_COLD_MIN = "cold_min"
CONF_FROST_MAX = "frost_max"
CONF_IDS_NORMALIZED = "ids_normalized"   # legacy flag (older versions: all sensors were normalised)
CONF_IDS_HANDLED = "ids_handled_keys"    # keys whose entity_id was already normalised once

LANGUAGES = ("en", "ru", "uk", "ro", "de")
UPDATE_INTERVAL = timedelta(minutes=15)
RETRY_INTERVAL = timedelta(minutes=1)    # used while the forecast is still missing
CUSTOM_SCENES_DIR = ("www", "outfit_scenes")   # relative to the HA config folder


def entity_id_for(key: str) -> str:
    """Stable, language-independent entity_id of a sensor key."""
    return f"sensor.outfit_{key}"
