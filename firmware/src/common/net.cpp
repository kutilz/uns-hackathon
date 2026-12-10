#include <Preferences.h>
#include <PubSubClient.h>
#include <WiFi.h>

#include "digestra_net.h"
#include "pins.h"

#if __has_include("secrets.h")
#include "secrets.h"
#else
#include "secrets.example.h"
#endif

namespace dnet {
namespace {
WiFiClient tcp;
PubSubClient mqtt(tcp);
Preferences prefs;

String ssid, pass, host;
uint16_t port = DEFAULT_MQTT_PORT;
String dev, clientId, statusTopic;

uint32_t lastWifiTry = 0, lastMqttTry = 0;
bool wifiWas = false, ntpStarted = false;
const uint32_t WIFI_RETRY_MS = 15000;
const uint32_t MQTT_RETRY_MS = 10000;

void loadCfg() {
  prefs.begin("net", true);
  ssid = prefs.getString("ssid", DEFAULT_WIFI_SSID);
  pass = prefs.getString("pass", DEFAULT_WIFI_PASS);
  host = prefs.getString("host", DEFAULT_MQTT_HOST);
  port = prefs.getUShort("port", DEFAULT_MQTT_PORT);
  prefs.end();
}

void saveStr(const char *key, const String &v) {
  prefs.begin("net", false);
  prefs.putString(key, v);
  prefs.end();
}

void startWifi() {
  WiFi.disconnect(true);
  WiFi.mode(WIFI_STA);
  WiFi.setHostname(clientId.c_str());
  WiFi.begin(ssid.c_str(), pass.c_str());
  lastWifiTry = millis();
}
}  // namespace

void begin(const char *device) {
  dev = device;
  clientId = "digestra-" + dev;
  clientId.replace('/', '-');
  statusTopic = "digestra/" + dev + "/status";
  loadCfg();
  WiFi.persistent(false);
  WiFi.setAutoReconnect(true);
  startWifi();
  mqtt.setBufferSize(512);
  mqtt.setSocketTimeout(3);
  mqtt.setKeepAlive(30);
  Serial.printf("# net: WiFi '%s', broker %s:%u\n", ssid.c_str(), host.c_str(), port);
}

void loop() {
  uint32_t now = millis();
  bool w = WiFi.status() == WL_CONNECTED;
  if (w != wifiWas) {
    wifiWas = w;
    if (w) {
      Serial.printf("# net: WiFi tersambung, IP %s, RSSI %d dBm\n",
                    WiFi.localIP().toString().c_str(), WiFi.RSSI());
      if (!ntpStarted) {  // jam dari internet kalau hotspot punya kuota; kalau tidak, diabaikan
        configTzTime("WIB-7", "pool.ntp.org", "time.google.com", "id.pool.ntp.org");
        ntpStarted = true;
      }
    } else {
      Serial.println("# net: WiFi putus");
    }
  }
  if (!w) {
    if (now - lastWifiTry > WIFI_RETRY_MS) startWifi();
    return;
  }
  if (!mqtt.connected()) {
    if (now - lastMqttTry > MQTT_RETRY_MS || lastMqttTry == 0) {
      lastMqttTry = now;
      mqtt.setServer(host.c_str(), port);
      // connect() bisa menahan loop maks ~3 s (timeout TCP); jadwal motor tetap berbasis millis.
      if (mqtt.connect(clientId.c_str(), nullptr, nullptr, statusTopic.c_str(), 1, true, "offline")) {
        mqtt.publish(statusTopic.c_str(), "online", true);
        Serial.printf("# net: MQTT tersambung ke %s:%u\n", host.c_str(), port);
      } else {
        Serial.printf("# net: MQTT gagal (state %d), coba lagi 10 s\n", mqtt.state());
      }
    }
  } else {
    mqtt.loop();
  }
}

bool wifiOk() { return WiFi.status() == WL_CONNECTED; }
bool mqttOk() { return mqtt.connected(); }

bool publish(const char *sub, const char *json, bool retain) {
  String topic = "digestra/" + dev + "/" + sub;
  Serial.printf("@%s %s\n", topic.c_str(), json);
  if (!mqtt.connected()) return false;
  return mqtt.publish(topic.c_str(), json, retain);
}

bool handleCommand(const String &cmd, const String &arg) {
  if (cmd == "ssid" && arg.length()) {
    saveStr("ssid", arg);
    ssid = arg;
    Serial.printf("# SSID disimpan: '%s'. Menyambung ulang...\n", ssid.c_str());
    startWifi();
    return true;
  }
  if (cmd == "pass") {
    saveStr("pass", arg);
    pass = arg;
    Serial.println("# password WiFi disimpan. Menyambung ulang...");
    startWifi();
    return true;
  }
  if (cmd == "broker" && arg.length()) {
    saveStr("host", arg);
    host = arg;
    mqtt.disconnect();
    lastMqttTry = 0;
    Serial.printf("# broker disimpan: %s\n", host.c_str());
    return true;
  }
  if (cmd == "port" && arg.toInt() > 0) {
    port = arg.toInt();
    prefs.begin("net", false);
    prefs.putUShort("port", port);
    prefs.end();
    mqtt.disconnect();
    lastMqttTry = 0;
    Serial.printf("# port MQTT disimpan: %u\n", port);
    return true;
  }
  if (cmd == "net") {
    printStatus();
    return true;
  }
  return false;
}

void printHelp() {
  Serial.println("#  ssid <nama>       nama WiFi/hotspot (2,4 GHz)");
  Serial.println("#  pass <password>   password WiFi (kosongkan untuk WiFi terbuka)");
  Serial.println("#  broker <ip>       IP Raspberry Pi / laptop yang menjalankan Mosquitto");
  Serial.println("#  port <n>          port MQTT (bawaan 1883)");
  Serial.println("#  net               status jaringan");
  Serial.println("#  restart           mulai ulang ESP32");
}

void printStatus() {
  Serial.printf("# WiFi '%s': %s", ssid.c_str(), wifiOk() ? "OK" : "belum");
  if (wifiOk()) Serial.printf(" IP %s RSSI %d dBm", WiFi.localIP().toString().c_str(), WiFi.RSSI());
  Serial.printf("\n# MQTT %s:%u: %s (topik digestra/%s/...)\n", host.c_str(), port,
                mqttOk() ? "OK" : "belum", dev.c_str());
  time_t t = time(nullptr);
  Serial.printf("# jam: %s\n", clockValid() ? iso(t).c_str() : "belum disetel (Pi yang memberi cap waktu)");
}

bool clockValid() { return time(nullptr) > 1767225600; }  // 2026-01-01 00:00 UTC

String iso(time_t t) {
  struct tm tmv;
  localtime_r(&t, &tmv);
  char buf[32];
  strftime(buf, sizeof buf, "%Y-%m-%dT%H:%M:%S+07:00", &tmv);
  return String(buf);
}
}  // namespace dnet

// ---------------- Konsol Serial ----------------
namespace dcon {
namespace {
Handler appHandler = nullptr;
void (*appHelpFn)() = nullptr;
String line;

void dispatch(String s) {
  s.trim();
  if (!s.length()) return;
  int sp = s.indexOf(' ');
  String cmd = sp < 0 ? s : s.substring(0, sp);
  String arg = sp < 0 ? String() : s.substring(sp + 1);
  cmd.toLowerCase();
  arg.trim();
  if (cmd == "help" || cmd == "?") {
    Serial.println("# ---- perintah ----");
    if (appHelpFn) appHelpFn();
    dnet::printHelp();
    return;
  }
  if (cmd == "restart") {
    Serial.println("# restart...");
    delay(200);
    ESP.restart();
  }
  if (appHandler && appHandler(cmd, arg)) return;
  if (dnet::handleCommand(cmd, arg)) return;
  Serial.printf("# perintah '%s' tidak dikenal, ketik help\n", cmd.c_str());
}
}  // namespace

void begin(Handler app, void (*appHelp)()) {
  appHandler = app;
  appHelpFn = appHelp;
}

void loop() {
  while (Serial.available()) {
    char c = Serial.read();
    if (c == '\r') continue;
    if (c == '\n') {
      dispatch(line);
      line = "";
    } else if (line.length() < 200) {
      line += c;
    }
  }
}
}  // namespace dcon
