"""Config flow + options flow (Met.no source, language, thresholds)."""
from __future__ import annotations

from typing import Any

import voluptuous as vol

from homeassistant.components.weather import WeatherEntityFeature
from homeassistant.config_entries import ConfigEntry, ConfigFlow, ConfigFlowResult, OptionsFlow
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers import selector

from .const import (
    CONF_COLD_MIN, CONF_COOL_MIN, CONF_FROST_MAX, CONF_HOT_MIN, CONF_LANGUAGE, CONF_THRESHOLD_UNIT,
    CONF_WARM_MIN, CONF_WEATHER_SOURCE, DOMAIN, LANGUAGES,
)
from .coordinator import default_language, effective_config, thresholds_for, user_unit
from .engine import Thresholds

_BAD = ("unavailable", "unknown")
_THRESHOLD_KEYS = (CONF_HOT_MIN, CONF_WARM_MIN, CONF_COOL_MIN, CONF_COLD_MIN, CONF_FROST_MAX)


def _num(unit: str) -> selector.NumberSelector:
    return selector.NumberSelector(
        selector.NumberSelectorConfig(
            min=-100, max=140, step=1, mode=selector.NumberSelectorMode.BOX, unit_of_measurement=unit
        )
    )


def _schema(d: dict[str, Any], unit: str) -> vol.Schema:
    source_default = d.get(CONF_WEATHER_SOURCE, vol.UNDEFINED)
    return vol.Schema(
        {
            vol.Required(CONF_WEATHER_SOURCE, default=source_default): selector.EntitySelector(
                selector.EntitySelectorConfig(domain="weather", integration="met")
            ),
            vol.Required(CONF_LANGUAGE, default=d[CONF_LANGUAGE]): selector.SelectSelector(
                selector.SelectSelectorConfig(
                    options=list(LANGUAGES), translation_key="language",
                    mode=selector.SelectSelectorMode.DROPDOWN,
                )
            ),
            **{vol.Required(k, default=d[k]): _num(unit) for k in _THRESHOLD_KEYS},
        }
    )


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
    out = dict(user_input)
    for k in _THRESHOLD_KEYS:
        out[k] = int(out[k])
    out[CONF_THRESHOLD_UNIT] = unit  # thresholds are stored together with their unit
    return out


class OutfitConfigFlow(ConfigFlow, domain=DOMAIN):
    VERSION = 1

    async def async_step_user(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        await self.async_set_unique_id(DOMAIN)
        self._abort_if_unique_id_configured()
        unit = user_unit(self.hass)
        errors: dict[str, str] = {}
        defaults = {
            CONF_LANGUAGE: default_language(self.hass),
            **{k: v for k, v in zip(_THRESHOLD_KEYS, _default_values(unit))},
        }
        if user_input is not None:
            errors = _validate(self.hass, user_input)
            if not errors:
                return self.async_create_entry(title="Outfit", data=_clean(user_input, unit))
            defaults.update(user_input)
        return self.async_show_form(step_id="user", data_schema=_schema(defaults, unit), errors=errors)

    @staticmethod
    @callback
    def async_get_options_flow(config_entry: ConfigEntry) -> OptionsFlow:
        return OutfitOptionsFlow()


def _default_values(unit: str) -> tuple[int, ...]:
    from .engine import default_thresholds

    t = default_thresholds(unit)
    return (t.hot_min, t.warm_min, t.cool_min, t.cold_min, t.frost_max)


class OutfitOptionsFlow(OptionsFlow):
    async def async_step_init(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        unit = user_unit(self.hass)
        errors: dict[str, str] = {}
        current = effective_config(self.hass, self.config_entry)
        shown = thresholds_for(current, unit)  # shown in the CURRENT unit, converted if the unit changed
        current.update(zip(_THRESHOLD_KEYS, (shown.hot_min, shown.warm_min, shown.cool_min, shown.cold_min, shown.frost_max)))
        if user_input is not None:
            errors = _validate(self.hass, user_input)
            if not errors:
                return self.async_create_entry(title="", data=_clean(user_input, unit))
            current.update(user_input)
        return self.async_show_form(step_id="init", data_schema=_schema(current, unit), errors=errors)
