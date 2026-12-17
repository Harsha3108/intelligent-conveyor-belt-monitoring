# Hardware Components & Circuit Connection Table

> **CRITICAL SAFETY RULES:**
> 1. ESP32 GPIOs are **3.3V ONLY** — never allow a 5V signal to reach any ESP32 pin.
> 2. Never connect the 12V DC motor, cooling fan, or relay load directly to ESP32 GPIOs.
> 3. Tie all GND rails (**12V PSU GND, 5V Buck GND, ESP32 GND, Sensor GNDs**) to a **common ground**.
> 4. **No HX711 / load cell** and **no ADXL345** are used in this project.

---

## 1. Complete Pin Connection Table (ESP32 DevKit V1)

| Component | Module Pin | ESP32 Pin / Connection | Electrical & Safety Notes |
|---|---|---|---|
| **LM393 3144 Hall Effect Module** | `VCC` | `3.3V` | Power at `3.3V` (or use a `10kΩ + 20kΩ` divider on `DO` if powered at `5V`) |
| LM393 3144 Hall Effect Module | `GND` | `GND` | Common ground |
| LM393 3144 Hall Effect Module | `DO` | `GPIO 27` | Digital output (verify active-LOW polarity with magnet before running) |
| **MPU6050 (Only Vibration Sensor)** | `VCC` | `3.3V` | Powered at `3.3V` |
| MPU6050 | `GND` | `GND` | Common ground |
| MPU6050 | `SDA` | `GPIO 21` | I2C Data |
| MPU6050 | `SCL` | `GPIO 22` | I2C Clock |
| **ACS712 Current Sensor** | `VCC` | `5V` | ACS712 requires `5V` supply |
| ACS712 Current Sensor | `GND` | `GND` | Common ground |
| ACS712 Current Sensor | `OUT` | `10kΩ` + `15kΩ` divider → `GPIO 34` | **Mandatory divider:** scales `5V` max down to `3.0V` for ADC1 (`GPIO 34`). Calibrate for exact 5A/20A/30A variant! |
| **DHT11 Temperature Sensor** | `VCC` | `3.3V` | Mount near motor/enclosure (rated `0–50°C`; adjust test thresholds if needed) |
| DHT11 Temperature Sensor | `GND` | `GND` | Common ground |
| DHT11 Temperature Sensor | `DATA` | `GPIO 4` | 3-pin module has built-in pull-up (bare 4-pin needs `4.7kΩ–10kΩ` pull-up to `3.3V`) |
| **1-Channel 5V Relay Module** | `VCC` | `5V` | Relay coil requires `5V` |
| 1-Channel 5V Relay Module | `GND` | `GND` | Common ground |
| 1-Channel 5V Relay Module | `IN` | `GPIO 26` | Verify active-LOW vs active-HIGH trigger in `config.h` |
| Relay Output (`COM` / `NO`) | `COM` / `NO` | Cooling Fan `+12V` loop | Switches cooling fan power safely isolated from ESP32 |
| **Local Buzzer** | `+` / `-` | `GPIO 25` / `GND` | Active 3.3V piezo buzzer (or NPN transistor if >20mA) |
| **L298N Motor Driver** | `IN1`, `IN2`, `ENA` | `GPIO 16`, `GPIO 17`, `GPIO 18` | PWM speed control via LEDC (`config.h`) |
| L298N Motor Driver | `+12V`, `GND` | `12V DC PSU` | Check motor current: if > `2A` continuous/stall, replace L298N with **BTS7960** or **DRV8871** |
| L298N Motor Driver | `OUT1`, `OUT2` | `12V DC Motor` | Drives conveyor belt |

---

## 2. ACS712 Voltage Divider Wiring (Mandatory)

```text
ACS712 OUT (0V–5V) ──[ 10 kΩ ]──┬──► ESP32 GPIO 34 (0V–3.0V Safe)
                                │
                            [ 15 kΩ ]
                                │
                               GND
```
- Ratio = `15 / (10 + 15) = 0.60`. At `0A` (`2.5V` out), `GPIO 34` sees `1.50V`.

---

## 3. ESP32-CAM (with ESP32-CAM-MB Base)
- Power via dedicated **5V ≥ 1A** supply (weak USB ports cause brownout resets).
- During flashing via ESP32-CAM-MB base, connect USB directly; remove `IO0-GND` jumper (if manual) after upload to boot normally.
