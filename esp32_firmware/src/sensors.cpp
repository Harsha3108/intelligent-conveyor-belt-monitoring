#include "sensors.h"
#include "config.h"

#include <Wire.h>
#include <Adafruit_MPU6050.h>
#include <Adafruit_Sensor.h>
#include <DHT.h>
#include <math.h>

static Adafruit_MPU6050 mpu;
static DHT dht(PIN_DHT11, DHT11);

static bool g_mpuOk = false;
static bool g_tempOk = false;

static volatile unsigned long g_hallDetections = 0;
static volatile unsigned long g_lastHallMs = 0;
static volatile unsigned long g_prevHallMs = 0;
static volatile unsigned long g_lastIntervalMs = EXPECTED_JOINT_INTERVAL_MS;
static unsigned long g_missingDetections = 0;
static unsigned long g_lastMissingCheckMs = 0;

void IRAM_ATTR onHallTrigger() {
  unsigned long now = millis();
  if (now - g_lastHallMs > 120) {  // debounce 120ms
    g_prevHallMs = g_lastHallMs;
    g_lastHallMs = now;
    if (g_prevHallMs > 0) {
      g_lastIntervalMs = g_lastHallMs - g_prevHallMs;
    }
    g_hallDetections = g_hallDetections + 1;
  }
}

void initSensors() {
  pinMode(PIN_HALL_SENSOR, HALL_ACTIVE_LOW ? INPUT_PULLUP : INPUT);
#if !SIMULATION_MODE
  attachInterrupt(digitalPinToInterrupt(PIN_HALL_SENSOR), onHallTrigger, HALL_ACTIVE_LOW ? FALLING : RISING);

  Wire.begin(PIN_I2C_SDA, PIN_I2C_SCL);
  g_mpuOk = mpu.begin();
  if (g_mpuOk) {
    mpu.setAccelerometerRange(MPU6050_RANGE_4_G);
    mpu.setGyroRange(MPU6050_RANGE_250_DEG);
    mpu.setFilterBandwidth(MPU6050_BAND_21_HZ);
    Serial.println("[SENSORS] MPU6050 initialized.");
  } else {
    Serial.println("[SENSORS] ERROR: MPU6050 not detected on I2C!");
  }

  dht.begin();
  g_tempOk = true;
  Serial.println("[SENSORS] DHT11 temperature sensor initialized.");
#else
  g_mpuOk = true;
  g_tempOk = true;
  g_lastHallMs = millis();
  Serial.println("[SENSORS] Running in SIMULATION_MODE=1 (bench test without physical sensors).");
#endif
}

void updateHallSensor() {
#if SIMULATION_MODE
  unsigned long now = millis();
  if (now - g_lastHallMs >= EXPECTED_JOINT_INTERVAL_MS) {
    g_prevHallMs = g_lastHallMs;
    g_lastHallMs = now;
    g_lastIntervalMs = EXPECTED_JOINT_INTERVAL_MS + random(-40, 41);
    g_hallDetections = g_hallDetections + 1;
  }
#endif
}

static float readCalibratedCurrentA() {
#if SIMULATION_MODE
  return 1.42f + (random(-12, 13) / 100.0f);
#else
  const int samples = 30;
  float sumSq = 0.0f;
  for (int i = 0; i < samples; i++) {
    int raw = analogRead(PIN_ACS712_ADC);
    float vAdc = (raw / 4095.0f) * 3.3f;
    float deltaV = (vAdc - ACS712_ZERO_V) / ACS712_DIVIDER_RATIO;
    float amps = deltaV / ACS712_SENSITIVITY_V_PER_A;
    sumSq += amps * amps;
    delay(2);
  }
  return sqrtf(sumSq / samples);
#endif
}

TelemetrySnapshot readAllSensors(bool fanOn, bool buzzerActive) {
  TelemetrySnapshot snap{};
  snap.systemOnline = true;
  snap.motorRunning = true;
  snap.expectedIntervalMs = EXPECTED_JOINT_INTERVAL_MS;
  snap.fanOn = fanOn;
  snap.buzzerActive = buzzerActive;

  unsigned long now = millis();
  unsigned long sinceLast = now - g_lastHallMs;

  if (sinceLast > MISSING_MARKER_TIMEOUT_MS && now - g_lastMissingCheckMs > MISSING_MARKER_TIMEOUT_MS) {
    g_missingDetections++;
    g_lastMissingCheckMs = now;
    snap.jointStatus = "Missing Marker Detection";
  } else {
    float minOk = EXPECTED_JOINT_INTERVAL_MS * (1.0f - INTERVAL_TOLERANCE_PCT);
    float maxOk = EXPECTED_JOINT_INTERVAL_MS * (1.0f + INTERVAL_TOLERANCE_PCT);
    if (g_lastIntervalMs < minOk || g_lastIntervalMs > maxOk) {
      snap.jointStatus = "Abnormal Detection Interval";
    } else {
      snap.jointStatus = "Normal";
    }
  }

  snap.hallDetections = g_hallDetections;
  snap.jointIntervalMs = (snap.jointStatus == "Missing Marker Detection") ? 0 : g_lastIntervalMs;
  snap.missingDetections = g_missingDetections;

#if SIMULATION_MODE
  snap.mpuOk = true;
  snap.tempOk = true;
  snap.ax = random(-5, 6) / 100.0f;
  snap.ay = random(-5, 6) / 100.0f;
  snap.az = 0.98f + random(-3, 4) / 100.0f;
  snap.gx = random(-15, 16) / 10.0f;
  snap.gy = random(-15, 16) / 10.0f;
  snap.gz = random(-10, 11) / 10.0f;
  snap.accelMag = sqrtf(snap.ax * snap.ax + snap.ay * snap.ay + snap.az * snap.az);
  snap.vibrationRms = 0.16f + random(0, 8) / 100.0f;
  snap.vibrationStd = snap.vibrationRms * 0.35f;
  snap.vibrationPeak = snap.vibrationRms + 0.14f;
  snap.temperatureC = 41.5f + random(-10, 15) / 10.0f;
#else
  snap.mpuOk = g_mpuOk;
  if (g_mpuOk) {
    const int N = 25;
    float dynVals[N];
    float sumSq = 0.0f, sum = 0.0f, peak = 0.0f;
    sensors_event_t a, g, temp;

    for (int i = 0; i < N; i++) {
      mpu.getEvent(&a, &g, &temp);
      float axG = a.acceleration.x / 9.80665f;
      float ayG = a.acceleration.y / 9.80665f;
      float azG = a.acceleration.z / 9.80665f;
      float mag = sqrtf(axG * axG + ayG * ayG + azG * azG);
      float dyn = fabsf(mag - 1.0f);
      dynVals[i] = dyn;
      sum += dyn;
      sumSq += dyn * dyn;
      if (dyn > peak) peak = dyn;

      if (i == N - 1) {
        snap.ax = axG;
        snap.ay = ayG;
        snap.az = azG;
        snap.gx = g.gyro.x * 57.2958f;
        snap.gy = g.gyro.y * 57.2958f;
        snap.gz = g.gyro.z * 57.2958f;
        snap.accelMag = mag;
      }
      delay(4);
    }
    float mean = sum / N;
    float varSum = 0.0f;
    for (int i = 0; i < N; i++) {
      float d = dynVals[i] - mean;
      varSum += d * d;
    }
    snap.vibrationRms = sqrtf(sumSq / N);
    snap.vibrationStd = sqrtf(varSum / N);
    snap.vibrationPeak = peak;
  } else {
    snap.jointStatus = "Monitoring Error";
  }

  float tC = dht.readTemperature();
  if (isnan(tC) || tC < -10.0f || tC > 120.0f) {
    snap.tempOk = false;
    snap.temperatureC = 0.0f;
  } else {
    snap.tempOk = true;
    snap.temperatureC = tC;
  }
#endif

  snap.currentA = readCalibratedCurrentA();
  return snap;
}
