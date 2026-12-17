// Pengurai jawaban GET /alat. Dipisah dari jaringan supaya bisa diuji di komputer (sim_layar).
#include "booth.h"

namespace booth {
static uint8_t cariStat(const char *s) {
  for (uint8_t i = 0; i < NSTAT; i++)
    if (!strcmp(s, STAT_ID[i])) return i;
  return S_AMAN;
}

bool urai(const char *teks, Data &d) {
  uint8_t ada = 0;  // bit 0-2 tangki, 3 stat, 4 tot
  for (const char *p = teks; *p;) {
    const char *e = strchr(p, '\n');
    size_t n = e ? (size_t)(e - p) : strlen(p);
    char b[96];
    size_t m = n < sizeof b - 1 ? n : sizeof b - 1;
    memcpy(b, p, m);
    b[m] = 0;
    p += n + (e ? 1 : 0);
    char st[12] = "", dari[8] = "", id[16] = "";
    if (b[0] >= 'A' && b[0] <= 'C' && b[1] == '=') {
      Tangki t = {};
      if (sscanf(b + 2, "%f,%f,%f,%f,%11s", &t.ph, &t.suhu, &t.gas, &t.tek, st) == 5) {
        t.st = cariStat(st);
        d.t[b[0] - 'A'] = t;
        ada |= 1 << (b[0] - 'A');
      }
    } else if (!strncmp(b, "stat=", 5)) { d.stat = cariStat(b + 5); ada |= 8; }
    else if (!strncmp(b, "tk=", 3)) d.utama = b[3] >= 'A' && b[3] <= 'C' ? b[3] - 'A' : 2;
    else if (!strncmp(b, "now=", 4)) d.epoch = strtoul(b + 4, nullptr, 10);
    else if (!strncmp(b, "layar=", 6)) { strncpy(d.layar, b + 6, sizeof d.layar - 1); d.layar[sizeof d.layar - 1] = 0; }
    else if (!strncmp(b, "beban=", 6)) d.beban = atof(b + 6);
    else if (!strncmp(b, "rec=", 4)) {
      int kat, umur;
      float g;
      if (sscanf(b + 4, "%15[^,],%d,%f,%7[^,],%d", id, &kat, &g, dari, &umur) == 5 && kat >= 0 && kat < 5) {
        strcpy(d.recId, id);
        d.recKat = kat; d.recG = g; d.recUmur = umur; d.recAlat = !strcmp(dari, "alat");
      }
    } else if (!strncmp(b, "tot=", 4)) {
      float t[5];
      if (sscanf(b + 4, "%f,%f,%f,%f,%f", t, t + 1, t + 2, t + 3, t + 4) == 5) { memcpy(d.tot, t, sizeof t); ada |= 16; }
    }
  }
  return ada == 31;
}
}  // namespace booth
