"""Sensor entities for Qidian Modbus Pressure/Level Sensor."""

from __future__ import annotations

from typing import Any

from homeassistant.components.sensor import (
    SensorDeviceClass,
    SensorEntity,
    SensorStateClass,
)
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import DOMAIN, UNIT_CODE_MAP
from .coordinator import QidianModbusCoordinator

DEVICE_CLASS_MAP: dict[str, SensorDeviceClass] = {
    "pressure": SensorDeviceClass.PRESSURE,
    "temperature": SensorDeviceClass.TEMPERATURE,
    "distance": SensorDeviceClass.DISTANCE,
    "weight": SensorDeviceClass.WEIGHT,
}


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up sensor entities."""
    coordinator: QidianModbusCoordinator = hass.data[DOMAIN][entry.entry_id]
    device_info = DeviceInfo(
        identifiers={(DOMAIN, entry.entry_id)},
        name=entry.title,
        manufacturer="Anhui Qidian Automation Technology",
        model="Modbus Pressure / Level Transmitter",
    )

    async_add_entities(
        [
            QidianMeasurementSensor(coordinator, entry, device_info),
            QidianRangeSensor(coordinator, entry, device_info, "range_min", "Range Minimum"),
            QidianRangeSensor(coordinator, entry, device_info, "range_max", "Range Maximum"),
        ]
    )


class QidianMeasurementSensor(
    CoordinatorEntity[QidianModbusCoordinator], SensorEntity
):
    """Primary measurement sensor (PV)."""

    _attr_state_class = SensorStateClass.MEASUREMENT
    _attr_has_entity_name = True
    _attr_name = "Measurement"

    def __init__(
        self,
        coordinator: QidianModbusCoordinator,
        entry: ConfigEntry,
        device_info: DeviceInfo,
    ) -> None:
        """Initialize the sensor."""
        super().__init__(coordinator)
        self._attr_unique_id = f"{entry.entry_id}_pv"
        self._attr_device_info = device_info

    def _unit_info(self) -> tuple[str | None, SensorDeviceClass | None]:
        code = (self.coordinator.data or {}).get("unit_code", 1)
        unit, dc_key = UNIT_CODE_MAP.get(code, (None, None))
        device_class = DEVICE_CLASS_MAP.get(dc_key) if dc_key else None
        return unit, device_class

    @property
    def native_unit_of_measurement(self) -> str | None:
        """Return unit read from register 0x0002."""
        unit, _ = self._unit_info()
        return unit

    @property
    def device_class(self) -> SensorDeviceClass | None:
        """Return device class derived from register 0x0002."""
        _, dc = self._unit_info()
        return dc

    @property
    def native_value(self) -> float | None:
        """Return current scaled or float measurement."""
        if not self.coordinator.data:
            return None
        return self.coordinator.data.get("value")

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        """Expose protocol metadata."""
        if not self.coordinator.data:
            return {}
        return {
            "connection_type": self.coordinator.connection_type,
            "endpoint": self.coordinator.endpoint_label,
            "unit_code": self.coordinator.data.get("unit_code"),
            "decimals": self.coordinator.data.get("decimals"),
            "zero_offset": self.coordinator.data.get("zero_offset"),
        }


class QidianRangeSensor(
    CoordinatorEntity[QidianModbusCoordinator], SensorEntity
):
    """Range min/max diagnostic sensor."""

    _attr_has_entity_name = True

    def __init__(
        self,
        coordinator: QidianModbusCoordinator,
        entry: ConfigEntry,
        device_info: DeviceInfo,
        key: str,
        label: str,
    ) -> None:
        """Initialize range sensor."""
        super().__init__(coordinator)
        self._key = key
        self._attr_name = label
        self._attr_unique_id = f"{entry.entry_id}_{key}"
        self._attr_device_info = device_info

    @property
    def native_unit_of_measurement(self) -> str | None:
        """Return unit read from register 0x0002."""
        code = (self.coordinator.data or {}).get("unit_code", 1)
        unit, _ = UNIT_CODE_MAP.get(code, (None, None))
        return unit

    @property
    def native_value(self) -> float | None:
        """Return range value."""
        if not self.coordinator.data:
            return None
        return self.coordinator.data.get(self._key)
