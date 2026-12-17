// Jaringan mode booth. Semua di tugas tersendiri (core 0): WiFi hilang atau laptop mati tidak
// pernah menahan layar dan tombol di core 1.
#include <HTTPClient.h>
#include <Preferences.h>
#include <WiFi.h>
#include <WiFiUdp.h>

#include "booth.h"
#include "digestra_net.h"

namespace booth {
namespace {
const uint16_t PORT_UDP = 8081;  // siaran "DIGESTRA <port>" dari booth/server.js
SemaphoreHandle_t kunci;
QueueHandle_t antrean;
Data terakhir;
volatile uint32_t dapatAt = 0;
char hub[40] = "";  // "ip:port", dijaga kunci
struct Aksi { char nama[8]; int8_t kat; float g; };

void simpanHub(const char *h) {
  Preferences p;
  p.begin("booth", false);
  p.putString("hub", h);
  p.end();
}
void setHub(const char *h, bool simpan) {
  xSemaphoreTake(kunci, portMAX_DELAY);
  bool beda = strcmp(hub, h) != 0;
  strncpy(hub, h, sizeof hub - 1);
  xSemaphoreGive(kunci);
  if (beda) Serial.printf("# booth: laptop di %s\n", h);
  if (beda && simpan) simpanHub(h);
}

bool tanya(const char *alamat, const Aksi *a) {
  char url[120];
  if (a) snprintf(url, sizeof url, "http://%s/alat?aksi=%s&kat=%d&g=%.0f", alamat, a->nama, a->kat, a->g);
  else snprintf(url, sizeof url, "http://%s/alat", alamat);
  WiFiClient tcp;
  HTTPClient http;
  http.setConnectTimeout(1500);
  http.setTimeout(1500);
  http.setReuse(false);
  if (!http.begin(tcp, url)) return false;
  int kode = a ? http.POST("") : http.GET();
  bool ok = false;
  if (kode == 200) {
    String isi = http.getString();
    Data d;
    if (urai(isi.c_str(), d)) {
      xSemaphoreTake(kunci, portMAX_DELAY);
      terakhir = d;
      xSemaphoreGive(kunci);
      dapatAt = millis() | 1;
      ok = true;
    }
  }
  http.end();
  return ok;
}

void tugas(void *) {
  WiFiUDP udp;
  bool udpNyala = false;
  uint32_t wifiAt = millis();
  uint8_t gagal = 0;
  for (;;) {
    if (WiFi.status() != WL_CONNECTED) {
      if (udpNyala) { udp.stop(); udpNyala = false; }
      if (millis() - wifiAt > 15000) { wifiAt = millis(); WiFi.reconnect(); }
      vTaskDelay(pdMS_TO_TICKS(300));
      continue;
    }
    wifiAt = millis();
    if (!udpNyala) udpNyala = udp.begin(PORT_UDP);
    while (udp.parsePacket() > 0) {
      char b[32];
      int n = udp.read(b, sizeof b - 1);
      b[n > 0 ? n : 0] = 0;
      unsigned port;
      if (sscanf(b, "DIGESTRA %u", &port) == 1 && port > 0 && port < 65536) {
        char h[40];
        snprintf(h, sizeof h, "%s:%u", udp.remoteIP().toString().c_str(), port);
        setHub(h, true);
      }
    }
    char h[40];
    xSemaphoreTake(kunci, portMAX_DELAY);
    strcpy(h, hub);
    xSemaphoreGive(kunci);
    // siaran diblokir hotspot: coba juga gateway (laptop yang membuat hotspot sendiri)
    if (gagal >= 3 && gagal % 2) snprintf(h, sizeof h, "%s:8080", WiFi.gatewayIP().toString().c_str());
    if (!h[0]) { gagal = 3; vTaskDelay(pdMS_TO_TICKS(300)); continue; }

    Aksi a;
    bool adaAksi = xQueueReceive(antrean, &a, pdMS_TO_TICKS(500)) == pdTRUE;  // tombol langsung dikirim
    if (tanya(h, adaAksi ? &a : nullptr)) {
      gagal = 0;
      setHub(h, true);
    } else {
      gagal = gagal < 250 ? gagal + 1 : 3;
      vTaskDelay(pdMS_TO_TICKS(gagal > 5 ? 1500 : 300));
    }
  }
}
}  // namespace

void begin() {
  kunci = xSemaphoreCreateMutex();
  antrean = xQueueCreate(6, sizeof(Aksi));
  Preferences p;
  p.begin("booth", true);
  String h = p.getString("hub", "");
  p.end();
  strncpy(hub, h.c_str(), sizeof hub - 1);
  dnet::begin("timbang");  // hanya menyalakan WiFi (ssid/pass dari Serial); dnet::loop() (MQTT) tidak dipakai
  xTaskCreatePinnedToCore(tugas, "booth", 8192, nullptr, 1, nullptr, 0);
}

bool data(Data &d) {
  uint32_t at = dapatAt;
  if (!at || millis() - at > 8000) return false;
  xSemaphoreTake(kunci, portMAX_DELAY);
  d = terakhir;
  xSemaphoreGive(kunci);
  d.recUmur += (millis() - at) / 1000;
  return true;
}

void kirim(const char *aksi, int kat, float g) {
  uint32_t at = dapatAt;
  if (!at || millis() - at > 8000) return;  // tidak ada laptop: jangan menumpuk tombol lama
  Aksi a = {};
  strncpy(a.nama, aksi, sizeof a.nama - 1);
  a.kat = kat;
  a.g = g;
  xQueueSend(antrean, &a, 0);
}

bool perintah(const String &cmd, const String &arg) {
  if (cmd != "hub") return false;
  if (arg.length() >= 7 && arg.length() < 32) setHub((arg.indexOf(':') < 0 ? arg + ":8080" : arg).c_str(), true);
  printStatus();
  return true;
}

void printStatus() {
  char h[40];
  xSemaphoreTake(kunci, portMAX_DELAY);
  strcpy(h, hub);
  xSemaphoreGive(kunci);
  uint32_t at = dapatAt;
  Serial.printf("# WiFi '%s' %s %s\n", WiFi.SSID().c_str(), WiFi.status() == WL_CONNECTED ? "OK" : "belum",
                WiFi.localIP().toString().c_str());
  Serial.printf("# laptop booth %s: %s\n", h[0] ? h : "(belum ditemukan)",
                at && millis() - at < 8000 ? "tersambung" : "tidak ada, layar jalan sendiri");
}
}  // namespace booth
