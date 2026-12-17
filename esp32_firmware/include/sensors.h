#pragma once
#include <Arduino.h>

struct TelemetrySnapshot {
  bool systemOnline;
  bool motorRunning;
  int rssiDbm;

  unsigned long hallDetections;
  unsigned long jointIntervalMs;
  unsigned long expectedIntervalMs;
  unsigned long missingDetections;
  String jointStatus;  // Normal | Abnormal Detection Interval | Missing Marker Detection | Monitoring Error

  float ax, ay, az;
  float gx, gy, gz;
  float accelMag;
  float vibrationRms;
  float vibrationStd;
  float vibrationPeak;

  float currentA;
  float temperatureC;
  bool fanOn;
  bool buzzerActive;
  bool mpuOk;
  bool tempOk;
};

void initSensors();
void updateHallSensor();
TelemetrySnapshot readAllSensors(bool fanOn, bool buzzerActive);
