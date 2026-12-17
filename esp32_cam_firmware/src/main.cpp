#include <Arduino.h>
#include <WiFi.h>
#include "esp_camera.h"
#include "soc/soc.h"
#include "soc/rtc_cntl_reg.h"
#include "cam_config.h"

static unsigned long g_lastCaptureMs = 0;

static bool initCamera() {
  camera_config_t config;
  config.ledc_channel = LEDC_CHANNEL_0;
  config.ledc_timer = LEDC_TIMER_0;
  config.pin_d0 = Y2_GPIO_NUM;
  config.pin_d1 = Y3_GPIO_NUM;
  config.pin_d2 = Y4_GPIO_NUM;
  config.pin_d3 = Y5_GPIO_NUM;
  config.pin_d4 = Y6_GPIO_NUM;
  config.pin_d5 = Y7_GPIO_NUM;
  config.pin_d6 = Y8_GPIO_NUM;
  config.pin_d7 = Y9_GPIO_NUM;
  config.pin_xclk = XCLK_GPIO_NUM;
  config.pin_pclk = PCLK_GPIO_NUM;
  config.pin_vsync = VSYNC_GPIO_NUM;
  config.pin_href = HREF_GPIO_NUM;
  config.pin_sccb_sda = SIOD_GPIO_NUM;
  config.pin_sccb_scl = SIOC_GPIO_NUM;
  config.pin_pwdn = PWDN_GPIO_NUM;
  config.pin_reset = RESET_GPIO_NUM;
  config.xclk_freq_hz = 20000000;
  config.pixel_format = PIXFORMAT_JPEG;

  if (psramFound()) {
    config.frame_size = FRAMESIZE_VGA;
    config.jpeg_quality = 12;
    config.fb_count = 2;
  } else {
    config.frame_size = FRAMESIZE_SVGA;
    config.jpeg_quality = 14;
    config.fb_count = 1;
  }

  esp_err_t err = esp_camera_init(&config);
  if (err != ESP_OK) {
    Serial.printf("[CAM] Init failed with error 0x%x\n", err);
    return false;
  }
  Serial.println("[CAM] ESP32-CAM initialized.");
  return true;
}

static void connectWiFi() {
  if (WiFi.status() == WL_CONNECTED) return;
  WiFi.mode(WIFI_STA);
  WiFi.begin(WIFI_SSID, WIFI_PASSWORD);
  Serial.printf("[CAM-WIFI] Connecting to %s", WIFI_SSID);
  unsigned long start = millis();
  while (WiFi.status() != WL_CONNECTED && millis() - start < 10000) {
    delay(300);
    Serial.print(".");
  }
  Serial.println();
  if (WiFi.status() == WL_CONNECTED) {
    Serial.print("[CAM-WIFI] Connected! IP: ");
    Serial.println(WiFi.localIP());
  } else {
    Serial.println("[CAM-WIFI] Connection failed; will retry.");
  }
}

static void captureAndUpload() {
  if (WiFi.status() != WL_CONNECTED) {
    connectWiFi();
    if (WiFi.status() != WL_CONNECTED) return;
  }

  camera_fb_t* fb = esp_camera_fb_get();
  if (!fb) {
    Serial.println("[CAM] Frame capture failed!");
    return;
  }

  WiFiClient client;
  if (!client.connect(BACKEND_HOST, BACKEND_PORT)) {
    Serial.println("[CAM-HTTP] Connection to FastAPI backend failed.");
    esp_camera_fb_return(fb);
    return;
  }

  String boundary = "----ConveyorGuardBoundary";
  String head = "--" + boundary + "\r\nContent-Disposition: form-data; name=\"file\"; filename=\"esp32cam.jpg\"\r\nContent-Type: image/jpeg\r\n\r\n";
  String tail = "\r\n--" + boundary + "--\r\n";
  size_t totalLen = head.length() + fb->len + tail.length();

  client.printf("POST %s HTTP/1.1\r\n", BACKEND_UPLOAD_PATH);
  client.printf("Host: %s:%d\r\n", BACKEND_HOST, BACKEND_PORT);
  client.printf("Content-Length: %u\r\n", (unsigned int)totalLen);
  client.printf("Content-Type: multipart/form-data; boundary=%s\r\n", boundary.c_str());
  client.println("Connection: close\r\n");

  client.print(head);
  const size_t chunkSize = 1024;
  for (size_t i = 0; i < fb->len; i += chunkSize) {
    size_t n = min(chunkSize, fb->len - i);
    client.write(fb->buf + i, n);
  }
  client.print(tail);

  unsigned long waitStart = millis();
  while (client.connected() && !client.available() && millis() - waitStart < 5000) {
    delay(20);
  }
  while (client.available()) {
    String line = client.readStringUntil('\n');
    if (line.startsWith("{")) {
      Serial.println("[CAM-HTTP] Response: " + line);
    }
  }
  client.stop();
  esp_camera_fb_return(fb);
}

void setup() {
  WRITE_PERI_REG(RTC_CNTL_BROWN_OUT_REG, 0);  // Protect against transient USB power dips (use stable 5V >=1A supply)
  Serial.begin(115200);
  delay(400);
  Serial.println("\n=== ConveyorGuard AI - ESP32-CAM Booting ===");

  if (!initCamera()) {
    Serial.println("[CAM] Halting due to camera init failure.");
  }
  connectWiFi();
}

void loop() {
  unsigned long now = millis();
  if (now - g_lastCaptureMs >= CAPTURE_INTERVAL_MS) {
    g_lastCaptureMs = now;
    captureAndUpload();
  }
  delay(50);
}
