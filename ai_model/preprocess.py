"""preprocess.py - Clean raw MPU6050 CSV readings and verify/extract vibration features."""

import argparse
from pathlib import Path
import numpy as np
import pandas as pd

FEATURE_COLUMNS = [
    "ax",
    "ay",
    "az",
    "gx",
    "gy",
    "gz",
    "accel_mag",
    "vibration_rms",
    "vibration_std",
    "vibration_peak",
]
VALID_LABELS = {"Normal", "Mild Anomaly", "High Anomaly"}


def preprocess_dataset(input_csv: Path, output_csv: Path) -> pd.DataFrame:
    df = pd.read_csv(input_csv)

    required = FEATURE_COLUMNS + ["label"]
    missing = [c for c in required if c not in df.columns]
    if missing:
        raise ValueError(f"Missing required columns in {input_csv}: {missing}")

    # Drop invalid/NaN rows and filter to expected classes
    df = df.dropna(subset=required).copy()
    df = df[df["label"].isin(VALID_LABELS)].copy()

    for col in FEATURE_COLUMNS:
        df[col] = pd.to_numeric(df[col], errors="coerce")
    df = df.dropna(subset=FEATURE_COLUMNS)

    # Recompute acceleration magnitude to guarantee consistency
    df["accel_mag"] = np.sqrt(df["ax"] ** 2 + df["ay"] ** 2 + df["az"] ** 2)

    output_csv.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(output_csv, index=False)

    sources = df["data_source"].unique().tolist() if "data_source" in df.columns else ["unknown"]
    print(f"Preprocessed {len(df)} rows -> {output_csv} (data_source={sources})")
    print("Class distribution:\n", df["label"].value_counts().to_string())
    return df


def main() -> None:
    parser = argparse.ArgumentParser(description="Preprocess MPU6050 vibration dataset.")
    parser.add_argument("--input", default="data/raw_mpu6050.csv", help="Input raw CSV path")
    parser.add_argument("--output", default="data/processed_dataset.csv", help="Output processed CSV path")
    args = parser.parse_args()
    preprocess_dataset(Path(args.input), Path(args.output))


if __name__ == "__main__":
    main()
