"""Data update coordinator: reads weather entities, runs the engine."""
from __future__ import annotations

import logging
from datetime import datetime, timezone
from typing import Any

from homeassistant.components.weather import WeatherEntityFeature
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant, State
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed

from .const import (
    CONF_COLD_MIN, CONF_COOL_MIN, CONF_FEELS_SOURCE, CONF_FORECAST_SOURCE, CONF_FROST_MAX,
    CONF_HOT_MIN, CONF_WARM_MIN, CONF_WEATHER_SOURCE, DEFAULTS, DOMAIN, FORECAST_FEELS,
    UPDATE_INTERVAL,
)
from .engine import OutfitReport, SunInfo, Thresholds, build_report, point_from_forecast_item, point_from_state
from .engine.providers import detect_fields
from .engine.weather import WeatherUnits, parse_time, to_celsius

_LOGGER = logging.getLogger(__name__)
_BAD = ("unavailable", "unknown", None)


def effective_config(entry: ConfigEntry) -> dict[str, Any]:
    return {**DEFAULTS, **entry.data, **entry.options}


class OutfitCoordinator(DataUpdateCoordinator[OutfitReport]):
    def __init__(self, hass: HomeAssistant, entry: ConfigEntry) -> None:
        super().__init__(hass, _LOGGER, name=DOMAIN, update_interval=UPDATE_INTERVAL, config_entry=entry)
        self.entry = entry

    @property
    def config(self) -> dict[str, Any]:
        return effective_config(self.entry)

    async def _fetch_forecast(self, entity_id: str, state: State) -> list[dict[str, Any]]:
        features = state.attributes.get("supported_features", 0)
        if not features & WeatherEntityFeature.FORECAST_HOURLY:
            _LOGGER.warning("%s does not provide an hourly forecast", entity_id)
            return []
        try:
            response = await self.hass.services.async_call(
                "weather", "get_forecasts", {"type": "hourly"},
                target={"entity_id": entity_id}, blocking=True, return_response=True,
            )
        except HomeAssistantError as err:
            _LOGGER.warning("Forecast request for %s failed: %s", entity_id, err)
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
        primary_id, feels_id = cfg[CONF_WEATHER_SOURCE], cfg[CONF_FEELS_SOURCE]
        primary = self.hass.states.get(primary_id)
        feels_state = self.hass.states.get(feels_id)
        if primary is None or primary.state in _BAD:
            raise UpdateFailed(f"Weather source {primary_id} is unavailable")

        now = datetime.now(timezone.utc)
        current = point_from_state(primary.state, primary.attributes, now)

        feels_provided = None
        if feels_state is not None and feels_state.state not in _BAD:
            feels_provided = to_celsius(
                feels_state.attributes.get("apparent_temperature"),
                feels_state.attributes.get("temperature_unit"),
            )

        if cfg[CONF_FORECAST_SOURCE] == FORECAST_FEELS and feels_state and feels_state.state not in _BAD:
            fc_state, fc_id = feels_state, feels_id
        else:
            fc_state, fc_id = primary, primary_id
        raw_forecast = await self._fetch_forecast(fc_id, fc_state)
        units = WeatherUnits.from_attributes(fc_state.attributes)
        forecast = [point_from_forecast_item(item, units) for item in raw_forecast]

        language = "ru" if str(self.hass.config.language).startswith("ru") else "en"
        thresholds = Thresholds(
            int(cfg[CONF_HOT_MIN]), int(cfg[CONF_WARM_MIN]), int(cfg[CONF_COOL_MIN]),
            int(cfg[CONF_COLD_MIN]), int(cfg[CONF_FROST_MAX]),
        )
        fields = detect_fields(primary.attributes, raw_forecast)
        fields["feels_source_available"] = feels_provided is not None
        return build_report(
            now=now, current=current, current_feels_provided=feels_provided, forecast=forecast,
            sun=self._sun_info(), thresholds=thresholds, language=language, fields=fields,
        )
