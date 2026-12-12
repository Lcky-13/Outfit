"""Outfit engine: pure Python, no Home Assistant imports (unit-testable)."""
from .apparent_temperature import ApparentResult, FeelsMethod, resolve_apparent, steadman
from .clothing import Category, Thresholds, classify, convert_thresholds, default_thresholds, round_half_up
from .report import HORIZONS, OutfitReport, OutfitSlot, build_report
from .scenes import SCENE_FILES, SunInfo, select_scene
from .weather import WeatherPoint, WeatherUnits, point_from_forecast_item, point_from_state

__all__ = [
    "ApparentResult", "FeelsMethod", "resolve_apparent", "steadman",
    "Category", "Thresholds", "classify", "convert_thresholds", "default_thresholds", "round_half_up",
    "HORIZONS", "OutfitReport", "OutfitSlot", "build_report",
    "SCENE_FILES", "SunInfo", "select_scene",
    "WeatherPoint", "WeatherUnits", "point_from_forecast_item", "point_from_state",
]
