"""Data update coordinator: reads the weather entities, runs the engine."""
from __future__ import annotations

import logging
from dataclasses import replace
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from homeassistant.components.weather import WeatherEntityFeature
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant, State
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers import entity_registry as er
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed

from .const import (
    CONF_CHARACTER, CONF_COLD_MIN, CONF_COOL_MIN, CONF_FEELS_SOURCE, CUSTOM_SCENES_DIR, LANGUAGES, CONF_FROST_MAX, CONF_HOT_MIN, CONF_LANGUAGE,
    CONF_THRESHOLD_UNIT, CONF_WARM_MIN, CONF_WEATHER_SOURCE, DOMAIN, RETRY_INTERVAL, UPDATE_INTERVAL,
)
from .engine import (
    CHARACTERS, DEFAULT_CHARACTER, OutfitReport, SunInfo, Thresholds, apply_feels_source, build_report,
    fill_current, resolve_scene_url, convert_thresholds, default_thresholds,
    point_from_forecast_item, point_from_state,
)
from .engine.providers import SUPPORTED_PLATFORMS, WeatherCandidate, choose_source, detect_fields
from .engine.weather import WeatherUnits, parse_time

_LOGGER = logging.getLogger(__name__)
_BAD = ("unavailable", "unknown", None)
_SCENES_DIR = Path(__file__).parent / "scenes"


def default_language(hass: HomeAssistant) -> str:
    language = str(hass.config.language).split("-")[0].lower()
    return language if language in LANGUAGES else "en"


def user_unit(hass: HomeAssistant) -> str:
    return str(hass.config.units.temperature_unit)


def resolve_source(hass: HomeAssistant, legacy: str | None = None) -> str | None:
    """Find a supported weather entity automatically (Met.no first)."""
    candidates = [
        WeatherCandidate(e.entity_id, e.unique_id, e.disabled_by is None, e.platform)
        for e in er.async_get(hass).entities.values()
        if e.domain == "weather" and e.platform in SUPPORTED_PLATFORMS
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
    # an auto-detected entity.
    stored = cfg.get(CONF_WEATHER_SOURCE)
    exists = bool(stored) and (hass.states.get(stored) is not None or er.async_get(hass).async_get(stored) is not None)
    cfg[CONF_WEATHER_SOURCE] = stored if exists else resolve_source(hass, stored)
    # Feels-like source: the user's choice, else the same entity as the forecast.
    feels = cfg.get(CONF_FEELS_SOURCE)
    if not feels or (hass.states.get(feels) is None and er.async_get(hass).async_get(feels) is None):
        cfg[CONF_FEELS_SOURCE] = cfg[CONF_WEATHER_SOURCE]
    if cfg.get(CONF_CHARACTER) not in CHARACTERS:
        cfg[CONF_CHARACTER] = DEFAULT_CHARACTER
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
        self._last_forecast: dict[str, list[dict[str, Any]]] = {}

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

    async def _read_source(self, entity_id: str, now: datetime):
        """(state, current point, forecast points, raw forecast) of one weather entity, or None."""
        state = self.hass.states.get(entity_id)
        if state is None or state.state in _BAD:
            return None
        raw = await self._fetch_forecast(entity_id, state)
        if raw:
            self._last_forecast[entity_id] = raw
        else:
            # keep the last good forecast; stale steps fall outside the time tolerance
            raw = self._last_forecast.get(entity_id, [])
        units = WeatherUnits.from_attributes(state.attributes)
        current = point_from_state(state.state, state.attributes, now)
        return state, current, [point_from_forecast_item(item, units) for item in raw], raw

    def _scene_urls(self, files: set[str], character: str) -> dict[str, str]:
        custom = Path(self.hass.config.path(*CUSTOM_SCENES_DIR))
        return {f: resolve_scene_url(f, character, _SCENES_DIR, custom) for f in files}

    async def _async_update_data(self) -> OutfitReport:
        cfg = self.config
        source_id = cfg[CONF_WEATHER_SOURCE]
        if source_id is None:
            raise UpdateFailed("No supported weather entity found (Met.no, Open-Meteo or OpenWeatherMap)")

        now = datetime.now(timezone.utc)
        data = await self._read_source(source_id, now)
        if data is None:
            raise UpdateFailed(f"Weather source {source_id} is unavailable")
        source, current, forecast, raw = data

        feels_id = cfg[CONF_FEELS_SOURCE]
        feels = data if feels_id == source_id else await self._read_source(feels_id, now)
        # Forecast not ready yet (typical right after a restart): retry quickly, not in 15 minutes.
        self.update_interval = UPDATE_INTERVAL if raw and feels and feels[3] else RETRY_INTERVAL

        current = fill_current(current, forecast, now)
        current, forecast = apply_feels_source(
            current, forecast, feels[1] if feels else None, feels[2] if feels else [], now
        )

        unit = self.unit
        report = build_report(
            now=now, current=current, current_feels_provided=None, forecast=forecast,
            sun=self._sun_info(), thresholds=thresholds_for(cfg, unit), language=cfg[CONF_LANGUAGE],
            fields=detect_fields(source.attributes, raw), unit=unit,
        )
        files = {s.scene_file for s in report.slots.values() if s.scene_file}
        urls = await self.hass.async_add_executor_job(self._scene_urls, files, cfg[CONF_CHARACTER])
        slots = {k: replace(s, scene_url=urls.get(s.scene_file)) for k, s in report.slots.items()}
        return replace(report, slots=slots)
