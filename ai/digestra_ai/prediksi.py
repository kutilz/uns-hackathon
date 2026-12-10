"""(a) Prediksi sisa H+1 dari rencana menu dan jumlah porsi.

Metode Des 2026 (Tabel 13): rata-rata sisa per porsi untuk hidangan yang sama di tiap kategori,
dikali porsi besok. Hidangan yang belum punya cukup riwayat memakai rata-rata kategori.
Pembanding tanpa model: "sama dengan hari kemarin".
Metode 2027 (regresi kuantil LightGBM) ada di lanjutan.py, terkunci sampai data cukup.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from .data import KATEGORI


def riwayat_dari_timbang(timbang: pd.DataFrame, menu: pd.DataFrame) -> pd.DataFrame:
    """Gabungkan total timbang harian per kategori (kg) dengan menu & porsi hari itu."""
    if timbang.empty or menu.empty:
        return pd.DataFrame(columns=["tgl", "porsi"] + KATEGORI + [f"sisa_{k}" for k in KATEGORI])
    tot = timbang.pivot_table(index="tgl", columns="kategori", values="netto_kg", aggfunc="sum").fillna(0.0)
    tot = tot.reindex(columns=KATEGORI, fill_value=0.0).add_prefix("sisa_").reset_index()
    return menu.merge(tot, on="tgl", how="inner").sort_values("tgl").reset_index(drop=True)


def prediksi(riw: pd.DataFrame, menu_besok: dict, cfg: dict) -> dict:
    """menu_besok: {'porsi': int, 'karbohidrat': 'nasi', 'protein': 'ayam semur', ...}"""
    min_n = cfg["prediksi"]["min_hari_per_menu"]
    porsi = float(menu_besok.get("porsi") or (riw["porsi"].median() if not riw.empty else 0))
    out = {"porsi": porsi, "kategori": {}, "n_riwayat": len(riw)}
    for k in KATEGORI:
        if riw.empty:
            out["kategori"][k] = None
            continue
        per_porsi = riw[f"sisa_{k}"] / riw["porsi"]
        hid = str(menu_besok.get(k, "")).strip().lower()
        cocok = per_porsi[riw[k] == hid] if hid else per_porsi.iloc[0:0]
        dasar, ket = (cocok, f"rata-rata {len(cocok)} hari menu '{hid}'") if len(cocok) >= min_n else \
                     (per_porsi, f"rata-rata kategori ({len(per_porsi)} hari; menu '{hid}' baru {len(cocok)} hari)")
        p50 = float(dasar.mean() * porsi)
        if len(dasar) >= 5:
            p10, p90 = float(dasar.quantile(0.1) * porsi), float(dasar.quantile(0.9) * porsi)
        else:
            p10, p90 = float(dasar.min() * porsi), float(dasar.max() * porsi)
        out["kategori"][k] = {"p10_kg": round(p10, 2), "p50_kg": round(p50, 2), "p90_kg": round(p90, 2), "dasar": ket}
    return out


def evaluasi(riw: pd.DataFrame, cfg: dict, min_latih: int = 3) -> dict | None:
    """Uji maju (walk-forward): hari ke-i diprediksi hanya dari hari < i. MAE per kategori (kg)."""
    if len(riw) <= min_latih:
        return None
    err_m, err_n = {k: [] for k in KATEGORI}, {k: [] for k in KATEGORI}
    for i in range(min_latih, len(riw)):
        lalu, hari = riw.iloc[:i], riw.iloc[i]
        pr = prediksi(lalu, hari.to_dict(), cfg)
        for k in KATEGORI:
            aktual = hari[f"sisa_{k}"]
            err_m[k].append(abs(pr["kategori"][k]["p50_kg"] - aktual))
            err_n[k].append(abs(lalu[f"sisa_{k}"].iloc[-1] - aktual))
    return {"n_hari_uji": len(riw) - min_latih,
            "mae_kg": {k: {"rata2_per_menu": round(float(np.mean(err_m[k])), 3),
                           "sama_dengan_kemarin": round(float(np.mean(err_n[k])), 3)} for k in KATEGORI}}
