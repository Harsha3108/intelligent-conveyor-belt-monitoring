# Physical Hardware Integration, Testing & Deployment Guide (Phases 6–9)

## Phase 6: Physical Hardware Integration & Calibration
1. **Pre-Power Safety Checks (Multimeter):**
   - Verify `ACS712 OUT` through the `10kΩ + 15kΩ` divider measures `~1.50V` at `0A` (never > `3.3V`).
   - Verify `LM393 3144 DO` never exceeds `3.3V` when triggered/untriggered.
   - Verify `DHT11` module is powered at `3.3V` (and note DHT11 is rated `0–50°C`, so for physical bench testing you may temporarily set `FAN_ON_TEMP_C` in `config.h` and `backend/.env` to e.g. `35.0`–`40.0°C`).
   - Verify L298N motor current draw is `<= 2A` continuous; if higher, swap to **BTS7960** or **DRV8871**.
2. **Switch Firmware to Live Hardware Mode:**
   - In `esp32_firmware/include/config.h`, change `#define SIMULATION_MODE 1` to `#define SIMULATION_MODE 0`.
   - Calibrate `ACS712_SENSITIVITY_V_PER_A` (`0.185` for 5A, `0.100` for 20A, `0.066` for 30A) and `EXPECTED_JOINT_INTERVAL_MS` to match one full belt revolution.
   - Upload via PlatformIO (`pio run --target upload`).
3. **Collect Real Prototype Data & Train Random Forest:**
   - Run `python ai_model/collect_data.py --port COMx --label Normal --samples 300 --out data/raw_mpu6050.csv` (repeat for `Mild Anomaly` and `High Anomaly`).
   - Run `preprocess.py`, `train_model.py`, and `evaluate_model.py` to generate `ai_model/models/rf_vibration_model.joblib` and real confusion matrix.

## Phase 7: End-to-End System Testing Procedure
1. **Backend:** `uvicorn app.main:app --host 0.0.0.0 --port 8000` (verify `/health` shows `"firebaseConnected": true`).
2. **Hall Sensor Test:** Pass magnetic marker past LM393 3144 -> verify count increments and interval matches belt speed; hold magnet away >6s -> verify `Missing Marker Detection` + buzzer + alert.
3. **Thermal & >5 Overheat Test:** Warm DHT11 (or temporarily lower `FAN_ON_TEMP_C` for safe bench test within DHT11's `0–50°C` range) -> verify Relay turns fan ON at threshold and OFF at `30°C`, and >5 events triggers the owner warning alert.
4. **ESP32-CAM Test:** Verify `/api/camera/upload` saves JPEG in `backend/uploaded_images/` and updates `/conveyor_monitoring/camera_latest`.
5. **Offline Test:** Disconnect Wi-Fi -> confirm local buzzer and cooling fan relay still respond, and ESP32 reconnects when Wi-Fi returns.

## Phase 8: Upload to GitHub (`https://github.com/Harsha3108`)
1. Verify `.gitignore` protects `backend/.env` and `backend/secrets/firebase-service-account.json` (`git status` must NOT list them!).
2. Initialize & push:
   ```powershell
   cd c:\Users\user\OneDrive\Desktop\hack
   git init
   git add .
   git commit -m "Initial commit: ConveyorGuard AI IoT & ML conveyor monitoring system"
   gh auth login
   gh repo create Harsha3108/intelligent-conveyor-belt-monitoring --public --source=. --remote=origin --push
   ```

## Phase 9: GitHub Pages & Backend Hosting
- **Frontend (GitHub Pages):**
  1. In GitHub repo `intelligent-conveyor-belt-monitoring` -> **Settings -> Pages**.
  2. Under **Build and deployment**, select **Deploy from a branch** (`main`, `/ (root)` or `/frontend` via GitHub Actions).
  3. Your static dashboard will be live at `https://harsha3108.github.io/intelligent-conveyor-belt-monitoring/frontend/dashboard.html`.
- **Important Note:** GitHub Pages hosts **only static HTML/CSS/JS** and **cannot execute Python**. Host `backend/` separately on Render, Railway, or your laptop (`uvicorn`) during the hackathon demo.
