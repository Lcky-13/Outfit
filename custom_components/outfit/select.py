"""Forecast-offset selector (now / +2 / +4 / +6 / +8 h) used by the Outfit card.

The entity_id is ALWAYS `select.outfit_offset`. It must never be derived from the translated
entity name (which depends on the Home Assistant / user language), because the Lovelace card
refers to this exact id.
"""
from __future__ import annotations


from homeassistant.components.select import SelectEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers import entity_registry as er
from homeassistant.helpers.device_registry import DeviceEntryType, DeviceInfo
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.restore_state import ExtraStoredData, RestoredExtraData, RestoreEntity

from .const import DOMAIN

OFFSET_OPTIONS = ["now", "2h", "4h", "6h", "8h"]  # same keys as the `forecast` attribute
OFFSET_UNIQUE_SUFFIX = "offset"
TARGET_ENTITY_ID = "select.outfit_offset"
_ID_CHECKED = "id_checked"


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry, async_add_entities: AddEntitiesCallback) -> None:
    # Register with the fixed object id first, so the name-based id is never generated.
    er.async_get(hass).async_get_or_create(
        "select", DOMAIN, f"{entry.entry_id}_{OFFSET_UNIQUE_SUFFIX}",
        config_entry=entry, suggested_object_id="outfit_offset",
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
        # The id suggested by the integration is used on first registration, instead of an id
        # built from the translated name ("select.outfit_prognoz_na" etc.).
        self.entity_id = TARGET_ENTITY_ID

    @property
    def extra_restore_state_data(self) -> ExtraStoredData:
        # Persisted together with the state: "the entity_id check was already done once".
        return RestoredExtraData({_ID_CHECKED: True})

    async def async_added_to_hass(self) -> None:
        await super().async_added_to_hass()
        last = await self.async_get_last_state()
        if last is not None and last.state in OFFSET_OPTIONS:
            self._attr_current_option = last.state  # keep the choice across restarts

        extra = await self.async_get_last_extra_data()
        already_checked = bool(extra and extra.as_dict().get(_ID_CHECKED))
        if not already_checked and self.entity_id != TARGET_ENTITY_ID:
            # Created by an older version (or with a name-based id): fix it once.
            # After that check a later manual rename by the user is respected.
            self.hass.async_create_task(self._async_fix_entity_id())

    async def _async_fix_entity_id(self) -> None:
        registry = er.async_get(self.hass)
        if registry.async_get(TARGET_ENTITY_ID) is None and registry.async_get(self.entity_id) is not None:
            registry.async_update_entity(self.entity_id, new_entity_id=TARGET_ENTITY_ID)

    async def async_select_option(self, option: str) -> None:
        self._attr_current_option = option
        self.async_write_ha_state()
