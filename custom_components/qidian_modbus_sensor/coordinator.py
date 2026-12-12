"""DataUpdateCoordinator for Qidian Modbus Pressure/Level Sensor."""

from __future__ import annotations

from datetime import timedelta
import logging
import struct
from typing import Any

from pymodbus.client import ModbusSerialClient, ModbusTcpClient
from pymodbus.exceptions import ModbusException

from homeassistant.core import HomeAssistant
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed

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
    DEFAULT_SCAN_INTERVAL,
    DEFAULT_SLAVE_ID,
    DEFAULT_TCP_PORT,
    DEFAULT_USE_FLOAT,
    DOMAIN,
    REG_PV_FLOAT,
    REG_SAVE_USER,
    REG_UNIT,
    REG_ZERO_OFFSET,
)

_LOGGER = logging.getLogger(__name__)


def _to_int16(val: int) -> int:
    """Convert unsigned 16-bit register value to signed int16."""
    return val - 0x10000 if val & 0x8000 else val


def _regs_to_float_abcd(reg_hi: int, reg_lo: int) -> float:
    """Decode two 16-bit registers into IEEE 754 float32 (big-endian ABCD)."""
    raw_bytes = struct.pack(">HH", reg_hi, reg_lo)
    return struct.unpack(">f", raw_bytes)[0]


class QidianModbusCoordinator(DataUpdateCoordinator[dict[str, Any]]):
    """Manage polling and writing Modbus registers over RS485 serial or TCP gateway."""

    def __init__(self, hass: HomeAssistant, config: dict[str, Any]) -> None:
        """Initialize the coordinator."""
        self.connection_type: str = config.get(
            CONF_CONNECTION_TYPE, DEFAULT_CONNECTION_TYPE
        )
        self.port: str | None = config.get(CONF_PORT)
        self.host: str | None = config.get(CONF_HOST)
        self.tcp_port: int = config.get(CONF_TCP_PORT, DEFAULT_TCP_PORT)
        self.slave_id: int = config.get(CONF_SLAVE_ID, DEFAULT_SLAVE_ID)
        self.baudrate: int = config.get(CONF_BAUDRATE, DEFAULT_BAUDRATE)
        self.parity: str = config.get(CONF_PARITY, DEFAULT_PARITY)
        self.use_float: bool = config.get(CONF_USE_FLOAT, DEFAULT_USE_FLOAT)
        self.persist_on_write: bool = config.get(
            CONF_PERSIST_ON_WRITE, DEFAULT_PERSIST_ON_WRITE
        )
        scan_interval = config.get(CONF_SCAN_INTERVAL, DEFAULT_SCAN_INTERVAL)

        if self.connection_type == CONNECTION_TCP:
            self._client: ModbusSerialClient | ModbusTcpClient = ModbusTcpClient(
                host=self.host or "",
                port=self.tcp_port,
                timeout=2.0,
            )
            endpoint_label = f"{self.host}:{self.tcp_port}"
        else:
            self._client = ModbusSerialClient(
                port=self.port or "",
                baudrate=self.baudrate,
                parity=self.parity,
                stopbits=1,
                bytesize=8,
                timeout=1.5,
            )
            endpoint_label = self.port or "serial"

        self.endpoint_label = endpoint_label

        super().__init__(
            hass,
            _LOGGER,
            name=f"{DOMAIN}_{endpoint_label}_{self.slave_id}",
            update_interval=timedelta(seconds=scan_interval),
        )

    def _ensure_connected_sync(self) -> None:
        """Ensure underlying serial or TCP client is connected."""
        if not self._client.connected and not self._client.connect():
            raise UpdateFailed(f"Unable to connect to {self.endpoint_label}")

    def _read_registers_sync(self) -> dict[str, Any]:
        """Blocking Modbus read executed in executor."""
        self._ensure_connected_sync()

        res_main = self._client.read_holding_registers(
            address=REG_UNIT, count=5, device_id=self.slave_id
        )
        if res_main.isError():
            raise UpdateFailed(f"Modbus read error (0x0002..0x0006): {res_main}")

        regs = res_main.registers
        unit_code = regs[0]
        decimals = max(0, min(4, regs[1]))
        pv_raw = _to_int16(regs[2])
        range_min_raw = _to_int16(regs[3])
        range_max_raw = _to_int16(regs[4])

        res_offset = self._client.read_holding_registers(
            address=REG_ZERO_OFFSET, count=1, device_id=self.slave_id
        )
        if res_offset.isError():
            raise UpdateFailed(f"Modbus read error (0x000C): {res_offset}")
        zero_offset_raw = _to_int16(res_offset.registers[0])

        scale = 10**decimals
        if self.use_float:
            res_float = self._client.read_holding_registers(
                address=REG_PV_FLOAT, count=2, device_id=self.slave_id
            )
            if res_float.isError() or len(res_float.registers) < 2:
                raise UpdateFailed(f"Modbus float read error (0x0016): {res_float}")
            value = _regs_to_float_abcd(res_float.registers[0], res_float.registers[1])
        else:
            value = round(pv_raw / scale, decimals)

        return {
            "value": value,
            "unit_code": unit_code,
            "decimals": decimals,
            "range_min": round(range_min_raw / scale, decimals),
            "range_max": round(range_max_raw / scale, decimals),
            "zero_offset_raw": zero_offset_raw,
            "zero_offset": round(zero_offset_raw / scale, decimals),
        }

    async def _async_update_data(self) -> dict[str, Any]:
        """Fetch latest data from sensor."""
        try:
            return await self.hass.async_add_executor_job(self._read_registers_sync)
        except ModbusException as err:
            raise UpdateFailed(f"Modbus communication error: {err}") from err

    def _write_zero_offset_sync(self, raw_offset: int) -> None:
        """Write zero-bit offset (0x000C) and optionally save to user area (0x000F)."""
        self._ensure_connected_sync()

        unsigned_val = raw_offset & 0xFFFF
        res = self._client.write_register(
            address=REG_ZERO_OFFSET, value=unsigned_val, device_id=self.slave_id
        )
        if res.isError():
            raise UpdateFailed(f"Failed writing zero offset (0x000C): {res}")

        if self.persist_on_write:
            res_save = self._client.write_register(
                address=REG_SAVE_USER, value=0, device_id=self.slave_id
            )
            if res_save.isError():
                raise UpdateFailed(f"Failed saving to user area (0x000F): {res_save}")

    async def async_set_zero_offset_raw(self, raw_offset: int) -> None:
        """Set zero-bit offset (-32768..32767) and refresh."""
        clamped = max(-32768, min(32767, int(raw_offset)))
        await self.hass.async_add_executor_job(self._write_zero_offset_sync, clamped)
        await self.async_request_refresh()

    async def async_close(self) -> None:
        """Close the serial or TCP client."""
        await self.hass.async_add_executor_job(self._client.close)
