#pragma once
#include <Arduino.h>

// ============================================================================
// ConveyorGuard AI - ESP32 Pin & Threshold Configuration
// ============================================================================
// Set to 1 for Phase 5 simulation testing (no physical sensors needed).
// Set to 0 for Phase 6 physical hardware integration.
#define SIMULATION_MODE 1

// --- Wi-Fi & FastAPI Backend ---
#define WIFI_SSID "HR3102"
#define WIFI_PASSWORD "11111111"
// Replace with your PC's local IP running `uvicorn app.main:app --host 0.0.0.0
// --port 8000`
#define BACKEND_TELEMETRY_URL "http://10.13.54.99:8000/api/telemetry"

// --- Safe ESP32 DevKit V1 GPIO Assignments (avoiding boot/flash pins
// 0,2,6-11,12,15) --- LM393 3144 Hall Effect Sensor Module (DO pin). IMPORTANT:
// Power module at 3.3V OR use a voltage divider on DO so 5V never reaches
// GPIO27!
#define PIN_HALL_SENSOR 27
#define HALL_ACTIVE_LOW true

// MPU6050 Vibration Sensor (I2C only; no ADXL345, no HX711/load cell)
#define PIN_I2C_SDA 21
#define PIN_I2C_SCL 22

// ACS712 Current Sensor (Input-only ADC1_CH6 - safe with Wi-Fi)
// IMPORTANT: ACS712 runs on 5V; use a voltage divider (e.g. 10k + 15k) before
// GPIO34!
#define PIN_ACS712_ADC 34
#define ACS712_SENSITIVITY_V_PER_A                                             \
  0.185f // 0.185 for 5A, 0.100 for 20A, 0.066 for 30A
#define ACS712_DIVIDER_RATIO                                                   \
  0.60f // V_adc / V_acs712 (15k / (10k + 15k) = 0.60)
#define ACS712_ZERO_V                                                          \
  1.50f // Calibrated zero-current ADC voltage (2.5V * 0.60 = 1.50V)

// DHT11 Motor/Enclosure Temperature Sensor (3.3V, 3-pin module has built-in pull-up; 0-50C rated)
#define PIN_DHT11 4
#define DHT_TYPE 11

// 1-Channel 5V Relay Module for Cooling Fan (never connect fan directly to
// GPIO)
#define PIN_RELAY_FAN 26
#define RELAY_ACTIVE_LOW true

// Local Buzzer (offline-capable alarm)
#define PIN_BUZZER 25

// L298N Dual Motor Driver (verify motor current <= 2A continuous; else use
// BTS7960/DRV8871)
#define PIN_MOTOR_IN1 16
#define PIN_MOTOR_IN2 17
#define PIN_MOTOR_ENA 18
#define MOTOR_PWM_CHANNEL 0
#define MOTOR_PWM_FREQ 5000
#define MOTOR_PWM_RES 8
#define MOTOR_DEFAULT_SPEED 190 // 0-255

// --- Configurable Thresholds (verify for your actual motor & mounting) ---
#define FAN_ON_TEMP_C 80.0f
#define FAN_OFF_TEMP_C 30.0f
#define OVERHEAT_MAX_EVENTS 5
#define EXPECTED_JOINT_INTERVAL_MS 2500UL
#define INTERVAL_TOLERANCE_PCT 0.25f
#define MISSING_MARKER_TIMEOUT_MS 6000UL
#define TELEMETRY_INTERVAL_MS 2500UL
