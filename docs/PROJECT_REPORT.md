# Intelligent Monitoring and Prediction of Conveyor Belt Joint Rupture and Damages Using IoT and AI

## 1. Abstract
Conveyor belts are critical to mining, manufacturing, logistics, and bulk material handling. Sudden belt joint rupture or motor overheating causes unplanned downtime, safety hazards, and costly repairs. This project presents **ConveyorGuard AI**, a low-cost, real-time IoT and AI predictive maintenance prototype built on **ESP32**, **ESP32-CAM**, **LM393 3144 Hall Effect Sensor**, **MPU6050**, **ACS712**, **DHT11**, **Python FastAPI**, **Scikit-learn Random Forest**, **Firebase Realtime Database**, and a **responsive Chart.js web dashboard**.

## 2. Problem Statement & Existing vs Proposed System
- **Problem:** Traditional conveyor maintenance relies on periodic manual visual checks, which miss sudden joint slippage, abnormal vibration, or motor overheating between inspections.
- **Existing System:** Manual inspection, reactive breakdown maintenance, no unified telemetry or AI anomaly prediction.
- **Proposed System:** Continuous multi-sensor monitoring (joint interval, 6-axis vibration, motor current, motor temperature), local offline-resilient safety (cooling fan relay + buzzer), Random Forest vibration classification, ESP32-CAM visual damage inspection, and real-time cloud alerts.

## 3. Objectives
1. Detect conveyor belt joint passage using an **LM393 3144 Hall Effect Sensor** and magnetic marker, distinguishing **Normal**, **Abnormal Detection Interval**, **Missing Marker Detection**, and **Monitoring Error** (without falsely equating a missing marker to confirmed rupture).
2. Sample **MPU6050** 3-axis accelerometer and gyroscope data over I2C to compute RMS, standard deviation, peak, and magnitude features for **Random Forest** classification (`Normal`, `Mild Anomaly`, `High Anomaly`).
3. Monitor motor current (**ACS712**) and motor/enclosure temperature (**DHT11**), driving a 5V relay cooling fan with hysteresis (demo: ON `>= 80°C`, OFF `<= 30°C` — note DHT11 is rated `0–50°C`, so thresholds are configurable) and triggering an **owner overheating warning** if `>= 80°C` occurs more than 5 times.
4. Capture belt/joint images via **ESP32-CAM** and classify visible condition (`Healthy`, `Minor Damage`, `Moderate Damage`, `Severe Damage`).
5. Present live telemetry, AI predictions, camera history, alerts, and maintenance logs on a responsive web dashboard backed by **FastAPI** and **Firebase Realtime Database** (`/conveyor_monitoring/`).

## 4. Hardware & Software Requirements
- **Hardware:** ESP32 DevKit V1, ESP32-CAM + ESP32-CAM-MB base, LM393 3144 Hall Effect Sensor Module, Magnetic Marker, MPU6050, ACS712 Current Sensor, DHT11 Temperature Sensor, 12V DC Motor, L298N Motor Driver, 1-Ch 5V Relay Module, 12V Cooling Fan, Buzzer, 12V DC PSU, 5V Buck Converter, Resistors (`10kΩ`, `15kΩ`), Conveyor Belt Prototype.
- **Software:** PlatformIO (Arduino framework), Python 3.10+, FastAPI, Uvicorn, Scikit-learn, NumPy, Pandas, OpenCV, Joblib, Firebase Admin SDK, Twilio (optional), HTML5, CSS3, JavaScript, Chart.js, Firebase JS SDK.

## 5. AI/ML Methodology (Random Forest)
- **Features (10):** `ax`, `ay`, `az`, `gx`, `gy`, `gz`, `accel_mag`, `vibration_rms`, `vibration_std`, `vibration_peak`.
- **Why Random Forest:** Handles non-linear multi-axis vibration boundaries, resists noise via ensemble voting of decision trees, requires minimal feature scaling, and runs fast on CPU.
- **Model Honesty:** Real prototype accuracy must be measured on CSV data collected via `ai_model/collect_data.py` from the physical conveyor belt. Synthetic data is used strictly for initial software pipeline verification and is never reported as real-world accuracy. Camera damage classification runs in a clearly labelled demonstration/baseline-comparison mode until a labelled belt-damage image dataset is trained.

## 6. Firebase Database Structure (`/conveyor_monitoring/`)
- `/conveyor_monitoring/telemetry` — Latest sensor & AI payload
- `/conveyor_monitoring/latest_status` — Summary status for fast reads
- `/conveyor_monitoring/overheat_state` — Fan state & overheat event counter (`>5` rule)
- `/conveyor_monitoring/alerts` — Deduplicated alerts with acknowledgement status
- `/conveyor_monitoring/camera_latest` & `camera_history` — Image URLs/references & classifications (binary images stored in backend storage, never in RTDB)
- `/conveyor_monitoring/maintenance_history` — Technician notes & timestamps

## 7. Advantages, Applications, Limitations & Future Scope
- **Advantages:** Low cost, offline local safety (buzzer + fan work without Wi-Fi), modular architecture, real-time remote visibility.
- **Applications:** Mining conveyors, cement/aggregate plants, warehouse sorting belts, agricultural grain elevators.
- **Limitations:** Demo thermal thresholds (`80°C`/`30°C`) require motor-specific tuning; camera model requires a real labelled defect dataset for production-grade crack detection.
- **Future Enhancements:** Custom CNN/YOLOv8 belt tear detector, automatic motor emergency stop via relay, edge TinyML inference directly on ESP32.

## 8. Testing Results (Complete After Physical Integration)
- *Record actual measured Hall interval accuracy, DHT11 fan trigger latency, ACS712 error vs multimeter, and Random Forest confusion matrix on real prototype data here during Phase 7.*

## 9. Conclusion
ConveyorGuard AI demonstrates a practical, reliable, and scalable IoT + AI predictive maintenance system capable of early detection of belt joint anomalies, mechanical vibration faults, and motor overheating.
