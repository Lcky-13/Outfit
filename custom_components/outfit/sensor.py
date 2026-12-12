"""Outfit sensors (16): current, +2/+4/+6 h forecast, diagnostics."""
from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from typing import Any

from homeassistant.components.sensor import (
    SensorDeviceClass, SensorEntity, SensorEntityDescription, SensorStateClass,
)
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import EntityCategory, UnitOfTemperature
from homeassistant.core import HomeAssistant
from homeassistant.helpers.device_registry import DeviceEntryType, DeviceInfo
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from homeassistant.helpers import entity_registry as er

from .const import CONF_LANGUAGE, CONF_WEATHER_SOURCE, DOMAIN, SCENES_URL
from .coordinator import OutfitCoordinator
from .engine import Category, FeelsMethod, OutfitReport, OutfitSlot
from .engine.clothing import CLOTHING_KEYS

CATEGORY_OPTIONS = [str(c) for c in Category]
SKY_OPTIONS = ["sun", "cloudy", "rain", "snow"]
METHOD_OPTIONS = [str(m) for m in FeelsMethod]
AVAILABILITY_OPTIONS = ["complete", "partial", "unavailable"]


@dataclass(frozen=True, kw_only=True)
class OutfitSensorDescription(SensorEntityDescription):
    value_fn: Callable[[OutfitReport, dict[str, Any]], Any]
    user_unit: bool = False  # native unit follows the user's HA temperature unit
    attrs_fn: Callable[[OutfitReport, dict[str, Any]], dict[str, Any]] | None = None


_CORE_FIELDS = ("current_temperature", "current_humidity", "current_wind_speed",
                "forecast_available", "forecast_temperature")


def _availability(report: OutfitReport, _cfg: dict[str, Any]) -> str:
    core = [report.fields.get(k, False) for k in _CORE_FIELDS]
    return "complete" if all(core) else "partial" if any(core) else "unavailable"


def _slot(report: OutfitReport, key: str) -> OutfitSlot:
    return report.slots[key]


def _slot_attrs(slot: OutfitSlot) -> dict[str, Any]:
    scene_url = f"{SCENES_URL}/{slot.scene_file}" if slot.scene_file else None
    return {
        "unit": slot.unit,
        "category": str(slot.category) if slot.category else None,
        "condition": slot.sky,
        "scene": slot.scene_id,
        "scene_file": slot.scene_file,
        "scene_url": scene_url,
        "accessories": list(slot.accessories),
        "forecast_time": slot.point_time.isoformat() if slot.point_time else None,
    }


def _temp_desc(key: str, slot_key: str, translation_key: str, attr: str) -> OutfitSensorDescription:
    return OutfitSensorDescription(
        key=key,
        translation_key=translation_key,
        device_class=SensorDeviceClass.TEMPERATURE,
        native_unit_of_measurement=UnitOfTemperature.CELSIUS,
        state_class=SensorStateClass.MEASUREMENT,
        suggested_display_precision=0,
        user_unit=(attr == "feels"),
        value_fn=lambda r, _c, s=slot_key, a=attr: getattr(_slot(r, s), a),
        attrs_fn=(lambda r, _c, s=slot_key: _slot_attrs(_slot(r, s))) if attr == "feels" else None,
    )


def _build_descriptions() -> list[OutfitSensorDescription]:
    now = "now"
    descs: list[OutfitSensorDescription] = [
        OutfitSensorDescription(
            key="recommendation", translation_key="recommendation",
            device_class=SensorDeviceClass.ENUM, options=list(CLOTHING_KEYS),
            value_fn=lambda r, c: _slot(r, now).clothing,
            attrs_fn=lambda r, c: {
                "advice": _slot(r, now).advice,
                "day_advice": r.day_advice,
                "body": _slot(r, now).body,
                "shoes": _slot(r, now).shoes,
                "feels": _slot(r, now).feels,
                "category": str(_slot(r, now).category) if _slot(r, now).category else None,
                "scene": _slot(r, now).scene_id,
                "scene_url": f"{SCENES_URL}/{_slot(r, now).scene_file}" if _slot(r, now).scene_file else None,
                "acc": list(_slot(r, now).accessories),
                "ice": _slot(r, now).ice,
                "windy": _slot(r, now).windy,
                "forecast": {k: s.as_dict() for k, s in r.slots.items()},
            },
        ),
        _temp_desc("temperature", now, "temperature", "temperature_c"),
        _temp_desc("feels_like", now, "feels_like", "feels"),
        OutfitSensorDescription(
            key="category", translation_key="category", device_class=SensorDeviceClass.ENUM,
            options=CATEGORY_OPTIONS,
            value_fn=lambda r, c: str(_slot(r, now).category) if _slot(r, now).category else None,
        ),
        OutfitSensorDescription(
            key="condition", translation_key="condition", device_class=SensorDeviceClass.ENUM,
            options=SKY_OPTIONS, value_fn=lambda r, c: _slot(r, now).sky,
            attrs_fn=lambda r, c: {"raw_condition": _slot(r, now).raw_condition,
                                   "wind_level": _slot(r, now).wind_level},
        ),
        OutfitSensorDescription(
            key="scene", translation_key="scene", value_fn=lambda r, c: _slot(r, now).scene_id,
            attrs_fn=lambda r, c: {"file": _slot(r, now).scene_file,
                                   "url": f"{SCENES_URL}/{_slot(r, now).scene_file}" if _slot(r, now).scene_file else None,
                                   "fallback_used": _slot(r, now).scene_fallback},
        ),
        OutfitSensorDescription(
            key="accessories", translation_key="accessories",
            value_fn=lambda r, c: (", ".join(_slot(r, now).accessories) or "none") if _slot(r, now).available else None,
            attrs_fn=lambda r, c: {"items": list(_slot(r, now).accessories)},
        ),
    ]
    for key in ("2h", "4h", "6h", "8h"):
        descs.append(_temp_desc(f"feels_{key}", key, f"feels_{key}", "feels"))
        descs.append(OutfitSensorDescription(
            key=f"category_{key}", translation_key=f"category_{key}", device_class=SensorDeviceClass.ENUM,
            options=CATEGORY_OPTIONS,
            value_fn=lambda r, c, k=key: str(_slot(r, k).category) if _slot(r, k).category else None,
            attrs_fn=lambda r, c, k=key: _slot_attrs(_slot(r, k)),
        ))
    diag = EntityCategory.DIAGNOSTIC
    descs += [
        OutfitSensorDescription(
            key="sources", translation_key="sources", entity_category=diag,
            value_fn=lambda r, c: c[CONF_WEATHER_SOURCE],
            attrs_fn=lambda r, c: {"weather_source": c[CONF_WEATHER_SOURCE], "language": c[CONF_LANGUAGE],
                                   "unit": _slot(r, now).unit},
        ),
        OutfitSensorDescription(
            key="feels_method", translation_key="feels_method", entity_category=diag,
            device_class=SensorDeviceClass.ENUM, options=METHOD_OPTIONS,
            value_fn=lambda r, c: str(_slot(r, now).feels_method),
            attrs_fn=lambda r, c: {k: str(s.feels_method) for k, s in r.slots.items()},
        ),
        OutfitSensorDescription(
            key="data_availability", translation_key="data_availability", entity_category=diag,
            device_class=SensorDeviceClass.ENUM, options=AVAILABILITY_OPTIONS,
            value_fn=_availability,
            attrs_fn=lambda r, c: dict(r.fields),
        ),
    ]
    return descs


DESCRIPTIONS = _build_descriptions()


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry, async_add_entities: AddEntitiesCallback) -> None:
    coordinator: OutfitCoordinator = hass.data[DOMAIN][entry.entry_id]
    # Register entities with a fixed, language-independent object id BEFORE they are added,
    # so ids never depend on the HA server language (sensor.outfit_recommendation, ...).
    registry = er.async_get(hass)
    for d in DESCRIPTIONS:
        registry.async_get_or_create(
            "sensor", DOMAIN, f"{entry.entry_id}_{d.key}",
            config_entry=entry, suggested_object_id=f"outfit_{d.key}",
        )
    async_add_entities(OutfitSensor(coordinator, d) for d in DESCRIPTIONS)


class OutfitSensor(CoordinatorEntity[OutfitCoordinator], SensorEntity):
    entity_description: OutfitSensorDescription
    _attr_has_entity_name = True

    def __init__(self, coordinator: OutfitCoordinator, description: OutfitSensorDescription) -> None:
        super().__init__(coordinator)
        self.entity_description = description
        entry = coordinator.entry
        self._attr_unique_id = f"{entry.entry_id}_{description.key}"
        # Stable, language-independent entity_id (sensor.outfit_recommendation, ...)
        self.entity_id = f"sensor.outfit_{description.key}"
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, entry.entry_id)}, name="Outfit", manufacturer="Outfit",
            entry_type=DeviceEntryType.SERVICE,
        )

    @property
    def native_unit_of_measurement(self) -> str | None:
        if self.entity_description.user_unit:
            return self.coordinator.unit
        return super().native_unit_of_measurement

    @property
    def native_value(self) -> Any:
        return self.entity_description.value_fn(self.coordinator.data, self.coordinator.config)

    @property
    def extra_state_attributes(self) -> dict[str, Any] | None:
        fn = self.entity_description.attrs_fn
        return fn(self.coordinator.data, self.coordinator.config) if fn else None
