"""(b) Model per reaktor: kinetika orde satu dengan parameter literatur (Tabel 5-6 Dokumen Teknis).

Setiap umpan m_j (g basah) pada hari j melepaskan gas Y * VS * m_j secara eksponensial dengan laju k
(per hari). Gas hari d (konvensi "sesudah": gas 24 jam setelah umpan hari d, seperti Logbook 2_Harian):

    G_d = sum_{j<=d} m_j * vs_j * Y * (exp(-k (d-j)) - exp(-k (d-j+1)))

Y (NmL biogas per g VS) = B0 * eta / kadar_metana * 1000. Satu-satunya parameter yang boleh
dikalibrasi adalah k, dan hanya pada Sel A (kontrol), lalu dibekukan.
"""
from __future__ import annotations

import json
from dataclasses import dataclass, asdict
from datetime import date, datetime, timedelta
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.optimize import minimize_scalar

from .data import WIB, tulis_json


@dataclass
class ModelOrde1:
    k: float                 # per hari
    y_nml_per_gvs: float     # NmL biogas / g VS
    vs_frac: float           # g VS / g basah (bawaan bila TS/VS hari itu tidak diukur)
    gas_baris: str = "sesudah"
    sumber_k: str = "literatur"

    @classmethod
    def dari_konfig(cls, cfg: dict, kalibrasi: dict | None = None) -> "ModelOrde1":
        r = cfg["reaktor"]
        y = r["b0_m3ch4_per_kgvs"] * r["eta"] / r["kadar_metana"] * 1000.0
        k, sumber = r["k_per_hari"], "literatur (Tabel 6, k BMP)"
        if kalibrasi:
            k = kalibrasi["k_per_hari"]
            sumber = f"kalibrasi Sel {kalibrasi['sel']} {kalibrasi['hari']} hari ({kalibrasi['label']})"
        return cls(k=k, y_nml_per_gvs=y, vs_frac=r["ts"] * r["vs_per_ts"], gas_baris=r.get("gas_baris", "sesudah"),
                   sumber_k=sumber)

    def gas_harian(self, umpan_g: np.ndarray, vs_frac: np.ndarray | None = None) -> np.ndarray:
        """Prediksi gas tiap hari (NmL) dari deret umpan harian berurutan (indeks = hari)."""
        m = np.asarray(umpan_g, dtype=float)
        v = np.full_like(m, self.vs_frac) if vs_frac is None else np.where(np.isnan(vs_frac), self.vs_frac, vs_frac)
        pot = m * v * self.y_nml_per_gvs  # potensi gas per umpan
        n = len(m)
        geser = 0 if self.gas_baris == "sesudah" else 1
        out = np.zeros(n)
        for d in range(n):
            j = np.arange(0, d + 1 - geser)
            if len(j) == 0:
                continue
            umur = d - geser - j
            out[d] = np.sum(pot[j] * (np.exp(-self.k * umur) - np.exp(-self.k * (umur + 1))))
        return out

    def g_per_gvs_24j(self) -> float:
        """Gas 24 jam pertama per g VS umpan baru (dipakai resep sebagai nilai ŷ)."""
        return self.y_nml_per_gvs * (1 - np.exp(-self.k))


def deret_sel(harian: pd.DataFrame, sel: str, umpan_lab: pd.DataFrame | None = None) -> pd.DataFrame:
    """Deret harian satu sel tanpa lubang tanggal (hari tanpa baris: umpan 0, gas kosong)."""
    h = harian[harian["sel"] == sel].set_index("tgl").sort_index()
    if h.empty:
        return pd.DataFrame(columns=["tgl", "t_baca", "umpan_g", "gas_nml", "vs_frac", "t_tersedia"])
    hari = pd.date_range(min(h.index), max(h.index), freq="D").date
    d = h.reindex(hari)
    d.index.name = "tgl"
    d["umpan_g"] = d["umpan_g"].fillna(0.0)
    d["gas_nml"] = pd.to_numeric(d["gas_nml"], errors="coerce")
    d["t_baca"] = [t if isinstance(t, datetime) else datetime.combine(g, datetime.min.time()).replace(hour=8, tzinfo=WIB)
                   for g, t in zip(d.index, d["t_baca"])]
    vs = np.full(len(d), np.nan)
    if umpan_lab is not None and not umpan_lab.empty:
        lab = umpan_lab.dropna(subset=["ts", "vs_per_ts"]).set_index("tgl")
        for i, g in enumerate(d.index):
            if g in lab.index:
                vs[i] = float(lab.loc[g, "ts"]) * float(lab.loc[g, "vs_per_ts"])
    d["vs_frac"] = vs
    # kapan gas baris d diketahui: konvensi "sesudah" -> saat pembacaan berikutnya
    t_baca = list(d["t_baca"])
    tersedia = []
    for i, t in enumerate(t_baca):
        if d["gas_nml"].iloc[i] is None or pd.isna(d["gas_nml"].iloc[i]):
            tersedia.append(None)
        elif i + 1 < len(t_baca):
            tersedia.append(t_baca[i + 1])
        else:
            tersedia.append(t + timedelta(hours=24))
    d["t_tersedia"] = tersedia
    return d.reset_index()


def kalibrasi_k(model: ModelOrde1, deret: pd.DataFrame, hari: int, batas: tuple[float, float]) -> dict:
    """Cari k yang meminimalkan galat kuadrat gas pada `hari` hari pertama (sel kontrol)."""
    d = deret.iloc[:hari]
    ok = d["gas_nml"].notna().to_numpy()
    if ok.sum() < 3:
        raise ValueError(f"butuh >= 3 hari gas untuk kalibrasi, ada {int(ok.sum())}")
    m, v, g = d["umpan_g"].to_numpy(float), d["vs_frac"].to_numpy(float), d["gas_nml"].to_numpy(float)

    def sse(k):
        mm = ModelOrde1(k, model.y_nml_per_gvs, model.vs_frac, model.gas_baris)
        return float(np.sum((mm.gas_harian(m, v)[ok] - g[ok]) ** 2))

    res = minimize_scalar(sse, bounds=batas, method="bounded")
    k = float(res.x)
    rmse = (res.fun / ok.sum()) ** 0.5
    return {"k_per_hari": round(k, 5), "rmse_nml": round(rmse, 1), "n_hari": int(ok.sum()),
            "di_tepi_batas": bool(min(abs(k - batas[0]), abs(k - batas[1])) < 1e-3),
            "dalam_rentang_literatur": bool(0.05 <= k <= 0.65)}


def kalibrasi_dari_data(cfg: dict, harian: pd.DataFrame, umpan_lab: pd.DataFrame, label: str) -> dict:
    r = cfg["reaktor"]
    sel, hari = r["sel_kalibrasi"], r["hari_kalibrasi"]
    deret = deret_sel(harian, sel, umpan_lab)
    if deret.empty:
        raise ValueError(f"tidak ada data harian Sel {sel}")
    hasil = kalibrasi_k(ModelOrde1.dari_konfig(cfg), deret, hari, tuple(r["k_batas_kalibrasi"]))
    hasil.update({"sel": sel, "hari": hari, "label": label, "dari_tgl": str(deret["tgl"].iloc[0]),
                  "sampai_tgl": str(deret["tgl"].iloc[min(hari, len(deret)) - 1]),
                  "dibuat": datetime.now(WIB).isoformat(timespec="seconds")})
    return hasil


def simpan_kalibrasi(path: Path, hasil: dict):
    tulis_json(path, hasil)


def muat_kalibrasi(path: Path) -> dict | None:
    return json.loads(path.read_text(encoding="utf-8")) if path.exists() else None
