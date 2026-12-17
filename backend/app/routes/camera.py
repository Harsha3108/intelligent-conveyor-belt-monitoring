"""ESP32-CAM image upload, belt comparison, and history routes."""

from fastapi import APIRouter, File, HTTPException, Request, UploadFile

from app.services.firebase_service import firebase_service
from app.services.image_service import inspect_belt_image
from app.services.notification_service import notification_service

router = APIRouter(prefix="/api/camera", tags=["ESP32-CAM Inspection"])


@router.post("/upload")
async def upload_camera_frame(request: Request, file: UploadFile = File(...)):
    """Receive an image from ESP32-CAM, inspect it against stored baseline/model, and store reference in Firebase."""
    try:
        raw_bytes = await file.read()
        base_url = str(request.base_url).rstrip("/")
        result = inspect_belt_image(raw_bytes, file.filename or "esp32cam.jpg", base_url=base_url)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    record = result.model_dump()
    firebase_service.save_camera_record(record)

    if result.cameraDamageClass in ("Moderate Damage", "Severe Damage"):
        notification_service.trigger_alert(
            key=f"cam_{result.cameraDamageClass.lower().replace(' ', '_')}",
            severity="critical" if result.cameraDamageClass == "Severe Damage" else "warning",
            sensor="ESP32-CAM",
            message=f"ESP32-CAM detected {result.cameraDamageClass} (conf {result.confidence:.0f}%).",
            send_sms=(result.cameraDamageClass == "Severe Damage"),
        )

    return record


@router.get("/latest")
def get_latest_capture():
    history = firebase_service.get_camera_history(limit=1)
    return {"latest": history[0] if history else None}


@router.get("/history")
def get_capture_history(limit: int = 10):
    return {"history": firebase_service.get_camera_history(limit=limit)}
