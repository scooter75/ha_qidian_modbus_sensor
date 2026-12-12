"""Config flow for Qidian Modbus Pressure/Level Sensor."""

from __future__ import annotations

from typing import Any

import voluptuous as vol

from homeassistant import config_entries
from homeassistant.data_entry_flow import FlowResult

from .const import (
    CONF_BAUDRATE,
    CONF_CONNECTION_TYPE,
    CONF_HOST,
    CONF_PARITY,
    CONF_PERSIST_ON_WRITE,
    CONF_PORT,
    CONF_SCAN_INTERVAL,
    CONF_SLAVE_ID,
    CONF_TCP_PORT,
    CONF_USE_FLOAT,
    CONNECTION_SERIAL,
    CONNECTION_TCP,
    DEFAULT_BAUDRATE,
    DEFAULT_CONNECTION_TYPE,
    DEFAULT_PARITY,
    DEFAULT_PERSIST_ON_WRITE,
    DEFAULT_PORT,
    DEFAULT_SCAN_INTERVAL,
    DEFAULT_SLAVE_ID,
    DEFAULT_TCP_PORT,
    DEFAULT_USE_FLOAT,
    DOMAIN,
    SUPPORTED_BAUDRATES,
    SUPPORTED_PARITIES,
)

CONNECTION_SCHEMA = vol.Schema(
    {
        vol.Required(CONF_CONNECTION_TYPE, default=DEFAULT_CONNECTION_TYPE): vol.In(
            [CONNECTION_SERIAL, CONNECTION_TCP]
        ),
    }
)

SERIAL_SCHEMA = vol.Schema(
    {
        vol.Required(CONF_PORT, default=DEFAULT_PORT): str,
        vol.Optional(CONF_SLAVE_ID, default=DEFAULT_SLAVE_ID): vol.All(
            vol.Coerce(int), vol.Range(min=1, max=255)
        ),
        vol.Optional(CONF_BAUDRATE, default=DEFAULT_BAUDRATE): vol.In(
            SUPPORTED_BAUDRATES
        ),
        vol.Optional(CONF_PARITY, default=DEFAULT_PARITY): vol.In(
            SUPPORTED_PARITIES
        ),
        vol.Optional(CONF_SCAN_INTERVAL, default=DEFAULT_SCAN_INTERVAL): vol.All(
            vol.Coerce(int), vol.Range(min=1, max=3600)
        ),
        vol.Optional(CONF_USE_FLOAT, default=DEFAULT_USE_FLOAT): bool,
        vol.Optional(
            CONF_PERSIST_ON_WRITE, default=DEFAULT_PERSIST_ON_WRITE
        ): bool,
    }
)

TCP_SCHEMA = vol.Schema(
    {
        vol.Required(CONF_HOST): str,
        vol.Optional(CONF_TCP_PORT, default=DEFAULT_TCP_PORT): vol.All(
            vol.Coerce(int), vol.Range(min=1, max=65535)
        ),
        vol.Optional(CONF_SLAVE_ID, default=DEFAULT_SLAVE_ID): vol.All(
            vol.Coerce(int), vol.Range(min=1, max=255)
        ),
        vol.Optional(CONF_SCAN_INTERVAL, default=DEFAULT_SCAN_INTERVAL): vol.All(
            vol.Coerce(int), vol.Range(min=1, max=3600)
        ),
        vol.Optional(CONF_USE_FLOAT, default=DEFAULT_USE_FLOAT): bool,
        vol.Optional(
            CONF_PERSIST_ON_WRITE, default=DEFAULT_PERSIST_ON_WRITE
        ): bool,
    }
)


class QidianModbusConfigFlow(config_entries.ConfigFlow, domain=DOMAIN):
    """Handle a config flow for Qidian Modbus Pressure/Level Sensor."""

    VERSION = 2

    def __init__(self) -> None:
        """Initialize config flow state."""
        self._connection_type: str = DEFAULT_CONNECTION_TYPE

    async def async_step_user(
        self, user_input: dict[str, Any] | None = None
    ) -> FlowResult:
        """Select direct RS485 serial or Waveshare/TCP IP gateway."""
        if user_input is not None:
            self._connection_type = user_input[CONF_CONNECTION_TYPE]
            if self._connection_type == CONNECTION_TCP:
                return await self.async_step_tcp()
            return await self.async_step_serial()

        return self.async_show_form(step_id="user", data_schema=CONNECTION_SCHEMA)

    async def async_step_serial(
        self, user_input: dict[str, Any] | None = None
    ) -> FlowResult:
        """Configure direct RS485 serial connection."""
        if user_input is not None:
            entry_data = {
                CONF_CONNECTION_TYPE: CONNECTION_SERIAL,
                **user_input,
            }
            unique_id = f"serial_{user_input[CONF_PORT]}_{user_input[CONF_SLAVE_ID]}"
            await self.async_set_unique_id(unique_id)
            self._abort_if_unique_id_configured()

            title = (
                f"Qidian Sensor (ID {user_input[CONF_SLAVE_ID]} @ "
                f"{user_input[CONF_PORT]})"
            )
            return self.async_create_entry(title=title, data=entry_data)

        return self.async_show_form(step_id="serial", data_schema=SERIAL_SCHEMA)

    async def async_step_tcp(
        self, user_input: dict[str, Any] | None = None
    ) -> FlowResult:
        """Configure IP address / TCP port for Waveshare SKU 21968 or similar gateway."""
        if user_input is not None:
            host = user_input[CONF_HOST].strip()
            tcp_port = user_input[CONF_TCP_PORT]
            slave_id = user_input[CONF_SLAVE_ID]
            entry_data = {
                CONF_CONNECTION_TYPE: CONNECTION_TCP,
                **user_input,
                CONF_HOST: host,
            }
            unique_id = f"tcp_{host}_{tcp_port}_{slave_id}"
            await self.async_set_unique_id(unique_id)
            self._abort_if_unique_id_configured()

            title = f"Qidian Sensor (ID {slave_id} @ {host}:{tcp_port})"
            return self.async_create_entry(title=title, data=entry_data)

        return self.async_show_form(step_id="tcp", data_schema=TCP_SCHEMA)
