"""train_model.py - Train Random Forest classifier on MPU6050 features and save with Joblib."""

import argparse
from pathlib import Path
import joblib
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, classification_report
from sklearn.model_selection import train_test_split

from preprocess import FEATURE_COLUMNS


def train_random_forest(
    dataset_csv: Path,
    model_out: Path,
    n_estimators: int = 150,
    test_size: float = 0.2,
    random_state: int = 42,
) -> None:
    df = pd.read_csv(dataset_csv)
    X = df[FEATURE_COLUMNS].values
    y = df["label"].values

    sources = df["data_source"].unique().tolist() if "data_source" in df.columns else ["unknown"]
    if "synthetic_software_test" in sources:
        print("=" * 70)
        print("NOTICE: Training on SYNTHETIC SOFTWARE-TEST DATA.")
        print("Metrics below verify software pipeline only — NOT real-world accuracy.")
        print("=" * 70)

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=test_size, random_state=random_state, stratify=y
    )

    clf = RandomForestClassifier(
        n_estimators=n_estimators,
        max_depth=12,
        min_samples_split=4,
        random_state=random_state,
        n_jobs=-1,
    )
    clf.fit(X_train, y_train)

    y_pred = clf.predict(X_test)
    acc = accuracy_score(y_test, y_pred)
    print(f"Validation Accuracy ({sources}): {acc * 100:.2f}%")
    print("\nClassification Report:\n", classification_report(y_test, y_pred))

    model_out.parent.mkdir(parents=True, exist_ok=True)
    joblib.dump(clf, model_out)
    print(f"Saved trained Random Forest model to {model_out}")


def main() -> None:
    parser = argparse.ArgumentParser(description="Train Random Forest vibration anomaly model.")
    parser.add_argument("--data", default="data/processed_dataset.csv", help="Processed CSV path")
    parser.add_argument("--out", default="models/rf_vibration_model.joblib", help="Joblib model output path")
    parser.add_argument("--trees", type=int, default=150, help="Number of trees (n_estimators)")
    args = parser.parse_args()
    train_random_forest(Path(args.data), Path(args.out), n_estimators=args.trees)


if __name__ == "__main__":
    main()
