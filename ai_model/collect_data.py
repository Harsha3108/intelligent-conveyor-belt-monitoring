"""collect_data.py - Collect real MPU6050 readings from ESP32 Serial into CSV.

Usage (Real Hardware):
  python collect_data.py --port COM3 --baud 115200 --label Normal --samples 300 --out data/raw_mpu6050.csv

Usage (Software Pipeline Testing ONLY - clearly labelled synthetic data):
  python collect_data.py --synthetic-test --out data/synthetic_test_data.csv
"""

import argparse
import csv
import time
from pathlib import Path
import numpy as np

CSV_HEADER = [
    "timestamp",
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
    "label",
    "data_source",
]


def collect_from_serial(port: str, baud: int, label: str, samples: int, out_path: Path) -> None:
    import serial  # pyserial

    out_path.parent.mkdir(parents=True, exist_ok=True)
    file_exists = out_path.exists()

    print(f"Connecting to {port} at {baud} baud... Collecting {samples} samples for label='{label}'.")
    print("Expected Serial CSV line format from ESP32:")
    print("ax,ay,az,gx,gy,gz,accel_mag,vibration_rms,vibration_std,vibration_peak")

    collected = 0
    with serial.Serial(port, baud, timeout=2) as ser, out_path.open("a", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        if not file_exists:
            writer.writerow(CSV_HEADER)

        while collected < samples:
            raw_line = ser.readline().decode("utf-8", errors="ignore").strip()
            if not raw_line or raw_line.startswith("#"):
                continue
            parts = raw_line.split(",")
            if len(parts) != 10:
                continue
            try:
                vals = [float(x) for x in parts]
            except ValueError:
                continue

            writer.writerow([int(time.time() * 1000), *vals, label, "real_prototype"])
            collected += 1
            if collected % 25 == 0 or collected == samples:
                print(f"Collected {collected}/{samples} real samples...")

    print(f"Saved real prototype readings to {out_path}")


def generate_synthetic_test_data(out_path: Path, samples_per_class: int = 120) -> None:
    """Generate clearly labelled synthetic data ONLY for initial software pipeline testing."""
    rng = np.random.default_rng(42)
    out_path.parent.mkdir(parents=True, exist_ok=True)

    specs = {
        "Normal": {"rms": (0.10, 0.25), "std": (0.03, 0.08), "peak": (0.20, 0.42), "gyro": 2.0},
        "Mild Anomaly": {"rms": (0.42, 0.72), "std": (0.14, 0.26), "peak": (0.75, 1.25), "gyro": 8.0},
        "High Anomaly": {"rms": (0.95, 1.65), "std": (0.32, 0.65), "peak": (1.55, 2.60), "gyro": 22.0},
    }

    with out_path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(CSV_HEADER)

        ts = int(time.time() * 1000)
        for label, cfg in specs.items():
            for _ in range(samples_per_class):
                rms = float(rng.uniform(*cfg["rms"]))
                std = float(rng.uniform(*cfg["std"]))
                peak = float(rng.uniform(*cfg["peak"]))
                ax = float(rng.normal(0.0, rms * 0.6))
                ay = float(rng.normal(0.0, rms * 0.6))
                az = float(1.0 + rng.normal(0.0, rms * 0.4))
                mag = float(np.sqrt(ax**2 + ay**2 + az**2))
                gx = float(rng.normal(0.0, cfg["gyro"]))
                gy = float(rng.normal(0.0, cfg["gyro"]))
                gz = float(rng.normal(0.0, cfg["gyro"] * 0.7))
                ts += 100
                writer.writerow(
                    [ts, round(ax, 4), round(ay, 4), round(az, 4), round(gx, 3), round(gy, 3), round(gz, 3), round(mag, 4), round(rms, 4), round(std, 4), round(peak, 4), label, "synthetic_software_test"]
                )

    print(
        f"[WARNING: SYNTHETIC SOFTWARE TEST DATA] Generated {samples_per_class * 3} rows in {out_path}. "
        "Do NOT report accuracy on this file as real-world prototype accuracy."
    )


def main() -> None:
    parser = argparse.ArgumentParser(description="Collect MPU6050 vibration dataset for Random Forest.")
    parser.add_argument("--port", default="COM3", help="ESP32 Serial port (e.g. COM3)")
    parser.add_argument("--baud", type=int, default=115200, help="Serial baud rate")
    parser.add_argument("--label", choices=["Normal", "Mild Anomaly", "High Anomaly"], default="Normal")
    parser.add_argument("--samples", type=int, default=200, help="Number of samples to collect")
    parser.add_argument("--out", default="data/raw_mpu6050.csv", help="Output CSV path")
    parser.add_argument(
        "--synthetic-test",
        action="store_true",
        help="Generate clearly labelled synthetic data for software pipeline testing ONLY",
    )
    args = parser.parse_args()

    out_path = Path(args.out)
    if args.synthetic_test:
        generate_synthetic_test_data(out_path)
    else:
        collect_from_serial(args.port, args.baud, args.label, args.samples, out_path)


if __name__ == "__main__":
    main()
