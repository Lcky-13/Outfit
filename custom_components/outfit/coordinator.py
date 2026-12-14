"""Data update coordinator: reads the Met.no entity, runs the engine."""
from __future__ import annotations

import logging
from dataclasses import replace
from datetime import datetime, timezone
from typing import Any

from homeassistant.components.weather import WeatherEntityFeature
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant, State
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers import entity_registry as er
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed

from .const import (
    CONF_COLD_MIN, CONF_COOL_MIN, CONF_FROST_MAX, CONF_HOT_MIN, CONF_LANGUAGE,
    CONF_THRESHOLD_UNIT, CONF_WARM_MIN, CONF_WEATHER_SOURCE, DOMAIN, RETRY_INTERVAL, UPDATE_INTERVAL,
)
from .engine import (
    OutfitReport, SunInfo, Thresholds, build_report, convert_thresholds, default_thresholds,
    point_from_forecast_item, point_from_state,
)
from .engine.providers import SUPPORTED_PLATFORM, WeatherCandidate, choose_source, detect_fields
from .engine.weather import WeatherUnits, parse_time

_LOGGER = logging.getLogger(__name__)
_BAD = ("unavailable", "unknown", None)


def default_language(hass: HomeAssistant) -> str:
    return "ru" if str(hass.config.language).startswith("ru") else "en"


def user_unit(hass: HomeAssistant) -> str:
    return str(hass.config.units.temperature_unit)


def resolve_source(hass: HomeAssistant, legacy: str | None = None) -> str | None:
    """Find the Met.no weather entity automatically (no user selection)."""
    candidates = [
        WeatherCandidate(e.entity_id, e.unique_id, e.disabled_by is None)
        for e in er.async_get(hass).entities.values()
        if e.domain == "weather" and e.platform == SUPPORTED_PLATFORM
    ]
    return choose_source(candidates, legacy)


def effective_config(hass: HomeAssistant, entry: ConfigEntry) -> dict[str, Any]:
    unit = user_unit(hass)
    base = default_thresholds(unit)
    cfg: dict[str, Any] = {
        CONF_LANGUAGE: default_language(hass),
        CONF_THRESHOLD_UNIT: unit,
        CONF_HOT_MIN: base.hot_min, CONF_WARM_MIN: base.warm_min, CONF_COOL_MIN: base.cool_min,
        CONF_COLD_MIN: base.cold_min, CONF_FROST_MAX: base.frost_max,
    }
    cfg.update(entry.data)
    cfg.update(entry.options)
    # Language is not a setting: texts follow the Home Assistant language.
    cfg[CONF_LANGUAGE] = default_language(hass)
    # Weather entity: the user's choice; if none was stored (or it no longer exists) fall back to
    # the auto-detected Met.no entity.
    stored = cfg.get(CONF_WEATHER_SOURCE)
    exists = bool(stored) and (hass.states.get(stored) is not None or er.async_get(hass).async_get(stored) is not None)
    cfg[CONF_WEATHER_SOURCE] = stored if exists else resolve_source(hass, stored)
    return cfg


def thresholds_for(cfg: dict[str, Any], unit: str) -> Thresholds:
    stored = Thresholds(
        int(cfg[CONF_HOT_MIN]), int(cfg[CONF_WARM_MIN]), int(cfg[CONF_COOL_MIN]),
        int(cfg[CONF_COLD_MIN]), int(cfg[CONF_FROST_MAX]),
    )
    return convert_thresholds(stored, cfg.get(CONF_THRESHOLD_UNIT, "°C"), unit)


class OutfitCoordinator(DataUpdateCoordinator[OutfitReport]):
    def __init__(self, hass: HomeAssistant, entry: ConfigEntry) -> None:
        super().__init__(hass, _LOGGER, name=DOMAIN, update_interval=UPDATE_INTERVAL, config_entry=entry)
        self.entry = entry
        self._last_forecast: list[dict[str, Any]] = []

    @property
    def config(self) -> dict[str, Any]:
        return effective_config(self.hass, self.entry)

    @property
    def unit(self) -> str:
        return user_unit(self.hass)

    async def _fetch_forecast(self, entity_id: str, state: State) -> list[dict[str, Any]]:
        if not state.attributes.get("supported_features", 0) & WeatherEntityFeature.FORECAST_HOURLY:
            _LOGGER.warning("%s does not provide an hourly forecast", entity_id)
            return []
        try:
            response = await self.hass.services.async_call(
                "weather", "get_forecasts", {"type": "hourly"},
                target={"entity_id": entity_id}, blocking=True, return_response=True,
            )
        except HomeAssistantError as err:
            _LOGGER.debug("Forecast request for %s failed: %s", entity_id, err)
            return []
        return list((response or {}).get(entity_id, {}).get("forecast", []))

    def _sun_info(self) -> SunInfo:
        sun = self.hass.states.get("sun.sun")
        if sun is None:
            return SunInfo(True)
        return SunInfo(
            sun_up=sun.state == "above_horizon",
            next_rising=parse_time(sun.attributes.get("next_rising")),
            next_setting=parse_time(sun.attributes.get("next_setting")),
        )

    async def _async_update_data(self) -> OutfitReport:
        cfg = self.config
        source_id = cfg[CONF_WEATHER_SOURCE]
        if source_id is None:
            raise UpdateFailed("No Met.no weather entity found (install the Met.no integration)")
        source = self.hass.states.get(source_id)
        if source is None or source.state in _BAD:
            raise UpdateFailed(f"Weather source {source_id} is unavailable")

        now = datetime.now(timezone.utc)
        current = point_from_state(source.state, source.attributes, now)

        raw = await self._fetch_forecast(source_id, source)
        if raw:
            self._last_forecast = raw
        elif self._last_forecast:
            raw = self._last_forecast  # keep last good forecast; stale steps fall outside the time tolerance
        # Forecast not ready yet (typical right after a restart): retry quickly, not in 15 minutes.
        self.update_interval = UPDATE_INTERVAL if raw else RETRY_INTERVAL

        units = WeatherUnits.from_attributes(source.attributes)
        forecast = [point_from_forecast_item(item, units) for item in raw]
        # v1: feels-like is always the Steadman calculation, never a service-provided value.
        current = replace(current, apparent_c=None)
        forecast = [replace(p, apparent_c=None) for p in forecast]

        unit = self.unit
        language = cfg[CONF_LANGUAGE]
        fields = detect_fields(source.attributes, raw)
        return build_report(
            now=now, current=current, current_feels_provided=None, forecast=forecast,
            sun=self._sun_info(), thresholds=thresholds_for(cfg, unit), language=language,
            fields=fields, unit=unit, use_provided=False,
        )
