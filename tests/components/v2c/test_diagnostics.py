"""Test V2C diagnostics."""

from unittest.mock import AsyncMock

from pytest_homeassistant.common import async_load_json_object_fixture
from pytest_homeassistant.components.diagnostics import get_diagnostics_for_config_entry
from pytest_homeassistant.typing import ClientSessionGenerator
from pytrydan.models.trydan import TrydanData
from syrupy.assertion import SnapshotAssertion
from syrupy.filters import props

from homeassistant.components.v2c.const import DOMAIN
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.json import json_dumps

from . import init_integration


async def test_entry_diagnostics(
    hass: HomeAssistant,
    mock_config_entry: ConfigEntry,
    mock_v2c_client: AsyncMock,
    hass_client: ClientSessionGenerator,
    snapshot: SnapshotAssertion,
) -> None:
    """Test config entry diagnostics."""

    await init_integration(hass, mock_config_entry)

    assert await get_diagnostics_for_config_entry(
        hass, hass_client, mock_config_entry
    ) == snapshot(exclude=props("created_at", "modified_at"))


async def test_entry_diagnostics_redacts_network_info(
    hass: HomeAssistant,
    mock_config_entry: ConfigEntry,
    mock_v2c_client: AsyncMock,
    hass_client: ClientSessionGenerator,
) -> None:
    """Test the serial number, IP address and Wi-Fi network are redacted."""
    get_data_json = {
        **await async_load_json_object_fixture(hass, "get_data.json", DOMAIN),
        "SSID": "MyHomeWiFi",
        "IP": "192.168.1.50",
    }
    mock_v2c_client.raw_data = {
        "content": json_dumps(get_data_json).encode("utf-8"),
        "status_code": 200,
    }
    mock_v2c_client.get_data.return_value = TrydanData.from_api(get_data_json)
    mock_v2c_client.data = mock_v2c_client.get_data.return_value

    await init_integration(hass, mock_config_entry)

    diagnostics = await get_diagnostics_for_config_entry(
        hass, hass_client, mock_config_entry
    )

    assert diagnostics["data"]["SSID"] == "**REDACTED**"
    assert diagnostics["data"]["IP"] == "**REDACTED**"
    assert diagnostics["raw_data"]["SSID"] == "**REDACTED**"
    assert diagnostics["raw_data"]["IP"] == "**REDACTED**"
    assert diagnostics["data"]["ID"] == "**REDACTED**"
    assert diagnostics["raw_data"]["ID"] == "**REDACTED**"
    assert "MyHomeWiFi" not in str(diagnostics)
    assert "192.168.1.50" not in str(diagnostics)
    assert "ABC123" not in str(diagnostics)
