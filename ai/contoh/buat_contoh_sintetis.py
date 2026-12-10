"""Buat data CONTOH SINTETIS untuk menguji prediksi sisa H+1 dan laporan timbang.

BUKAN data SPPG. Menu diambil dari catatan sheet 3_Umpan Logbook (yang juga data contoh); berat sisa
dibangkitkan acak (seed tetap) supaya totalnya ±25 kg/hari seperti angka di Lembar Kerja. Jumlah porsi
3.000 adalah asumsi. Setiap baris timbang diberi catatan "SINTETIS".

    python contoh/buat_contoh_sintetis.py
"""
from __future__ import annotations

import csv
from datetime import date, datetime, time, timedelta, timezone
from pathlib import Path

import numpy as np

WIB = timezone(timedelta(hours=7))
HERE = Path(__file__).resolve().parent
MENU = [  # dari catatan 3_Umpan (21-28 Nov)
    ("nasi", "ayam serundeng", "tumis kacang panjang", "jeruk"),
    ("nasi", "telur dadar", "lodeh labu", "pisang"),
    ("nasi", "ikan fillet asam manis", "capcay", "jeruk"),
    ("nasi", "ayam semur", "tumis buncis tahu", "pepaya"),
    ("nasi", "rolade daging", "sup makaroni wortel", "semangka"),
    ("nasi", "ikan kembung balado", "sayur bayam jagung", "melon"),
]
# sisa dasar per porsi (g) per kategori, dan pengali per hidangan (asumsi sintetis)
DASAR = {"karbohidrat": 4.0, "protein": 1.6, "sayur": 1.7, "buah": 1.0}
PENGALI = {"ikan fillet asam manis": 1.3, "ikan kembung balado": 1.4, "telur dadar": 0.7, "lodeh labu": 1.3,
           "sup makaroni wortel": 0.8, "capcay": 1.2, "jeruk": 1.3, "semangka": 0.8, "pisang": 0.6}
KAT = ["karbohidrat", "protein", "sayur", "buah"]
HEADER = ["timestamp", "boot", "seq", "kategori", "netto_kg", "ember_kg", "bruto_kg", "terkalibrasi", "catatan"]


def main():
    rng = np.random.default_rng(20261209)
    mulai, akhir_timbang, akhir_menu = date(2026, 11, 2), date(2026, 12, 8), date(2026, 12, 12)
    tdir = HERE / "timbang"
    tdir.mkdir(exist_ok=True)
    for f in tdir.glob("Timbang_*.csv"):
        f.unlink()
    menu_rows, i, d = [], 0, mulai
    while d <= akhir_menu:
        if d.weekday() < 5:  # SPPG libur Sabtu-Minggu
            m = MENU[i % len(MENU)]
            porsi = int(rng.normal(3000, 60))
            menu_rows.append([d.isoformat(), porsi, *m])
            if d <= akhir_timbang:
                rows, seq = [], 0
                for k, hid in zip(KAT, m):
                    kg = porsi * DASAR[k] * PENGALI.get(hid, 1.0) * rng.lognormal(0, 0.15) / 1000
                    if d.weekday() == 0:
                        kg *= 1.1  # Senin sedikit lebih banyak (asumsi sintetis)
                    for bag in kg * rng.dirichlet(np.ones(int(rng.integers(2, 4))) * 4):  # 2-3 ember per kategori
                        seq += 1
                        t = datetime.combine(d, time(13, 0)).replace(tzinfo=WIB) + timedelta(minutes=4 * seq)
                        rows.append([t.isoformat(), "SINT", seq, k, f"{bag:.3f}", "0.850", f"{bag + 0.85:.3f}", 1, "SINTETIS"])
                non = rng.uniform(0.6, 1.4)
                seq += 1
                rows.append([(datetime.combine(d, time(13, 40)).replace(tzinfo=WIB)).isoformat(), "SINT", seq,
                             "non_pangan", f"{non:.3f}", "0.850", f"{non + 0.85:.3f}", 1, "SINTETIS"])
                with (tdir / f"Timbang_{d.isoformat()}.csv").open("w", encoding="utf-8", newline="") as fh:
                    w = csv.writer(fh)
                    w.writerow(HEADER)
                    w.writerows(rows)
            i += 1
        d += timedelta(days=1)
    with (HERE / "menu_rencana_contoh.csv").open("w", encoding="utf-8", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["tanggal", "porsi", "karbohidrat", "protein", "sayur", "buah"])
        w.writerows(menu_rows)
    print(f"{len(menu_rows)} hari menu, {len(list(tdir.glob('Timbang_*.csv')))} hari timbang (SINTETIS) di {HERE}")


if __name__ == "__main__":
    main()
