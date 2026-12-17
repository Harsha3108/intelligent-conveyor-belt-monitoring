# Hackathon Pitch, Sensor Explanations, PPT Outline & Judge Q&A

## 1. Three-Minute Hackathon Pitch
> "Every year, unexpected conveyor belt joint failures and motor burnouts cost industries millions in unplanned downtime and safety incidents. Today, most small and mid-scale plants still rely on manual walk-around inspections—meaning a loose splice or overheating motor goes unnoticed until the belt snaps.
>
> We built **ConveyorGuard AI**—an affordable, end-to-end IoT and AI predictive maintenance system for conveyor belts.
>
> Near the belt joint, we attach a magnetic marker and an **LM393 3144 Hall Effect sensor**. Every revolution, the ESP32 measures the exact time interval between joint passes. If the interval drifts, it flags an **Abnormal Detection Interval**; if the marker stops appearing, it flags **Missing Marker Detection**—triggering a local buzzer and dashboard alert without jumping to false rupture claims.
>
> Second, an **MPU6050** 6-axis IMU measures vibration RMS, standard deviation, and peak acceleration, which our **Random Forest** machine learning model classifies in real time as Normal, Mild Anomaly, or High Anomaly.
>
> Third, an **ACS712** current sensor and **DHT11** temperature sensor protect the drive motor. When motor temperature hits 80°C, a 5V relay automatically turns on the cooling fan until it cools to 30°C—and if it overheats more than 5 times, our FastAPI backend sends an urgent warning to the owner that motor damage is imminent.
>
> Finally, an **ESP32-CAM** inspects the belt surface, syncing everything through **FastAPI** and **Firebase Realtime Database** to our live **Chart.js** dashboard—while keeping local fan and buzzer safety running even if Wi-Fi drops. Thank you!"

---

## 2. Short Explanation of Every Sensor (For Judges)
- **LM393 3144 Hall Effect Sensor Module:** Detects the magnetic marker near the belt joint on each pass so the ESP32 can compute belt speed/interval and detect slippage or missing markers.
- **MPU6050 (6-Axis Accelerometer + Gyroscope):** Measures 3-axis acceleration and angular velocity over I2C to quantify mechanical vibration (RMS, Peak, Std Dev) for Random Forest anomaly detection.
- **ACS712 Current Sensor:** Measures motor current draw (via a 3.3V-safe voltage divider) to spot mechanical jams or motor overload.
- **DHT11 Temperature Sensor:** Digital temperature & humidity sensor mounted near the motor/enclosure to drive relay cooling fan hysteresis and track repeat overheat events (rated `0–50°C`; thresholds are configurable).
- **ESP32-CAM:** Captures periodic belt/joint frames and sends them to the FastAPI image pipeline for visual condition classification.

---

## 3. Random Forest Explained Simply for Hackathon Judges
> "Think of Random Forest as a panel of 150 independent decision-tree 'inspectors.' Each tree looks at different combinations of our 10 MPU6050 vibration features—like RMS vibration, peak shock, and gyro tilt—and votes on whether the belt is **Normal**, **Mild Anomaly**, or **High Anomaly**. Taking the majority vote makes it much more accurate and resistant to single-sensor noise than a simple static threshold."

---

## 4. Slide-by-Slide PPT Content (12 Slides)
1. **Title Slide:** Project Title, Team Name, Tech Stack (`ESP32 • ESP32-CAM • Random Forest • FastAPI • Firebase`).
2. **Problem Statement:** Cost of sudden belt joint rupture & motor burnout; why manual checks fail.
3. **Objectives:** Real-time joint tracking, vibration AI, thermal protection, visual inspection, cloud dashboard.
4. **Hardware Architecture:** Block diagram + safety highlights (3.3V dividers, common ground, relay isolation).
5. **Sensors & Actuators:** LM393 3144, MPU6050, ACS712, DHT11, L298N, 5V Relay + Fan, Buzzer, ESP32-CAM.
6. **Software & Cloud Architecture:** PlatformIO → FastAPI → Firebase RTDB (`/conveyor_monitoring/`) → GitHub Pages Dashboard.
7. **Joint Detection & Anomaly Logic:** Interval tolerance, Missing Marker vs Confirmed Rupture distinction.
8. **Motor Thermal Protection:** `80°C` ON / `30°C` OFF hysteresis + `>5` overheat events owner alert.
9. **AI & ML Pipeline:** Data collection → Preprocessing → Random Forest (10 features) → Confusion Matrix + ESP32-CAM pipeline.
10. **Live Web Dashboard:** Screenshots of KPIs, live sensors, 5 Chart.js graphs, alerts, maintenance log.
11. **Testing & Reliability:** Offline safety fallback, alert deduplication, real vs demo transparency.
12. **Future Scope & Conclusion:** TinyML on-device inference, custom CNN tear dataset, industrial deployment.

---

## 5. Possible Judge Questions & Answers
1. **Q: Why did you distinguish "Missing Marker Detection" from "Confirmed Belt Rupture"?**
   - *A:* A missing Hall pulse could mean the magnet fell off or the sensor shifted, not necessarily a snapped belt. Combining Hall data with MPU6050 vibration, ACS712 current drop, and ESP32-CAM avoids false emergency shutdowns.
2. **Q: How do you protect the 3.3V ESP32 from 5V sensors like the ACS712?**
   - *A:* We use a `10kΩ + 15kΩ` resistive voltage divider on the ACS712 output to scale `5V` down to `3.0V` max on `GPIO 34`, and we power the LM393 3144 at `3.3V` (or divide `DO`).
3. **Q: What happens if Wi-Fi goes down during operation?**
   - *A:* The ESP32 continues running local DHT11 cooling fan hysteresis, Hall/vibration monitoring, and local buzzer alarms offline, and auto-reconnects every 10 seconds.
4. **Q: Why use FastAPI + Firebase instead of ESP32 writing directly to GitHub Pages?**
   - *A:* GitHub Pages is static HTML/JS only. FastAPI handles Python Random Forest inference, OpenCV image processing, and secure Twilio SMS without exposing private keys in the browser or firmware.
5. **Q: Is your camera damage model trained on real industrial cracks?**
   - *A:* We are transparent: without a large labelled industrial belt-crack dataset, our camera pipeline runs in a clearly labelled baseline-comparison / demonstration mode, ready to swap in a trained CNN/YOLO model.
