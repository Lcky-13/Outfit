"""Config flow + options flow (sources, thresholds)."""
from __future__ import annotations

from typing import Any

import voluptuous as vol

from homeassistant.components.weather import WeatherEntityFeature
from homeassistant.config_entries import ConfigEntry, ConfigFlow, ConfigFlowResult, OptionsFlow
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers import selector

from .const import (
    CONF_COLD_MIN, CONF_COOL_MIN, CONF_FEELS_SOURCE, CONF_FORECAST_SOURCE, CONF_FROST_MAX,
    CONF_HOT_MIN, CONF_WARM_MIN, CONF_WEATHER_SOURCE, DEFAULTS, DOMAIN, FORECAST_FEELS,
    FORECAST_PRIMARY,
)
from .engine import Thresholds

_BAD = ("unavailable", "unknown")


def _num() -> selector.NumberSelector:
    return selector.NumberSelector(
        selector.NumberSelectorConfig(min=-60, max=60, step=1, mode=selector.NumberSelectorMode.BOX,
                                      unit_of_measurement="°C")
    )


def _schema(d: dict[str, Any]) -> vol.Schema:
    weather = selector.EntitySelector(selector.EntitySelectorConfig(domain="weather"))
    return vol.Schema(
        {
            vol.Required(CONF_WEATHER_SOURCE, default=d.get(CONF_WEATHER_SOURCE, vol.UNDEFINED)): weather,
            vol.Required(CONF_FEELS_SOURCE, default=d.get(CONF_FEELS_SOURCE, vol.UNDEFINED)): weather,
            vol.Required(CONF_FORECAST_SOURCE, default=d[CONF_FORECAST_SOURCE]): selector.SelectSelector(
                selector.SelectSelectorConfig(
                    options=[FORECAST_PRIMARY, FORECAST_FEELS],
                    translation_key="forecast_source",
                    mode=selector.SelectSelectorMode.DROPDOWN,
                )
            ),
            vol.Required(CONF_HOT_MIN, default=d[CONF_HOT_MIN]): _num(),
            vol.Required(CONF_WARM_MIN, default=d[CONF_WARM_MIN]): _num(),
            vol.Required(CONF_COOL_MIN, default=d[CONF_COOL_MIN]): _num(),
            vol.Required(CONF_COLD_MIN, default=d[CONF_COLD_MIN]): _num(),
            vol.Required(CONF_FROST_MAX, default=d[CONF_FROST_MAX]): _num(),
        }
    )


def _validate(hass: HomeAssistant, user_input: dict[str, Any]) -> dict[str, str]:
    errors: dict[str, str] = {}
    for key in (CONF_WEATHER_SOURCE, CONF_FEELS_SOURCE):
        state = hass.states.get(user_input[key])
        if state is None or state.state in _BAD:
            errors[key] = "entity_unavailable"
    fc_key = CONF_FEELS_SOURCE if user_input[CONF_FORECAST_SOURCE] == FORECAST_FEELS else CONF_WEATHER_SOURCE
    if fc_key not in errors:
        state = hass.states.get(user_input[fc_key])
        if not state.attributes.get("supported_features", 0) & WeatherEntityFeature.FORECAST_HOURLY:
            errors[fc_key] = "no_hourly_forecast"
    t = Thresholds(*(int(user_input[k]) for k in (CONF_HOT_MIN, CONF_WARM_MIN, CONF_COOL_MIN, CONF_COLD_MIN, CONF_FROST_MAX)))
    if not t.is_valid():
        errors["base"] = "thresholds_invalid"
    return errors


def _clean(user_input: dict[str, Any]) -> dict[str, Any]:
    out = dict(user_input)
    for k in (CONF_HOT_MIN, CONF_WARM_MIN, CONF_COOL_MIN, CONF_COLD_MIN, CONF_FROST_MAX):
        out[k] = int(out[k])
    return out


class OutfitConfigFlow(ConfigFlow, domain=DOMAIN):
    VERSION = 1

    async def async_step_user(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        await self.async_set_unique_id(DOMAIN)
        self._abort_if_unique_id_configured()
        errors: dict[str, str] = {}
        defaults = dict(DEFAULTS)
        if user_input is not None:
            errors = _validate(self.hass, user_input)
            if not errors:
                return self.async_create_entry(title="Outfit", data=_clean(user_input))
            defaults.update(user_input)
        return self.async_show_form(step_id="user", data_schema=_schema(defaults), errors=errors)

    @staticmethod
    @callback
    def async_get_options_flow(config_entry: ConfigEntry) -> OptionsFlow:
        return OutfitOptionsFlow()


class OutfitOptionsFlow(OptionsFlow):
    async def async_step_init(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        errors: dict[str, str] = {}
        current = {**DEFAULTS, **self.config_entry.data, **self.config_entry.options}
        if user_input is not None:
            errors = _validate(self.hass, user_input)
            if not errors:
                return self.async_create_entry(title="", data=_clean(user_input))
            current.update(user_input)
        return self.async_show_form(step_id="init", data_schema=_schema(current), errors=errors)
