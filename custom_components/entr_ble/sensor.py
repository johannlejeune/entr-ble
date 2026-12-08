from typing import override

from homeassistant.components.sensor import RestoreSensor, SensorDeviceClass
from homeassistant.const import PERCENTAGE, EntityCategory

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
        ]
    )
