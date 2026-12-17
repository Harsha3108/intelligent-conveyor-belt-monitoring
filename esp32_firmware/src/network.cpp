#include <Arduino.h>
#include <WiFi.h>
#include <HTTPClient.h>
#include <ArduinoJson.h>
#include "wifi_client.h"
#include "config.h"

static unsigned long g_lastReconnectAttempt = 0;

void initNetwork() {
  WiFi.mode(WIFI_STA);
  WiFi.begin(WIFI_SSID, WIFI_PASSWORD);
  Serial.printf("[WIFI] Connecting to %s", WIFI_SSID);

  unsigned long start = millis();
  while (WiFi.status() != WL_CONNECTED && millis() - start < 8000) {
    delay(250);
    Serial.print(".");
  }
  Serial.println();

  if (WiFi.status() == WL_CONNECTED) {
    Serial.print("[WIFI] Connected! IP: ");
    Serial.println(WiFi.localIP());
  } else {
    Serial.println("[WIFI] Offline at boot — local safety & fan control remain active.");
  }
}

void ensureWiFiConnected() {
  if (WiFi.status() == WL_CONNECTED) return;
  unsigned long now = millis();
  if (now - g_lastReconnectAttempt >= 10000) {
    g_lastReconnectAttempt = now;
    Serial.println("[WIFI] Reconnecting...");
    WiFi.disconnect();
    WiFi.begin(WIFI_SSID, WIFI_PASSWORD);
  }
}

bool postTelemetryToBackend(const TelemetrySnapshot& snap) {
  if (WiFi.status() != WL_CONNECTED) return false;

  HTTPClient http;
  http.begin(BACKEND_TELEMETRY_URL);
  http.addHeader("Content-Type", "application/json");
  http.setTimeout(10000);

  JsonDocument doc;
  doc["systemOnline"] = snap.systemOnline;
  doc["motorRunning"] = snap.motorRunning;
  doc["rssiDbm"] = WiFi.RSSI();
  doc["hallDetections"] = snap.hallDetections;
  doc["jointIntervalMs"] = snap.jointIntervalMs;
  doc["expectedIntervalMs"] = snap.expectedIntervalMs;
  doc["missingDetections"] = snap.missingDetections;
  doc["jointStatus"] = snap.jointStatus;

  doc["ax"] = snap.ax;
  doc["ay"] = snap.ay;
  doc["az"] = snap.az;
  doc["gx"] = snap.gx;
  doc["gy"] = snap.gy;
  doc["gz"] = snap.gz;
  doc["accelMag"] = snap.accelMag;
  doc["vibrationRms"] = snap.vibrationRms;
  doc["vibrationStd"] = snap.vibrationStd;
  doc["vibrationPeak"] = snap.vibrationPeak;

  doc["currentA"] = snap.currentA;
  doc["temperatureC"] = snap.temperatureC;
  doc["fanOn"] = snap.fanOn;
  doc["buzzerActive"] = snap.buzzerActive;

  String body;
  serializeJson(doc, body);

  int code = http.POST(body);
  http.end();

  if (code >= 200 && code < 300) {
    Serial.printf("[HTTP] Telemetry sent OK (%d)\n", code);
    return true;
  }
  Serial.printf("[HTTP] Telemetry POST failed: %d\n", code);
  return false;
}
