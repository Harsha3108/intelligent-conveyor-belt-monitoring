"""Vibration anomaly ML service using trained Joblib Random Forest or safe threshold fallback."""

import logging
import numpy as np

from app.config import settings
from app.schemas import SensorTelemetryIn, VibrationPredictionOut

logger = logging.getLogger(__name__)

try:
    import joblib
except ImportError:  # pragma: no cover
    joblib = None


class MLService:
    def __init__(self) -> None:
        self.model = None
        self.load_model()

    def load_model(self) -> None:
        if joblib is not None and settings.RF_MODEL_PATH.exists():
            try:
                self.model = joblib.load(settings.RF_MODEL_PATH)
                logger.info("Loaded Random Forest model from %s", settings.RF_MODEL_PATH)
            except Exception as exc:
                logger.error("Failed to load RF model: %s", exc)
                self.model = None
        else:
            logger.info(
                "No trained RF model at %s yet; using threshold_fallback mode until Phase 4.",
                settings.RF_MODEL_PATH,
            )

    def predict_vibration(self, data: SensorTelemetryIn) -> VibrationPredictionOut:
        features = np.array(
            [
                [
                    data.ax,
                    data.ay,
                    data.az,
                    data.gx,
                    data.gy,
                    data.gz,
                    data.accelMag,
                    data.vibrationRms,
                    data.vibrationStd,
                    data.vibrationPeak,
                ]
            ],
            dtype=float,
        )

        if self.model is not None:
            pred = self.model.predict(features)[0]
            conf = 0.90
            if hasattr(self.model, "predict_proba"):
                probs = self.model.predict_proba(features)[0]
                conf = float(np.max(probs))
            return VibrationPredictionOut(
                aiVibrationClass=str(pred),
                confidence=round(conf * 100.0, 1),
                modelMode="trained_rf",
            )

        # Deterministic baseline fallback before Phase 4 model training
        if data.vibrationRms >= 0.9 or data.vibrationPeak >= 1.6:
            label, conf = "High Anomaly", 85.0
        elif data.vibrationRms >= 0.4 or data.vibrationPeak >= 0.8:
            label, conf = "Mild Anomaly", 78.0
        else:
            label, conf = "Normal", 88.0

        return VibrationPredictionOut(
            aiVibrationClass=label,
            confidence=conf,
            modelMode="threshold_fallback",
        )


ml_service = MLService()

