"""(e) Laporan otomatis dari stasiun timbang: rekap harian per kategori Perban BGN + non-pangan."""
from __future__ import annotations

import pandas as pd

from .data import KATEGORI_SEMUA


def rekap_harian(timbang: pd.DataFrame) -> pd.DataFrame:
    if timbang.empty:
        return pd.DataFrame(columns=["tgl"] + KATEGORI_SEMUA + ["total_pangan_kg", "n_timbang", "belum_kalibrasi"])
    pv = timbang.pivot_table(index="tgl", columns="kategori", values="netto_kg", aggfunc="sum").fillna(0.0)
    pv = pv.reindex(columns=KATEGORI_SEMUA, fill_value=0.0).round(2)
    pv["total_pangan_kg"] = pv[[k for k in KATEGORI_SEMUA if k != "non_pangan"]].sum(axis=1).round(2)
    g = timbang.groupby("tgl")
    pv["n_timbang"] = g.size()
    pv["belum_kalibrasi"] = g["terkalibrasi"].apply(lambda s: int((~s).sum()))
    return pv.reset_index()


def rekap_bulanan(harian: pd.DataFrame) -> pd.DataFrame:
    if harian.empty:
        return harian
    h = harian.copy()
    h["bulan"] = pd.to_datetime(h["tgl"]).dt.strftime("%Y-%m")
    kol = KATEGORI_SEMUA + ["total_pangan_kg", "n_timbang"]
    b = h.groupby("bulan")[kol].sum().round(2)
    b["hari_tercatat"] = h.groupby("bulan").size()
    return b.reset_index()


def teks_markdown(harian: pd.DataFrame, label: str) -> str:
    if harian.empty:
        return "Belum ada data timbang.\n"
    nama = {"karbohidrat": "Karbohidrat", "protein": "Protein", "sayur": "Sayur", "buah": "Buah",
            "non_pangan": "Non-pangan"}
    baris = ["| Tanggal | " + " | ".join(nama[k] for k in KATEGORI_SEMUA) + " | Total pangan (kg) |",
             "|---" * (len(KATEGORI_SEMUA) + 2) + "|"]
    for _, r in harian.iterrows():
        baris.append(f"| {r['tgl']} | " + " | ".join(f"{r[k]:.2f}".replace(".", ",") for k in KATEGORI_SEMUA)
                     + f" | {r['total_pangan_kg']:.2f} |".replace(".", ","))
    catatan = "" if label == "uji" else "\n_Data contoh, bukan hasil timbang._\n"
    return "\n".join(baris) + "\n" + catatan
