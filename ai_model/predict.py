"""predict.py - Run inference using the saved Random Forest Joblib model."""

import argparse
from pathlib import Path
import joblib
import numpy as np


def predict_sample(
    model_path: Path,
    ax: float,
    ay: float,
    az: float,
    gx: float,
    gy: float,
    gz: float,
    accel_mag: float,
    vibration_rms: float,
    vibration_std: float,
    vibration_peak: float,
) -> tuple[str, float]:
    clf = joblib.load(model_path)
    features = np.array(
        [[ax, ay, az, gx, gy, gz, accel_mag, vibration_rms, vibration_std, vibration_peak]],
        dtype=float,
    )
    pred = str(clf.predict(features)[0])
    conf = 100.0
    if hasattr(clf, "predict_proba"):
        conf = float(np.max(clf.predict_proba(features)[0]) * 100.0)
    return pred, round(conf, 1)


def main() -> None:
    parser = argparse.ArgumentParser(description="Predict conveyor vibration anomaly class.")
    parser.add_argument("--model", default="models/rf_vibration_model.joblib")
    parser.add_argument("--ax", type=float, default=0.02)
    parser.add_argument("--ay", type=float, default=-0.01)
    parser.add_argument("--az", type=float, default=0.99)
    parser.add_argument("--gx", type=float, default=0.5)
    parser.add_argument("--gy", type=float, default=-0.3)
    parser.add_argument("--gz", type=float, default=0.1)
    parser.add_argument("--mag", type=float, default=1.01)
    parser.add_argument("--rms", type=float, default=0.18)
    parser.add_argument("--std", type=float, default=0.06)
    parser.add_argument("--peak", type=float, default=0.31)
    args = parser.parse_args()

    label, conf = predict_sample(
        Path(args.model),
        args.ax,
        args.ay,
        args.az,
        args.gx,
        args.gy,
        args.gz,
        args.mag,
        args.rms,
        args.std,
        args.peak,
    )
    print(f"Prediction: {label} (Confidence: {conf}%)")


if __name__ == "__main__":
    main()
