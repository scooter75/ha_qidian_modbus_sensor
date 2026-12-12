"""Constants for the Qidian Modbus Pressure/Level Sensor integration."""

from homeassistant.const import (
    UnitOfLength,
    UnitOfPressure,
    UnitOfTemperature,
)

DOMAIN = "qidian_modbus_sensor"

CONF_CONNECTION_TYPE = "connection_type"
CONF_PORT = "port"
CONF_HOST = "host"
CONF_TCP_PORT = "tcp_port"
CONF_SLAVE_ID = "slave_id"
CONF_BAUDRATE = "baudrate"
CONF_PARITY = "parity"
CONF_SCAN_INTERVAL = "scan_interval"
CONF_USE_FLOAT = "use_float"
CONF_PERSIST_ON_WRITE = "persist_on_write"

CONNECTION_SERIAL = "serial"
CONNECTION_TCP = "tcp"

DEFAULT_CONNECTION_TYPE = CONNECTION_SERIAL
DEFAULT_PORT = "/dev/ttyUSB0"
DEFAULT_TCP_PORT = 8899
DEFAULT_BAUDRATE = 9600
DEFAULT_PARITY = "N"
DEFAULT_SLAVE_ID = 1
DEFAULT_SCAN_INTERVAL = 5
DEFAULT_USE_FLOAT = False
DEFAULT_PERSIST_ON_WRITE = True

SUPPORTED_BAUDRATES = [1200, 2400, 4800, 9600, 19200, 38400, 57600, 115200]
SUPPORTED_PARITIES = ["N", "O", "E"]

# Registers (Modbus-RTU FC 0x03 / 0x04 / 0x06)
REG_ADDRESS = 0x0000
REG_BAUDRATE = 0x0001
REG_UNIT = 0x0002
REG_DECIMALS = 0x0003
REG_PV_RAW = 0x0004
REG_RANGE_MIN = 0x0005
REG_RANGE_MAX = 0x0006
REG_ZERO_OFFSET = 0x000C
REG_SAVE_USER = 0x000F
REG_PV_FLOAT = 0x0016

# Protocol unit code map (register 0x0002)
UNIT_CODE_MAP: dict[int, tuple[str | None, str | None]] = {
    0: (UnitOfPressure.MPA, "pressure"),
    1: (UnitOfPressure.KPA, "pressure"),
    2: (UnitOfPressure.PA, "pressure"),
    3: (UnitOfPressure.BAR, "pressure"),
    4: (UnitOfPressure.MBAR, "pressure"),
    5: ("kgf/cm²", "pressure"),
    6: (UnitOfPressure.PSI, "pressure"),
    7: ("mH2O", "pressure"),
    8: ("mmH2O", "pressure"),
    9: (UnitOfPressure.INHG, None),
    10: ("H2O", "pressure"),
    11: ("mHg", "pressure"),
    12: ("mmHg", None),
    13: (UnitOfPressure.INHG, "pressure"),
    14: ("atm", "pressure"),
    15: ("Torr", "pressure"),
    16: (UnitOfLength.METERS, "distance"),
    17: (UnitOfLength.CENTIMETERS, "distance"),
    18: (UnitOfLength.MILLIMETERS, "distance"),
    19: ("kg", "weight"),
    20: (UnitOfTemperature.CELSIUS, "temperature"),
    21: ("pH", None),
    22: (UnitOfTemperature.FAHRENHEIT, "temperature"),
    23: (None, None),
}
