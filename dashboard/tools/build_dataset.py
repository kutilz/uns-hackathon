"""Ubah log ESP32 + Logbook Excel menjadi data/dataset.js untuk dasbor DIGESTRA.

Dasbor dibuka langsung dari file (file://) tanpa server, jadi data dibungkus
sebagai skrip JS (`window.DIGESTRA_DATA = {...}`), bukan JSON yang di-fetch.

Pakai:
    python tools/build_dataset.py                       # data contoh (default)
    python tools/build_dataset.py --label uji --log DIR --logbook FILE
    python tools/build_dataset.py --watch 60            # tulis ulang tiap 60 dtk (mode live di Pi)

--label menentukan badge di dasbor:
    contoh  -> "DATA CONTOH, bukan hasil uji"  (log di repo saat ini)
    uji     -> "DATA UJI" (log asli Sel A/B/C)
Jangan pakai --label uji untuk data contoh.
"""

from __future__ import annotations

import argparse
import csv
import json
import re
import sys
import time
from collections import defaultdict
from datetime import datetime, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DEFAULT_LOG = ROOT / "capstone_2026-11-28" / "pengumpulan" / "Logbook Digestra" / "log_esp32"
DEFAULT_LOGBOOK = ROOT / "capstone_2026-11-28" / "pengumpulan" / "Logbook Digestra" / "Logbook_SelABC.xlsx"
OUT = Path(__file__).resolve().parents[1] / "data" / "dataset.js"

BUCKET_MIN = 30  # rata-rata per 30 menit untuk grafik


def jenis_kejadian(catatan: str) -> str | None:
    c = catatan.lower()
    if "peringatan dini" in c:
        return "peringatan"
    if "alarm asam" in c:
        return "alarm"
    if "pemulihan" in c or "nahco3" in c:
        return "pemulihan"
    if "listrik" in c:
        return "daya"
    if "umpan" in c or "inokulasi" in c:
        return "umpan"
    if "pengadukan terjadwal" in c or "reset botol gas" in c:
        return None  # rutin, tidak ditampilkan sebagai kejadian
    return "catatan"


def pemanas(v):
    """Logger mengosongkan pemanas_on (pemanas bertermostat sendiri, tidak diukur): None, bukan 0."""
    v = (v or "").strip()
    return int(v) if v.isdigit() else None


def frac(vals):
    vals = [v for v in vals if v is not None]
    return round(sum(vals) / len(vals), 2) if vals else None


def baca_log(log_dir: Path):
    series = defaultdict(list)   # sel -> [[t_ms, ph, suhu, tekanan, pemanas], ...] per bucket
    latest = {}                  # sel -> baris terakhir (resolusi asli)
    events = []
    raw = defaultdict(list)
    files = sorted(p for p in log_dir.glob("Sel*_*.csv") if not p.name.startswith("CONTOH"))
    if not files:
        sys.exit(f"Tidak ada log Sel*_*.csv di {log_dir}")
    for f in files:
        with f.open(encoding="utf-8-sig", newline="") as fh:
            for row in csv.DictReader(fh):
                try:
                    t = datetime.fromisoformat(row["timestamp"])
                    rec = (t, float(row["ph"]), float(row["suhu_c"]), float(row["tekanan_hpa"]),
                           pemanas(row.get("pemanas_on")), int(row.get("pengaduk_on") or 0),
                           (row.get("catatan") or "").strip())
                except (KeyError, ValueError):
                    continue
                raw[row["sel"].strip().upper()].append(rec)

    for sel, rows in raw.items():
        rows.sort(key=lambda r: r[0])
        latest[sel] = rows[-1]
        bucket = defaultdict(list)
        prev_note = None
        for r in rows:
            t = r[0]
            b = t.replace(minute=(t.minute // BUCKET_MIN) * BUCKET_MIN, second=0, microsecond=0)
            bucket[b].append(r)
            note = r[6]
            kind = jenis_kejadian(note) if note else None
            # gabungkan baris berturut-turut dengan catatan sama (mis. "listrik PLN padam")
            base = note.split(";")[0]
            if kind and base != prev_note:
                events.append({"t": int(t.timestamp() * 1000), "sel": sel, "jenis": kind,
                               "teks": note, "ph": r[1]})
            prev_note = base if note else None
        for b in sorted(bucket):
            rs = bucket[b]
            n = len(rs)
            series[sel].append([
                int(b.timestamp() * 1000),
                round(sum(r[1] for r in rs) / n, 3),
                round(sum(r[2] for r in rs) / n, 2),
                round(sum(r[3] for r in rs) / n, 1),
                frac([r[4] for r in rs]),
            ])
    latest_out = {s: {"t": int(r[0].timestamp() * 1000), "ph": r[1], "suhu": r[2], "tekanan": r[3],
                      "pemanas": r[4], "pengaduk": r[5]} for s, r in latest.items()}
    events.sort(key=lambda e: e["t"])
    return dict(series), latest_out, events


def baca_kejadian_ai(d: Path):
    """Kejadian dari lapisan AI (ai/: AI_Sel*_YYYY-MM-DD.csv, header sama dengan log ESP32)."""
    out = []
    for f in sorted(d.glob("AI_Sel*.csv")):
        with f.open(encoding="utf-8-sig", newline="") as fh:
            for row in csv.DictReader(fh):
                try:
                    t = datetime.fromisoformat(row["timestamp"])
                    ph = float(row["ph"]) if row.get("ph") else None
                except (KeyError, ValueError):
                    continue
                note = (row.get("catatan") or "").strip()
                kind = jenis_kejadian(note)
                if kind:
                    out.append({"t": int(t.timestamp() * 1000), "sel": row["sel"].strip().upper(), "jenis": kind,
                                "teks": note, "ph": ph})
    return out


def baca_logbook(path: Path):
    """Ambil sheet 2_Harian (gas harian) dan 3_Umpan (berat per kategori). Opsional."""
    if not path.exists():
        return [], []
    try:
        import openpyxl
    except ImportError:
        print("openpyxl tidak terpasang: gas harian dan umpan dilewati", file=sys.stderr)
        return [], []
    wb = openpyxl.load_workbook(path, data_only=True)
    harian, umpan = [], []
    if "2_Harian" in wb.sheetnames:
        for r in wb["2_Harian"].iter_rows(min_row=2, values_only=True):
            if not r or not r[0] or not re.match(r"\d{4}-\d{2}-\d{2}", str(r[0])):
                continue
            harian.append({"tgl": str(r[0])[:10], "sel": str(r[2]).strip().upper(),
                           "umpan_g": num(r[3]), "ph": num(r[4]), "gas_ml": num(r[6]),
                           "gas_nml": num(r[9]), "amatan": r[10] or ""})
    if "3_Umpan" in wb.sheetnames:
        for r in wb["3_Umpan"].iter_rows(min_row=2, values_only=True):
            if not r or not r[0] or not re.match(r"\d{4}-\d{2}-\d{2}", str(r[0])):
                continue
            umpan.append({"tgl": str(r[0])[:10], "karbo": num(r[2]), "protein": num(r[3]),
                          "sayur": num(r[4]), "buah": num(r[5]), "nonpangan": num(r[6]),
                          "catatan": r[11] or ""})
    return harian, umpan


KAT_TIMBANG = {"karbohidrat": "karbo", "protein": "protein", "sayur": "sayur", "buah": "buah",
               "non_pangan": "nonpangan"}


def baca_timbang(d: Path | None):
    """Rekaman stasiun timbang dari logger (timbang/Timbang_YYYY-MM-DD.csv). Opsional.

    Mengembalikan (rekaman, rekap): rekaman = [{t, cat, kg, kal}] per penimbangan,
    rekap = [{tgl, karbo, protein, sayur, buah, nonpangan, n, belum_kal}] per hari.
    """
    if not d or not d.is_dir():
        return [], []
    rekaman = []
    for f in sorted(d.glob("Timbang_*.csv")):
        with f.open(encoding="utf-8-sig", newline="") as fh:
            for row in csv.DictReader(fh):
                cat = KAT_TIMBANG.get((row.get("kategori") or "").strip().lower())
                kg = num(row.get("netto_kg"))
                try:
                    t = datetime.fromisoformat(row["timestamp"])
                except (KeyError, ValueError):
                    continue
                if not cat or kg is None:
                    continue
                kal = (row.get("terkalibrasi") or "1").strip() not in ("0", "false", "False", "")
                rekaman.append({"t": int(t.timestamp() * 1000), "tgl": t.date().isoformat(),
                                "cat": cat, "kg": round(kg, 3), "kal": kal})
    rekaman.sort(key=lambda r: r["t"])
    per_hari: dict[str, dict] = {}
    for r in rekaman:
        h = per_hari.setdefault(r["tgl"], {"tgl": r["tgl"], **{k: 0.0 for k in KAT_TIMBANG.values()},
                                           "n": 0, "belum_kal": 0})
        h[r["cat"]] = round(h[r["cat"]] + r["kg"], 3)
        h["n"] += 1
        h["belum_kal"] += 0 if r["kal"] else 1
    for r in rekaman:
        del r["tgl"]
    return rekaman, [per_hari[k] for k in sorted(per_hari)]


def num(v):
    if v is None or v == "":
        return None
    try:
        return float(str(v).replace(",", "."))
    except ValueError:
        return None


def build(args):
    series, latest, events = baca_log(Path(args.log))
    if args.kejadian_ai:
        # peringatan & alarm diambil dari detektor AI, bukan dari catatan tangan di log
        events = [e for e in events if e["jenis"] not in ("peringatan", "alarm")]
        events = sorted(events + baca_kejadian_ai(Path(args.kejadian_ai)), key=lambda e: e["t"])
    harian, umpan = baca_logbook(Path(args.logbook))
    tdir = Path(args.timbang) if args.timbang else Path(args.log).parent / "timbang"
    timbang, rekap_timbang = baca_timbang(tdir)
    data = {
        "label": args.label,
        "dibuat": datetime.now().isoformat(timespec="seconds"),
        "bucket_menit": BUCKET_MIN,
        "seri": series,          # sel -> [[t_ms, ph, suhu, tekanan_hpa, frac_pemanas|null bila tidak diukur]]
        "terakhir": latest,
        "kejadian": events,
        "harian": harian,
        "umpan": umpan,
        "timbang": timbang[-200:],       # penimbangan terakhir dari stasiun timbang
        "rekap_timbang": rekap_timbang,  # per hari; kalau ada, jadi sumber layar Laporan
    }
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    tmp = out.with_suffix(".tmp")
    tmp.write_text("window.DIGESTRA_DATA = " + json.dumps(data, ensure_ascii=False, separators=(",", ":")) + ";\n",
                   encoding="utf-8")
    tmp.replace(out)
    n = sum(len(v) for v in series.values())
    print(f"{out.name}: {len(series)} sel, {n} titik, {len(events)} kejadian, "
          f"{len(harian)} baris harian, {len(umpan)} hari umpan, "
          f"{len(timbang)} timbang ({len(rekap_timbang)} hari), label={args.label}")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--log", default=str(DEFAULT_LOG))
    ap.add_argument("--logbook", default=str(DEFAULT_LOGBOOK))
    ap.add_argument("--timbang", help="folder Timbang_*.csv dari logger. Bawaan: <log>/../timbang (dilewati kalau tidak ada)")
    ap.add_argument("--label", choices=["contoh", "uji"], default="contoh")
    ap.add_argument("--out", default=str(OUT))
    ap.add_argument("--watch", type=int, default=0, help="detik; 0 = sekali jalan")
    ap.add_argument("--kejadian-ai", help="folder AI_Sel*.csv dari ai/ (pantau: <out>/kejadian; "
                                          "putar ulang: <out>/evaluasi/kejadian). Bawaan: catatan di log")
    args = ap.parse_args()
    build(args)
    while args.watch:
        time.sleep(args.watch)
        build(args)


if __name__ == "__main__":
    main()
