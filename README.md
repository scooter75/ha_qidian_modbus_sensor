# Qidian Modbus Pressure/Level Sensor (Home Assistant Marketplace Integration)

![Qidian Sensor Logo](assets/qidian_sensor_logo.png)

A Home Assistant Marketplace (HACS-compatible) custom integration for **Anhui Qidian Automation Technology** Modbus-RTU pressure and level transmitters over RS485 half-duplex serial connections.

Licensed under the **MIT License**.

## Features

- **Marketplace & HACS Ready:** Includes `hacs.json`, `manifest.json` metadata (`issue_tracker`, `documentation`, `codeowners`, `version`, `license`), bundled `brand/` assets (`icon.png`, `icon@2x.png`, `logo.png`, `logo@2x.png`), and GitHub validation workflow.
- **Config Flow Setup:** Configure serial port, Modbus slave ID (`1–255`), baud rate (`1200`–`115200`), parity (`N`, `O`, `E`), polling interval, float vs. scaled integer mode, and user-memory persistence directly from the Home Assistant UI.
- **Dynamic Units & Device Classes:** Reads the transmitter's configured unit code (`0x0002`) and maps it to Home Assistant units (`kPa`, `MPa`, `Pa`, `bar`, `mbar`, `psi`, `m`, `cm`, `mm`, `°C`, `°F`) and device classes (`pressure`, `distance`, `temperature`, `weight`).
- **Scaled Integer & IEEE 754 Float Support:** Reads primary process values (`0x0004`) scaled by `10 ** decimals` (where decimal count `0–4` comes from `0x0003`), or optionally reads IEEE 754 big-endian (`ABCD`) 32-bit floats (`0x0016`).
- **Range & Offset Entities:** Exposes range minimum (`0x0005`) and range maximum (`0x0006`) sensors alongside a configurable **Zero Bit Offset** (`0x000C`) number entity (`-32768` to `32767`).

## Protocol Overview

The integration implements the Modbus-RTU subset over RS485 half-duplex (`8` data bits, `1` stop bit, configurable baud rate and parity, CRC-16 polynomial `0xA001`) using function codes `0x03`/`0x04` (read) and `0x06` (write single register).

### Key Registers Used

| Register | Name / Purpose | Format / Notes |
| :--- | :--- | :--- |
| `0x0000` | Slave / Machine Address | `1–255` |
| `0x0001` | Baud Rate Code | `0` (`1200`) to `7` (`115200`) |
| `0x0002` | Measurement Unit Code | `0–23` (pressure, level/distance, temperature, etc.) |
| `0x0003` | Decimal Places | `0–4` (`0` = integer, `1` = `###.#`, `2` = `##.##`, `3` = `#.###`, `4` = `.####`) |
| `0x0004` | Measurement Output (PV) | Signed 16-bit integer; divided by `10 ** decimals` |
| `0x0005` | Range Zero / Minimum | Signed 16-bit integer; scaled by `10 ** decimals` |
| `0x0006` | Range Full / Maximum | Signed 16-bit integer; scaled by `10 ** decimals` |
| `0x000C` | Zero-Bit Offset | Signed 16-bit integer (`-32768` to `32767`); written via `FC 0x06` |
| `0x000F` | Save to User Area | Write `0` via `FC 0x06` to persist user changes |
| `0x0010` | Restore Factory Defaults | Write `1` via `FC 0x06` (requires re-scanning device parameters) |
| `0x0016` | Float Measurement Value | 2 registers (4 bytes), IEEE 754 single precision, big-endian `ABCD` |
| `0x0025` | Serial Parity Setting | `1` = None, `2` = Odd, `3` = Even |

## Installation via Home Assistant Marketplace

1. Open Home Assistant and go to **Settings > Marketplace**.
2. Select **Add from link** (top-right) and enter your GitHub repository URL (for example, `https://github.com/your-org/qidian_modbus_sensor`).
3. Open the repository entry, select **Install**, and restart Home Assistant when prompted.
4. Go to **Settings > Devices & Services > + Add Integration** and search for **Qidian Modbus Pressure/Level Sensor**.

## Manual Installation

1. Copy `custom_components/qidian_modbus_sensor` into your Home Assistant `config/custom_components/` directory:
   ```text
   config/custom_components/qidian_modbus_sensor/
   ```
2. Restart Home Assistant and add the integration under **Settings > Devices & Services**.

## Entities Created

- **`sensor.<device>_measurement`**: Primary live reading with unit and device class determined from register `0x0002`, plus attributes (`unit_code`, `decimals`, `zero_offset`).
- **`sensor.<device>_range_minimum`**: Transmitter lower range limit (`0x0005`) scaled using the active decimal setting.
- **`sensor.<device>_range_maximum`**: Transmitter upper range limit (`0x0006`) scaled using the active decimal setting.
- **`number.<device>_zero_bit_offset`**: Raw zero-bit offset (`0x000C`, `-32768` to `32767`) for applying zero offset adjustments.

## Important Operational & Safety Notes

- **Calibration Data:** Do not send unauthorized writes to factory calibration registers; use the manufacturer's calibration software and avoid sending invalid calibration writes that trigger Modbus exceptions.
- **Factory Reset Behavior:** Restoring factory parameters (`0x0010`) can revert address, baud rate, parity, or calibration settings to factory defaults, requiring re-discovery/re-configuration.
- **Multi-Drop RS485 Bus:** Coordinate serial port access when multiple RS485 devices share a bus so concurrent frames do not collide.
- **Wiring & Termination:** Verify RS485 A/B polarity and add proper bus termination/biasing on longer runs if timeouts or CRC errors occur.

## License

This project is released under the **MIT License**. See the `LICENSE` file for full terms.
