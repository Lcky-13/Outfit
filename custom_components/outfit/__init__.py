"""Outfit — smart weather clothing advisor."""
from __future__ import annotations

from pathlib import Path

from homeassistant.components.http import StaticPathConfig
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers import entity_registry as er
from homeassistant.helpers.event import async_track_state_change_event

from .const import (
    CONF_IDS_HANDLED, CONF_IDS_NORMALIZED, CONF_WEATHER_SOURCE, DOMAIN, SCENES_URL, entity_id_for,
)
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

    if cfg[CONF_WEATHER_SOURCE]:
        entry.async_on_unload(
            async_track_state_change_event(hass, [cfg[CONF_WEATHER_SOURCE]], _source_changed)
        )
    entry.async_on_unload(entry.add_update_listener(_reload_on_update))
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    _normalize_entity_ids_once(hass, entry)
    return True


def _normalize_entity_ids_once(hass: HomeAssistant, entry: ConfigEntry) -> None:
    """Give every Outfit entity its stable id (sensor.outfit_<key>, select.outfit_offset) once.

    Per key, so entities added by a later version (e.g. the offset select) are fixed too,
    while a manual rename done after the first fix is never overwritten.
    """
    from .engine.ids import plan_id_fixes
    from .select import OFFSET_UNIQUE_SUFFIX
    from .sensor import DESCRIPTIONS

    registry = er.async_get(hass)
    layout = {d.key: ("sensor", f"{entry.entry_id}_{d.key}", entity_id_for(d.key)) for d in DESCRIPTIONS}
    layout["offset"] = ("select", f"{entry.entry_id}_{OFFSET_UNIQUE_SUFFIX}", "select.outfit_offset")

    handled = set(entry.data.get(CONF_IDS_HANDLED, []))
    if entry.data.get(CONF_IDS_NORMALIZED):  # older version already normalised all sensors
        handled |= {k for k, (domain, _u, _t) in layout.items() if domain == "sensor"}

    current = {k: registry.async_get_entity_id(domain, DOMAIN, uid) for k, (domain, uid, _t) in layout.items()}
    renames, done = plan_id_fixes(
        {k: t for k, (_d, _u, t) in layout.items()}, current, handled,
        lambda entity_id: registry.async_get(entity_id) is not None,
    )
    for old_id, new_id in renames:
        registry.async_update_entity(old_id, new_entity_id=new_id)
    if done - handled:
        hass.data[DOMAIN].setdefault(_SKIP_RELOAD, set()).add(entry.entry_id)
        hass.config_entries.async_update_entry(
            entry, data={**entry.data, CONF_IDS_HANDLED: sorted(handled | done)}
        )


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
