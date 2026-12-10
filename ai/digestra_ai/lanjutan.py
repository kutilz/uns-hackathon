"""Model tahap 2027 (Tabel 13 kolom kanan). Terkunci sampai data UJI cukup.

  b'. GPR koreksi residu model orde satu   butuh >= gpr_min_hari_uji hari gas per sel
  a'. Regresi kuantil (LightGBM) sisa H+1  butuh >= lgbm_min_hari_uji hari timbang + menu
  d'. Regresi logistik skor risiko         butuh >= logistik_min_episode episode asam berlabel

Kunci ini sengaja: dengan 6-9 hari data satu sel per perlakuan, model ini hanya akan menghafal.
"""
from __future__ import annotations

import numpy as np
import pandas as pd


class BelumCukupData(RuntimeError):
    pass


def cek_gerbang(label: str, n: int, minimal: int, nama: str):
    if label != "uji":
        raise BelumCukupData(f"{nama}: hanya dilatih dari data uji asli (label sekarang '{label}').")
    if n < minimal:
        raise BelumCukupData(f"{nama}: butuh >= {minimal}, baru ada {n}.")


def gpr_residu(residu: pd.DataFrame, label: str, cfg: dict):
    """Latih GPR pada (hari ke-, umpan 3 hari terakhir) -> (gas - model). Kembalikan model sklearn."""
    ok = residu.dropna(subset=["gas_nml"])
    cek_gerbang(label, len(ok), cfg["lanjutan"]["gpr_min_hari_uji"], "GPR residu")
    from sklearn.gaussian_process import GaussianProcessRegressor
    from sklearn.gaussian_process.kernels import RBF, WhiteKernel
    um = residu["umpan_g"].to_numpy(float)
    x3 = np.array([um[max(0, i - 2):i + 1].sum() for i in range(len(um))])
    X = np.c_[np.arange(len(residu)), x3][ok.index]
    y = (ok["gas_nml"] - ok["model_nml"]).to_numpy(float)
    return GaussianProcessRegressor(RBF([5.0, 300.0]) + WhiteKernel(), normalize_y=True).fit(X, y)


def kuantil_sisa(riw: pd.DataFrame, label: str, cfg: dict):
    cek_gerbang(label, len(riw), cfg["lanjutan"]["lgbm_min_hari_uji"], "Regresi kuantil sisa H+1")
    try:
        import lightgbm  # noqa: F401
    except ImportError:
        raise BelumCukupData("lightgbm belum terpasang (pip install lightgbm)")
    raise NotImplementedError("Disusun setelah ada >= 30 hari data timbang + menu (2027).")


def logistik_risiko(episode_berlabel: int, label: str, cfg: dict):
    cek_gerbang(label, episode_berlabel, cfg["lanjutan"]["logistik_min_episode"], "Regresi logistik risiko")
    raise NotImplementedError("Disusun setelah ada episode asam berlabel dari Sel C dan logbook.")


def status_gerbang(label: str, n_hari_gas: int, n_hari_timbang: int, n_episode: int, cfg: dict) -> list[dict]:
    L = cfg["lanjutan"]
    out = []
    for nama, n, m in (("GPR koreksi residu gas", n_hari_gas, L["gpr_min_hari_uji"]),
                       ("Regresi kuantil sisa H+1 (LightGBM)", n_hari_timbang, L["lgbm_min_hari_uji"]),
                       ("Regresi logistik skor risiko", n_episode, L["logistik_min_episode"])):
        out.append({"model": nama, "punya": n, "butuh": m, "label": label,
                    "terbuka": label == "uji" and n >= m})
    return out
