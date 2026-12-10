// DIGESTRA kontroler sel uji 30 L (Sel A/B/C).
// Membaca pH (PH-4502C), suhu isi (DS18B20), tekanan ruang gas (BMP280),
// menjalankan jadwal pengaduk (motor DC 12 V lewat D4184), mengirim data ke Pi.
//
// Batas peran firmware (Lapis 2):
// - Pemanas TIDAK dikendalikan firmware. Termostat bawaan pemanas berdiri sendiri,
//   jadi kolom pemanas_on dibiarkan kosong (tidak diukur).
// - Jadwal aduk lokal dan deterministik, ada batas lama nyala. Pi/AI tidak bisa
//   menyalakan motor (tidak ada subscribe MQTT); aduk manual hanya via tombol/Serial.
// - Alarm di sini hanya catatan/data, bukan pengaman. Pengaman gas tetap pasif.

#include <Adafruit_BMP280.h>
#include <Arduino.h>
#include <DallasTemperature.h>
#include <OneWire.h>
#include <Preferences.h>
#include <WiFi.h>
#include <Wire.h>
#include <esp_task_wdt.h>

#include <algorithm>

#include "digestra_net.h"
#include "pins.h"

#ifndef SEL_ID
#error "SEL_ID belum didefinisikan (pakai env sel_a / sel_b / sel_c)"
#endif

static const uint32_t MOTOR_MAX_ON_S = 300;   // batas keras satu kali aduk
static const uint32_t MOTOR_MIN_REST_S = 60;  // jeda minimum antar aduk
static const float PH_ALARM = 6.5f;
static const float SUHU_MIN = 30.0f, SUHU_MAX = 40.0f;
static const int LEDC_CH = 0;

// ---------------- konfigurasi (NVS) ----------------
struct Cfg {
  float ph1 = 7.0f, mv1 = 1667.0f;   // titik netral (bawaan: tebakan sebelum kalibrasi)
  float ph2 = 4.0f, mv2 = 2018.0f;   // titik kedua (bawaan: kemiringan ±117 mV/pH di pin)
  uint8_t phPts = 0;                 // 0 = belum, 1 = satu titik, 2 = dua titik
  uint16_t adukIntMin = 120;         // aduk tiap N menit (0 = mati)
  uint16_t adukDurS = 60;            // lama aduk terjadwal
  uint8_t pwm = 100;                 // % duty motor
  uint16_t liveS = 10;               // kirim data live tiap N detik
  uint8_t logMin = 5;                // baris logbook tiap N menit (rata-rata)
} cfg;
Preferences prefs;

void loadCfg() {
  prefs.begin("sel", true);
  cfg.ph1 = prefs.getFloat("ph1", cfg.ph1);
  cfg.mv1 = prefs.getFloat("mv1", cfg.mv1);
  cfg.ph2 = prefs.getFloat("ph2", cfg.ph2);
  cfg.mv2 = prefs.getFloat("mv2", cfg.mv2);
  cfg.phPts = prefs.getUChar("phPts", 0);
  cfg.adukIntMin = prefs.getUShort("aInt", cfg.adukIntMin);
  cfg.adukDurS = prefs.getUShort("aDur", cfg.adukDurS);
  cfg.pwm = prefs.getUChar("pwm", cfg.pwm);
  cfg.liveS = prefs.getUShort("liveS", cfg.liveS);
  cfg.logMin = prefs.getUChar("logMin", cfg.logMin);
  prefs.end();
}

void saveCfg() {
  prefs.begin("sel", false);
  prefs.putFloat("ph1", cfg.ph1);
  prefs.putFloat("mv1", cfg.mv1);
  prefs.putFloat("ph2", cfg.ph2);
  prefs.putFloat("mv2", cfg.mv2);
  prefs.putUChar("phPts", cfg.phPts);
  prefs.putUShort("aInt", cfg.adukIntMin);
  prefs.putUShort("aDur", cfg.adukDurS);
  prefs.putUChar("pwm", cfg.pwm);
  prefs.putUShort("liveS", cfg.liveS);
  prefs.putUChar("logMin", cfg.logMin);
  prefs.end();
}

// ---------------- sensor ----------------
OneWire ow(PIN_DS18B20);
DallasTemperature ds(&ow);
Adafruit_BMP280 bmp;
bool bmpOk = false;
uint8_t bmpAddr = 0;
bool dsOk = false;
uint32_t dsReqAt = 0;
float suhuNow = NAN, tekNow = NAN, phMvNow = NAN;

float readPhMv() {
  // 64 sampel, buang 16 terendah dan 16 tertinggi, rata-rata sisanya
  uint16_t v[64];
  for (int i = 0; i < 64; i++) v[i] = analogReadMilliVolts(PIN_PH_ADC);
  std::sort(v, v + 64);
  uint32_t s = 0;
  for (int i = 16; i < 48; i++) s += v[i];
  return s / 32.0f;
}

float phFromMv(float mv) {
  float slope;  // pH per mV
  if (cfg.phPts >= 2 && fabsf(cfg.mv2 - cfg.mv1) > 1)
    slope = (cfg.ph2 - cfg.ph1) / (cfg.mv2 - cfg.mv1);
  else
    slope = -1.0f / 117.0f;  // perkiraan PH-4502C lewat pembagi 2/3
  return cfg.ph1 + slope * (mv - cfg.mv1);
}

void beginSensors() {
  analogSetPinAttenuation(PIN_PH_ADC, ADC_11db);
  ds.begin();
  ds.setResolution(12);
  ds.setWaitForConversion(false);
  dsOk = ds.getDeviceCount() > 0;
  if (dsOk) {
    ds.requestTemperatures();
    dsReqAt = millis();
  }
  // GY-BMP280 umumnya 0x76; modul Adafruit 0x77
  for (uint8_t a : {0x76, 0x77}) {
    if (bmp.begin(a)) {
      bmpOk = true;
      bmpAddr = a;
      bmp.setSampling(Adafruit_BMP280::MODE_NORMAL, Adafruit_BMP280::SAMPLING_X2,
                      Adafruit_BMP280::SAMPLING_X16, Adafruit_BMP280::FILTER_X16,
                      Adafruit_BMP280::STANDBY_MS_500);
      break;
    }
  }
  Serial.printf("# sensor: DS18B20 %s, BMP280 %s", dsOk ? "OK" : "TIDAK ADA", bmpOk ? "OK" : "TIDAK ADA");
  if (bmpOk) Serial.printf(" (0x%02X)", bmpAddr);
  Serial.printf(", pH %s\n", cfg.phPts ? "terkalibrasi" : "BELUM dikalibrasi");
}

void sampleSensors() {
  phMvNow = readPhMv();
  if (dsOk && millis() - dsReqAt >= 800) {
    float t = ds.getTempCByIndex(0);
    suhuNow = (t == DEVICE_DISCONNECTED_C || t < -50) ? NAN : t;
    ds.requestTemperatures();
    dsReqAt = millis();
  } else if (!dsOk) {
    suhuNow = NAN;
  }
  tekNow = bmpOk ? bmp.readPressure() / 100.0f : NAN;
  if (tekNow < 300 || tekNow > 1200) tekNow = NAN;
}

// ---------------- motor pengaduk ----------------
bool motorOn = false;
uint32_t motorStart = 0, motorDurMs = 0, motorStop = 0, lastAdukSched = 0;
String motorWhy;

void motorWrite(uint8_t pct) { ledcWrite(LEDC_CH, (uint32_t)pct * 255 / 100); }

bool startAduk(uint32_t durS, const char *why) {
  if (motorOn) return false;
  if (motorStop && millis() - motorStop < MOTOR_MIN_REST_S * 1000UL) {
    Serial.printf("# aduk ditolak: jeda minimum %lu s belum lewat\n", (unsigned long)MOTOR_MIN_REST_S);
    return false;
  }
  if (durS > MOTOR_MAX_ON_S) durS = MOTOR_MAX_ON_S;
  motorOn = true;
  motorStart = millis();
  motorDurMs = durS * 1000UL;
  motorWhy = why;
  Serial.printf("# aduk mulai: %lu s (%s)\n", (unsigned long)durS, why);
  return true;
}

void stopAduk(const char *why) {
  if (!motorOn) return;
  motorOn = false;
  motorWrite(0);
  motorStop = millis();
  Serial.printf("# aduk berhenti (%s)\n", why);
}

void motorLoop() {
  uint32_t now = millis();
  if (motorOn) {
    uint32_t el = now - motorStart;
    if (el >= motorDurMs || el >= MOTOR_MAX_ON_S * 1000UL) {
      stopAduk("selesai");
    } else {
      // soft start 1 s supaya gearbox dan PSU tidak kaget
      uint32_t pct = el < 1000 ? cfg.pwm * el / 1000 : cfg.pwm;
      motorWrite(pct);
    }
  }
  if (cfg.adukIntMin && now - lastAdukSched >= cfg.adukIntMin * 60000UL) {
    lastAdukSched = now;
    startAduk(cfg.adukDurS, "pengadukan terjadwal");
  }
}

// ---------------- akumulasi & buffer logbook ----------------
struct Acc {
  double ph = 0, suhu = 0, tek = 0;
  uint16_t nPh = 0, nSuhu = 0, nTek = 0;
  bool aduk = false;
  String note;
  void add() {
    if (!isnan(phMvNow)) { ph += phFromMv(phMvNow); nPh++; }
    if (!isnan(suhuNow)) { suhu += suhuNow; nSuhu++; }
    if (!isnan(tekNow)) { tek += tekNow; nTek++; }
    if (motorOn) aduk = true;
  }
  void addNote(const String &s) {
    if (note.indexOf(s) >= 0) return;
    if (note.length()) note += "; ";
    note += s;
  }
  float mPh() const { return nPh ? ph / nPh : NAN; }
  float mSuhu() const { return nSuhu ? suhu / nSuhu : NAN; }
  float mTek() const { return nTek ? tek / nTek : NAN; }
} live, row;

struct LogRow {
  uint32_t seq, ms;
  float ph, suhu, tek;
  bool aduk;
  char note[128];
};
static const int RING = 288;  // 24 jam baris 5 menit, kalau Pi/WiFi mati
LogRow ring[RING];
uint32_t seqNext = 1, seqSent = 0;
uint32_t bootId;

String fmt(float v, int d) { return isnan(v) ? String("null") : String(v, d); }

void sendRow(const LogRow &r) {
  char buf[400];
  String ts = dnet::clockValid() ? dnet::iso(time(nullptr) - (millis() - r.ms) / 1000) : String();
  snprintf(buf, sizeof buf,
           "{\"sel\":\"%s\",\"boot\":\"%08lx\",\"seq\":%lu,\"age_s\":%lu,\"ts\":\"%s\",\"ph\":%s,"
           "\"suhu_c\":%s,\"tekanan_hpa\":%s,\"pemanas_on\":null,\"pengaduk_on\":%d,"
           "\"catatan\":\"%s\",\"ph_kal\":%d}",
           SEL_ID, (unsigned long)bootId, (unsigned long)r.seq, (unsigned long)((millis() - r.ms) / 1000),
           ts.c_str(), fmt(r.ph, 2).c_str(), fmt(r.suhu, 1).c_str(), fmt(r.tek, 1).c_str(), r.aduk ? 1 : 0,
           r.note, cfg.phPts);
  // penanda terkirim hanya maju berurutan; baris lama yang belum terkirim tetap dikirim ulang
  if (dnet::publish("log", buf) && r.seq == seqSent + 1) seqSent = r.seq;
}

void closeRow() {
  LogRow &r = ring[seqNext % RING];
  r.seq = seqNext++;
  r.ms = millis();
  r.ph = row.mPh();
  r.suhu = row.mSuhu();
  r.tek = row.mTek();
  r.aduk = row.aduk;
  if (row.aduk && motorWhy.length()) row.addNote(motorWhy);
  if (!cfg.phPts) row.addNote("pH belum dikalibrasi");
  strlcpy(r.note, row.note.c_str(), sizeof r.note);
  row = Acc();
  sendRow(r);
}

void replayUnsent() {
  // kirim ulang satu baris per putaran loop supaya loop tetap lancar
  static uint32_t lastTry = 0;
  if (!dnet::mqttOk() || seqSent + 1 >= seqNext || millis() - lastTry < 200) return;
  lastTry = millis();
  uint32_t oldest = seqNext > RING ? seqNext - RING : 1;
  if (seqSent + 1 < oldest) seqSent = oldest - 1;  // yang lebih tua sudah tertimpa
  sendRow(ring[(seqSent + 1) % RING]);
}

void checkAlarms(Acc &a) {
  float p = cfg.phPts ? phFromMv(phMvNow) : NAN;
  if (!isnan(p) && p < PH_ALARM) a.addNote("pH di bawah 6,5");
  if (!isnan(suhuNow) && (suhuNow < SUHU_MIN || suhuNow > SUHU_MAX)) a.addNote("suhu di luar 30-40 C");
  if (isnan(suhuNow)) a.addNote("DS18B20 tidak terbaca");
  if (isnan(tekNow)) a.addNote("BMP280 tidak terbaca");
}

void sendLive() {
  char buf[360];
  snprintf(buf, sizeof buf,
           "{\"sel\":\"%s\",\"ph\":%s,\"ph_mv\":%s,\"suhu_c\":%s,\"tekanan_hpa\":%s,\"pengaduk_on\":%d,"
           "\"ph_kal\":%d,\"catatan\":\"%s\",\"rssi\":%d,\"up_s\":%lu}",
           SEL_ID, fmt(live.mPh(), 2).c_str(), fmt(phMvNow, 1).c_str(), fmt(live.mSuhu(), 2).c_str(),
           fmt(live.mTek(), 2).c_str(), motorOn ? 1 : 0, cfg.phPts, live.note.c_str(),
           dnet::wifiOk() ? WiFi.RSSI() : 0, (unsigned long)(millis() / 1000));
  dnet::publish("live", buf);
  live = Acc();
}

// ---------------- perintah Serial ----------------
void help() {
  Serial.printf("# Sel %s\n", SEL_ID);
  Serial.println("#  status            ringkasan pembacaan sekarang");
  Serial.println("#  diag              cek semua sensor (I2C scan, mV pH, ROM DS18B20)");
  Serial.println("#  phcal <pH>        kalibrasi: celup probe di buffer, tunggu 1-2 menit, lalu");
  Serial.println("#                    'phcal 6.86' (netral) dan 'phcal 4.00' atau 'phcal 9.18'");
  Serial.println("#  phcal reset       hapus kalibrasi pH");
  Serial.println("#  aduk [detik]      aduk manual sekarang (maks 300 s)");
  Serial.println("#  stop              hentikan motor");
  Serial.println("#  jadwal <menit> <detik>  aduk terjadwal (0 = mati), mis. 'jadwal 120 60'");
  Serial.println("#  pwm <10-100>      kecepatan motor (%)");
  Serial.println("#  interval <detik>  kirim data live tiap N detik (bawaan 10)");
  Serial.println("#  logmenit <1-60>   baris logbook tiap N menit (bawaan 5)");
}

void printStatus() {
  Serial.printf("# Sel %s | pH %s (%.1f mV, %s) | suhu %s C | tekanan %s hPa | motor %s\n", SEL_ID,
                fmt(phFromMv(phMvNow), 2).c_str(), phMvNow,
                cfg.phPts == 2 ? "kal 2 titik" : cfg.phPts == 1 ? "kal 1 titik" : "BELUM kal",
                fmt(suhuNow, 2).c_str(), fmt(tekNow, 1).c_str(), motorOn ? "NYALA" : "mati");
  Serial.printf("# jadwal aduk tiap %u menit selama %u s, pwm %u%%, live %u s, logbook %u menit\n",
                cfg.adukIntMin, cfg.adukDurS, cfg.pwm, cfg.liveS, cfg.logMin);
  Serial.printf("# baris logbook: dibuat %lu, terkirim %lu\n", (unsigned long)(seqNext - 1),
                (unsigned long)seqSent);
  dnet::printStatus();
}

void diag() {
  Serial.println("# ---- diag ----");
  Serial.print("# I2C:");
  int n = 0;
  for (uint8_t a = 1; a < 127; a++) {
    Wire.beginTransmission(a);
    if (Wire.endTransmission() == 0) { Serial.printf(" 0x%02X", a); n++; }
  }
  Serial.printf(n ? "  (BMP280 = 0x76/0x77)\n" : " tidak ada perangkat. Cek SDA=%d SCL=%d, 3V3, GND\n",
                PIN_I2C_SDA, PIN_I2C_SCL);
  float mv = readPhMv();
  Serial.printf("# pH: pin GPIO%d = %.1f mV, Po kira-kira %.0f mV (Po 2500 mV = pH 7 sebelum kal)\n",
                PIN_PH_ADC, mv, mv * PH_DIVIDER_RATIO);
  if (mv > 3000) Serial.println("#   PERINGATAN: >3000 mV di pin, cek pembagi tegangan Po!");
  if (mv < 50) Serial.println("#   PERINGATAN: ~0 mV, kabel Po putus atau modul tidak dapat 5 V");
  int cnt = ds.getDeviceCount();
  Serial.printf("# DS18B20 di GPIO%d: %d sensor", PIN_DS18B20, cnt);
  DeviceAddress addr;
  if (cnt && ds.getAddress(addr, 0)) {
    Serial.print(" ROM ");
    for (int i = 0; i < 8; i++) Serial.printf("%02X", addr[i]);
  }
  Serial.println(cnt ? "" : "  (cek pull-up 4,7k ke 3V3)");
  if (bmpOk)
    Serial.printf("# BMP280 0x%02X: %.2f hPa, %.2f C (suhu papan)\n", bmpAddr, bmp.readPressure() / 100.0f,
                  bmp.readTemperature());
  else
    Serial.println("# BMP280: tidak terdeteksi");
  Serial.printf("# heap bebas %u B, uptime %lu s\n", ESP.getFreeHeap(), (unsigned long)(millis() / 1000));
  dnet::printStatus();
}

void phCal(const String &arg) {
  if (arg == "reset") {
    Cfg d;
    cfg.ph1 = d.ph1;
    cfg.mv1 = d.mv1;
    cfg.ph2 = d.ph2;
    cfg.mv2 = d.mv2;
    cfg.phPts = 0;
    saveCfg();
    Serial.println("# kalibrasi pH dihapus");
    return;
  }
  float ph = arg.toFloat();
  if (ph < 1 || ph > 13) {
    Serial.println("# format: phcal 6.86   (nilai buffer yang dipakai)");
    return;
  }
  Serial.println("# mengukur 3 detik, probe jangan digoyang...");
  double s = 0;
  for (int i = 0; i < 30; i++) {
    s += readPhMv();
    delay(100);
    esp_task_wdt_reset();
  }
  float mv = s / 30;
  if (fabsf(ph - 7.0f) < 1.0f) {
    cfg.ph1 = ph;
    cfg.mv1 = mv;
    if (cfg.phPts == 0) cfg.phPts = 1;
  } else {
    cfg.ph2 = ph;
    cfg.mv2 = mv;
    cfg.phPts = 2;
  }
  saveCfg();
  Serial.printf("# KALIBRASI pH: buffer %.2f -> %.1f mV di pin (Po ~%.0f mV), suhu %s C\n", ph, mv,
                mv * PH_DIVIDER_RATIO, fmt(suhuNow, 1).c_str());
  if (cfg.phPts == 2) {
    float mvPerPh = (cfg.mv1 - cfg.mv2) / (cfg.ph2 - cfg.ph1);
    Serial.printf("# kemiringan %.1f mV/pH di pin (wajar ~80-160). Titik: %.2f@%.0f, %.2f@%.0f\n",
                  -mvPerPh, cfg.ph1, cfg.mv1, cfg.ph2, cfg.mv2);
    if (fabsf(mvPerPh) < 60 || fabsf(mvPerPh) > 200)
      Serial.println("# PERINGATAN: kemiringan tidak wajar. Cek buffer, bilas probe, ulangi.");
  } else {
    Serial.println("# sekarang celupkan ke buffer kedua (4.00 atau 9.18) lalu 'phcal 4.00'");
  }
  Serial.println("# salin baris KALIBRASI ini ke sheet 4_Kalibrasi");
}

bool handle(const String &cmd, const String &arg) {
  if (cmd == "status") { printStatus(); return true; }
  if (cmd == "diag") { diag(); return true; }
  if (cmd == "phcal") { phCal(arg); return true; }
  if (cmd == "aduk") {
    uint32_t d = arg.toInt() > 0 ? arg.toInt() : cfg.adukDurS;
    startAduk(d, "pengadukan manual");
    return true;
  }
  if (cmd == "stop") { stopAduk("manual"); return true; }
  if (cmd == "jadwal") {
    int sp = arg.indexOf(' ');
    if (sp < 0) { Serial.println("# format: jadwal <menit> <detik>"); return true; }
    cfg.adukIntMin = constrain(arg.substring(0, sp).toInt(), 0, 1440);
    cfg.adukDurS = constrain(arg.substring(sp + 1).toInt(), 5, (int)MOTOR_MAX_ON_S);
    saveCfg();
    lastAdukSched = millis();
    Serial.printf("# jadwal: tiap %u menit, %u s\n", cfg.adukIntMin, cfg.adukDurS);
    return true;
  }
  if (cmd == "pwm") {
    cfg.pwm = constrain(arg.toInt(), 10, 100);
    saveCfg();
    Serial.printf("# pwm %u%%\n", cfg.pwm);
    return true;
  }
  if (cmd == "interval") {
    cfg.liveS = constrain(arg.toInt(), 2, 600);
    saveCfg();
    Serial.printf("# live tiap %u s\n", cfg.liveS);
    return true;
  }
  if (cmd == "logmenit") {
    cfg.logMin = constrain(arg.toInt(), 1, 60);
    saveCfg();
    Serial.printf("# logbook tiap %u menit\n", cfg.logMin);
    return true;
  }
  return false;
}

// ---------------- setup / loop ----------------
uint32_t lastSample = 0, lastLive = 0, lastRow = 0, lastLed = 0;
bool btnPrev = true, ledState = false;
uint32_t btnChange = 0;

void setup() {
  // Motor dipastikan mati paling awal
  ledcSetup(LEDC_CH, 500, 8);
  ledcAttachPin(PIN_MOTOR_PWM, LEDC_CH);
  ledcWrite(LEDC_CH, 0);
  pinMode(PIN_LED, OUTPUT);
  pinMode(PIN_BTN_ADUK, INPUT_PULLUP);

  Serial.begin(115200);
  delay(300);
  bootId = esp_random();
  Serial.printf("\n# DIGESTRA Sel %s, firmware %s %s, boot %08lx\n", SEL_ID, __DATE__, __TIME__,
                (unsigned long)bootId);
  Wire.begin(PIN_I2C_SDA, PIN_I2C_SCL);
  loadCfg();
  beginSensors();
  dnet::begin("sel/" SEL_ID);
  dcon::begin(handle, help);
  esp_task_wdt_init(15, true);
  esp_task_wdt_add(NULL);
  lastAdukSched = millis();
  Serial.println("# ketik 'help' untuk daftar perintah");
}

void loop() {
  esp_task_wdt_reset();
  uint32_t now = millis();
  dcon::loop();
  dnet::loop();
  motorLoop();

  // tombol aduk manual (aktif LOW)
  bool b = digitalRead(PIN_BTN_ADUK);
  if (b != btnPrev && now - btnChange > 50) {
    btnChange = now;
    btnPrev = b;
    if (!b) {
      if (motorOn) stopAduk("tombol");
      else startAduk(cfg.adukDurS, "pengadukan manual");
    }
  }

  if (now - lastSample >= 1000) {
    lastSample = now;
    sampleSensors();
    live.add();
    row.add();
    checkAlarms(live);
    checkAlarms(row);
  }
  if (now - lastLive >= cfg.liveS * 1000UL) {
    lastLive = now;
    sendLive();
  }
  if (now - lastRow >= cfg.logMin * 60000UL) {
    lastRow = now;
    closeRow();
  }
  replayUnsent();

  if (now - lastLed >= 250) {
    lastLed = now;
    ledState = dnet::mqttOk() ? true : !ledState;
    digitalWrite(PIN_LED, ledState);
  }
}
