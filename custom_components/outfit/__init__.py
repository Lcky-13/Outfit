"""Outfit — smart weather clothing advisor."""
from __future__ import annotations

from pathlib import Path

from homeassistant.components.http import StaticPathConfig
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers import entity_registry as er
from homeassistant.helpers.event import async_track_state_change_event

from .const import CONF_IDS_NORMALIZED, CONF_WEATHER_SOURCE, DOMAIN, SCENES_URL, entity_id_for
from .coordinator import OutfitCoordinator, effective_config

PLATFORMS = ["sensor", "select"]
_SKIP_RELOAD = "_skip_reload"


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
    domain_data = hass.data.setdefault(DOMAIN, {})
    domain_data[entry.entry_id] = coordinator

    cfg = effective_config(hass, entry)

    @callback
    def _source_changed(_event) -> None:
        hass.async_create_task(coordinator.async_request_refresh())

    entry.async_on_unload(
        async_track_state_change_event(hass, [cfg[CONF_WEATHER_SOURCE]], _source_changed)
    )
    entry.async_on_unload(entry.add_update_listener(_reload_on_update))
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    _normalize_entity_ids_once(hass, entry)
    return True


def _normalize_entity_ids_once(hass: HomeAssistant, entry: ConfigEntry) -> None:
    """One-time: give entities created by older versions their stable ids (sensor.outfit_<key>).

    Runs once per config entry (flag in entry data), so a later manual rename by the
    user is never overwritten.
    """
    if entry.data.get(CONF_IDS_NORMALIZED):
        return
    from .sensor import DESCRIPTIONS

    registry = er.async_get(hass)
    for description in DESCRIPTIONS:
        current = registry.async_get_entity_id("sensor", DOMAIN, f"{entry.entry_id}_{description.key}")
        wanted = entity_id_for(description.key)
        if current and current != wanted and registry.async_get(wanted) is None:
            registry.async_update_entity(current, new_entity_id=wanted)
    hass.data[DOMAIN].setdefault(_SKIP_RELOAD, set()).add(entry.entry_id)
    hass.config_entries.async_update_entry(entry, data={**entry.data, CONF_IDS_NORMALIZED: True})


async def _reload_on_update(hass: HomeAssistant, entry: ConfigEntry) -> None:
    """Options changed (source / language / thresholds): reload, no HA restart needed."""
    skip = hass.data.get(DOMAIN, {}).get(_SKIP_RELOAD, set())
    if entry.entry_id in skip:
        skip.discard(entry.entry_id)  # our own flag update, nothing to reload
        return
    await hass.config_entries.async_reload(entry.entry_id)


async def async_unload_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    if unloaded := await hass.config_entries.async_unload_platforms(entry, PLATFORMS):
        hass.data[DOMAIN].pop(entry.entry_id, None)
    return unloaded
