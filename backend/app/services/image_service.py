"""ESP32-CAM image ingestion, validation, baseline comparison, and demonstration classifier."""

import time
from pathlib import Path
import cv2
import numpy as np

from app.config import settings
from app.schemas import ImageInspectionOut

ALLOWED_EXTENSIONS = {".jpg", ".jpeg", ".png"}
MAX_IMAGE_BYTES = 5 * 1024 * 1024  # 5 MB


def inspect_belt_image(image_bytes: bytes, filename: str, base_url: str = "") -> ImageInspectionOut:
    if not image_bytes or len(image_bytes) > MAX_IMAGE_BYTES:
        raise ValueError("Invalid image size (must be > 0 and <= 5 MB).")

    ext = Path(filename or "capture.jpg").suffix.lower()
    if ext not in ALLOWED_EXTENSIONS:
        ext = ".jpg"

    np_buf = np.frombuffer(image_bytes, dtype=np.uint8)
    img = cv2.imdecode(np_buf, cv2.IMREAD_COLOR)
    if img is None:
        raise ValueError("Corrupted or unreadable image file.")

    ts_ms = int(time.time() * 1000)
    saved_name = f"belt_{ts_ms}{ext}"
    save_path = settings.IMAGE_STORAGE_DIR / saved_name
    save_path.write_bytes(image_bytes)

    image_url = f"{base_url.rstrip('/')}/images/{saved_name}" if base_url else f"/images/{saved_name}"

    # If a stored healthy baseline belt image exists, compare structural edge/intensity difference
    if settings.BASELINE_BELT_IMAGE_PATH.exists():
        baseline = cv2.imread(str(settings.BASELINE_BELT_IMAGE_PATH))
        if baseline is not None:
            resized = cv2.resize(img, (baseline.shape[1], baseline.shape[0]))
            diff = cv2.absdiff(cv2.cvtColor(resized, cv2.COLOR_BGR2GRAY), cv2.cvtColor(baseline, cv2.COLOR_BGR2GRAY))
            mean_diff = float(np.mean(diff))
            if mean_diff > 48:
                cls, conf = "Severe Damage", 82.0
            elif mean_diff > 30:
                cls, conf = "Moderate Damage", 76.0
            elif mean_diff > 16:
                cls, conf = "Minor Damage", 72.0
            else:
                cls, conf = "Healthy", 88.0

            return ImageInspectionOut(
                cameraDamageClass=cls,
                confidence=conf,
                imageUrl=image_url,
                capturedAt=ts_ms,
                mode="baseline_comparison",
                note=f"Compared against stored baseline image (mean pixel diff={mean_diff:.1f}).",
            )

    # Clearly labelled demonstration mode when no trained dataset or baseline image is present
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    edge_density = float(np.mean(cv2.Canny(gray, 80, 180) > 0))
    if edge_density > 0.22:
        cls, conf = "Moderate Damage", 65.0
    elif edge_density > 0.14:
        cls, conf = "Minor Damage", 68.0
    else:
        cls, conf = "Healthy", 75.0

    return ImageInspectionOut(
        cameraDamageClass=cls,
        confidence=conf,
        imageUrl=image_url,
        capturedAt=ts_ms,
        mode="demonstration_mode",
        note="Demonstration mode (edge-density heuristic). Train and plug in a labelled belt damage model for production accuracy.",
    )

