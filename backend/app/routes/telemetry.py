"""Telemetry, status, alerts, and maintenance API routes."""

import time
from fastapi import APIRouter, HTTPException

from app.config import settings
from app.schemas import MaintenanceNoteIn, SensorTelemetryIn
from app.services.firebase_service import firebase_service
from app.services.ml_service import ml_service
from app.services.notification_service import notification_service

router = APIRouter(prefix="/api", tags=["Telemetry & Monitoring"])


@router.post("/telemetry")
def ingest_telemetry(payload: SensorTelemetryIn):
    """Ingest ESP32 telemetry, run Random Forest vibration inference, evaluate fan/overheat rules, and sync to Firebase."""
    ts_ms = payload.timestamp or int(time.time() * 1000)

    # 1. Run ML vibration prediction
    vib_pred = ml_service.predict_vibration(payload)

    # 2. Evaluate cooling fan hysteresis & >5 overheat events rule
    oh_state = firebase_service.get_overheat_state()
    fan_on = bool(oh_state.get("fan_on", False))
    was_overheating = bool(oh_state.get("was_overheating", False))
    overheat_count = int(oh_state.get("count", 0))

    if payload.temperatureC >= settings.FAN_ON_TEMP_C:
        fan_on = True
        if not was_overheating:
            overheat_count += 1
            was_overheating = True
            notification_service.trigger_alert(
                key="motor_overheat",
                severity="critical",
                sensor="DHT11",
                message=f"Motor temperature reached {payload.temperatureC:.1f}°C (>= {settings.FAN_ON_TEMP_C}°C). Cooling fan ON (event #{overheat_count}).",
                send_sms=(overheat_count > settings.OVERHEAT_MAX_EVENTS),
            )
            if overheat_count > settings.OVERHEAT_MAX_EVENTS:
                notification_service.trigger_alert(
                    key="motor_overheat_owner_warning",
                    severity="critical",
                    sensor="DHT11",
                    message=(
                        f"OWNER WARNING: Motor exceeded {settings.FAN_ON_TEMP_C}°C "
                        f"{overheat_count} times (>{settings.OVERHEAT_MAX_EVENTS}). "
                        "Motor is overheating and may cause motor damage in a few days!"
                    ),
                    send_sms=True,
                )
    elif payload.temperatureC <= settings.FAN_OFF_TEMP_C:
        fan_on = False
        was_overheating = False
    else:
        was_overheating = False

    firebase_service.save_overheat_state(
        {
            "count": overheat_count,
            "was_overheating": was_overheating,
            "fan_on": fan_on,
        }
    )

    # 3. Evaluate joint, vibration, and current alerts
    if payload.jointStatus == "Abnormal Detection Interval":
        notification_service.trigger_alert(
            key="abnormal_joint_interval",
            severity="warning",
            sensor="LM393 3144 Hall",
            message=f"Abnormal belt joint interval ({payload.jointIntervalMs} ms vs {payload.expectedIntervalMs} ms expected).",
        )
    elif payload.jointStatus == "Missing Marker Detection":
        notification_service.trigger_alert(
            key="missing_marker",
            severity="critical",
            sensor="LM393 3144 Hall",
            message="Missing magnetic marker detection! Inspect belt joint and Hall sensor alignment (missing marker != confirmed rupture).",
            send_sms=True,
        )
    elif payload.jointStatus == "Monitoring Error":
        notification_service.trigger_alert(
            key="hall_monitoring_error",
            severity="critical",
            sensor="LM393 3144 Hall",
            message="Hall sensor monitoring error detected.",
        )

    if vib_pred.aiVibrationClass == "High Anomaly":
        notification_service.trigger_alert(
            key="high_vibration",
            severity="critical",
            sensor="MPU6050",
            message=f"High vibration anomaly detected (RMS={payload.vibrationRms:.2f}g, Peak={payload.vibrationPeak:.2f}g).",
            send_sms=True,
        )

    if payload.currentA >= 3.0:
        notification_service.trigger_alert(
            key="high_motor_current",
            severity="warning",
            sensor="ACS712",
            message=f"Abnormal motor current detected: {payload.currentA:.2f} A.",
        )

    record = payload.model_dump()
    record["timestamp"] = ts_ms
    record["fanOn"] = fan_on
    record["overheatCount"] = overheat_count
    record["aiVibrationClass"] = vib_pred.aiVibrationClass
    record["aiVibConfidence"] = vib_pred.confidence
    record["aiModelMode"] = vib_pred.modelMode

    firebase_service.write_telemetry(record)

    return {
        "status": "ok",
        "fanOn": fan_on,
        "overheatCount": overheat_count,
        "prediction": vib_pred.model_dump(),
    }


@router.get("/status")
def get_status():
    return {
        "telemetry": firebase_service.get_latest_telemetry(),
        "overheatState": firebase_service.get_overheat_state(),
        "firebaseConnected": firebase_service.enabled,
    }


@router.get("/alerts")
def get_alerts(limit: int = 30):
    return {"alerts": firebase_service.list_alerts(limit=limit)}


@router.post("/alerts/{alert_id}/ack")
def acknowledge_alert(alert_id: str):
    ok = firebase_service.acknowledge_alert(alert_id)
    if not ok:
        raise HTTPException(status_code=404, detail="Alert not found")
    return {"status": "acknowledged", "alertId": alert_id}


@router.get("/maintenance")
def list_maintenance():
    return {"entries": firebase_service.get_maintenance_history()}


@router.post("/maintenance")
def create_maintenance_note(body: MaintenanceNoteIn):
    entry = {
        "timestamp": int(time.time() * 1000),
        "date": time.strftime("%Y-%m-%d %H:%M:%S"),
        "condition": body.condition,
        "note": body.note,
    }
    return {"entry": firebase_service.add_maintenance_note(entry)}
