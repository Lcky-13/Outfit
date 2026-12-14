"""Config flow + options flow: Met.no weather entity and the six temperature thresholds.

The language is not a setting: texts follow the Home Assistant language.
"""
from __future__ import annotations

from typing import Any

import voluptuous as vol

from homeassistant.components.weather import WeatherEntityFeature
from homeassistant.config_entries import ConfigEntry, ConfigFlow, ConfigFlowResult, OptionsFlow
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers import selector

from .const import (
    CONF_COLD_MIN, CONF_COOL_MIN, CONF_FROST_MAX, CONF_HOT_MIN, CONF_THRESHOLD_UNIT,
    CONF_WARM_MIN, CONF_WEATHER_SOURCE, DOMAIN,
)
from .coordinator import effective_config, resolve_source, thresholds_for, user_unit
from .engine import Thresholds, default_thresholds

_BAD = ("unavailable", "unknown")
_THRESHOLD_KEYS = (CONF_HOT_MIN, CONF_WARM_MIN, CONF_COOL_MIN, CONF_COLD_MIN, CONF_FROST_MAX)


def _num(unit: str) -> selector.NumberSelector:
    return selector.NumberSelector(
        selector.NumberSelectorConfig(
            min=-100, max=140, step=1, mode=selector.NumberSelectorMode.BOX, unit_of_measurement=unit
        )
    )


def _schema(values: dict[str, Any], unit: str) -> vol.Schema:
    return vol.Schema(
        {
            # v1: Met.no entities only; the auto-detected one is pre-selected.
            vol.Required(CONF_WEATHER_SOURCE, default=values[CONF_WEATHER_SOURCE]): selector.EntitySelector(
                selector.EntitySelectorConfig(domain="weather", integration="met")
            ),
            **{vol.Required(k, default=values[k]): _num(unit) for k in _THRESHOLD_KEYS},
        }
    )


def _defaults(unit: str) -> dict[str, int]:
    t = default_thresholds(unit)
    return dict(zip(_THRESHOLD_KEYS, (t.hot_min, t.warm_min, t.cool_min, t.cold_min, t.frost_max)))


def _validate(hass: HomeAssistant, user_input: dict[str, Any]) -> dict[str, str]:
    errors: dict[str, str] = {}
    state = hass.states.get(user_input[CONF_WEATHER_SOURCE])
    if state is None or state.state in _BAD:
        errors[CONF_WEATHER_SOURCE] = "entity_unavailable"
    elif not state.attributes.get("supported_features", 0) & WeatherEntityFeature.FORECAST_HOURLY:
        errors[CONF_WEATHER_SOURCE] = "no_hourly_forecast"
    if not Thresholds(*(int(user_input[k]) for k in _THRESHOLD_KEYS)).is_valid():
        errors["base"] = "thresholds_invalid"
    return errors


def _clean(user_input: dict[str, Any], unit: str) -> dict[str, Any]:
    out: dict[str, Any] = {CONF_WEATHER_SOURCE: user_input[CONF_WEATHER_SOURCE]}
    out.update({k: int(user_input[k]) for k in _THRESHOLD_KEYS})
    out[CONF_THRESHOLD_UNIT] = unit  # thresholds are stored together with their unit
    return out


class OutfitConfigFlow(ConfigFlow, domain=DOMAIN):
    VERSION = 1

    async def async_step_user(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        await self.async_set_unique_id(DOMAIN)
        self._abort_if_unique_id_configured()

        source = resolve_source(self.hass)
        if source is None:
            return self.async_abort(reason="no_met_source")

        unit = user_unit(self.hass)
        values: dict[str, Any] = {CONF_WEATHER_SOURCE: source, **_defaults(unit)}
        errors: dict[str, str] = {}
        if user_input is not None:
            errors = _validate(self.hass, user_input)
            if not errors:
                return self.async_create_entry(title="Outfit", data=_clean(user_input, unit))
            values.update({CONF_WEATHER_SOURCE: user_input[CONF_WEATHER_SOURCE],
                           **{k: int(user_input[k]) for k in _THRESHOLD_KEYS}})
        return self.async_show_form(step_id="user", data_schema=_schema(values, unit), errors=errors)

    @staticmethod
    @callback
    def async_get_options_flow(config_entry: ConfigEntry) -> OptionsFlow:
        return OutfitOptionsFlow()


class OutfitOptionsFlow(OptionsFlow):
    async def async_step_init(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        unit = user_unit(self.hass)
        cfg = effective_config(self.hass, self.config_entry)
        shown = thresholds_for(cfg, unit)  # in the CURRENT unit (converted if the unit system changed)
        values: dict[str, Any] = {
            CONF_WEATHER_SOURCE: cfg[CONF_WEATHER_SOURCE] or "",
            **dict(zip(_THRESHOLD_KEYS, (shown.hot_min, shown.warm_min, shown.cool_min, shown.cold_min, shown.frost_max))),
        }
        errors: dict[str, str] = {}
        if user_input is not None:
            errors = _validate(self.hass, user_input)
            if not errors:
                return self.async_create_entry(title="", data=_clean(user_input, unit))
            values.update({CONF_WEATHER_SOURCE: user_input[CONF_WEATHER_SOURCE],
                           **{k: int(user_input[k]) for k in _THRESHOLD_KEYS}})
        return self.async_show_form(step_id="init", data_schema=_schema(values, unit), errors=errors)
