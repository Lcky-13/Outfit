"""Forecast-offset selector (now / +2 / +4 / +6 / +8 h) used by the Outfit card."""
from __future__ import annotations

from homeassistant.components.select import SelectEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers import entity_registry as er
from homeassistant.helpers.device_registry import DeviceEntryType, DeviceInfo
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.restore_state import RestoreEntity

from .const import DOMAIN

OFFSET_OPTIONS = ["now", "2h", "4h", "6h", "8h"]  # same keys as the `forecast` attribute
OFFSET_UNIQUE_SUFFIX = "offset"


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry, async_add_entities: AddEntitiesCallback) -> None:
    # Fixed, language-independent id: select.outfit_offset
    er.async_get(hass).async_get_or_create(
        "select", DOMAIN, f"{entry.entry_id}_{OFFSET_UNIQUE_SUFFIX}", config_entry=entry, suggested_object_id="outfit_offset"
    )
    async_add_entities([OutfitOffsetSelect(entry)])


class OutfitOffsetSelect(SelectEntity, RestoreEntity):
    _attr_has_entity_name = True
    _attr_translation_key = "offset"
    _attr_icon = "mdi:clock-outline"
    _attr_options = OFFSET_OPTIONS
    _attr_current_option = "now"
    _attr_should_poll = False

    def __init__(self, entry: ConfigEntry) -> None:
        self._attr_unique_id = f"{entry.entry_id}_{OFFSET_UNIQUE_SUFFIX}"
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, entry.entry_id)}, name="Outfit", manufacturer="Outfit",
            entry_type=DeviceEntryType.SERVICE,
        )

    async def async_added_to_hass(self) -> None:
        await super().async_added_to_hass()
        last = await self.async_get_last_state()
        if last is not None and last.state in OFFSET_OPTIONS:
            self._attr_current_option = last.state  # keep the choice across restarts

    async def async_select_option(self, option: str) -> None:
        self._attr_current_option = option
        self.async_write_ha_state()
