# Intelligent Monitoring and Prediction of Conveyor Belt Joint Rupture and Damages Using IoT and AI

An end-to-end IoT and Machine Learning predictive maintenance system built with **ESP32**, **ESP32-CAM**, **LM393 3144 Hall Effect Sensor**, **MPU6050**, **ACS712**, **DHT11**, **Python FastAPI**, **Scikit-learn Random Forest**, **Firebase Realtime Database**, and **Chart.js**.

---

## Project Structure

```text
hack/
├── frontend/               # Static HTML5/CSS3/JS + Chart.js + Firebase Web SDK (GitHub Pages ready)
├── backend/                # Python FastAPI + Uvicorn + Firebase Admin SDK + OpenCV + Twilio
├── ai_model/               # Data collection, preprocessing, Random Forest training & evaluation (Joblib)
├── esp32_firmware/         # PlatformIO firmware for main ESP32 controller
├── esp32_cam_firmware/     # PlatformIO firmware for ESP32-CAM visual inspection
├── firebase/               # RTDB security rules (/conveyor_monitoring/), schema, setup guide
├── diagrams/               # Architecture, flowchart, DFD, and circuit connection tables
└── docs/                   # Project report, 3-min pitch, PPT outline, judge Q&A, testing & deployment
```

---

## Key Features
- **Belt Joint Monitoring (LM393 3144 + Magnetic Marker):** Tracks joint pass intervals and distinguishes *Normal*, *Abnormal Detection Interval*, *Missing Marker Detection*, and *Monitoring Error* (without falsely claiming confirmed rupture from a missing magnet).
- **Vibration Anomaly AI (MPU6050 + Random Forest):** Extracts 10 features (`ax, ay, az, gx, gy, gz, accel_mag, vibration_rms, vibration_std, vibration_peak`) and classifies *Normal*, *Mild Anomaly*, or *High Anomaly*.
- **Motor Electrical & Thermal Protection (ACS712 + DHT11 + 5V Relay):** Drives cooling fan with hysteresis (`ON >= 80°C`, `OFF <= 30°C`, configurable; note DHT11 is rated `0–50°C`) and sends an owner warning if `>= 80°C` occurs more than 5 times.
- **ESP32-CAM Visual Inspection:** Captures belt/joint frames and classifies condition (*Healthy*, *Minor Damage*, *Moderate Damage*, *Severe Damage*) via FastAPI.
- **Offline-Resilient Safety:** Local buzzer and cooling fan relay continue operating even if Wi-Fi disconnects.

---

## Quick Start

### 1. Backend (FastAPI)
```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
# Place Firebase Admin SDK JSON at backend/secrets/firebase-service-account.json
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

### 2. AI Model (Random Forest)
```powershell
cd ai_model
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python collect_data.py --port COM3 --label Normal --samples 300 --out data/raw_mpu6050.csv
python preprocess.py --input data/raw_mpu6050.csv --output data/processed_dataset.csv
python train_model.py --data data/processed_dataset.csv --out models/rf_vibration_model.joblib
python evaluate_model.py --data data/processed_dataset.csv --model models/rf_vibration_model.joblib
```

### 3. ESP32 & ESP32-CAM Firmware (PlatformIO)
- Edit `esp32_firmware/include/config.h` and `esp32_cam_firmware/include/cam_config.h` with your Wi-Fi and PC IPv4 address.
- Upload via PlatformIO in VS Code (`pio run --target upload`).

### 4. Frontend & Hosting
- Hosted statically on **GitHub Pages** (`frontend/index.html` and `frontend/dashboard.html`).
- Note: GitHub Pages serves static files only; run `backend/` locally or on a Python host (Render/Railway).

---

## Documentation
- [Hardware & Software Diagrams](diagrams/architecture_and_flows.md)
- [Circuit Connections & Safety Table](diagrams/circuit_connections.md)
- [Firebase Setup Guide](firebase/README_FIREBASE.md)
- [Complete Project Report](docs/PROJECT_REPORT.md)
- [3-Minute Pitch, PPT Outline & Judge Q&A](docs/PITCH_AND_JUDGE_QA.md)
- [Testing & GitHub Deployment Guide](docs/TESTING_AND_DEPLOYMENT.md)
