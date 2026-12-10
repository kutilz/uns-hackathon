// Nilai awal WiFi/MQTT saat ESP32 baru di-flash.
// Salin jadi secrets.h (tidak ikut git) kalau mau mengisi password asli.
// Setelah di-flash, semuanya bisa diganti lewat Serial tanpa flash ulang:
//   ssid NamaHotspot / pass rahasia / broker 192.168.43.10 / port 1883
#pragma once
#define DEFAULT_WIFI_SSID "DIGESTRA"
#define DEFAULT_WIFI_PASS "digestra123"
#define DEFAULT_MQTT_HOST "192.168.1.10"
#define DEFAULT_MQTT_PORT 1883
