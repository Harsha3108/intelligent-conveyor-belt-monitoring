"""Pydantic schemas for telemetry, AI predictions, camera inspection, alerts, and maintenance."""

from typing import Optional, Literal
from pydantic import BaseModel, Field


JointStatus = Literal[
    "Normal",
    "Abnormal Detection Interval",
    "Missing Marker Detection",
    "Monitoring Error",
]

VibrationClass = Literal["Normal", "Mild Anomaly", "High Anomaly"]
DamageClass = Literal["Healthy", "Minor Damage", "Moderate Damage", "Severe Damage"]


class SensorTelemetryIn(BaseModel):
    timestamp: Optional[int] = None
    systemOnline: bool = True
    motorRunning: bool = True
    rssiDbm: int = -60

    # LM393 3144 Hall Effect Sensor
    hallDetections: int = Field(ge=0)
    jointIntervalMs: int = Field(ge=0)
    expectedIntervalMs: int = Field(gt=0, default=2500)
    missingDetections: int = Field(ge=0, default=0)
    jointStatus: JointStatus = "Normal"

    # MPU6050 6-axis IMU (only vibration sensor)
    ax: float
    ay: float
    az: float
    gx: float
    gy: float
    gz: float
    accelMag: float
    vibrationRms: float = Field(ge=0.0)
    vibrationStd: float = Field(ge=0.0)
    vibrationPeak: float = Field(ge=0.0)

    # ACS712 Current & DHT11 Temperature
    currentA: float = Field(ge=0.0)
    temperatureC: float
    fanOn: Optional[bool] = None
    buzzerActive: Optional[bool] = None


class VibrationPredictionOut(BaseModel):
    aiVibrationClass: VibrationClass
    confidence: float
    modelMode: Literal["trained_rf", "threshold_fallback"]


class ImageInspectionOut(BaseModel):
    cameraDamageClass: DamageClass
    confidence: float
    imageUrl: str
    capturedAt: int
    mode: Literal["baseline_comparison", "demonstration_mode"]
    note: str


class AlertRecord(BaseModel):
    id: str
    key: str
    severity: Literal["info", "warning", "critical"]
    sensor: str
    message: str
    timestamp: int
    acknowledged: bool = False
    smsSent: bool = False


class MaintenanceNoteIn(BaseModel):
    condition: Literal["Healthy", "Needs Inspection", "Repaired"]
    note: str = Field(min_length=2, max_length=500)

