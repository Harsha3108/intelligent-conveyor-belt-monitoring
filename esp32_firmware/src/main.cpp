#include <Arduino.h>
#include "config.h"
#include "sensors.h"
#include "wifi_client.h"

static bool g_fanOn = false;
static bool g_buzzerActive = false;
static bool g_wasOverheating = false;
static int g_overheatCount = 0;
static unsigned long g_lastTelemetryMs = 0;

static void setRelayFan(bool on) {
  g_fanOn = on;
  int level = RELAY_ACTIVE_LOW ? (on ? LOW : HIGH) : (on ? HIGH : LOW);
  digitalWrite(PIN_RELAY_FAN, level);
}

static void setBuzzer(bool on) {
  g_buzzerActive = on;
  digitalWrite(PIN_BUZZER, on ? HIGH : LOW);
}

static void startMotorPWM() {
  pinMode(PIN_MOTOR_IN1, OUTPUT);
  pinMode(PIN_MOTOR_IN2, OUTPUT);
  digitalWrite(PIN_MOTOR_IN1, HIGH);
  digitalWrite(PIN_MOTOR_IN2, LOW);
  ledcAttach(PIN_MOTOR_ENA, MOTOR_PWM_FREQ, MOTOR_PWM_RES);
  ledcWrite(PIN_MOTOR_ENA, MOTOR_DEFAULT_SPEED);
}

void setup() {
  Serial.begin(115200);
  delay(400);
  Serial.println("\n=== ConveyorGuard AI - ESP32 Controller Booting ===");

  pinMode(PIN_RELAY_FAN, OUTPUT);
  setRelayFan(false);
  pinMode(PIN_BUZZER, OUTPUT);
  setBuzzer(false);

  startMotorPWM();
  initSensors();
  initNetwork();
}

void loop() {
  updateHallSensor();
  ensureWiFiConnected();

  unsigned long now = millis();
  if (now - g_lastTelemetryMs >= TELEMETRY_INTERVAL_MS) {
    g_lastTelemetryMs = now;

    TelemetrySnapshot snap = readAllSensors(g_fanOn, g_buzzerActive);

    // Local offline-safe cooling fan hysteresis: ON >= 80°C, OFF <= 30°C
    if (snap.tempOk) {
      if (snap.temperatureC >= FAN_ON_TEMP_C) {
        setRelayFan(true);
        if (!g_wasOverheating) {
          g_overheatCount++;
          g_wasOverheating = true;
          Serial.printf("[SAFETY] Overheat event #%d (>= %.1f°C). Fan ON.\n", g_overheatCount, FAN_ON_TEMP_C);
        }
      } else if (snap.temperatureC <= FAN_OFF_TEMP_C) {
        setRelayFan(false);
        g_wasOverheating = false;
      } else {
        g_wasOverheating = false;
      }
    }

    // Local offline-safe buzzer trigger
    bool anomaly = (snap.jointStatus != "Normal") ||
                   (snap.vibrationRms >= 0.90f) ||
                   (snap.tempOk && snap.temperatureC >= FAN_ON_TEMP_C);
    setBuzzer(anomaly);

    snap.fanOn = g_fanOn;
    snap.buzzerActive = g_buzzerActive;

    // Serial CSV debug line (compatible with ai_model/collect_data.py)
    Serial.printf(
        "DATA: %.4f,%.4f,%.4f,%.3f,%.3f,%.3f,%.4f,%.4f,%.4f,%.4f | Temp=%.1fC Fan=%s Joint=%s\n",
        snap.ax, snap.ay, snap.az, snap.gx, snap.gy, snap.gz,
        snap.accelMag, snap.vibrationRms, snap.vibrationStd, snap.vibrationPeak,
        snap.temperatureC, g_fanOn ? "ON" : "OFF", snap.jointStatus.c_str()
    );

    postTelemetryToBackend(snap);
  }
}
