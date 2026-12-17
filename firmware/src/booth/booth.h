// Mode booth (env:timbang_booth, -DBOOTH): layar alat memakai data simulasi, bukan sensor.
// - Tersambung ke laptop booth (booth/server.js): mengikuti skenario dari panel HP.
// - Tidak tersambung: memutar skenario sendiri (Lokal), jadi layar tidak pernah kosong atau galat.
// Hanya ada di env booth. Firmware asli (timbang, sel_a/b/c) tidak menerima perintah apa pun.
#pragma once
#include <Arduino.h>
#include <math.h>

namespace booth {
enum Stat : uint8_t { S_AMAN, S_PULIH, S_DINGIN, S_WASPADA, S_ASAM, S_TEKANAN, S_LISTRIK, NSTAT };  // urut gawat
static const char *const STAT_ID[NSTAT] = {"aman", "pulih", "dingin", "waspada", "asam", "tekanan", "listrik"};

struct Tangki { float ph, suhu, gas, tek; uint8_t st; };
struct Data {
  Tangki t[3];
  uint8_t stat = S_AMAN, utama = 2;
  char layar[10] = "auto";
  float beban = 0;                       // berat di timbangan menurut laptop (g)
  char recId[16] = "";                   // catatan terakhir
  int recKat = -1, recUmur = 9999;
  float recG = 0;
  bool recAlat = false;                  // dicatat dari tombol alat ini sendiri
  float tot[5] = {3200, 1400, 2600, 900, 500};
  uint32_t epoch = 0;
};

// Putaran otomatis di alat; angka dan waktunya sama dengan PUTARAN/AUTO_SEG di booth/www/engine.js
class Lokal {
 public:
  void isi(Data &d, uint32_t ms) {
    static const float DASAR[3][4] = {{6.98f, 35.1f, 9.3f, 0.42f}, {7.12f, 34.9f, 10.1f, 0.45f}, {7.05f, 35.0f, 9.1f, 0.40f}};
    float dt = lalu ? min((ms - lalu) / 1000.0f, 1.0f) : 0;
    lalu = ms;
    float s = fmodf(ms / 1000.0f, 96.0f);
    // fase: 0 normal, 1 peringatan, 2 asam, 3 pulih
    int f = s < 22 ? 0 : s < 25.5f ? 1 : s < 46 ? 2 : s < 72 ? 3 : 0;
    static const float PH[4] = {7.05f, 6.72f, 6.15f, 7.05f}, GAS[4] = {1, 0.6f, 0.3f, 1};
    static const float TPH[4] = {6, 14, 14, 16}, TGAS[4] = {5, 8, 10, 18};
    ph += (PH[f] - ph) * (1 - expf(-dt * 2 / TPH[f]));  // 1 detik = 2 jam
    gas += (9.1f * GAS[f] - gas) * (1 - expf(-dt * 2 / TGAS[f]));
    for (int i = 0; i < 3; i++) {
      float r = sinf(ms / 1900.0f + i * 2.1f);
      d.t[i] = {DASAR[i][0] + r * 0.008f, DASAR[i][1] + r * 0.12f, DASAR[i][2] + r * 0.1f, DASAR[i][3], S_AMAN};
    }
    float r = sinf(ms / 1700.0f);
    d.t[2].ph = ph + r * 0.008f;
    d.t[2].gas = gas + r * 0.1f;
    d.t[2].st = ph < 6.5f ? S_ASAM : ph < 6.97f ? (f == 3 || f == 0 ? S_PULIH : S_WASPADA) : S_AMAN;
    d.stat = d.t[2].st;
    d.utama = 2;
    strcpy(d.layar, "auto");
    d.epoch = 0;
  }

 private:
  float ph = 7.05f, gas = 9.1f;
  uint32_t lalu = 0;
};

bool urai(const char *teks, Data &d);  // isi GET /alat -> Data; false kalau tidak lengkap

void begin();                          // WiFi + tugas jaringan di core 0 (tidak pernah menahan layar)
bool data(Data &d);                    // salin data terakhir dari laptop; false kalau putus > 8 detik
void kirim(const char *aksi, int kat, float g);  // "beban" / "catat"; dibuang kalau laptop tidak ada
bool perintah(const String &cmd, const String &arg);  // Serial: hub <ip[:port]>
void printStatus();
}  // namespace booth
