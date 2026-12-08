from homeassistant.components.diagnostics import async_redact_data

from .const import (
    CONF_ADDRESS,
    CONF_AES_KEY,
    CONF_APP_ID,
    CONF_BLE_EKEY,
    CONF_DETAILS,
    CONF_USER_ID,
)

TO_REDACT = {
    CONF_ADDRESS,
    CONF_AES_KEY,
    CONF_APP_ID,
    CONF_BLE_EKEY,
    CONF_USER_ID,
    "serial",
    "device_id",
}


async def async_get_config_entry_diagnostics(_hass, entry):
    device = entry.runtime_data
    details = entry.data.get(CONF_DETAILS, {})
    return {
        "entry": async_redact_data(
            {key: value for key, value in entry.data.items() if key != CONF_DETAILS},
            TO_REDACT,
        ),
        "options": dict(entry.options),
        "details": async_redact_data(details, {*TO_REDACT, "raw"}),
        "available": device.available,
        "last_update_success": device.last_update_success,
        "locked": device.locked,
        "status": device.status,
    }
