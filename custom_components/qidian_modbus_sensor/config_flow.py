"""Config flow for Qidian Modbus Pressure/Level Sensor."""

from __future__ import annotations

from typing import Any

import voluptuous as vol

from homeassistant import config_entries
from homeassistant.data_entry_flow import FlowResult

from .const import (
    CONF_BAUDRATE,
    CONF_PARITY,
    CONF_PERSIST_ON_WRITE,
    CONF_PORT,
    CONF_SCAN_INTERVAL,
    CONF_SLAVE_ID,
    CONF_USE_FLOAT,
    DEFAULT_BAUDRATE,
    DEFAULT_PARITY,
    DEFAULT_PERSIST_ON_WRITE,
    DEFAULT_SCAN_INTERVAL,
    DEFAULT_SLAVE_ID,
    DEFAULT_USE_FLOAT,
    DOMAIN,
    SUPPORTED_BAUDRATES,
    SUPPORTED_PARITIES,
)

DATA_SCHEMA = vol.Schema(
    {
        vol.Required(CONF_PORT): str,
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


class QidianModbusConfigFlow(config_entries.ConfigFlow, domain=DOMAIN):
    """Handle a config flow for Qidian Modbus Pressure/Level Sensor."""

    VERSION = 1

    async def async_step_user(
        self, user_input: dict[str, Any] | None = None
    ) -> FlowResult:
        """Handle the initial step."""
        if user_input is not None:
            unique_id = f"{user_input[CONF_PORT]}_{user_input[CONF_SLAVE_ID]}"
            await self.async_set_unique_id(unique_id)
            self._abort_if_unique_id_configured()

            title = (
                f"Qidian Sensor (ID {user_input[CONF_SLAVE_ID]} @ "
                f"{user_input[CONF_PORT]})"
            )
            return self.async_create_entry(title=title, data=user_input)

        return self.async_show_form(step_id="user", data_schema=DATA_SCHEMA)
