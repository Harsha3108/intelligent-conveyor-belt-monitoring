# System Architecture, Flowchart & Data Flow Diagrams

## 1. Hardware Architecture Diagram

```mermaid
flowchart LR
    PSU["12V DC Power Supply"] -->|"12V"| L298N["L298N Motor Driver"]
    PSU -->|"12V via Relay NO/COM"| FAN["12V Cooling Fan"]
    PSU -->|"Buck 5V >= 2A"| CAM["ESP32-CAM (AI-Thinker)"]
    PSU -->|"Buck 5V"| ESP["ESP32 DevKit V1 (3.3V Logic)"]

    L298N -->|"PWM + Dir"| MOTOR["12V DC Conveyor Motor"]
    MAG["Magnetic Marker (Near Belt Joint)"] -.->|"Magnetic Field"| HALL["LM393 3144 Hall Sensor (3.3V Safe DO)"]
    HALL -->|"GPIO 27"| ESP
    MPU["MPU6050 (I2C: SDA 21, SCL 22)"] -->|"3.3V I2C"| ESP
    ACS["ACS712 Current Sensor (5V) -> 10k/15k Divider"] -->|"<=3.0V Analog -> GPIO 34"| ESP
    DS["DHT11 Motor/Enclosure Temp (3.3V)"] -->|"GPIO 4 Data"| ESP

    ESP -->|"GPIO 26"| RELAY["1-Ch 5V Relay Module"]
    RELAY --> FAN
    ESP -->|"GPIO 25"| BUZZ["Local Buzzer"]
    ESP -->|"GPIO 16,17,18"| L298N
```

---

## 2. Software Architecture Diagram

```mermaid
flowchart TD
    ESP["ESP32 Firmware (PlatformIO / Arduino)"] -->|"HTTP POST /api/telemetry"| API["Python FastAPI + Uvicorn"]
    CAM["ESP32-CAM Firmware (PlatformIO)"] -->|"HTTP POST /api/camera/upload"| API

    API --> RF["Random Forest Classifier (Joblib)"]
    API --> CV["OpenCV Image Pipeline / Baseline Compare"]
    API --> NOTIF["Alert Deduplication + Optional Twilio SMS"]
    API -->|"Firebase Admin SDK"| RTDB["Firebase RTDB (/conveyor_monitoring/)"]

    RTDB -->|"Real-time WebSocket (Web SDK)"| FE["Static Web Dashboard (GitHub Pages)"]
```

---

## 3. System Flowchart (Cooling Fan Hysteresis & Anomaly Logic)

```mermaid
flowchart TD
    Start(["Start / Boot ESP32"]) --> Init["Init Sensors, PWM Motor, Wi-Fi"]
    Init --> Read["Read Hall (LM393 3144), MPU6050, ACS712, DHT11"]
    Read --> TempCheck{"Temp >= 80°C?"}
    TempCheck -->|"Yes"| FanOn["Relay ON (Cooling Fan ON), Increment Overheat Count"]
    TempCheck -->|"No"| TempLow{"Temp <= 30°C?"}
    TempLow -->|"Yes"| FanOff["Relay OFF (Cooling Fan OFF)"]
    TempLow -->|"No"| KeepFan["Keep Previous Fan State (Hysteresis)"]

    FanOn --> Over5{"Overheat Count > 5?"}
    Over5 -->|"Yes"| OwnerWarn["Send Owner Warning: Motor Overheating!"]
    Over5 -->|"No"| JointCheck
    FanOff --> JointCheck
    KeepFan --> JointCheck

    OwnerWarn --> JointCheck{"Hall Marker Missing > Timeout?"}
    JointCheck -->|"Yes"| Missing["Status: Missing Marker Detection + Local Buzzer"]
    JointCheck -->|"No"| IntCheck{"Interval Out of Tolerance?"}
    IntCheck -->|"Yes"| AbnInt["Status: Abnormal Detection Interval + Buzzer"]
    IntCheck -->|"No"| NormalJoint["Status: Normal"]

    Missing --> Send["Send JSON to FastAPI (if Wi-Fi up) -> Firebase -> Dashboard"]
    AbnInt --> Send
    NormalJoint --> Send
    Send --> Read
```

---

## 4. Data Flow Diagram (DFD)

```text
[Sensors: LM393 3144, MPU6050, ACS712, DHT11]
        │ (Raw electrical & I2C signals)
        ▼
[ESP32 Controller] ──(Local Safety: Relay Fan + Buzzer)──► [Actuators]
        │ (JSON Telemetry over Wi-Fi)
        ▼
[FastAPI Backend] ◄──(JPEG Frames)── [ESP32-CAM]
        │
        ├──► [Random Forest (Joblib)] ──► Vibration Class (Normal / Mild / High)
        ├──► [OpenCV Pipeline]        ──► Damage Class (Healthy / Minor / Moderate / Severe)
        ├──► [Twilio SMS (Optional)]  ──► Owner Phone (Critical & >5 Overheat Alerts)
        └──► [Firebase RTDB (/conveyor_monitoring/)] ──► [Web Dashboard (Chart.js)]
```
