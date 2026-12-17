"""evaluate_model.py - Evaluate saved Random Forest model and generate confusion matrix."""

import argparse
from pathlib import Path
import joblib
import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix
from sklearn.model_selection import train_test_split

from preprocess import FEATURE_COLUMNS

CLASS_ORDER = ["Normal", "Mild Anomaly", "High Anomaly"]


def evaluate(dataset_csv: Path, model_path: Path, report_dir: Path) -> None:
    df = pd.read_csv(dataset_csv)
    X = df[FEATURE_COLUMNS].values
    y = df["label"].values

    _, X_test, _, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y
    )

    clf = joblib.load(model_path)
    y_pred = clf.predict(X_test)

    acc = accuracy_score(y_test, y_pred)
    cls_report = classification_report(y_test, y_pred, labels=CLASS_ORDER)
    cm = confusion_matrix(y_test, y_pred, labels=CLASS_ORDER)

    sources = df["data_source"].unique().tolist() if "data_source" in df.columns else ["unknown"]
    report_dir.mkdir(parents=True, exist_ok=True)

    # Save text report
    report_txt = report_dir / "evaluation_report.txt"
    report_txt.write_text(
        f"Data Source: {sources}\n"
        f"Test Accuracy: {acc * 100:.2f}%\n\n"
        f"Classification Report:\n{cls_report}\n"
        f"Confusion Matrix (rows=true, cols=pred, order={CLASS_ORDER}):\n{cm}\n",
        encoding="utf-8",
    )

    # Plot & save confusion matrix PNG
    plt.figure(figsize=(6.5, 5))
    sns.heatmap(
        cm,
        annot=True,
        fmt="d",
        cmap="Blues",
        xticklabels=CLASS_ORDER,
        yticklabels=CLASS_ORDER,
    )
    plt.title(f"Random Forest Confusion Matrix ({', '.join(sources)})")
    plt.xlabel("Predicted Label")
    plt.ylabel("True Label")
    plt.tight_layout()
    cm_path = report_dir / "confusion_matrix.png"
    plt.savefig(cm_path, dpi=150)
    plt.close()

    print(f"Saved evaluation report -> {report_txt}")
    print(f"Saved confusion matrix  -> {cm_path}")
    print(f"Test Accuracy ({sources}): {acc * 100:.2f}%")


def main() -> None:
    parser = argparse.ArgumentParser(description="Evaluate saved Random Forest model.")
    parser.add_argument("--data", default="data/processed_dataset.csv")
    parser.add_argument("--model", default="models/rf_vibration_model.joblib")
    parser.add_argument("--reports", default="reports")
    args = parser.parse_args()
    evaluate(Path(args.data), Path(args.model), Path(args.reports))


if __name__ == "__main__":
    main()
