"""Number entity for adjusting zero-bit offset (register 0x000C)."""

from __future__ import annotations

from homeassistant.components.number import NumberEntity, NumberMode
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import DOMAIN
from .coordinator import QidianModbusCoordinator


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up number entities."""
    coordinator: QidianModbusCoordinator = hass.data[DOMAIN][entry.entry_id]
    device_info = DeviceInfo(
        identifiers={(DOMAIN, entry.entry_id)},
        name=entry.title,
        manufacturer="Anhui Qidian Automation Technology",
        model="Modbus Pressure / Level Transmitter",
    )
    async_add_entities([QidianZeroOffsetNumber(coordinator, entry, device_info)])


class QidianZeroOffsetNumber(
    CoordinatorEntity[QidianModbusCoordinator], NumberEntity
):
    """Raw zero-bit offset register (0x000C, -32768..32767)."""

    _attr_has_entity_name = True
    _attr_name = "Zero Bit Offset"
    _attr_native_min_value = -32768
    _attr_native_max_value = 32767
    _attr_native_step = 1
    _attr_mode = NumberMode.BOX

    def __init__(
        self,
        coordinator: QidianModbusCoordinator,
        entry: ConfigEntry,
        device_info: DeviceInfo,
    ) -> None:
        """Initialize the zero-offset number entity."""
        super().__init__(coordinator)
        self._attr_unique_id = f"{entry.entry_id}_zero_offset"
        self._attr_device_info = device_info

    @property
    def native_value(self) -> float | None:
        """Return raw zero offset value."""
        if not self.coordinator.data:
            return None
        return float(self.coordinator.data.get("zero_offset_raw", 0))

    async def async_set_native_value(self, value: float) -> None:
        """Write new zero offset value to register 0x000C."""
        await self.coordinator.async_set_zero_offset_raw(int(value))
