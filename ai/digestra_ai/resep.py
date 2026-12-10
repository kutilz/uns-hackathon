"""(c) Resep umpan: linear programming (SciPy, solver HiGHS).

Untuk modul i yang mengikuti resep dan kategori c:
    maks  sum_i sum_c  yhat_i * vs * x_ic   -  eps * sum |x_ic - p_c * T_i|
    s.t.  sum_i x_ic + x_komposter,c = W_c            (stok tiap kategori habis terbagi)
          sum_c vs * x_ic <= OLR_maks * V_i * (1 - derate * r_i)
          x_i,protein <= porsi_maks * T_i             (lauk berminyak/berkuah dibatasi)
          x_ic = 0 bila r_i >= risiko_tahan atau data sensor modul tidak lengkap (tahan umpan)
p_c = porsi kategori pada stok hari itu; suku eps menjaga komposisi mendekati stok bila hasil
gas antar kategori sama (parameter per kategori belum ada dari lab).

Modul "tetap" (Sel A kontrol, Sel C protokol beban) diambil lebih dulu dengan komposisi sama dengan
stok, lalu sisanya dibagi LP. Modul jaringan 2027 (Tote, Drum) cukup ditambah di konfig.
"""
from __future__ import annotations

import numpy as np
from scipy.optimize import linprog

from .data import KATEGORI


def susun_resep(stok_g: dict, cfg: dict, yhat_nml_per_gvs: float, vs_frac: float,
                status: dict | None = None, tetap_g: dict | None = None) -> dict:
    """stok_g: {kategori: gram tersedia}. status: {modul: Status-dict (risiko, data_lengkap)}.
    tetap_g: override umpan modul mode 'tetap' (mis. {'C': 450})."""
    rc = cfg["resep"]
    status = status or {}
    tetap_g = tetap_g or {}
    kat = [k for k in rc.get("kategori", KATEGORI)]
    W = np.array([max(0.0, float(stok_g.get(k, 0) or 0)) for k in kat])
    total0 = W.sum()
    hasil = {"stok_g": dict(zip(kat, W.round(0).tolist())), "modul": {}, "komposter_g": {}, "catatan": []}
    if total0 <= 0:
        hasil["catatan"].append("stok sisa kosong: semua modul tahan umpan")
    p = W / total0 if total0 > 0 else np.full(len(kat), 1 / len(kat))

    # 1) modul tetap: ambil proporsional
    for m in cfg["modul"]:
        if m["mode"] != "tetap":
            continue
        mau = float(tetap_g.get(m["nama"], m.get("umpan_g", 0)))
        ambil = np.minimum(W, p * min(mau, W.sum()))
        W = W - ambil
        hasil["modul"][m["nama"]] = _ringkas(m, dict(zip(kat, ambil)), vs_frac, yhat_nml_per_gvs, "tetap",
                                             f"{m.get('peran', 'tetap')}: {mau:.0f} g/hari sesuai protokol", None)
        if ambil.sum() + 1e-6 < mau:
            hasil["catatan"].append(f"stok kurang untuk modul {m['nama']} ({ambil.sum():.0f} dari {mau:.0f} g)")

    # 2) modul resep: LP
    res_mod = [m for m in cfg["modul"] if m["mode"] == "resep"]
    nM, nC = len(res_mod), len(kat)
    if nM:
        caps, tahan = [], []
        for m in res_mod:
            st = status.get(m["nama"], {})
            r = float(st.get("risiko", 0.0) or 0.0)
            lengkap = bool(st.get("data_lengkap", True))
            cap = rc["olr_maks_kgvs_m3_hari"] * m["v_kerja_l"] * (1 - rc["derate_risiko"] * min(r, 1.0))  # g VS
            alasan = None
            if not lengkap:
                alasan = "data sensor tidak lengkap (" + (st.get("alasan_data") or "?") + ")"
            elif r >= rc["risiko_tahan"]:
                alasan = "risiko pengasaman tinggi (status %s)" % st.get("status", "?")
            caps.append(0.0 if alasan else cap)
            tahan.append(alasan)

        # variabel: x (nM*nC) | komposter (nC) | d (nM*nC)
        nx, nk = nM * nC, nC
        N = nx + nk + nx
        gain = yhat_nml_per_gvs * vs_frac
        eps = 0.01 * gain
        c = np.zeros(N)
        c[:nx] = -gain
        c[nx + nk:] = eps
        A_eq, b_eq = [], []
        for j in range(nC):
            row = np.zeros(N)
            row[[i * nC + j for i in range(nM)]] = 1
            row[nx + j] = 1
            A_eq.append(row); b_eq.append(W[j])
        A_ub, b_ub = [], []
        pk = {k: v for k, v in rc.get("porsi_maks", {}).items() if k in kat}
        for i in range(nM):
            row = np.zeros(N); row[i * nC:(i + 1) * nC] = vs_frac
            A_ub.append(row); b_ub.append(caps[i])
            for k, frac in pk.items():
                j = kat.index(k)
                row = np.zeros(N); row[i * nC:(i + 1) * nC] = -frac; row[i * nC + j] += 1
                A_ub.append(row); b_ub.append(0.0)
            for j in range(nC):  # d_ij >= |x_ij - p_j T_i|
                for sgn in (1, -1):
                    row = np.zeros(N)
                    row[i * nC:(i + 1) * nC] = -sgn * p[j]
                    row[i * nC + j] += sgn
                    row[nx + nk + i * nC + j] = -1
                    A_ub.append(row); b_ub.append(0.0)
        bounds = [(0, 0 if caps[i] == 0 else None) for i in range(nM) for _ in range(nC)] + [(0, None)] * (nk + nx)
        sol = linprog(c, A_ub=np.array(A_ub), b_ub=b_ub, A_eq=np.array(A_eq), b_eq=b_eq, bounds=bounds, method="highs")
        if not sol.success:
            hasil["catatan"].append("LP gagal (%s): semua modul resep tahan umpan" % sol.message)
            x = np.zeros(nx)
        else:
            x = sol.x[:nx]
        step = rc["pembulatan_g"]
        for i, m in enumerate(res_mod):
            xi = bulatkan(x[i * nC:(i + 1) * nC], step)
            W = W - xi
            ket = tahan[i] or ("batas OLR %.1f g VS%s" % (caps[i], " (diturunkan karena risiko)" if
                                                           status.get(m["nama"], {}).get("risiko", 0) else ""))
            hasil["modul"][m["nama"]] = _ringkas(m, dict(zip(kat, xi)), vs_frac, yhat_nml_per_gvs,
                                                 "tahan" if tahan[i] else "isi", ket, caps[i])
    hasil["komposter_g"] = dict(zip(kat, np.maximum(W, 0).round(0).tolist()))
    hasil["modul"] = dict(sorted(hasil["modul"].items()))
    return hasil


def bulatkan(x: np.ndarray, step: float) -> np.ndarray:
    """Bulatkan ke kelipatan `step` tanpa menaikkan total (tetap di bawah batas OLR): total dibulatkan ke
    bawah, sisa kelipatan dibagi ke kategori dengan pecahan terbesar."""
    x = np.maximum(np.asarray(x, float), 0)
    total = np.floor(x.sum() / step + 1e-9) * step
    dasar = np.floor(x / step + 1e-9) * step
    kurang = int(round((total - dasar.sum()) / step))
    for j in np.argsort(-(x - dasar))[:max(kurang, 0)]:
        dasar[j] += step
    return dasar


def _ringkas(m, per_kat: dict, vs_frac, yhat, mode, ket, cap):
    tot = float(sum(per_kat.values()))
    return {"peran": m.get("peran", ""), "mode": mode, "per_kategori_g": {k: round(float(v)) for k, v in per_kat.items()},
            "total_g": round(tot), "g_vs": round(tot * vs_frac, 1), "batas_g_vs": None if cap is None else round(cap, 1),
            "prediksi_gas_24j_nml": round(tot * vs_frac * yhat), "keterangan": ket}
