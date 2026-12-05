"""Diagnostics support for V2C."""

from dataclasses import asdict
from typing import Any, cast

from homeassistant.components.diagnostics import async_redact_data
from homeassistant.const import CONF_HOST
from homeassistant.core import HomeAssistant
from homeassistant.util.json import json_loads_object

from .coordinator import V2CConfigEntry

TO_REDACT = {CONF_HOST, "title", "unique_id"}
TO_REDACT_DATA = {"ID", "IP", "SSID"}


async def async_get_config_entry_diagnostics(
    hass: HomeAssistant, entry: V2CConfigEntry
) -> dict[str, Any]:
    """Return diagnostics for a config entry."""
    coordinator = entry.runtime_data

    coordinator_data = coordinator.data
    evse_raw_data = cast(dict[str, Any], coordinator.evse.raw_data)

    return {
        "config_entry": async_redact_data(entry.as_dict(), TO_REDACT),
        "data": async_redact_data(asdict(coordinator_data), TO_REDACT_DATA),
        "raw_data": async_redact_data(
            json_loads_object(evse_raw_data["content"]), TO_REDACT_DATA
        ),
        "host_status": evse_raw_data["status_code"],
    }
