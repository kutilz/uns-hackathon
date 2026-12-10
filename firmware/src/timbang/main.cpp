// DIGESTRA stasiun timbang-pilah.
// Load cell 60 kg + HX711, 5 tombol kategori (4 kategori Perban BGN + non-pangan),
// OLED 0,96" SSD1306, RTC DS3231. Rekaman disimpan dulu di flash (LittleFS),
// lalu dikirim ke Pi lewat MQTT; yang belum terkirim dikirim ulang saat tersambung.
//
// Cara pakai petugas:
//   1. Platform kosong -> tekan TARE (sekali saja per hari, atau saat angka tidak 0).
//   2. Taruh ember kategori yang berisi -> tunggu angka diam -> tekan tombol kategorinya.
//      Berat ember kosong otomatis dikurangkan.
//   3. Menyimpan berat ember kosong: taruh ember KOSONG -> tahan tombol kategorinya 3 detik.

#include <Adafruit_GFX.h>
#include <Adafruit_SSD1306.h>
#include <Arduino.h>
#include <FS.h>
#include <HX711.h>
#include <LittleFS.h>
#include <Preferences.h>
#include <RTClib.h>
#include <Wire.h>
#include <esp_sntp.h>
#include <esp_task_wdt.h>
#include <sys/time.h>

#include "digestra_net.h"
#include "pins.h"

static const char *FILE_REKAMAN = "/rekaman.csv";
static const int NKAT = 5;
static const char *KAT_KEY[NKAT] = {"karbohidrat", "protein", "sayur", "buah", "non_pangan"};
static const char *KAT_LCD[NKAT] = {"Karbo (nasi)", "Protein(lauk)", "Sayur", "Buah", "Non-pangan"};
static const uint8_t KAT_PIN[NKAT] = {PIN_BTN_KARBO, PIN_BTN_PROTEIN, PIN_BTN_SAYUR, PIN_BTN_BUAH,
                                      PIN_BTN_NONPANGAN};
static const float MIN_NETTO_G = 50;
static const uint32_t LONG_PRESS_MS = 3000;

// ---------------- konfigurasi (NVS) ----------------
Preferences prefs;
struct Cfg {
  int32_t offset = 0;      // raw HX711 saat platform kosong
  float factor = 60.0f;    // count per gram (perkiraan sebelum kalibrasi)
  bool kal = false;
  float ember[NKAT] = {0, 0, 0, 0, 0};  // berat ember kosong per kategori (g)
  float stabilG = 20;      // ambang stabil (g, rentang 8 bacaan terakhir)
  uint32_t seq = 0, sent = 0;
} cfg;

void loadCfg() {
  prefs.begin("tb", true);
  cfg.offset = prefs.getInt("off", 0);
  cfg.factor = prefs.getFloat("fac", cfg.factor);
  cfg.kal = prefs.getBool("kal", false);
  for (int i = 0; i < NKAT; i++) cfg.ember[i] = prefs.getFloat(("e" + String(i)).c_str(), 0);
  cfg.stabilG = prefs.getFloat("stab", cfg.stabilG);
  cfg.seq = prefs.getUInt("seq", 0);
  cfg.sent = prefs.getUInt("sent", 0);
  prefs.end();
}
template <typename F> void withPrefs(F f) {
  prefs.begin("tb", false);
  f();
  prefs.end();
}

// ---------------- perangkat ----------------
HX711 scale;
Adafruit_SSD1306 oled(128, 64, &Wire, -1);
RTC_DS3231 rtc;
bool oledOk = false, rtcOk = false, fsOk = false, ntpSynced = false;
uint32_t bootId;

// 8 bacaan terakhir (HX711 10 SPS -> ±0,8 s)
int32_t rawBuf[8];
uint8_t rawN = 0, rawI = 0;
uint32_t lastRawAt = 0;

float rawAvg() {
  if (!rawN) return NAN;
  double s = 0;
  for (int i = 0; i < rawN; i++) s += rawBuf[i];
  return s / rawN;
}
float grossG() { return rawN ? (rawAvg() - cfg.offset) / cfg.factor : NAN; }
bool stable() {
  if (rawN < 8) return false;
  int32_t mn = rawBuf[0], mx = rawBuf[0];
  for (int i = 1; i < 8; i++) { mn = min(mn, rawBuf[i]); mx = max(mx, rawBuf[i]); }
  return fabsf((mx - mn) / cfg.factor) <= cfg.stabilG;
}
void scaleLoop() {
  if (scale.is_ready()) {
    rawBuf[rawI] = scale.read();
    rawI = (rawI + 1) % 8;
    if (rawN < 8) rawN++;
    lastRawAt = millis();
  }
}
bool hxOk() { return millis() - lastRawAt < 1000; }

// ---------------- jam ----------------
void clockFromRtc() {
  if (!rtcOk || rtc.lostPower()) return;
  DateTime d = rtc.now();  // RTC disimpan dalam WIB
  struct tm t = {};
  t.tm_year = d.year() - 1900; t.tm_mon = d.month() - 1; t.tm_mday = d.day();
  t.tm_hour = d.hour(); t.tm_min = d.minute(); t.tm_sec = d.second();
  setenv("TZ", "WIB-7", 1);
  tzset();
  time_t e = mktime(&t);
  struct timeval tv = {e, 0};
  settimeofday(&tv, nullptr);
}
void rtcFromClock() {
  if (!rtcOk || !dnet::clockValid()) return;
  time_t e = time(nullptr);
  struct tm t;
  localtime_r(&e, &t);
  rtc.adjust(DateTime(t.tm_year + 1900, t.tm_mon + 1, t.tm_mday, t.tm_hour, t.tm_min, t.tm_sec));
}

// ---------------- tampilan ----------------
String msg1, msg2;
uint32_t msgUntil = 0;
void flash(const String &a, const String &b, uint32_t ms = 4000) {
  msg1 = a; msg2 = b; msgUntil = millis() + ms;
  Serial.printf("# %s %s\n", a.c_str(), b.c_str());
}
String kg(float g) {
  String s = String(g / 1000.0f, 2);
  s.replace('.', ',');
  return s + " kg";
}
void draw() {
  if (!oledOk) return;
  oled.clearDisplay();
  oled.setTextColor(SSD1306_WHITE);
  oled.setTextSize(1);
  oled.setCursor(0, 0);
  char jam[8] = "--:--";
  if (dnet::clockValid()) {
    time_t e = time(nullptr);
    struct tm t;
    localtime_r(&e, &t);
    strftime(jam, sizeof jam, "%H:%M", &t);
  }
  oled.printf("DIGESTRA  %s %s%s", jam, dnet::wifiOk() ? "W" : "-", dnet::mqttOk() ? "M" : "-");
  oled.setTextSize(2);
  oled.setCursor(0, 16);
  float g = grossG();
  oled.print(!hxOk() ? String("HX711 ?") : kg(g));
  oled.setTextSize(1);
  oled.setCursor(0, 40);
  if (millis() < msgUntil) {
    oled.print(msg1);
    oled.setCursor(0, 52);
    oled.print(msg2);
  } else {
    oled.print(!cfg.kal ? "BELUM DIKALIBRASI" : stable() ? "Stabil" : "Menunggu stabil...");
    oled.setCursor(0, 52);
    oled.printf("Terkirim %lu/%lu", (unsigned long)cfg.sent, (unsigned long)cfg.seq);
  }
  oled.display();
}

// ---------------- rekaman ----------------
// baris file: seq,epoch,boot,ms,kategori,netto_g,ember_g,bruto_g
bool publishLine(const String &line) {  // false = baris rusak
  char kat[16];
  unsigned long seq, epoch, boot, ms;
  float net, emb, bru;
  if (sscanf(line.c_str(), "%lu,%lu,%lx,%lu,%15[^,],%f,%f,%f", &seq, &epoch, &boot, &ms, kat, &net, &emb,
             &bru) != 8)
    return false;
  String ts = epoch ? dnet::iso(epoch) : String();
  long age = (!epoch && boot == bootId) ? (long)((millis() - ms) / 1000) : -1;
  char buf[320];
  snprintf(buf, sizeof buf,
           "{\"seq\":%lu,\"boot\":\"%08lx\",\"ts\":\"%s\",\"age_s\":%ld,\"kategori\":\"%s\",\"netto_g\":%.0f,"
           "\"ember_g\":%.0f,\"bruto_g\":%.0f,\"kal\":%d}",
           seq, boot, ts.c_str(), age, kat, net, emb, bru, cfg.kal ? 1 : 0);
  if (dnet::publish("rekaman", buf)) {
    cfg.sent = seq;
    withPrefs([] { prefs.putUInt("sent", cfg.sent); });
  }
  return true;
}

String findLine(uint32_t seq) {
  File f = LittleFS.open(FILE_REKAMAN, "r");
  if (!f) return String();
  String prefix = String(seq) + ",";
  while (f.available()) {
    String l = f.readStringUntil('\n');
    if (l.startsWith(prefix)) { f.close(); return l; }
  }
  f.close();
  return String();
}

void record(int k) {
  float bruto = grossG();
  float net = bruto - cfg.ember[k];
  if (net < MIN_NETTO_G) {
    flash("Terlalu ringan", "Isi ember? " + kg(net));
    return;
  }
  cfg.seq++;
  time_t e = dnet::clockValid() ? time(nullptr) : 0;
  char line[128];
  snprintf(line, sizeof line, "%lu,%lu,%08lx,%lu,%s,%.0f,%.0f,%.0f", (unsigned long)cfg.seq,
           (unsigned long)e, (unsigned long)bootId, (unsigned long)millis(), KAT_KEY[k], net, cfg.ember[k],
           bruto);
  if (fsOk) {
    File f = LittleFS.open(FILE_REKAMAN, "a");
    if (f) { f.println(line); f.close(); }
  }
  withPrefs([] { prefs.putUInt("seq", cfg.seq); });
  flash(String("Tercatat: ") + KAT_LCD[k], kg(net) + (e ? "" : " (jam?)"));
  if (cfg.sent + 1 == cfg.seq) publishLine(line);  // selebihnya lewat replay
}

void replay() {
  static uint32_t lastTry = 0;
  if (!dnet::mqttOk() || cfg.sent >= cfg.seq || !fsOk || millis() - lastTry < 200) return;
  lastTry = millis();
  String l = findLine(cfg.sent + 1);
  // baris hilang/terpotong (mis. listrik putus saat menulis): lewati supaya antrean tidak macet
  if (!l.length() || !publishLine(l)) {
    Serial.printf("# rekaman #%lu rusak/hilang, dilewati\n", (unsigned long)(cfg.sent + 1));
    cfg.sent++;
    withPrefs([] { prefs.putUInt("sent", cfg.sent); });
  }
}

void rekap() {
  File f = LittleFS.open(FILE_REKAMAN, "r");
  if (!f) { Serial.println("# belum ada rekaman"); return; }
  time_t now = time(nullptr);
  struct tm tn;
  localtime_r(&now, &tn);
  double tot[NKAT] = {0};
  int n = 0;
  while (f.available()) {
    String l = f.readStringUntil('\n');
    char kat[16];
    unsigned long seq, epoch, boot, ms;
    float net, emb, bru;
    if (sscanf(l.c_str(), "%lu,%lu,%lx,%lu,%15[^,],%f,%f,%f", &seq, &epoch, &boot, &ms, kat, &net, &emb,
               &bru) != 8 || !epoch)
      continue;
    time_t e = epoch;
    struct tm t;
    localtime_r(&e, &t);
    if (t.tm_yday != tn.tm_yday || t.tm_year != tn.tm_year) continue;
    for (int i = 0; i < NKAT; i++)
      if (!strcmp(kat, KAT_KEY[i])) { tot[i] += net; n++; }
  }
  f.close();
  Serial.printf("# rekap hari ini (%d rekaman ber-jam):\n", n);
  for (int i = 0; i < NKAT; i++) Serial.printf("#   %-12s %8.2f kg\n", KAT_KEY[i], tot[i] / 1000);
}

// ---------------- tombol ----------------
struct Btn {
  uint8_t pin;
  bool prev = true, longDone = false;
  uint32_t downAt = 0, changeAt = 0;
};
Btn btn[NKAT + 1];
int pendingKat = -1;
uint32_t pendingUntil = 0;

void doTare() {
  if (!rawN) { flash("HX711 tidak", "terbaca"); return; }
  cfg.offset = (int32_t)rawAvg();
  withPrefs([] { prefs.putInt("off", cfg.offset); });
  flash("Nol disetel", "Platform harus kosong");
}

void onShort(int k) {
  if (k == NKAT) { doTare(); return; }
  pendingKat = k;
  pendingUntil = millis() + 3000;
  flash(KAT_LCD[k], "Menunggu stabil...", 3000);
}
void onLong(int k) {
  if (k == NKAT) return;
  if (!stable()) { flash("Belum stabil", "Ulangi tahan 3 dtk"); return; }
  cfg.ember[k] = grossG();
  withPrefs([k] { prefs.putFloat(("e" + String(k)).c_str(), cfg.ember[k]); });
  flash(String("Ember ") + KAT_LCD[k], "= " + kg(cfg.ember[k]) + " disimpan");
}

void buttonsLoop() {
  uint32_t now = millis();
  for (int i = 0; i <= NKAT; i++) {
    Btn &b = btn[i];
    bool v = digitalRead(b.pin);
    if (v != b.prev && now - b.changeAt > 40) {
      b.changeAt = now;
      b.prev = v;
      if (!v) { b.downAt = now; b.longDone = false; }
      else if (!b.longDone) onShort(i);
    }
    if (!b.prev && !b.longDone && now - b.downAt >= LONG_PRESS_MS) {
      b.longDone = true;
      onLong(i);
    }
  }
  if (pendingKat >= 0) {
    if (stable()) { record(pendingKat); pendingKat = -1; }
    else if (now > pendingUntil) { flash("Tidak stabil", "Ulangi tekan tombol"); pendingKat = -1; }
  }
}

// ---------------- perintah Serial ----------------
void help() {
  Serial.println("# Stasiun timbang");
  Serial.println("#  status            berat sekarang, kalibrasi, antrean kirim");
  Serial.println("#  diag              I2C scan, raw HX711, RTC, LittleFS");
  Serial.println("#  tare              nol-kan (platform kosong)");
  Serial.println("#  cal <gram>        kalibrasi: tare dulu, taruh beban acuan (mis. 'cal 5000')");
  Serial.println("#  ember <1-5> <g>   set berat ember kosong manual (1 karbo 2 protein 3 sayur 4 buah 5 non)");
  Serial.println("#  catat <1-5>       sama dengan menekan tombol kategori");
  Serial.println("#  waktu YYYY-MM-DD HH:MM:SS   setel jam RTC (WIB)");
  Serial.println("#  stabil <g>        ambang stabil (bawaan 20 g)");
  Serial.println("#  rekap             total per kategori hari ini");
  Serial.println("#  log               cetak semua rekaman di flash");
  Serial.println("#  hapuslog ya       hapus semua rekaman di flash");
}

void printStatus() {
  Serial.printf("# berat %s (%s), raw %.0f, offset %ld, faktor %.3f count/g, %s\n",
                hxOk() ? kg(grossG()).c_str() : "HX711 ?", stable() ? "stabil" : "goyang", rawAvg(),
                (long)cfg.offset, cfg.factor, cfg.kal ? "terkalibrasi" : "BELUM dikalibrasi");
  for (int i = 0; i < NKAT; i++) Serial.printf("#   %d %-12s ember %.0f g\n", i + 1, KAT_KEY[i], cfg.ember[i]);
  Serial.printf("# rekaman %lu, terkirim %lu\n", (unsigned long)cfg.seq, (unsigned long)cfg.sent);
  dnet::printStatus();
}

void diag() {
  Serial.print("# I2C:");
  for (uint8_t a = 1; a < 127; a++) {
    Wire.beginTransmission(a);
    if (Wire.endTransmission() == 0) Serial.printf(" 0x%02X", a);
  }
  Serial.println("  (OLED 0x3C, RTC 0x68, EEPROM RTC 0x57)");
  Serial.printf("# OLED %s, RTC %s%s, LittleFS %s (%u/%u B)\n", oledOk ? "OK" : "TIDAK ADA",
                rtcOk ? "OK" : "TIDAK ADA", rtcOk && rtc.lostPower() ? " (jam hilang, setel 'waktu')" : "",
                fsOk ? "OK" : "GAGAL", fsOk ? LittleFS.usedBytes() : 0, fsOk ? LittleFS.totalBytes() : 0);
  if (rtcOk) {
    DateTime d = rtc.now();
    Serial.printf("# RTC %04d-%02d-%02d %02d:%02d:%02d, suhu RTC %.1f C\n", d.year(), d.month(), d.day(),
                  d.hour(), d.minute(), d.second(), rtc.getTemperature());
  }
  Serial.printf("# HX711 DT=%d SCK=%d: %s, raw terakhir %.0f\n", PIN_HX711_DT, PIN_HX711_SCK,
                hxOk() ? "OK" : "TIDAK ADA DATA (cek kabel/VCC)", rawAvg());
  for (int i = 0; i <= NKAT; i++)
    Serial.printf("# tombol %s GPIO%d: %s\n", i < NKAT ? KAT_KEY[i] : "tare", btn[i].pin,
                  digitalRead(btn[i].pin) ? "lepas" : "DITEKAN");
}

bool handle(const String &cmd, const String &arg) {
  if (cmd == "status") { printStatus(); return true; }
  if (cmd == "diag") { diag(); return true; }
  if (cmd == "tare") { doTare(); return true; }
  if (cmd == "cal") {
    float g = arg.toFloat();
    if (g <= 0 || !stable()) {
      Serial.println(g <= 0 ? "# format: cal 5000" : "# beban belum stabil, ulangi");
      return true;
    }
    float f = (rawAvg() - cfg.offset) / g;
    if (fabsf(f) < 1) { Serial.println("# selisih raw terlalu kecil. Sudah 'tare' dengan platform kosong?"); return true; }
    cfg.factor = f;
    cfg.kal = true;
    withPrefs([] { prefs.putFloat("fac", cfg.factor); prefs.putBool("kal", true); });
    Serial.printf("# KALIBRASI timbang: beban %.0f g, faktor %.3f count/g, offset %ld\n", g, f, (long)cfg.offset);
    Serial.println("# uji: taruh beban lain yang diketahui, bandingkan 'status'. Target galat <=2%");
    return true;
  }
  if (cmd == "ember") {
    int sp = arg.indexOf(' ');
    int k = arg.substring(0, sp).toInt() - 1;
    if (k < 0 || k >= NKAT || sp < 0) { Serial.println("# format: ember 2 850"); return true; }
    cfg.ember[k] = arg.substring(sp + 1).toFloat();
    withPrefs([k] { prefs.putFloat(("e" + String(k)).c_str(), cfg.ember[k]); });
    Serial.printf("# ember %s = %.0f g\n", KAT_KEY[k], cfg.ember[k]);
    return true;
  }
  if (cmd == "catat") {
    int k = arg.toInt() - 1;
    if (k < 0 || k >= NKAT) { Serial.println("# format: catat 1..5"); return true; }
    onShort(k);
    return true;
  }
  if (cmd == "waktu") {
    int Y, M, D, h, m, s;
    if (sscanf(arg.c_str(), "%d-%d-%d %d:%d:%d", &Y, &M, &D, &h, &m, &s) != 6) {
      Serial.println("# format: waktu 2026-12-11 08:30:00");
      return true;
    }
    if (rtcOk) rtc.adjust(DateTime(Y, M, D, h, m, s));
    struct tm t = {};
    t.tm_year = Y - 1900; t.tm_mon = M - 1; t.tm_mday = D; t.tm_hour = h; t.tm_min = m; t.tm_sec = s;
    struct timeval tv = {mktime(&t), 0};
    settimeofday(&tv, nullptr);
    Serial.printf("# jam disetel %s%s\n", dnet::iso(time(nullptr)).c_str(), rtcOk ? " (RTC juga)" : " (RTC tidak ada!)");
    return true;
  }
  if (cmd == "stabil") {
    cfg.stabilG = constrain(arg.toFloat(), 2, 500);
    withPrefs([] { prefs.putFloat("stab", cfg.stabilG); });
    Serial.printf("# ambang stabil %.0f g\n", cfg.stabilG);
    return true;
  }
  if (cmd == "rekap") { rekap(); return true; }
  if (cmd == "log") {
    File f = LittleFS.open(FILE_REKAMAN, "r");
    Serial.println("# seq,epoch,boot,ms,kategori,netto_g,ember_g,bruto_g");
    while (f && f.available()) {
      Serial.print("# ");
      Serial.println(f.readStringUntil('\n'));
      esp_task_wdt_reset();
    }
    if (f) f.close();
    return true;
  }
  if (cmd == "hapuslog") {
    if (arg != "ya") { Serial.println("# ketik 'hapuslog ya' untuk menghapus semua rekaman"); return true; }
    LittleFS.remove(FILE_REKAMAN);
    // nomor urut tidak di-nol-kan supaya rekaman baru tidak bentrok dengan yang sudah di Pi
    cfg.sent = cfg.seq;
    withPrefs([] { prefs.putUInt("sent", cfg.sent); });
    Serial.printf("# rekaman di flash dihapus; nomor berikutnya #%lu\n", (unsigned long)(cfg.seq + 1));
    return true;
  }
  return false;
}

// ---------------- setup / loop ----------------
void setup() {
  Serial.begin(115200);
  delay(300);
  bootId = esp_random();
  setenv("TZ", "WIB-7", 1);
  tzset();
  Serial.printf("\n# DIGESTRA stasiun timbang, firmware %s %s, boot %08lx\n", __DATE__, __TIME__,
                (unsigned long)bootId);
  pinMode(PIN_LED, OUTPUT);
  for (int i = 0; i < NKAT; i++) btn[i].pin = KAT_PIN[i];
  btn[NKAT].pin = PIN_BTN_TARE;
  for (auto &b : btn) pinMode(b.pin, INPUT_PULLUP);

  loadCfg();
  Wire.begin(PIN_I2C_SDA, PIN_I2C_SCL);
  oledOk = oled.begin(SSD1306_SWITCHCAPVCC, 0x3C);
  rtcOk = rtc.begin();
  clockFromRtc();
  fsOk = LittleFS.begin(true);
  scale.begin(PIN_HX711_DT, PIN_HX711_SCK);
  Serial.printf("# OLED %s, RTC %s, LittleFS %s, timbangan %s\n", oledOk ? "OK" : "TIDAK ADA",
                rtcOk ? (rtc.lostPower() ? "jam hilang" : "OK") : "TIDAK ADA", fsOk ? "OK" : "GAGAL",
                cfg.kal ? "terkalibrasi" : "BELUM dikalibrasi");
  dnet::begin("timbang");
  dcon::begin(handle, help);
  esp_task_wdt_init(15, true);
  esp_task_wdt_add(NULL);
  flash("Siap", cfg.kal ? "Tekan TARE kalau 0 geser" : "Kalibrasi dulu (Serial)");
  Serial.println("# ketik 'help' untuk daftar perintah");
}

void loop() {
  esp_task_wdt_reset();
  uint32_t now = millis();
  dcon::loop();
  dnet::loop();
  scaleLoop();
  buttonsLoop();
  replay();

  // NTP berhasil -> salin ke RTC sekali
  if (!ntpSynced && dnet::wifiOk() && dnet::clockValid() && sntp_get_sync_status() == SNTP_SYNC_STATUS_COMPLETED) {
    ntpSynced = true;
    rtcFromClock();
    Serial.printf("# jam NTP %s disalin ke RTC\n", dnet::iso(time(nullptr)).c_str());
  }

  static uint32_t lastLive = 0, lastDraw = 0;
  static bool led = false;
  if (now - lastLive >= 2000) {
    lastLive = now;
    char buf[160];
    snprintf(buf, sizeof buf, "{\"berat_g\":%.0f,\"stabil\":%d,\"kal\":%d,\"antre\":%lu}",
             hxOk() ? grossG() : NAN, stable() ? 1 : 0, cfg.kal ? 1 : 0, (unsigned long)(cfg.seq - cfg.sent));
    String s(buf);
    s.replace("nan", "null");
    dnet::publish("live", s.c_str());
    led = dnet::mqttOk() ? true : !led;
    digitalWrite(PIN_LED, led);
  }
  if (now - lastDraw >= 200) {
    lastDraw = now;
    draw();
  }
}
