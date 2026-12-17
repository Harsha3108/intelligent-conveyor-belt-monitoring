#pragma once

// Wi-Fi & FastAPI Image Upload Endpoint
#define WIFI_SSID "HR3102"
#define WIFI_PASSWORD "11111111"
// Replace with your PC's local IP running FastAPI
#define BACKEND_HOST "10.13.54.99"
#define BACKEND_PORT 8000
#define BACKEND_UPLOAD_PATH "/api/camera/upload"

#define CAPTURE_INTERVAL_MS 15000UL

// AI-Thinker ESP32-CAM Pinout
#define PWDN_GPIO_NUM 32
#define RESET_GPIO_NUM -1
#define XCLK_GPIO_NUM 0
#define SIOD_GPIO_NUM 26
#define SIOC_GPIO_NUM 27

#define Y9_GPIO_NUM 35
#define Y8_GPIO_NUM 34
#define Y7_GPIO_NUM 39
#define Y6_GPIO_NUM 36
#define Y5_GPIO_NUM 21
#define Y4_GPIO_NUM 19
#define Y3_GPIO_NUM 18
#define Y2_GPIO_NUM 5
#define VSYNC_GPIO_NUM 25
#define HREF_GPIO_NUM 23
#define PCLK_GPIO_NUM 22
