"""Constants for the Outfit integration."""
from __future__ import annotations

from datetime import timedelta

DOMAIN = "outfit"

CONF_WEATHER_SOURCE = "weather_source"   # Met.no weather entity (v1: the only supported source)
CONF_LANGUAGE = "language"               # texts of advice / day advice: "ru" | "en"
CONF_THRESHOLD_UNIT = "threshold_unit"   # unit the stored thresholds are expressed in
CONF_HOT_MIN = "hot_min"
CONF_WARM_MIN = "warm_min"
CONF_COOL_MIN = "cool_min"
CONF_COLD_MIN = "cold_min"
CONF_FROST_MAX = "frost_max"
CONF_IDS_NORMALIZED = "ids_normalized"   # legacy flag (older versions: all sensors were normalised)
CONF_IDS_HANDLED = "ids_handled_keys"    # keys whose entity_id was already normalised once

LANGUAGES = ("ru", "en")
UPDATE_INTERVAL = timedelta(minutes=15)
RETRY_INTERVAL = timedelta(minutes=1)    # used while the forecast is still missing
SCENES_URL = "/outfit/scenes"


def entity_id_for(key: str) -> str:
    """Stable, language-independent entity_id of a sensor key."""
    return f"sensor.outfit_{key}"
