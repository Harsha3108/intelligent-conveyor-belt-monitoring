#pragma once
#include <Arduino.h>
#include "sensors.h"

void initNetwork();
void ensureWiFiConnected();
bool postTelemetryToBackend(const TelemetrySnapshot& snap);
