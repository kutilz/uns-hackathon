// DIGESTRA stasiun timbang-pilah.
// Load cell 60 kg + HX711, layar TFT ST7735S 1,8" 128x160 (SPI) berisi menu, 5 tombol navigasi
// (MENU/KEMBALI, naik, turun, OK, TARE), RTC DS3231. Rekaman disimpan dulu di flash (LittleFS),
// lalu dikirim ke Pi lewat MQTT; yang belum terkirim dikirim ulang saat tersambung.
//
// Cara pakai petugas:
//   1. Platform kosong -> tekan TARE (sekali saja per hari, atau saat angka tidak 0).
//   2. Taruh ember berisi -> pilih kategorinya di layar dengan naik/turun -> tekan OK.
//      Berat dicatat setelah angka diam. Berat ember kosong otomatis dikurangkan.
//   3. Menyimpan berat ember kosong: MENU -> Ember kosong -> taruh ember KOSONG ->
//      pilih kategorinya -> tekan OK.

#include <Adafruit_GFX.h>
#include <Adafruit_ST7735.h>
#include <Arduino.h>
#include <SPI.h>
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
#ifdef BOOTH  // env:timbang_booth: data simulasi untuk pameran, lihat src/booth/booth.h
#include "../booth/booth.h"
#endif

static const char *FILE_REKAMAN = "/rekaman.csv";
static const int NKAT = 5;
static const char *KAT_KEY[NKAT] = {"karbohidrat", "protein", "sayur", "buah", "non_pangan"};
static const char *KAT_LCD[NKAT] = {"Karbo", "Protein", "Sayur", "Buah", "Non-pangan"};
static const char *KAT_KET[NKAT] = {"nasi", "lauk", "", "", ""};  // keterangan kecil di kanan daftar
static const float MIN_NETTO_G = 50;
static const uint32_t DIAM_MS = 60000;  // tanpa tombol selama ini -> kembali ke layar timbang

// ---------------- konfigurasi (NVS) ----------------
Preferences prefs;
struct Cfg {
  int32_t offset = 0;      // raw HX711 saat platform kosong
  float factor = 60.0f;    // count per gram (perkiraan sebelum kalibrasi)
  bool kal = false;
  float ember[NKAT] = {0, 0, 0, 0, 0};  // berat ember kosong per kategori (g)
  float stabilG = 20;      // ambang stabil (g, rentang 8 bacaan terakhir)
  uint32_t seq = 0, sent = 0;
  uint8_t tab = 0;         // varian ST7735: 0 hitam, 1 hijau, 2 merah (lihat 'layar')
} cfg;

#ifdef BOOTH
static const char *NVS = "tbbooth";  // terpisah: kalibrasi dan nomor rekaman alat asli tidak tersentuh
#else
static const char *NVS = "tb";
#endif
void loadCfg() {
  prefs.begin(NVS, true);
  cfg.offset = prefs.getInt("off", 0);
  cfg.factor = prefs.getFloat("fac", cfg.factor);
  cfg.kal = prefs.getBool("kal", false);
  for (int i = 0; i < NKAT; i++) cfg.ember[i] = prefs.getFloat(("e" + String(i)).c_str(), 0);
  cfg.stabilG = prefs.getFloat("stab", cfg.stabilG);
  cfg.seq = prefs.getUInt("seq", 0);
  cfg.sent = prefs.getUInt("sent", 0);
  cfg.tab = prefs.getUChar("tab", 0);
  prefs.end();
#ifdef BOOTH
  prefs.begin("tb", true);  // varian layar ikut pengaturan alat asli
  cfg.tab = prefs.getUChar("tab", cfg.tab);
  prefs.end();
  cfg.kal = true;
  for (float &e : cfg.ember) e = 0;
#endif
}
template <typename F> void withPrefs(F f) {
  prefs.begin(NVS, false);
  f();
  prefs.end();
}

// ---------------- perangkat ----------------
HX711 scale;
Adafruit_ST7735 tft(&SPI, PIN_TFT_CS, PIN_TFT_DC, PIN_TFT_RST);
GFXcanvas16 canvas(160, 128);  // digambar di RAM dulu (40 KB), lalu dikirim sekaligus: layar tidak berkedip
RTC_DS3231 rtc;
// ST7735 hanya bisa ditulis, tidak bisa ditanya, jadi tftOk = sudah diinisialisasi, bukan bukti tersambung
bool tftOk = false, rtcOk = false, fsOk = false, ntpSynced = false;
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
#ifdef BOOTH
booth::Data bd;        // yang sedang ditampilkan
booth::Lokal lokal;    // putaran sendiri saat laptop tidak ada
bool bdHub = false;
float bG = 0, bTuju = 0;             // berat di layar merayap ke bTuju
uint32_t bDiamAt = 0, bTahan = 0, bAngkatAt = 0;
float grossG() { return bG; }
bool hxOk() { return true; }
bool stable() { return millis() - bDiamAt > 600; }
void scaleLoop() {
  static uint32_t at = 0;
  if (millis() - at < 50) return;
  at = millis();
  if (bAngkatAt && (int32_t)(millis() - bAngkatAt) >= 0) { bAngkatAt = 0; bTuju = 0; }
  if (bdHub && (int32_t)(millis() - bTahan) >= 0) bTuju = bd.beban;
  float beda = bTuju - bG;
  if (fabsf(beda) > 8) {
    bDiamAt = millis();
    bG += beda * 0.16f + (float)random(-20, 21) * min(1.0f, fabsf(beda) / 400);
    if (bG < 0) bG = 0;
  } else bG = bTuju;
}
#else
float grossG() { return rawN ? (rawAvg() - cfg.offset) / cfg.factor : NAN; }
bool hxOk() { return millis() - lastRawAt < 1000; }
bool stable() {
  if (rawN < 8 || !hxOk()) return false;  // kabel HX711 lepas: bacaan lama jangan dianggap stabil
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
#endif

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
// warna RGB565
static const uint16_t C_BIRU = 0x22D4;    // biru DIGESTRA #2358A4
static const uint16_t C_HIJAU = 0x2589;   // #22B14C
static const uint16_t C_KUNING = 0xFE60;  // #FFCC00
static const uint16_t C_MERAH = 0xE8E4;   // #E81C24
static const uint16_t C_ABU = 0x8410;     // #808080
static const uint16_t C_PUTIH = 0xFFFF, C_HITAM = 0x0000;
// warna tiap kategori (baris terpilih dan pesan), urutan sama dengan KAT_KEY
static const uint16_t KAT_WARNA[NKAT] = {0xFFE0 /*kuning nasi*/, 0xFA60 /*oranye-merah lauk*/,
                                         0x07E0 /*hijau sayur*/, 0xFD20 /*oranye buah*/, 0xC618 /*abu muda*/};

static const uint8_t TFT_TAB[] = {INITR_BLACKTAB, INITR_GREENTAB, INITR_REDTAB};
static const char *TFT_TAB_NAMA[] = {"hitam", "hijau", "merah"};
// bawaan pustaka 32 MHz terlalu cepat untuk kabel jumper / PCB lubang; 20 MHz = 1 layar penuh ±16 ms
static const uint32_t TFT_SPI_HZ = 20000000;
void tftBegin() {
  SPI.begin(PIN_TFT_SCK, MISO, PIN_TFT_MOSI, PIN_TFT_CS);
  tft.initR(TFT_TAB[cfg.tab % 3]);
  tft.setSPISpeed(TFT_SPI_HZ);
  tft.setRotation(1);  // mendatar 160x128
  tft.fillScreen(C_HITAM);
  tftOk = canvas.getBuffer() != nullptr;
}

// ---------------- menu ----------------
enum Layar : uint8_t { L_TIMBANG, L_MENU, L_EMBER, L_REKAP, L_STATUS, L_TANGKI };
#ifdef BOOTH
static const int NMENU = 3;
static const char *MENU_NAMA[NMENU] = {"Timbang", "Tangki", "Rekap"};
static const Layar MENU_KE[NMENU] = {L_TIMBANG, L_TANGKI, L_REKAP};
#else
static const int NMENU = 4;
static const char *MENU_NAMA[NMENU] = {"Timbang", "Ember kosong", "Rekap", "Status alat"};
static const Layar MENU_KE[NMENU] = {L_TIMBANG, L_EMBER, L_REKAP, L_STATUS};
#endif
Layar layar = L_TIMBANG;
uint8_t pilKat = 0, pilMenu = 0;  // baris yang sedang dipilih
double rekTot[NKAT];              // isi layar Rekap, dihitung sekali saat dibuka
int rekN = 0, rekTanpaJam = 0;
bool gambarSekarang = false;      // tombol ditekan: gambar ulang tanpa menunggu 200 ms

String msg1, msg2;  // msg2: '|' = ganti baris
uint16_t msgWarna = C_PUTIH;
uint32_t msgUntil = 0;
bool msgKunci = false;  // pesan "berhasil": OK berikutnya hanya menutup pesan (cegah tercatat dua kali)
void flash(const String &a, const String &b, uint32_t ms = 4000, uint16_t warna = C_PUTIH) {
  msg1 = a; msg2 = b; msgUntil = millis() + ms; msgWarna = warna; msgKunci = false;
  gambarSekarang = true;
  String satu = b;
  satu.replace('|', ' ');
  Serial.printf("# %s: %s\n", a.c_str(), satu.c_str());
}
String angka(float g) {  // gram -> "1,23" (kg)
  if (fabsf(g) < 5) g = 0;  // jangan tampil "-0,00"
  String s = String(g / 1000.0f, 2);
  s.replace('.', ',');
  return s;
}
String kg(float g) { return angka(g) + " kg"; }

void tulis(const String &s, int16_t x, int16_t y, uint8_t ukuran, uint16_t warna) {
  canvas.setTextSize(ukuran);
  canvas.setTextColor(warna);
  canvas.setCursor(x, y);
  canvas.print(s);
}
void tulisTengah(const String &s, int16_t y, uint8_t ukuran, uint16_t warna) {
  tulis(s, max(0, (160 - (int)s.length() * 6 * ukuran) / 2), y, ukuran, warna);
}
void tulisKanan(const String &s, int16_t y, uint8_t ukuran, uint16_t warna) {
  tulis(s, 156 - (int)s.length() * 6 * ukuran, y, ukuran, warna);
}

extern int pendingKat;
// fungsi tombol kiri saat ini; ikon dan tulisannya sama dengan ukiran di tutup box
void gambarTombolKiri() {
  bool menu = (layar == L_TIMBANG || layar == L_TANGKI) && pendingKat < 0 && !(msgKunci && millis() < msgUntil);
  canvas.fillRoundRect(1, 1, menu ? 39 : 57, 12, 3, C_PUTIH);
  if (menu) for (int i = 0; i < 3; i++) canvas.fillRect(4, 3 + i * 3, 7, 2, C_BIRU);
  else canvas.fillTriangle(4, 6, 9, 2, 9, 10, C_BIRU);
  tulis(menu ? "MENU" : "KEMBALI", menu ? 14 : 13, 3, 1, C_BIRU);
}
void gambarKepala() {  // fungsi tombol kiri, jumlah antrean kirim, jam, W (WiFi), M (MQTT)
  canvas.fillRect(0, 0, 160, 14, C_BIRU);
  gambarTombolKiri();
#ifndef BOOTH
  uint32_t antre = cfg.seq - cfg.sent;
  if (antre) tulis("+" + String((unsigned long)min(antre, (uint32_t)999)), 62, 3, 1, C_KUNING);
#endif
  char jam[8] = "--:--";
  if (dnet::clockValid()) {
    time_t e = time(nullptr);
    struct tm t;
    localtime_r(&e, &t);
    strftime(jam, sizeof jam, "%H:%M", &t);
  }
#ifdef BOOTH
  if (dnet::clockValid()) tulisKanan(jam, 3, 1, C_PUTIH);  // jam belum ada: kosongkan, jangan "--:--"
#else
  tulis(jam, 88, 3, 1, C_PUTIH);
  canvas.fillCircle(134, 6, 5, dnet::wifiOk() ? C_HIJAU : C_MERAH);
  canvas.fillCircle(150, 6, 5, dnet::mqttOk() ? C_HIJAU : C_MERAH);
  tulis("W", 132, 3, 1, C_HITAM);
  tulis("M", 148, 3, 1, C_HITAM);
#endif
}
// berat besar; warna pita = status (merah bermasalah, kuning goyang, hijau siap dicatat)
void gambarBerat(const char *judul) {
  bool ok = hxOk();
  uint16_t w = !ok || !cfg.kal ? C_MERAH : stable() ? C_HIJAU : C_KUNING;
#ifdef BOOTH
  if (stable() && bG < MIN_NETTO_G) { w = C_BIRU; judul = "Taruh ember di timbangan"; }
#endif
  uint16_t tw = w == C_KUNING ? C_HITAM : C_PUTIH;
  canvas.fillRect(0, 14, 160, 33, w);
  tulisTengah(ok ? kg(grossG()) : String("-- kg"), 14, 3, tw);
  const char *st = !ok ? "Sensor berat tidak terbaca"
                   : !cfg.kal ? "Belum dikalibrasi"
                   : !stable() ? "Tunggu angka diam..."
                               : judul;
  tulisTengah(st, 39, 1, tw);
}
void gambarJudul(const String &s) {
  canvas.fillRect(0, 14, 160, 33, C_BIRU);
  canvas.drawFastHLine(0, 14, 160, C_PUTIH);
  tulisTengah(s, 23, 2, C_PUTIH);
}
// satu baris daftar setinggi 16 px mulai y=47; yang terpilih diberi latar berwarna
void gambarBaris(int i, const String &s, const String &kanan, bool pilih, uint16_t warna) {
  int16_t y = 47 + i * 16;
  if (pilih) canvas.fillRect(0, y, 160, 16, warna);
  tulis(s, 5, y, 2, pilih ? C_HITAM : C_PUTIH);
  if (kanan.length()) tulisKanan(kanan, y + 5, 1, pilih ? C_HITAM : C_PUTIH);
}
void gambarCek(int i, const char *nama, bool ok, const String &ket) {
  int16_t y = 50 + i * 13;
  canvas.fillCircle(8, y + 3, 4, ok ? C_HIJAU : C_MERAH);
  tulis(nama, 18, y, 1, C_PUTIH);
  tulisKanan(ket, y, 1, C_PUTIH);
}
void gambarPesan() {  // kotak di atas daftar: judul berwarna + isi maks 3 baris @13 huruf
  canvas.fillRect(0, 47, 160, 81, C_HITAM);
  canvas.fillRect(0, 47, 160, 20, msgWarna);
  canvas.drawRect(0, 47, 160, 81, msgWarna);
  tulisTengah(msg1, 50, msg1.length() <= 13 ? 2 : 1, msgWarna == C_MERAH ? C_PUTIH : C_HITAM);
  String sisa = msg2;
  for (int i = 0; i < 3 && sisa.length(); i++) {
    int n = sisa.indexOf('|');
    if (n < 0) n = sisa.length();
    if (n > 13) {
      n = sisa.lastIndexOf(' ', 13);
      if (n <= 0) n = 13;
    }
    tulisTengah(sisa.substring(0, n), 70 + i * 19, 2, C_PUTIH);
    char c = n < (int)sisa.length() ? sisa[n] : 0;
    sisa = sisa.substring(n + (c == ' ' || c == '|' ? 1 : 0));
  }
}

#ifdef BOOTH
// keadaan 3 tangki: pita status + saran di atas, lalu satu baris per tangki
void gambarTangki() {
  using namespace booth;
  static const uint16_t WARNA[NSTAT] = {C_HIJAU, 0x1B77, 0x1B77, 0xCAC0, 0xC1A3, 0xCAC0, 0x4ACC};
  static const char *NAMA[NSTAT] = {"Semua aman", " membaik", " dingin", " mulai asam", " asam", " gas lebih", "Listrik padam"};
  static const char *SARAN[NSTAT] = {"Isi seperti biasa", "Isi separuh takaran dulu", "Periksa pemanas", "Jangan diisi dulu",
                                     "Stop isi, beri soda kue", "Gas lebih keluar sendiri", "Katup gas menutup sendiri"};
  uint8_t st = bd.stat < NSTAT ? bd.stat : 0;
  bool semua = st == S_AMAN || st == S_LISTRIK;
  canvas.fillRect(0, 14, 160, 33, WARNA[st]);
  String j = semua ? String(NAMA[st]) : String((char)('A' + bd.utama)) + NAMA[st];
  tulisTengah(j, 17, 2, C_PUTIH);
  tulisTengah(SARAN[st], 37, 1, C_PUTIH);
  for (int i = 0; i < 3; i++) {
    const Tangki &t = bd.t[i];
    int16_t y = 48 + i * 27;
    uint16_t w = WARNA[t.st < NSTAT ? t.st : 0];
    canvas.fillRoundRect(2, y + 1, 22, 25, 3, w);
    tulis(String((char)('A' + i)), 8, y + 6, 2, C_PUTIH);
    String ph = String(t.ph, 2), su = String(t.suhu, 1) + " C", ga = String(t.gas, 1) + " L/hr";
    ph.replace('.', ','); su.replace('.', ','); ga.replace('.', ',');
    tulis("pH", 30, y + 12, 1, C_ABU);
    tulis(ph, 45, y + 6, 2, C_PUTIH);
    tulisKanan(su, y + 4, 1, C_PUTIH);
    tulisKanan(ga, y + 16, 1, C_PUTIH);
    if (i) canvas.drawFastHLine(0, y - 1, 160, 0x3186);
  }
}
#endif

uint32_t ujiUntil = 0;  // selama 'layar uji' tampil, draw() berhenti
void draw() {
  if (!tftOk || millis() < ujiUntil) return;
  canvas.fillScreen(C_HITAM);
  gambarKepala();
  switch (layar) {
    case L_TIMBANG:
      gambarBerat("Pilih isi ember, tekan OK");
      for (int i = 0; i < NKAT; i++) gambarBaris(i, KAT_LCD[i], KAT_KET[i], i == pilKat, KAT_WARNA[i]);
      break;
    case L_EMBER:
      gambarBerat("Ember KOSONG, tekan OK");
      for (int i = 0; i < NKAT; i++)
        gambarBaris(i, KAT_LCD[i], angka(cfg.ember[i]), i == pilKat, KAT_WARNA[i]);
      break;
    case L_MENU:
      gambarJudul("MENU");
      for (int i = 0; i < NMENU; i++) gambarBaris(i, MENU_NAMA[i], "", i == pilMenu, C_PUTIH);
      tulisTengah("OK: buka  KEMBALI: keluar", 117, 1, C_ABU);
      break;
    case L_REKAP: {
      double total = 0;
      for (int i = 0; i < NKAT; i++) total += rekTot[i];
      gambarJudul(dnet::clockValid() ? "Hari ini" : "Jam belum ada");
#ifdef BOOTH
      tulisTengah("Total " + kg(total), 39, 1, C_PUTIH);
#else
      tulisTengah(String(rekN) + "x " + kg(total) +
                      (rekTanpaJam ? " +" + String(rekTanpaJam) + " tanpa jam" : String()), 39, 1, C_PUTIH);
#endif
      for (int i = 0; i < NKAT; i++) {
        canvas.fillRect(0, 48 + i * 16, 4, 14, KAT_WARNA[i]);
        tulis(KAT_LCD[i], 9, 52 + i * 16, 1, C_PUTIH);
        tulisKanan(kg(rekTot[i]), 48 + i * 16, 2, C_PUTIH);
      }
      break;
    }
    case L_TANGKI:
#ifdef BOOTH
      gambarTangki();
#endif
      break;
    case L_STATUS:
      gambarJudul("Status alat");
      gambarCek(0, "WiFi", dnet::wifiOk(), dnet::wifiOk() ? "tersambung" : "putus");
      gambarCek(1, "Server data", dnet::mqttOk(), dnet::mqttOk() ? "tersambung" : "putus");
      gambarCek(2, "Jam", dnet::clockValid(), dnet::clockValid() ? (rtcOk ? "OK" : "tanpa RTC") : "belum disetel");
      gambarCek(3, "Sensor berat", hxOk(), hxOk() ? "OK" : "tidak terbaca");
      gambarCek(4, "Kalibrasi", cfg.kal, cfg.kal ? "sudah" : "belum");
      gambarCek(5, "Simpanan", fsOk, String((unsigned long)(cfg.seq - cfg.sent)) + " antre kirim");
      break;
  }
  if (millis() < msgUntil) gambarPesan();
  tft.drawRGBBitmap(0, 0, canvas.getBuffer(), 160, 128);
}

// 'layar uji': 4 kotak warna untuk mengecek varian modul
void layarUji() {
  if (!tftOk) return;
  const uint16_t w[4] = {0xF800, 0x07E0, 0x001F, C_PUTIH};
  const char *n[4] = {"MERAH", "HIJAU", "BIRU", "PUTIH"};
  for (int i = 0; i < 4; i++) {
    tft.fillRect(i * 40, 0, 40, 128, w[i]);
    tft.setTextSize(1);
    tft.setTextColor(i == 3 ? C_HITAM : C_PUTIH);
    tft.setCursor(i * 40 + 3, 60);
    tft.print(n[i]);
  }
  tft.drawRect(0, 0, 160, 128, C_PUTIH);
  ujiUntil = millis() + 8000;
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
#ifdef BOOTH
    flash("Belum ada", "Taruh ember|dulu", 3000, C_KUNING);
    return;
#endif
    flash("Kurang berat", net < 0 ? String("Ember belum|ditaruh?") : "Isi cuma|" + kg(net), 4000, C_MERAH);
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
  flash("Tercatat", String(KAT_LCD[k]) + "|" + kg(net) + (e ? "" : "|jam belum ada"), 4000, KAT_WARNA[k]);
  msgKunci = true;
#ifdef BOOTH
  bd.tot[k] += net;                     // dipakai kalau laptop tidak ada; kalau ada, ditimpa total dari laptop
  booth::kirim("catat", k, net);
  bTahan = millis() + 3500;             // tahan berat di layar sampai laptop tahu
  bAngkatAt = millis() + 3000;
#else
  if (cfg.sent + 1 == cfg.seq) publishLine(line);  // selebihnya lewat replay
#endif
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

void hitungRekap() {  // total hari ini per kategori -> rekTot, rekN, rekTanpaJam
#ifdef BOOTH
  for (int i = 0; i < NKAT; i++) rekTot[i] = bd.tot[i];
  return;
#endif
  for (double &t : rekTot) t = 0;
  rekN = rekTanpaJam = 0;
  File f = LittleFS.open(FILE_REKAMAN, "r");
  if (!f) return;
  time_t now = time(nullptr);
  struct tm tn;
  localtime_r(&now, &tn);
  while (f.available()) {
    esp_task_wdt_reset();
    String l = f.readStringUntil('\n');
    char kat[16];
    unsigned long seq, epoch, boot, ms;
    float net, emb, bru;
    if (sscanf(l.c_str(), "%lu,%lu,%lx,%lu,%15[^,],%f,%f,%f", &seq, &epoch, &boot, &ms, kat, &net, &emb,
               &bru) != 8)
      continue;
    if (!epoch) {  // dicatat saat jam belum ada: tanggalnya tidak diketahui, jadi tidak dijumlah
      if (boot == bootId) rekTanpaJam++;
      continue;
    }
    time_t e = epoch;
    struct tm t;
    localtime_r(&e, &t);
    if (t.tm_yday != tn.tm_yday || t.tm_year != tn.tm_year) continue;
    for (int i = 0; i < NKAT; i++)
      if (!strcmp(kat, KAT_KEY[i])) { rekTot[i] += net; rekN++; }
  }
  f.close();
}
void rekap() {
  hitungRekap();
  Serial.printf("# rekap hari ini (%d rekaman ber-jam, %d tanpa jam sejak nyala):\n", rekN, rekTanpaJam);
  for (int i = 0; i < NKAT; i++) Serial.printf("#   %-12s %8.2f kg\n", KAT_KEY[i], rekTot[i] / 1000);
}

// ---------------- tombol ----------------
enum Tombol : uint8_t { T_KEMBALI, T_NAIK, T_TURUN, T_OK, T_TARE, NBTN };
static const char *BTN_NAMA[NBTN] = {"kembali", "naik", "turun", "ok", "tare"};
static const uint8_t BTN_PIN[NBTN] = {PIN_BTN_KEMBALI, PIN_BTN_NAIK, PIN_BTN_TURUN, PIN_BTN_OK, PIN_BTN_TARE};
struct Btn {
  bool prev = true;
  uint32_t changeAt = 0, ulangAt = 0;
};
Btn btn[NBTN];
uint32_t tekanAt = 0;  // tombol terakhir, untuk kembali otomatis ke layar timbang
int pendingKat = -1;
uint32_t pendingUntil = 0;

void doTare() {
#ifdef BOOTH  // TARE menaruh / mengangkat ember contoh, tanpa HP pun demo bisa jalan
  bTuju = bTuju > MIN_NETTO_G ? 0 : 1200 + 50 * (float)random(0, 60);
  bAngkatAt = 0;
  bTahan = millis() + 2500;
  booth::kirim("beban", pilKat, bTuju);
  layar = L_TIMBANG;
  return;
#endif
  if (!rawN || !hxOk()) { flash("Sensor berat", "tidak terbaca", 4000, C_MERAH); return; }
  cfg.offset = (int32_t)rawAvg();
  withPrefs([] { prefs.putInt("off", cfg.offset); });
  flash("Nol disetel", "Platform harus kosong");
}
void mulaiCatat(int k) {  // dicatat di buttonsLoop() begitu angka diam
  pendingKat = k;
  pendingUntil = millis() + 3000;
  flash(KAT_LCD[k], "Tunggu diam|KEMBALI=batal", 3000, KAT_WARNA[k]);
}
void simpanEmber(int k) {
  if (!stable()) { flash("Belum stabil", "Tunggu diam, tekan OK lagi", 4000, C_MERAH); return; }
  cfg.ember[k] = max(0.0f, grossG());
  withPrefs([k] { prefs.putFloat(("e" + String(k)).c_str(), cfg.ember[k]); });
  flash("Tersimpan", String("Ember ") + KAT_LCD[k] + "|" + kg(cfg.ember[k]), 4000, KAT_WARNA[k]);
  msgKunci = true;
}
void bukaLayar(Layar l) {
  layar = l;
  if (l == L_REKAP) hitungRekap();
}

void onTekan(Tombol t) {
  tekanAt = millis();
  gambarSekarang = true;
  if (pendingKat >= 0) {  // sedang menunggu angka diam: hanya KEMBALI yang berlaku (batal)
    if (t == T_KEMBALI) { pendingKat = -1; flash("Dibatalkan", "Tidak dicatat", 2000); }
    return;
  }
  bool adaPesan = millis() < msgUntil;
  msgUntil = 0;
  if (adaPesan && msgKunci && (t == T_OK || t == T_KEMBALI)) return;

  if (t == T_TARE) { doTare(); return; }
  if (t == T_KEMBALI) { bukaLayar(layar == L_MENU ? L_TIMBANG : L_MENU); return; }
  if (layar == L_TANGKI) { layar = L_TIMBANG; return; }
  bool kat = layar == L_TIMBANG || layar == L_EMBER;
  if (t == T_NAIK || t == T_TURUN) {
    int n = kat ? NKAT : NMENU;
    uint8_t &p = kat ? pilKat : pilMenu;
    if (kat || layar == L_MENU) p = (p + (t == T_TURUN ? 1 : n - 1)) % n;
    return;
  }
  if (layar == L_TIMBANG) mulaiCatat(pilKat);
  else if (layar == L_EMBER) simpanEmber(pilKat);
  else if (layar == L_MENU) bukaLayar(MENU_KE[pilMenu]);
}

void buttonsLoop() {
  uint32_t now = millis();
  for (int i = 0; i < NBTN; i++) {
    Btn &b = btn[i];
    bool v = digitalRead(BTN_PIN[i]);
    if (v != b.prev && now - b.changeAt > 40) {
      b.changeAt = now;
      b.prev = v;
      if (!v) { b.ulangAt = now + 600; onTekan((Tombol)i); }
    }
    if (!b.prev && (i == T_NAIK || i == T_TURUN) && (int32_t)(now - b.ulangAt) >= 0) {  // ditahan
      b.ulangAt = now + 250;
      onTekan((Tombol)i);
    }
  }
  if (pendingKat >= 0) {
    if (stable()) { record(pendingKat); pendingKat = -1; }
    else if (now > pendingUntil) {
      flash("Tidak stabil", "Belum dicatat, tekan OK lagi", 4000, C_MERAH);
      pendingKat = -1;
    }
  }
#ifndef BOOTH
  if (layar != L_TIMBANG && millis() - tekanAt > DIAM_MS) { layar = L_TIMBANG; pilMenu = 0; }
#endif
}

#ifdef BOOTH
void boothLoop() {
  static uint32_t at = 0;
  static char rec[16] = "?", mau[10] = "auto";
  uint32_t now = millis();
  if (now - at < 100) return;
  at = now;
  booth::Data d = bd;
  bdHub = booth::data(d);
  if (!bdHub) lokal.isi(d, now);
  bd = d;
  if (bdHub && bd.epoch && !dnet::clockValid()) {  // RTC tidak ada: jam dari laptop
    struct timeval tv = {(time_t)bd.epoch, 0};
    settimeofday(&tv, nullptr);
  }
  if (bdHub && strcmp(rec, bd.recId)) {  // ada catatan baru dari HP atau putaran otomatis
    if (rec[0] != '?' && !bd.recAlat && bd.recUmur < 6 && bd.recKat >= 0 && pendingKat < 0) {
      layar = L_TIMBANG;
      pilKat = bd.recKat;
      flash("Tercatat", String(KAT_LCD[bd.recKat]) + "|" + kg(bd.recG), 4000, KAT_WARNA[bd.recKat]);
      msgKunci = true;
    }
    strcpy(rec, bd.recId);
  }
  // pindah layar sendiri kalau tombol tidak disentuh 15 detik; perintah dari HP berlaku langsung
  if (strcmp(mau, bd.layar)) { strcpy(mau, bd.layar); tekanAt = now - 15000; }
  if (now - tekanAt < 15000 || pendingKat >= 0 || now < msgUntil) return;
  Layar l;
  if (!strcmp(bd.layar, "timbang")) l = L_TIMBANG;
  else if (!strcmp(bd.layar, "tangki")) l = L_TANGKI;
  else if (bG > MIN_NETTO_G || bTuju > MIN_NETTO_G) l = L_TIMBANG;
  else if (bd.stat != booth::S_AMAN) l = L_TANGKI;
  else l = now / 10000 % 2 ? L_TANGKI : L_TIMBANG;  // aman: bergantian tiap 10 detik
  if (l != layar) { layar = l; pilMenu = 0; gambarSekarang = true; }
}
#endif

// ---------------- perintah Serial ----------------
void help() {
  Serial.println("# Stasiun timbang");
#ifdef BOOTH
  Serial.println("#  MODE BOOTH (simulasi). Yang berlaku: status, tekan, layar, tare, dan");
  Serial.println("#  hub <ip[:port]>   alamat laptop booth (biasanya ditemukan sendiri)");
#endif
  Serial.println("#  status            berat sekarang, kalibrasi, antrean kirim");
  Serial.println("#  diag              I2C scan, raw HX711, RTC, LittleFS");
  Serial.println("#  tare              nol-kan (platform kosong)");
  Serial.println("#  cal <gram>        kalibrasi: tare dulu, taruh beban acuan (mis. 'cal 5000')");
  Serial.println("#  ember <1-5> <g>   set berat ember kosong manual (1 karbo 2 protein 3 sayur 4 buah 5 non)");
  Serial.println("#  catat <1-5>       catat berat sekarang ke kategori itu (tanpa memilih di layar)");
  Serial.println("#  tekan <kembali|naik|turun|ok|tare>   sama dengan menekan tombol (uji menu tanpa tombol)");
  Serial.println("#  waktu YYYY-MM-DD HH:MM:SS   setel jam RTC (WIB)");
  Serial.println("#  stabil <g>        ambang stabil (bawaan 20 g)");
  Serial.println("#  rekap             total per kategori hari ini");
  Serial.println("#  log               cetak semua rekaman di flash");
  Serial.println("#  hapuslog ya       hapus semua rekaman di flash");
  Serial.println("#  layar uji         kotak merah/hijau/biru/putih 8 detik (cek warna & tepi)");
  Serial.println("#  layar <hitam|hijau|merah>  varian modul ST7735 kalau warna/tepi salah");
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
  Serial.println("  (RTC 0x68, EEPROM RTC 0x57)");
  Serial.printf("# TFT ST7735 varian %s (SPI, tidak bisa dicek otomatis: ketik 'layar uji')\n",
                TFT_TAB_NAMA[cfg.tab % 3]);
  Serial.printf("# RTC %s%s, LittleFS %s (%u/%u B)\n",
                rtcOk ? "OK" : "TIDAK ADA", rtcOk && rtc.lostPower() ? " (jam hilang, setel 'waktu')" : "",
                fsOk ? "OK" : "GAGAL", fsOk ? LittleFS.usedBytes() : 0, fsOk ? LittleFS.totalBytes() : 0);
  if (rtcOk) {
    DateTime d = rtc.now();
    Serial.printf("# RTC %04d-%02d-%02d %02d:%02d:%02d, suhu RTC %.1f C\n", d.year(), d.month(), d.day(),
                  d.hour(), d.minute(), d.second(), rtc.getTemperature());
  }
  Serial.printf("# HX711 DT=%d SCK=%d: %s, raw terakhir %.0f\n", PIN_HX711_DT, PIN_HX711_SCK,
                hxOk() ? "OK" : "TIDAK ADA DATA (cek kabel/VCC)", rawAvg());
  for (int i = 0; i < NBTN; i++)
    Serial.printf("# tombol %s GPIO%d: %s\n", BTN_NAMA[i], BTN_PIN[i], digitalRead(BTN_PIN[i]) ? "lepas" : "DITEKAN");
}

bool handle(const String &cmd, const String &arg) {
#ifdef BOOTH
  if (booth::perintah(cmd, arg)) return true;
  if (cmd == "status" || cmd == "net") {
    Serial.println("# MODE BOOTH: angka simulasi, sensor tidak dibaca");
    booth::printStatus();
    return true;
  }
  if (cmd == "cal" || cmd == "ember" || cmd == "diag" || cmd == "log" || cmd == "hapuslog") {
    Serial.println("# tidak ada di mode booth. Flash env 'timbang' untuk alat asli");
    return true;
  }
#endif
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
    mulaiCatat(k);
    return true;
  }
  if (cmd == "tekan") {
    for (int i = 0; i < NBTN; i++)
      if (arg == BTN_NAMA[i]) { onTekan((Tombol)i); return true; }
    Serial.println("# format: tekan kembali | naik | turun | ok | tare");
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
  if (cmd == "layar") {
    if (arg == "uji") { layarUji(); Serial.println("# urutan kiri->kanan harus MERAH HIJAU BIRU PUTIH, bingkai putih utuh"); return true; }
    for (uint8_t i = 0; i < 3; i++)
      if (arg == TFT_TAB_NAMA[i]) {
        cfg.tab = i;
        withPrefs([] { prefs.putUChar("tab", cfg.tab); });
        tft.initR(TFT_TAB[i]);
        tft.setSPISpeed(TFT_SPI_HZ);
        tft.setRotation(1);
        layarUji();
        Serial.printf("# varian %s disimpan; cek lagi kotak warnanya\n", TFT_TAB_NAMA[i]);
        return true;
      }
    Serial.println("# format: layar uji | layar hitam | layar hijau | layar merah");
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
  for (uint8_t p : BTN_PIN) pinMode(p, INPUT_PULLUP);

  loadCfg();
  Wire.begin(PIN_I2C_SDA, PIN_I2C_SCL);
  tftBegin();
  rtcOk = rtc.begin();
  clockFromRtc();
#ifdef BOOTH
  lokal.isi(bd, millis());
  booth::begin();
#else
  fsOk = LittleFS.begin(true);
  scale.begin(PIN_HX711_DT, PIN_HX711_SCK);
#endif
  Serial.printf("# TFT %s (varian %s), RTC %s, LittleFS %s, timbangan %s\n", tftOk ? "siap" : "GAGAL",
                TFT_TAB_NAMA[cfg.tab % 3],
                rtcOk ? (rtc.lostPower() ? "jam hilang" : "OK") : "TIDAK ADA", fsOk ? "OK" : "GAGAL",
                cfg.kal ? "terkalibrasi" : "BELUM dikalibrasi");
#ifndef BOOTH
  dnet::begin("timbang");
#endif
  dcon::begin(handle, help);
  esp_task_wdt_init(15, true);
  esp_task_wdt_add(NULL);
#ifdef BOOTH
  tekanAt = millis() - 15000;
#else
  flash("Siap", cfg.kal ? "Angka bukan 0? Tekan TARE" : "Kalibrasi dulu lewat laptop");
#endif
  Serial.println("# ketik 'help' untuk daftar perintah");
}

void loop() {
  esp_task_wdt_reset();
  uint32_t now = millis();
  dcon::loop();
#ifdef BOOTH
  boothLoop();
  scaleLoop();
  buttonsLoop();
#else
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

  static uint32_t lastLive = 0;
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
#endif
  static uint32_t lastDraw = 0;
  if (gambarSekarang || now - lastDraw >= 200) {
    gambarSekarang = false;
    lastDraw = now;
    draw();
  }
}
