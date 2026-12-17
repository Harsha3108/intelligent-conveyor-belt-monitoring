"""Firebase Realtime Database service using Firebase Admin SDK.

All data is strictly isolated under /conveyor_monitoring/ and falls back to
an in-memory store when no service account key is present (Phase 2 local dev).
"""

import logging
import time
from pathlib import Path
from typing import Any

from app.config import settings

logger = logging.getLogger(__name__)

try:
    import firebase_admin
    from firebase_admin import credentials, db as rtdb
except ImportError:  # pragma: no cover
    firebase_admin = None
    credentials = None
    rtdb = None


class FirebaseService:
    def __init__(self) -> None:
        self.enabled: bool = False
        self._memory_store: dict[str, Any] = {
            "telemetry": {},
            "alerts": {},
            "camera_captures": [],
            "maintenance_history": [],
            "overheat_state": {"count": 0, "was_overheating": False, "fan_on": False},
        }
        self._init_firebase()

    def _init_firebase(self) -> None:
        sa_path = Path(settings.FIREBASE_SERVICE_ACCOUNT_PATH)
        if firebase_admin is None or not sa_path.exists():
            logger.warning(
                "Firebase Admin SDK not initialized (missing %s). Running in local memory mode.",
                sa_path,
            )
            self.enabled = False
            return

        try:
            if not firebase_admin._apps:
                cred = credentials.Certificate(str(sa_path))
                firebase_admin.initialize_app(
                    cred, {"databaseURL": settings.FIREBASE_DATABASE_URL}
                )
            self.enabled = True
            logger.info("Firebase Admin SDK connected to %s", settings.FIREBASE_DATABASE_URL)
        except Exception as exc:
            logger.error("Firebase Admin initialization error: %s", exc)
            self.enabled = False

    def _ref(self, subpath: str = ""):
        clean = subpath.strip("/")
        full_path = f"{settings.FIREBASE_ROOT_NODE}/{clean}" if clean else settings.FIREBASE_ROOT_NODE
        return rtdb.reference(full_path)

    def write_telemetry(self, payload: dict[str, Any]) -> None:
        self._memory_store["telemetry"] = payload
        if self.enabled:
            self._ref("telemetry").set(payload)
            self._ref("latest_status").set(
                {
                    "systemOnline": payload.get("systemOnline", True),
                    "motorRunning": payload.get("motorRunning", True),
                    "jointStatus": payload.get("jointStatus", "Normal"),
                    "temperatureC": payload.get("temperatureC"),
                    "currentA": payload.get("currentA"),
                    "fanOn": payload.get("fanOn", False),
                    "aiVibrationClass": payload.get("aiVibrationClass"),
                    "updatedAt": payload.get("timestamp", int(time.time() * 1000)),
                }
            )

    def get_latest_telemetry(self) -> dict[str, Any]:
        if self.enabled:
            return self._ref("telemetry").get() or {}
        return self._memory_store["telemetry"]

    def get_overheat_state(self) -> dict[str, Any]:
        if self.enabled:
            data = self._ref("overheat_state").get()
            if isinstance(data, dict):
                return data
        return self._memory_store["overheat_state"]

    def save_overheat_state(self, state: dict[str, Any]) -> None:
        self._memory_store["overheat_state"] = state
        if self.enabled:
            self._ref("overheat_state").set(state)

    def save_alert(self, alert: dict[str, Any]) -> None:
        alert_id = alert["id"]
        self._memory_store["alerts"][alert_id] = alert
        if self.enabled:
            self._ref(f"alerts/{alert_id}").set(alert)

    def list_alerts(self, limit: int = 30) -> list[dict[str, Any]]:
        if self.enabled:
            raw = self._ref("alerts").get() or {}
            items = list(raw.values())
        else:
            items = list(self._memory_store["alerts"].values())
        items.sort(key=lambda x: x.get("timestamp", 0), reverse=True)
        return items[:limit]

    def acknowledge_alert(self, alert_id: str) -> bool:
        ack_data = {"acknowledged": True, "acknowledgedAt": int(time.time() * 1000)}
        if alert_id in self._memory_store["alerts"]:
            self._memory_store["alerts"][alert_id].update(ack_data)
        if self.enabled:
            ref = self._ref(f"alerts/{alert_id}")
            if ref.get() is None:
                return False
            ref.update(ack_data)
            return True
        return alert_id in self._memory_store["alerts"]

    def save_camera_record(self, record: dict[str, Any]) -> None:
        self._memory_store["camera_captures"].insert(0, record)
        self._memory_store["camera_captures"] = self._memory_store["camera_captures"][:20]
        if self.enabled:
            self._ref("camera_latest").set(record)
            self._ref("camera_history").push(record)

    def get_camera_history(self, limit: int = 10) -> list[dict[str, Any]]:
        if self.enabled:
            raw = self._ref("camera_history").get() or {}
            items = list(raw.values())
            items.sort(key=lambda x: x.get("capturedAt", 0), reverse=True)
            return items[:limit]
        return self._memory_store["camera_captures"][:limit]

    def add_maintenance_note(self, entry: dict[str, Any]) -> dict[str, Any]:
        self._memory_store["maintenance_history"].insert(0, entry)
        if self.enabled:
            self._ref("maintenance_history").push(entry)
        return entry

    def get_maintenance_history(self) -> list[dict[str, Any]]:
        if self.enabled:
            raw = self._ref("maintenance_history").get() or {}
            items = list(raw.values())
            items.sort(key=lambda x: x.get("timestamp", 0), reverse=True)
            return items
        return self._memory_store["maintenance_history"]


firebase_service = FirebaseService()

