# Qidian Modbus Pressure/Level Sensor (Home Assistant Marketplace Integration)

![Qidian Sensor Logo](assets/qidian_sensor_logo.png)

A Home Assistant Marketplace (HACS-compatible) custom integration for **Anhui Qidian Automation Technology** Modbus-RTU pressure and level transmitters connected either directly via **RS485 serial** or over a network using an **IP / serial-to-Ethernet or Wi-Fi gateway** such as **Waveshare SKU 21968** (`RS485 TO WIFI/ETH`).

Licensed under the **MIT License**.

---

## Table of Contents

- [Features](#features)
- [Architecture & Connection Modes](#architecture--connection-modes)
- [Protocol & Register Reference](#protocol--register-reference)
- [Installation](#installation)
- [Configuration](#configuration)
- [Entities & State Attributes](#entities--state-attributes)
- [Waveshare SKU 21968 Setup Guide](#waveshare-sku-21968-setup-guide)
- [Operational Notes & Safety](#operational-notes--safety)
- [Troubleshooting](#troubleshooting)
- [Repository Layout](#repository-layout)
- [License](#license)

---

## Features

- **Dual Connection Modes:** Connect directly to a local RS485 serial port (`/dev/ttyUSB0`, `/dev/serial/by-id/...`) or over IP (`host` + `tcp_port`) via Waveshare SKU 21968 or a compatible RS485-to-TCP gateway.
- **Home Assistant Marketplace & HACS Ready:** Includes `hacs.json`, `manifest.json` (`version`, `license`, `codeowners`, `documentation`, `issue_tracker`), bundled `brand/` assets (`icon.png`, `icon@2x.png`, `logo.png`, `logo@2x.png`), and GitHub Actions validation.
- **Dynamic Units & Device Classes:** Reads register `0x0002` and maps protocol unit codes to Home Assistant units (`kPa`, `MPa`, `Pa`, `bar`, `mbar`, `psi`, `m`, `cm`, `mm`, `°C`, `°F`) and device classes (`pressure`, `distance`, `temperature`, `weight`).
- **Scaled Integer & IEEE 754 Float Reading:** Reads primary measurement values (`0x0004`) scaled by `10 ** decimals` (with decimal precision `0–4` from `0x0003`), or reads 4-byte IEEE 754 big-endian (`ABCD`) floating-point values (`0x0016`).
- **Range & Zero-Offset Controls:** Exposes **Range Minimum** (`0x0005`), **Range Maximum** (`0x0006`), and a writable **Zero Bit Offset** (`0x000C`, `-32768` to `32767`) number entity with optional persistence to user memory (`0x000F`).

---

## Architecture & Connection Modes

The integration uses a `DataUpdateCoordinator` (`QidianModbusCoordinator`) to poll holding registers and write user-configurable offset registers:

1. **Direct RS485 Serial (`serial`):** Uses `ModbusSerialClient` (`8` data bits, `1` stop bit, configurable baud rate `1200`–`115200` and parity `N`/`O`/`E`).
2. **IP / TCP Gateway (`tcp`):** Uses `ModbusTcpClient` to connect to a network serial/Modbus gateway by IP address or hostname and TCP port (such as Waveshare SKU 21968).

---

## Protocol & Register Reference

Communication follows the Modbus-RTU subset over RS485 half-duplex with CRC-16 (`0xA001`) using function codes `0x03`/`0x04` (read) and `0x06` (write single register).

### Supported Baud Rates & Parity

- **Baud Rates:** `1200`, `2400`, `4800`, `9600` (default), `19200`, `38400`, `57600`, `115200`
- **Parity:** `N` (None, default), `O` (Odd), `E` (Even)
- **Slave IDs:** `1–255` (default `1`)

### Register Map

| Register | Name | Access / Function Code | Format & Details |
| :--- | :--- | :--- | :--- |
| `0x0000` | Slave / Machine Address | Read (`0x03`/`0x04`), Write (`0x06`) | Valid range `1–255`; device applies new address after reply |
| `0x0001` | Baud Rate Code | Read (`0x03`/`0x04`), Write (`0x06`) | `0`=1200, `1`=2400, `2`=4800, `3`=9600, `4`=19200, `5`=38400, `6`=57600, `7`=115200 |
| `0x0002` | Unit Code | Read (`0x03`/`0x04`) | `0–23` unit code (`0` MPa, `1` kPa, `2` Pa, `3` bar, `4` mbar, `6` PSI, `16` m, `17` cm, `18` mm, `20` °C, `22` °F, etc.) |
| `0x0003` | Decimal Point Count | Read (`0x03`/`0x04`) | `0–4` (`0` = integer, `1` = `###.#`, `2` = `##.##`, `3` = `#.###`, `4` = `.####`) |
| `0x0004` | Measurement Output (PV) | Read (`0x03`/`0x04`) | Signed 16-bit integer; divide by `10 ** decimals` |
| `0x0005` | Range Zero / Minimum | Read (`0x03`/`0x04`) | Signed 16-bit integer; divide by `10 ** decimals` |
| `0x0006` | Range Full / Maximum | Read (`0x03`/`0x04`) | Signed 16-bit integer; divide by `10 ** decimals` |
| `0x000C` | Zero-Bit Offset | Read (`0x03`/`0x04`), Write (`0x06`) | Signed 16-bit integer (`-32768` to `32767`); `output = measured + offset` |
| `0x000F` | Save to User Area | Write (`0x06`) | Write `0` to persist user modifications to non-volatile user area |
| `0x0010` | Restore Factory Defaults | Write (`0x06`) | Write `1` to restore factory parameters (re-scan required afterward) |
| `0x0016` | Float Measurement Value | Read (`0x03`/`0x04`) | 2 registers (4 bytes), IEEE 754 single-precision float, big-endian `ABCD` |
| `0x0025` | Serial Parity Setting | Read (`0x03`/`0x04`), Write (`0x06`) | `1` = None, `2` = Odd, `3` = Even |

---

## Installation

### Option A: Home Assistant Marketplace (HACS)

1. Push this repository to GitHub and publish a release tag (such as `v1.1.0`).
2. In Home Assistant, go to **Settings > Marketplace**.
3. Open **Add from link** and enter your GitHub repository URL.
4. Select **Install** and restart Home Assistant.

### Option B: Manual Installation

1. Copy `custom_components/qidian_modbus_sensor` into `<config>/custom_components/qidian_modbus_sensor`.
2. Restart Home Assistant.

---

## Configuration

1. Navigate to **Settings > Devices & Services > + Add Integration**.
2. Search for **Qidian Modbus Pressure/Level Sensor**.
3. Choose your connection type:
   - **RS485 Serial (`serial`):** Enter **Serial Port**, **Slave ID**, **Baud Rate**, **Parity**, **Polling Interval**, **Use Float (`0x0016`)**, and **Save Zero Offset to User Memory (`0x000F`)**.
   - **IP / Gateway (`tcp`):** Enter **Gateway IP Address / Hostname**, **TCP Port** (default `8899`), **Slave ID**, **Polling Interval**, **Use Float (`0x0016`)**, and **Save Zero Offset to User Memory (`0x000F`)**.

---

## Entities & State Attributes

- **`sensor.<device>_measurement`**: Current reading with dynamic unit and device class from `0x0002`.
  - Attributes: `connection_type`, `endpoint`, `unit_code`, `decimals`, `zero_offset`.
- **`sensor.<device>_range_minimum`**: Lower range point (`0x0005`) scaled by `10 ** decimals`.
- **`sensor.<device>_range_maximum`**: Upper range point (`0x0006`) scaled by `10 ** decimals`.
- **`number.<device>_zero_bit_offset`**: Writable signed 16-bit zero offset (`0x000C`, `-32768` to `32767`).

---

## Waveshare SKU 21968 Setup Guide

1. Connect the Qidian transmitter's RS485 `A+` and `B-` lines to the Waveshare SKU 21968 RS485 terminals (`A` and `B`), observing polarity.
2. Configure the Waveshare gateway's serial parameters (`baudrate`, `8` data bits, `1` stop bit, parity) to match the Qidian transmitter.
3. Assign a static IP or DHCP reservation on your network for the Waveshare SKU 21968 and note its listening TCP port (commonly `8899` or your configured port).
4. Add the integration in Home Assistant using the IP/TCP gateway flow with that IP address, TCP port, and the sensor's Modbus slave address (`1–255`).

---

## Operational Notes & Safety

- **Calibration Registers:** Do not write to factory calibration registers; use the manufacturer's calibration tool to prevent Modbus exception responses.
- **Factory Reset (`0x0010`):** Restoring factory parameters can change address, baud rate, parity, or calibration values; re-discover and verify settings afterward.
- **Half-Duplex RS485 Bus:** Avoid concurrent uncoordinated writes/polls on a shared RS485 bus and ensure proper A/B wiring and termination on long cable runs.

---

## Troubleshooting

- **Connection / Timeout Errors:** Confirm the gateway IP address, TCP port, and network reachability (or `/dev/ttyUSB0` permissions for serial).
- **Modbus Error / CRC / Exception Responses:** Verify slave ID (`1–255`), baud rate, parity (`N`/`O`/`E`), and `8N1` serial settings match on both the gateway/host and the transmitter.
- **Unexpected Values or Scaling:** Check register `0x0003` decimal count (`0–4`), register `0x0002` unit code, or test switching between scaled integer (`0x0004`) and IEEE 754 float (`0x0016`).

---

## Repository Layout

```text
qidian_modbus_sensor/
├── .github/
│   └── workflows/
│       └── validate.yml
├── assets/
│   └── qidian_sensor_logo.png
├── custom_components/
│   └── qidian_modbus_sensor/
│       ├── brand/
│       │   ├── icon.png
│       │   ├── icon@2x.png
│       │   ├── logo.png
│       │   └── logo@2x.png
│       ├── LICENSE
│       ├── __init__.py
│       ├── config_flow.py
│       ├── const.py
│       ├── coordinator.py
│       ├── manifest.json
│       ├── number.py
│       ├── sensor.py
│       └── translations/
│           └── en.json
├── LICENSE
├── README.md
└── hacs.json
```

---

## License

This project is licensed under the **MIT License**. See the [`LICENSE`](LICENSE) file for details.
