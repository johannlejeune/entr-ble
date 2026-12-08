from typing import override

from homeassistant.components import bluetooth
from homeassistant.components.sensor import (
    RestoreSensor,
    SensorDeviceClass,
    SensorEntity,
)
from homeassistant.const import (
    PERCENTAGE,
    SIGNAL_STRENGTH_DECIBELS_MILLIWATT,
    EntityCategory,
)

from entr_ble.const import VOLUME_NAMES

from .entity import EntrEntity


class EntrStatusSensor(EntrEntity, RestoreSensor):  # pyright: ignore[reportIncompatibleVariableOverride]
    def __init__(self, entry, key, field, valid, device_class, **attributes):
        super().__init__(entry, key)
        self._field = field
        self._valid = valid
        self._attr_translation_key = key
        self._attr_device_class = device_class
        for name, value in attributes.items():
            setattr(self, f"_attr_{name}", value)
        self._attr_native_value = None

    @override
    async def _async_restore(self):
        restored = await self.async_get_last_sensor_data()
        if restored is not None and self._valid(restored.native_value):
            self._attr_native_value = restored.native_value

    @override
    def _set_state(self):
        if self._device.status is not None:
            value = self._device.status.get(self._field)
            if self._valid(value):
                self._attr_native_value = value


class EntrSignalStrength(EntrEntity, SensorEntity):  # pyright: ignore[reportIncompatibleVariableOverride]
    _attr_should_poll = True
    _attr_translation_key = "rssi"
    _attr_device_class = SensorDeviceClass.SIGNAL_STRENGTH
    _attr_native_unit_of_measurement = SIGNAL_STRENGTH_DECIBELS_MILLIWATT
    _attr_entity_category = EntityCategory.DIAGNOSTIC
    _attr_entity_registry_enabled_default = False

    def __init__(self, entry):
        super().__init__(entry, "rssi")

    @override
    def _set_state(self):
        info = bluetooth.async_last_service_info(self.hass, self._device.address)
        self._attr_native_value = info.rssi if info is not None else None

    async def async_update(self):
        self._refresh_attributes()


def _is_battery(value):
    return isinstance(value, int)


def _is_volume(value):
    return value in VOLUME_NAMES.values()


async def async_setup_entry(_hass, entry, async_add_entities):
    async_add_entities(
        [
            EntrStatusSensor(
                entry,
                "battery",
                "battery_percentage",
                _is_battery,
                SensorDeviceClass.BATTERY,
                native_unit_of_measurement=PERCENTAGE,
            ),
            EntrStatusSensor(
                entry,
                "volume",
                "volume",
                _is_volume,
                SensorDeviceClass.ENUM,
                options=list(VOLUME_NAMES.values()),
                entity_category=EntityCategory.DIAGNOSTIC,
            ),
            EntrSignalStrength(entry),
        ]
    )
