"""Notification service with alert deduplication, cooldowns, and optional Twilio SMS."""

import logging
import time
from typing import Literal

from app.config import settings
from app.services.firebase_service import firebase_service

logger = logging.getLogger(__name__)

try:
    from twilio.rest import Client as TwilioClient
except ImportError:  # pragma: no cover
    TwilioClient = None


class NotificationService:
    def __init__(self) -> None:
        self._last_sent: dict[str, float] = {}
        self._twilio = None
        if (
            TwilioClient is not None
            and settings.TWILIO_ACCOUNT_SID
            and settings.TWILIO_AUTH_TOKEN
            and settings.TWILIO_FROM_NUMBER
            and settings.OWNER_PHONE_NUMBER
        ):
            self._twilio = TwilioClient(
                settings.TWILIO_ACCOUNT_SID, settings.TWILIO_AUTH_TOKEN
            )

    def _send_sms(self, body: str) -> bool:
        if self._twilio is None:
            logger.info("[SMS Disabled/Unconfigured] Would send to owner: %s", body)
            return False
        try:
            self._twilio.messages.create(
                body=body,
                from_=settings.TWILIO_FROM_NUMBER,
                to=settings.OWNER_PHONE_NUMBER,
            )
            return True
        except Exception as exc:
            logger.error("Twilio SMS failed: %s", exc)
            return False

    def trigger_alert(
        self,
        key: str,
        severity: Literal["info", "warning", "critical"],
        sensor: str,
        message: str,
        send_sms: bool = False,
    ) -> dict | None:
        """Create and store a deduplicated alert respecting cooldown."""
        now_sec = time.time()
        last = self._last_sent.get(key, 0.0)
        if now_sec - last < settings.ALERT_COOLDOWN_SEC:
            return None

        self._last_sent[key] = now_sec
        ts_ms = int(now_sec * 1000)
        sms_sent = self._send_sms(f"[ConveyorGuard {severity.upper()}] {message}") if send_sms else False

        alert = {
            "id": f"alt_{ts_ms}_{key}",
            "key": key,
            "severity": severity,
            "sensor": sensor,
            "message": message,
            "timestamp": ts_ms,
            "acknowledged": False,
            "smsSent": sms_sent,
        }
        firebase_service.save_alert(alert)
        return alert


notification_service = NotificationService()

