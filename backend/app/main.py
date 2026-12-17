"""FastAPI application entrypoint for ConveyorGuard AI."""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from app.config import settings
from app.routes import camera, telemetry
from app.services.firebase_service import firebase_service

app = FastAPI(
    title="ConveyorGuard AI - FastAPI Backend",
    description="IoT & AI Conveyor Belt Joint Rupture and Damage Monitoring API",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Serve uploaded ESP32-CAM images statically under /images
app.mount(
    "/images",
    StaticFiles(directory=str(settings.IMAGE_STORAGE_DIR)),
    name="uploaded_images",
)

app.include_router(telemetry.router)
app.include_router(camera.router)


@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "firebaseConnected": firebase_service.enabled,
        "firebaseRoot": settings.FIREBASE_ROOT_NODE,
        "fanOnTempC": settings.FAN_ON_TEMP_C,
        "fanOffTempC": settings.FAN_OFF_TEMP_C,
        "overheatMaxEvents": settings.OVERHEAT_MAX_EVENTS,
    }
