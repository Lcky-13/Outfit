"""Outfit — smart weather clothing advisor."""
from __future__ import annotations

from pathlib import Path

from homeassistant.components.http import StaticPathConfig
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers.event import async_track_state_change_event

from .const import CONF_FEELS_SOURCE, CONF_WEATHER_SOURCE, DOMAIN, SCENES_URL
from .coordinator import OutfitCoordinator, effective_config

PLATFORMS = ["sensor"]


async def async_setup(hass: HomeAssistant, config: dict) -> bool:
    """Serve the SVG scenes at /outfit/scenes/<file>.svg (used by the Outfit card)."""
    scenes_dir = Path(__file__).parent / "scenes"
    if scenes_dir.is_dir():
        await hass.http.async_register_static_paths(
            [StaticPathConfig(SCENES_URL, str(scenes_dir), cache_headers=True)]
        )
    return True


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    coordinator = OutfitCoordinator(hass, entry)
    await coordinator.async_config_entry_first_refresh()
    hass.data.setdefault(DOMAIN, {})[entry.entry_id] = coordinator

    cfg = effective_config(entry)

    @callback
    def _source_changed(_event) -> None:
        hass.async_create_task(coordinator.async_request_refresh())

    entry.async_on_unload(
        async_track_state_change_event(
            hass,
            {cfg[CONF_WEATHER_SOURCE], cfg[CONF_FEELS_SOURCE]},
            _source_changed,
        )
    )
    entry.async_on_unload(entry.add_update_listener(_reload_on_update))
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    return True


async def _reload_on_update(hass: HomeAssistant, entry: ConfigEntry) -> None:
    """Options changed (sources / thresholds): reload the entry, no HA restart needed."""
    await hass.config_entries.async_reload(entry.entry_id)


async def async_unload_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    if unloaded := await hass.config_entries.async_unload_platforms(entry, PLATFORMS):
        hass.data[DOMAIN].pop(entry.entry_id, None)
    return unloaded
