from typing import override

from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.helpers.entity import Entity

from entr_ble.const import FIRMWARE_MODES

from .const import CONF_ADDRESS, CONF_DETAILS, CONF_LOCK_NAME, DOMAIN


def device_fields(entry):
    address = entry.data[CONF_ADDRESS]
    details = entry.data.get(CONF_DETAILS, {})
    lock_sn = details.get("lock_sn", {})
    firmware = details.get("device_info", {})
    fields = {
        "identifiers": {(DOMAIN, address)},
        "name": entry.data.get(CONF_LOCK_NAME) or "ENTR lock",
        "connections": {("bluetooth", address)},
        "manufacturer": "ASSA ABLOY",
        "model": FIRMWARE_MODES.get(lock_sn.get("firmware_mode"), "ENTR").replace(
            "_", " "
        ),
    }
    if "serial" in lock_sn:
        fields["serial_number"] = lock_sn["serial"]
    if "code_version" in firmware:
        fields["sw_version"] = firmware["code_version"]
        fields["hw_version"] = firmware["model"]
    return fields


class EntrEntity(Entity):
    """Shared wiring: device info, availability and device listener."""

    _attr_has_entity_name = True
    _attr_should_poll = False

    def __init__(self, entry, key):
        self._entry = entry
        self._device = entry.runtime_data
        self._attr_unique_id = f"{entry.data[CONF_ADDRESS]}_{key}"
        self._attr_device_info = DeviceInfo(**device_fields(entry))

    @override
    async def async_added_to_hass(self):
        await super().async_added_to_hass()
        await self._async_restore()
        self._refresh_attributes()
        self.async_on_remove(self._device.add_listener(self._update_state))

    async def _async_restore(self):
        """Restore the last known value before the first Bluetooth contact."""

    def _update_state(self):
        self._refresh_attributes()
        self.async_write_ha_state()

    def _refresh_attributes(self):
        self._attr_available = self._device.available
        self._set_state()

    def _set_state(self):
        """Copy device state onto the entity; keep restored values when unknown."""
