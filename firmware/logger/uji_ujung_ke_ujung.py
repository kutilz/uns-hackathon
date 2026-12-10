#!/usr/bin/env python3
"""Uji ujung ke ujung tanpa papan: payload ESP32 -> logger -> AI -> dasbor.

Log contoh Sel A/B/C (Logbook) dan timbang sintetis (ai/contoh/timbang) diubah balik menjadi baris
'@topik json' persis seperti yang dicetak firmware (sel/main.cpp sendRow, timbang/main.cpp publishLine),
lalu dilewatkan ke logger. Hasil logger dibandingkan dengan sumbernya, lalu dipakai AI (evaluasi + laporan)
dan build_dataset.py dasbor. Hasil AI dan dasbor dibandingkan dengan jalur langsung dari CSV sumber.

Yang diuji juga:
  - kiriman ulang (boot, seq sama) harus terbuang, baik baris sel maupun timbang
  - baris tanpa jam (ts kosong, ESP32 belum dapat NTP): waktu = diterima - age_s
  - pH kosong -> "ph":null (firmware mengirim null untuk NaN)
  - timbangan belum dikalibrasi -> catatan logger + tanda di dasbor

Ini memakai DATA CONTOH. Lulus = kabel datanya nyambung, bukan bukti alat bekerja.

    python firmware/logger/uji_ujung_ke_ujung.py            # keluaran di out/uji_e2e (di-.gitignore)
"""
from __future__ import annotations

import csv
import json
import os
import shutil
import subprocess
import sys
from datetime import datetime, timedelta
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE))
import digestra_logger as lg  # noqa: E402

LOG_SRC = ROOT / "capstone_2026-11-28" / "pengumpulan" / "Logbook Digestra" / "log_esp32"
LOGBOOK = LOG_SRC.parent / "Logbook_SelABC.xlsx"
TIMB_SRC = ROOT / "ai" / "contoh" / "timbang"
OUT = ROOT / "out" / "uji_e2e"
REF_LOG = OUT / "sumber" / "log_esp32"   # sumber + sisipan pH null: acuan jalur langsung
PY = sys.executable
ENV = {**os.environ, "PYTHONIOENCODING": "utf-8"}

GAGAL: list[str] = []


def cek(ok: bool, teks: str):
    print(("  OK    " if ok else "  GAGAL ") + teks)
    if not ok:
        GAGAL.append(teks)


def fnum(s: str):
    s = (s or "").strip()
    return None if s == "" else float(s)


def baca_csv(p: Path) -> list[dict]:
    with p.open(encoding="utf-8-sig", newline="") as fh:
        return list(csv.DictReader(fh))


# ---------------------------------------------------------------- 1. payload seperti firmware

def payload_sel(sel, boot, seq, ts, age, r) -> str:
    # urutan dan nama kunci mengikuti snprintf di firmware/src/sel/main.cpp sendRow()
    d = {"sel": sel, "boot": boot, "seq": seq, "age_s": age, "ts": ts, "ph": fnum(r["ph"]),
         "suhu_c": fnum(r["suhu_c"]), "tekanan_hpa": fnum(r["tekanan_hpa"]), "pemanas_on": None,
         "pengaduk_on": int(r.get("pengaduk_on") or 0), "catatan": r.get("catatan") or "", "ph_kal": 2}
    return json.dumps(d, ensure_ascii=False, separators=(",", ":"))


def payload_timbang(seq, boot, ts, age, kat, netto_kg, ember_kg, kal) -> str:
    # firmware/src/timbang/main.cpp publishLine(): gram bulat, kal 0/1
    d = {"seq": seq, "boot": boot, "ts": ts, "age_s": age, "kategori": kat,
         "netto_g": round(netto_kg * 1000), "ember_g": round(ember_kg * 1000),
         "bruto_g": round((netto_kg + ember_kg) * 1000), "kal": kal}
    return json.dumps(d, separators=(",", ":"))


def buat_kiriman():
    """-> daftar (baris '@topik json', waktu terima) + catatan harapan untuk pengecekan."""
    kiriman, harapan_sel, harapan_tb = [], {}, []
    n_tanpa_jam = n_ulang = n_null = 0
    files = sorted(p for p in LOG_SRC.glob("Sel*_*.csv"))
    seq, ref_rows = {}, {}
    for f in files:
        for r in baca_csv(f):
            sel = r["sel"].strip().upper()
            seq[sel] = seq.get(sel, 0) + 1
            s = seq[sel]
            t = datetime.fromisoformat(r["timestamp"])
            boot = f"e2e0000{sel.lower()}"
            if s % 97 == 0:      # ESP32 belum dapat jam: kirim age_s, logger yang menghitung mundur
                ts, age, recv = "", 180, t + timedelta(seconds=180)
                n_tanpa_jam += 1
            else:
                ts, age, recv = t.isoformat(), 0, t + timedelta(seconds=2)
            if s % 211 == 0:
                r = {**r, "ph": ""}
                n_null += 1
            line = f"@digestra/sel/{sel}/log {payload_sel(sel, boot, s, ts, age, r)}"
            kiriman.append((line, recv))
            if s % 53 == 0:      # MQTT putus lalu ESP32 mengirim ulang baris yang sama
                kiriman.append((line, recv + timedelta(minutes=7)))
                n_ulang += 1
            harapan_sel.setdefault(sel, []).append((t.isoformat(), r))
            ref_rows.setdefault(f.name, []).append(r)
    # timbang: seq menerus lintas hari (tersimpan di Preferences ESP32), satu hari belum dikalibrasi
    s = 0
    hari_tanpa_kal = None
    for f in sorted(TIMB_SRC.glob("Timbang_*.csv")):
        rows = baca_csv(f)
        if hari_tanpa_kal is None:
            hari_tanpa_kal = f.stem.split("_")[1]
        for r in rows:
            s += 1
            t = datetime.fromisoformat(r["timestamp"])
            kal = 0 if f.stem.endswith(hari_tanpa_kal) else 1
            line = "@digestra/timbang/rekaman " + payload_timbang(
                s, "e2e0000f", t.isoformat(), -1, r["kategori"], float(r["netto_kg"]), float(r["ember_kg"] or 0), kal)
            kiriman.append((line, t + timedelta(seconds=1)))
            if s % 17 == 0:
                kiriman.append((line, t + timedelta(minutes=3)))
                n_ulang += 1
            harapan_tb.append((t.isoformat(), r["kategori"], float(r["netto_kg"]), kal))
    kiriman.sort(key=lambda x: x[1])
    REF_LOG.mkdir(parents=True, exist_ok=True)
    for name, rows in ref_rows.items():
        with (REF_LOG / name).open("w", newline="", encoding="utf-8") as fh:
            w = csv.DictWriter(fh, fieldnames=list(rows[0].keys()))
            w.writeheader()
            w.writerows(rows)
    info = {"tanpa_jam": n_tanpa_jam, "ulang": n_ulang, "ph_null": n_null, "hari_tanpa_kal": hari_tanpa_kal}
    return kiriman, harapan_sel, harapan_tb, info


# ---------------------------------------------------------------- 2. lewatkan ke logger

def jalankan_logger(kiriman):
    w = lg.Writer(OUT, quiet_live=True)
    import contextlib
    import io
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        for line, recv in kiriman:
            p = lg.parse_line(line)
            assert p, line
            w.handle(*p, recv=recv.astimezone(lg.WIB))
    return buf.getvalue().count("\n")


def cek_logger(harapan_sel, harapan_tb, info):
    print("\n[2] logger -> CSV")
    for sel, exp in sorted(harapan_sel.items()):
        got = []
        for f in sorted((OUT / "log_esp32").glob(f"Sel{sel}_*.csv")):
            got += baca_csv(f)
        cek(len(got) == len(exp), f"Sel {sel}: {len(got)} baris (harapan {len(exp)}, kiriman ulang terbuang)")
        beda = 0
        for (ts, r), g in zip(exp, got):
            same = (g["timestamp"] == ts and fnum(g["ph"]) == fnum(r["ph"]) and fnum(g["suhu_c"]) == fnum(r["suhu_c"])
                    and fnum(g["tekanan_hpa"]) == fnum(r["tekanan_hpa"])
                    and g["pengaduk_on"] == str(int(r.get("pengaduk_on") or 0))
                    and g["catatan"] == (r.get("catatan") or ""))
            beda += not same
            if not same and beda <= 3:
                print(f"        beda: {ts} {dict(r)} -> {dict(g)}")
        cek(beda == 0, f"Sel {sel}: isi sama dengan sumber (waktu, pH, suhu, tekanan, aduk, catatan); beda {beda}")
    got = []
    for f in sorted((OUT / "timbang").glob("Timbang_*.csv")):
        got += baca_csv(f)
    cek(len(got) == len(harapan_tb), f"timbang: {len(got)} rekaman (harapan {len(harapan_tb)})")
    # urutan tulis = urutan terima, sumber sintetis tidak selalu urut waktu: bandingkan sebagai himpunan
    a = sorted((ts, k, round(kg, 3), str(kal)) for ts, k, kg, kal in harapan_tb)
    b = sorted((g["timestamp"], g["kategori"], round(float(g["netto_kg"]), 3), g["terkalibrasi"]) for g in got)
    beda = sum(x != y for x, y in zip(a, b))
    cek(beda == 0, f"timbang: waktu, kategori, netto, status kalibrasi sama; beda {beda}")
    n_cat = sum("belum dikalibrasi" in g["catatan"] for g in got)
    n_exp = sum(1 for x in harapan_tb if x[3] == 0)
    cek(n_cat == n_exp and n_exp > 0, f"timbang: {n_cat} baris bercatatan 'belum dikalibrasi' (hari {info['hari_tanpa_kal']})")


# ---------------------------------------------------------------- 3. AI dan 4. dasbor

def jalan(args, cwd):
    r = subprocess.run([PY, *args], cwd=cwd, env=ENV, capture_output=True, text=True, encoding="utf-8")
    if r.returncode:
        print(r.stdout[-1500:], r.stderr[-1500:])
    return r


def tanpa_cap_waktu(o):
    if isinstance(o, dict):
        # "sintetis" dideteksi AI dari catatan "SINTETIS" di CSV timbang contoh; firmware tidak membawa catatan
        return {k: tanpa_cap_waktu(v) for k, v in o.items() if k not in ("dibuat", "sintetis")}
    if isinstance(o, list):
        return [tanpa_cap_waktu(v) for v in o]
    return o


def cek_ai():
    print("\n[3] AI (evaluasi + laporan)")
    ai = ROOT / "ai"
    ref, e2e = OUT / "ai_ref", OUT / "ai_e2e"
    r1 = jalan(["-m", "digestra_ai", "evaluasi", "--log", str(REF_LOG), "--logbook", str(LOGBOOK), "--out", str(ref)], ai)
    r2 = jalan(["-m", "digestra_ai", "evaluasi", "--data", str(OUT), "--logbook", str(LOGBOOK), "--out", str(e2e)], ai)
    cek(r1.returncode == 0 and r2.returncode == 0, "evaluasi jalan di jalur langsung dan jalur logger")
    if r1.returncode or r2.returncode:
        return
    a = json.loads((ref / "evaluasi" / "evaluasi.json").read_text(encoding="utf-8"))
    b = json.loads((e2e / "evaluasi" / "evaluasi.json").read_text(encoding="utf-8"))
    sama = tanpa_cap_waktu(a) == tanpa_cap_waktu(b)
    cek(sama, "evaluasi.json identik (selain cap waktu): logger tidak mengubah hasil deteksi")
    if not sama:
        for sel in a.get("sel", {}):
            if a["sel"][sel] != b["sel"].get(sel):
                print(f"        Sel {sel} beda:\n          langsung {json.dumps(a['sel'][sel])[:300]}\n"
                      f"          logger   {json.dumps(b['sel'].get(sel))[:300]}")
    md = (e2e / "evaluasi" / "evaluasi.md").read_text(encoding="utf-8")
    baris = [x for x in md.splitlines() if "Sel C" in x or "selang" in x.lower()][:3]
    for x in baris:
        print("        " + x.strip()[:140])
    r3 = jalan(["-m", "digestra_ai", "laporan", "--data", str(OUT), "--out", str(e2e)], ai)
    cek(r3.returncode == 0 and (e2e / "laporan" / "rekap_harian.csv").exists(), "laporan rekap timbang tersusun")
    if r3.returncode == 0:
        rk = baca_csv(e2e / "laporan" / "rekap_harian.csv")
        n_bk = sum(int(float(x.get("belum_kalibrasi") or 0)) > 0 for x in rk)
        cek(n_bk == 1, f"laporan: {len(rk)} hari, {n_bk} hari ditandai belum kalibrasi")


def baca_dataset(p: Path) -> dict:
    s = p.read_text(encoding="utf-8")
    return json.loads(s[s.index("{"):s.rindex("}") + 1])


def cek_dasbor(harapan_tb):
    print("\n[4] dasbor (build_dataset.py)")
    bd = ROOT / "dashboard" / "tools" / "build_dataset.py"
    r1 = jalan([str(bd), "--log", str(REF_LOG), "--logbook", str(LOGBOOK), "--timbang", str(TIMB_SRC),
                "--out", str(OUT / "dataset_ref.js")], ROOT)
    r2 = jalan([str(bd), "--log", str(OUT / "log_esp32"), "--logbook", str(LOGBOOK), "--out", str(OUT / "dataset.js"),
                "--kejadian-ai", str(OUT / "ai_e2e" / "evaluasi" / "kejadian")], ROOT)
    cek(r1.returncode == 0 and r2.returncode == 0, "build_dataset jalan (timbang terbaca otomatis dari <log>/../timbang)")
    if r1.returncode or r2.returncode:
        return
    print("        " + r2.stdout.strip().splitlines()[-1])
    a, b = baca_dataset(OUT / "dataset_ref.js"), baca_dataset(OUT / "dataset.js")
    # kolom ke-5 (pemanas) sengaja kosong dari logger -> null; log contoh mengisinya 0/1
    cut = lambda d: {k: [p[:4] for p in v] for k, v in d["seri"].items()}
    cek(cut(a) == cut(b), "grafik pH/suhu/tekanan per 30 menit identik dengan jalur langsung")
    cek(all(p[4] is None for v in b["seri"].values() for p in v), "pemanas dari logger = null (tidak diukur), bukan 0")
    cek(a["terakhir"] == b["terakhir"] or all(a["terakhir"][s]["ph"] == b["terakhir"][s]["ph"] for s in a["terakhir"]),
        "nilai terakhir tiap sel sama")
    jen = lambda d: sorted({e["jenis"] for e in d["kejadian"]})
    cek("peringatan" in jen(b), f"kejadian dari AI masuk dasbor: {', '.join(jen(b))}")
    rk = b["rekap_timbang"]
    tot_src = round(sum(x[2] for x in harapan_tb), 2)
    tot_dash = round(sum(r[k] for r in rk for k in ("karbo", "protein", "sayur", "buah", "nonpangan")), 2)
    cek(abs(tot_src - tot_dash) < 0.05, f"rekap timbang dasbor {tot_dash} kg = sumber {tot_src} kg ({len(rk)} hari)")
    cek(sum(r["belum_kal"] > 0 for r in rk) == 1, "dasbor: satu hari bertanda belum kalibrasi")
    cek(len(b["timbang"]) == min(200, len(harapan_tb)), f"dasbor: {len(b['timbang'])} penimbangan terakhir dikirim ke layar Timbang")


def main():
    if OUT.exists():
        shutil.rmtree(OUT)
    OUT.mkdir(parents=True)
    print("# DATA CONTOH: lulus = jalur data nyambung, bukan bukti alat bekerja")
    print(f"# keluaran: {OUT}")
    kiriman, harapan_sel, harapan_tb, info = buat_kiriman()
    (OUT / "kiriman_esp32.txt").write_text("\n".join(x[0] for x in kiriman) + "\n", encoding="utf-8")
    print(f"\n[1] {len(kiriman)} baris '@topik json' seperti firmware "
          f"({info['ulang']} kiriman ulang, {info['tanpa_jam']} tanpa jam, {info['ph_null']} pH null)")
    jalankan_logger(kiriman)
    cek_logger(harapan_sel, harapan_tb, info)
    cek_ai()
    cek_dasbor(harapan_tb)
    print(f"\n{'SEMUA LULUS' if not GAGAL else f'{len(GAGAL)} GAGAL'}")
    sys.exit(1 if GAGAL else 0)


if __name__ == "__main__":
    main()
