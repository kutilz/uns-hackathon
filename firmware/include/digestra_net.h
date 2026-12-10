// WiFi + MQTT tanpa blocking, jam NTP, dan gema ke Serial.
// Setiap publish juga dicetak ke Serial sebagai:  @<topik> <json>
// sehingga logger bisa membaca lewat USB kalau WiFi tidak ada.
//
// Sengaja TIDAK ada subscribe: Raspberry Pi/AI tidak bisa menggerakkan aktuator.
#pragma once
#include <Arduino.h>
#include <time.h>

namespace dnet {
// device: "sel/A" atau "timbang". Topik jadi digestra/<device>/<sub>
void begin(const char *device);
void loop();
bool wifiOk();
bool mqttOk();
bool publish(const char *sub, const char *json, bool retain = false);
bool handleCommand(const String &cmd, const String &arg);
void printHelp();
void printStatus();

bool clockValid();          // true kalau jam sistem sudah > 2026-01-01
String iso(time_t t);       // 2026-12-09T14:30:00+07:00
}  // namespace dnet

namespace dcon {
typedef bool (*Handler)(const String &cmd, const String &arg);
void begin(Handler app, void (*appHelp)());
void loop();
}  // namespace dcon
