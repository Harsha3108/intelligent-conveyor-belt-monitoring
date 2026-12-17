"""Application configuration loaded from environment variables."""

import os
from pathlib import Path
from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / ".env")


class Settings:
    FIREBASE_DATABASE_URL: str = os.getenv(
        "FIREBASE_DATABASE_URL",
        "https://conveyor-7bf50-default-rtdb.asia-southeast1.firebasedatabase.app",
    )
    FIREBASE_SERVICE_ACCOUNT_PATH: str = os.getenv(
        "FIREBASE_SERVICE_ACCOUNT_PATH",
        str(BASE_DIR / "secrets" / "firebase-service-account.json"),
    )
    FIREBASE_ROOT_NODE: str = "/conveyor_monitoring"

    # Twilio SMS (optional)
    TWILIO_ACCOUNT_SID: str = os.getenv("TWILIO_ACCOUNT_SID", "")
    TWILIO_AUTH_TOKEN: str = os.getenv("TWILIO_AUTH_TOKEN", "")
    TWILIO_FROM_NUMBER: str = os.getenv("TWILIO_FROM_NUMBER", "")
    OWNER_PHONE_NUMBER: str = os.getenv("OWNER_PHONE_NUMBER", "")

    # Thermal & Alert Thresholds (configurable)
    FAN_ON_TEMP_C: float = float(os.getenv("FAN_ON_TEMP_C", "80.0"))
    FAN_OFF_TEMP_C: float = float(os.getenv("FAN_OFF_TEMP_C", "30.0"))
    OVERHEAT_MAX_EVENTS: int = int(os.getenv("OVERHEAT_MAX_EVENTS", "5"))
    ALERT_COOLDOWN_SEC: int = int(os.getenv("ALERT_COOLDOWN_SEC", "60"))

    # Paths
    IMAGE_STORAGE_DIR: Path = Path(
        os.getenv("IMAGE_STORAGE_DIR", str(BASE_DIR / "uploaded_images"))
    )
    RF_MODEL_PATH: Path = Path(
        os.getenv(
            "RF_MODEL_PATH",
            str(BASE_DIR.parent / "ai_model" / "models" / "rf_vibration_model.joblib"),
        )
    )
    BASELINE_BELT_IMAGE_PATH: Path = Path(
        os.getenv(
            "BASELINE_BELT_IMAGE_PATH",
            str(BASE_DIR / "baseline" / "healthy_belt.jpg"),
        )
    )

    ALLOWED_ORIGINS: list[str] = [
        o.strip()
        for o in os.getenv("ALLOWED_ORIGINS", "*").split(",")
        if o.strip()
    ]


settings = Settings()
settings.IMAGE_STORAGE_DIR.mkdir(parents=True, exist_ok=True)

