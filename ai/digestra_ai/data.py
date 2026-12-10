"""Pembaca data: log ESP32, Logbook Excel (atau CSV gas manual), timbang, rencana menu."""
from __future__ import annotations

import csv
import json
import re
from datetime import datetime, timedelta, timezone
from pathlib import Path

import pandas as pd

WIB = timezone(timedelta(hours=7))
ROOT = Path(__file__).resolve().parents[2]
CONTOH_DIR = ROOT / "capstone_2026-11-28" / "pengumpulan" / "Logbook Digestra"
CONTOH_LOG = CONTOH_DIR / "log_esp32"
CONTOH_LOGBOOK = CONTOH_DIR / "Logbook_SelABC.xlsx"
KONFIG = Path(__file__).resolve().parents[1] / "konfig.json"

LOG_HEADER = ["timestamp", "sel", "ph", "suhu_c", "tekanan_hpa", "pemanas_on", "pengaduk_on", "catatan"]
KATEGORI = ["karbohidrat", "protein", "sayur", "buah"]
KATEGORI_SEMUA = KATEGORI + ["non_pangan"]

# Catatan buatan manusia/contoh yang berisi hasil deteksi. Dibuang sebelum deteksi supaya AI
# tidak "membaca jawabannya sendiri".
_POLA_HASIL = re.compile(r"peringatan dini|alarm asam|lead time|cusum", re.I)


def muat_konfig(path: str | Path | None = None) -> dict:
    return json.loads(Path(path or KONFIG).read_text(encoding="utf-8"))


def num(v):
    if v is None or v == "":
        return None
    try:
        return float(str(v).replace(",", "."))
    except ValueError:
        return None


def adalah_contoh(path: str | Path) -> bool:
    """True bila path menunjuk folder/berkas contoh di repo (bukan hasil uji)."""
    p = Path(path).resolve()
    try:
        p.relative_to(CONTOH_DIR.resolve())
        return True
    except ValueError:
        return False


def cek_label(label: str, *paths) -> str:
    if label == "uji" and any(p and adalah_contoh(p) for p in paths):
        raise SystemExit("Menolak --label uji: data yang dibaca adalah data CONTOH di folder pengumpulan. "
                         "Pakai --label contoh, atau arahkan --log/--logbook ke log uji asli.")
    return label


# ---------------------------------------------------------------- log ESP32 (5 menit)

def baca_log(log_dir: str | Path) -> pd.DataFrame:
    """Gabungkan Sel{A,B,C}_YYYY-MM-DD.csv. Berkas CONTOH_* dilewati.

    Kolom: t (WIB), sel, ph, suhu, tekanan, pengaduk, catatan, valid, alasan
    """
    log_dir = Path(log_dir)
    rows = []
    for f in sorted(log_dir.glob("Sel*_*.csv")):
        if f.name.startswith("CONTOH"):
            continue
        with f.open(encoding="utf-8-sig", newline="") as fh:
            for r in csv.DictReader(fh):
                try:
                    t = datetime.fromisoformat(r["timestamp"].strip())
                except (KeyError, ValueError):
                    continue
                if t.tzinfo is None:
                    t = t.replace(tzinfo=WIB)
                rows.append({
                    "t": t.astimezone(WIB), "sel": (r.get("sel") or "").strip().upper(),
                    "ph": num(r.get("ph")), "suhu": num(r.get("suhu_c")), "tekanan": num(r.get("tekanan_hpa")),
                    "pengaduk": int(num(r.get("pengaduk_on")) or 0), "catatan": (r.get("catatan") or "").strip(),
                })
    df = pd.DataFrame(rows, columns=["t", "sel", "ph", "suhu", "tekanan", "pengaduk", "catatan"])
    if df.empty:
        return df.assign(valid=pd.Series(dtype=bool), alasan=pd.Series(dtype=str))
    df = df.sort_values(["sel", "t"]).drop_duplicates(["sel", "t"], keep="last").reset_index(drop=True)
    # buang hasil deteksi yang sudah tertulis di catatan (data contoh memuatnya)
    df["catatan"] = df["catatan"].map(lambda c: "" if _POLA_HASIL.search(c) else c)
    alasan = []
    for ph, pg, cat in zip(df["ph"], df["pengaduk"], df["catatan"]):
        if ph is None or pd.isna(ph):
            alasan.append("pH kosong")
        elif "belum dikalibrasi" in cat.lower():
            alasan.append("pH belum dikalibrasi")
        elif pg:
            alasan.append("pengaduk menyala")
        elif not (2.0 <= ph <= 12.0):
            alasan.append("pH di luar rentang wajar")
        else:
            alasan.append("")
    df["alasan"] = alasan
    df["valid"] = df["alasan"] == ""
    return df


# ---------------------------------------------------------------- gas & umpan harian

def gas_normal(ml: float, suhu_c: float | None, tekanan_hpa: float | None) -> float | None:
    """Rumus Logbook 2_Harian: V_N = V x (P_atm - P_uap)/1013,25 x 273,15/(273,15 + T); P_uap rumus Magnus."""
    if ml is None or suhu_c is None or tekanan_hpa is None:
        return None
    import math
    p_uap = 6.112 * math.exp(17.62 * suhu_c / (243.12 + suhu_c))
    return ml * (tekanan_hpa - p_uap) / 1013.25 * 273.15 / (273.15 + suhu_c)


def baca_harian(path: str | Path) -> pd.DataFrame:
    """Gas harian per sel. Sumber: Logbook .xlsx sheet 2_Harian, atau CSV dengan kolom
    tanggal,jam,sel,umpan_g,gas_nml[,ph]  atau  tanggal,jam,sel,umpan_g,gas_ml,suhu_ruang_c,tekanan_hpa[,ph]
    (gas_ml dinormalkan dengan rumus yang sama dengan Logbook).

    Kolom keluaran: tgl (date), t_baca (WIB), sel, umpan_g, gas_nml, ph
    """
    path = Path(path)
    rows = []
    if path.suffix.lower() == ".csv":
        with path.open(encoding="utf-8-sig", newline="") as fh:
            for r in csv.DictReader(fh):
                gas = num(r.get("gas_nml"))
                if gas is None and num(r.get("gas_ml")) is not None:
                    gas = gas_normal(num(r["gas_ml"]), num(r.get("suhu_ruang_c")), num(r.get("tekanan_hpa")))
                rows.append((r.get("tanggal"), r.get("jam"), r.get("sel"), r.get("umpan_g"), gas, r.get("ph")))
    else:
        import openpyxl
        wb = openpyxl.load_workbook(path, data_only=True)
        if "2_Harian" not in wb.sheetnames:
            return pd.DataFrame(columns=["tgl", "t_baca", "sel", "umpan_g", "gas_nml", "ph"])
        for r in wb["2_Harian"].iter_rows(min_row=2, values_only=True):
            if r and r[0]:
                rows.append((r[0], r[1], r[2], r[3], r[9], r[4]))
    out = []
    for tgl, jam, sel, umpan, gas, ph in rows:
        s = str(tgl)[:10]
        if not re.match(r"\d{4}-\d{2}-\d{2}$", s):
            continue
        j = str(jam or "08:00").strip()[:5].replace(".", ":")
        try:
            t = datetime.fromisoformat(f"{s}T{j}:00").replace(tzinfo=WIB)
        except ValueError:
            t = datetime.fromisoformat(f"{s}T08:00:00").replace(tzinfo=WIB)
        out.append({"tgl": t.date(), "t_baca": t, "sel": str(sel).strip().upper(),
                    "umpan_g": num(umpan) or 0.0, "gas_nml": num(gas), "ph": num(ph)})
    df = pd.DataFrame(out, columns=["tgl", "t_baca", "sel", "umpan_g", "gas_nml", "ph"])
    if df.empty:
        return df
    # beberapa pembacaan per hari: jumlahkan umpan dan gas, jam = pembacaan pertama
    df = (df.sort_values("t_baca")
            .groupby(["sel", "tgl"], as_index=False)
            .agg(t_baca=("t_baca", "first"), umpan_g=("umpan_g", "sum"),
                 gas_nml=("gas_nml", lambda s: s.sum() if s.notna().any() else None), ph=("ph", "first")))
    return df.sort_values(["sel", "tgl"]).reset_index(drop=True)


def baca_umpan(path: str | Path) -> pd.DataFrame:
    """Sheet 3_Umpan: stok sisa per kategori (kg) yang dibawa ke lab, TS/VS bila diukur."""
    path = Path(path)
    cols = ["tgl"] + KATEGORI_SEMUA + ["ts", "vs_per_ts", "catatan"]
    if path.suffix.lower() != ".xlsx" or not path.exists():
        return pd.DataFrame(columns=cols)
    import openpyxl
    wb = openpyxl.load_workbook(path, data_only=True)
    if "3_Umpan" not in wb.sheetnames:
        return pd.DataFrame(columns=cols)
    out = []
    for r in wb["3_Umpan"].iter_rows(min_row=2, values_only=True):
        if not r or not r[0] or not re.match(r"\d{4}-\d{2}-\d{2}", str(r[0])):
            continue
        ts = vs = None
        m = re.match(r"\s*([\d.,]+)\s*/\s*([\d.,]+)", str(r[10] or ""))
        if m:
            ts, vs = num(m.group(1)) / 100, num(m.group(2)) / 100
        out.append({"tgl": datetime.fromisoformat(str(r[0])[:10]).date(),
                    "karbohidrat": num(r[2]), "protein": num(r[3]), "sayur": num(r[4]), "buah": num(r[5]),
                    "non_pangan": num(r[6]), "ts": ts, "vs_per_ts": vs, "catatan": r[11] or ""})
    return pd.DataFrame(out, columns=cols)


# ---------------------------------------------------------------- stasiun timbang & menu

def baca_timbang(timbang_dir: str | Path) -> pd.DataFrame:
    """Timbang_YYYY-MM-DD.csv dari logger. Kolom: t, tgl, kategori, netto_kg, terkalibrasi, catatan."""
    rows = []
    for f in sorted(Path(timbang_dir).glob("Timbang_*.csv")):
        with f.open(encoding="utf-8-sig", newline="") as fh:
            for r in csv.DictReader(fh):
                try:
                    t = datetime.fromisoformat(r["timestamp"].strip()).astimezone(WIB)
                except (KeyError, ValueError):
                    continue
                kg = num(r.get("netto_kg"))
                if kg is None:
                    continue
                rows.append({"t": t, "tgl": t.date(), "kategori": (r.get("kategori") or "").strip().lower(),
                             "netto_kg": kg, "terkalibrasi": str(r.get("terkalibrasi", "")).strip() in ("1", "True", "true"),
                             "catatan": (r.get("catatan") or "").strip()})
    return pd.DataFrame(rows, columns=["t", "tgl", "kategori", "netto_kg", "terkalibrasi", "catatan"])


def baca_menu(path: str | Path) -> pd.DataFrame:
    """menu_rencana.csv: tanggal,porsi,karbohidrat,protein,sayur,buah (nama hidangan per kategori)."""
    path = Path(path)
    if not path.exists():
        return pd.DataFrame(columns=["tgl", "porsi"] + KATEGORI)
    df = pd.read_csv(path, dtype=str).fillna("")
    df["tgl"] = pd.to_datetime(df["tanggal"]).dt.date
    df["porsi"] = pd.to_numeric(df["porsi"], errors="coerce")
    for k in KATEGORI:
        df[k] = df.get(k, "").astype(str).str.strip().str.lower()
    return df[["tgl", "porsi"] + KATEGORI]


def tulis_csv_tambah(path: Path, header: list[str], row: list):
    path.parent.mkdir(parents=True, exist_ok=True)
    baru = not path.exists()
    with path.open("a", encoding="utf-8", newline="") as fh:
        w = csv.writer(fh)
        if baru:
            w.writerow(header)
        w.writerow(row)


def tulis_json(path: Path, obj):
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps(obj, ensure_ascii=False, indent=2, default=str), encoding="utf-8")
    tmp.replace(path)
