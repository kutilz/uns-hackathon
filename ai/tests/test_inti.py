"""Tes inti AI DIGESTRA. Jalankan dari folder ai/:  python tests/test_inti.py   (atau pytest)"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from digestra_ai import asisten, peringatan, reaktor, resep  # noqa: E402
from digestra_ai.data import CONTOH_LOG, CONTOH_LOGBOOK, baca_harian, baca_log, baca_umpan, cek_label, muat_konfig  # noqa: E402

CFG = muat_konfig()
STOK = {"karbohidrat": 1160, "protein": 720, "sayur": 600, "buah": 300}
M = reaktor.ModelOrde1.dari_konfig(CFG)


def _resep(status=None, stok=STOK, tetap=None):
    return resep.susun_resep(stok, CFG, M.g_per_gvs_24j(), M.vs_frac, status, tetap)


def test_bulatkan_tidak_menaikkan_total():
    x = np.array([80.4, 47.9, 40.2, 23.7])
    b = resep.bulatkan(x, 5)
    assert b.sum() <= x.sum() and np.all(b % 5 == 0) and x.sum() - b.sum() < 5


def test_resep_b_dekat_200g_dan_tidak_lewat_olr():
    b = _resep()["modul"]["B"]
    assert b["mode"] == "isi" and 180 <= b["total_g"] <= 205
    assert b["g_vs"] <= CFG["resep"]["olr_maks_kgvs_m3_hari"] * 24 + 1e-6


def test_peringatan_menahan_umpan_b():
    b = _resep({"B": {"risiko": 1.0, "data_lengkap": True, "status": "PERINGATAN"}})["modul"]["B"]
    assert b["mode"] == "tahan" and b["total_g"] == 0


def test_waspada_hanya_menurunkan():
    normal = _resep()["modul"]["B"]["total_g"]
    w = _resep({"B": {"risiko": CFG["peringatan"]["risiko_maks_tanpa_peringatan"], "data_lengkap": True,
                      "status": "WASPADA"}})["modul"]["B"]
    assert w["mode"] == "isi" and 0 < w["total_g"] < normal


def test_data_kurang_menahan_umpan():
    b = _resep({"B": {"risiko": 0, "data_lengkap": False, "alasan_data": "pH tidak masuk"}})["modul"]["B"]
    assert b["mode"] == "tahan"


def test_batas_porsi_lauk():
    b = _resep(stok={"karbohidrat": 300, "protein": 2000, "sayur": 200, "buah": 100})["modul"]["B"]
    assert b["per_kategori_g"]["protein"] <= CFG["resep"]["porsi_maks"]["protein"] * b["total_g"] + 5


def test_tetap_c_hanya_mengubah_c():
    r0, r1 = _resep(), _resep(tetap={"C": 450})
    assert r1["modul"]["C"]["total_g"] == 450 and r1["modul"]["A"]["total_g"] == r0["modul"]["A"]["total_g"]


def test_penjaga_angka_llm():
    t = "Tangki B: isi 195 g (nasi 105 g, lauk 35 g)."
    assert asisten.angka(t) == asisten.angka("Isi Tangki B 195 g ya: nasi 105 g dan lauk 35 g.")
    assert asisten.angka(t) != asisten.angka("Isi Tangki B 200 g: nasi 105 g, lauk 35 g.")


def test_label_uji_ditolak_untuk_data_contoh():
    try:
        cek_label("uji", CONTOH_LOG)
    except SystemExit:
        return
    raise AssertionError("label uji seharusnya ditolak")


def test_model_menuju_tunak():
    g = M.gas_harian(np.full(200, 200.0))
    tunak = 200 * M.vs_frac * M.y_nml_per_gvs
    assert abs(g[-1] - tunak) / tunak < 0.01


def test_acuan_a_tidak_pernah_alarm_cusum_dan_tanpa_mengintip():
    log, h, u = baca_log(CONTOH_LOG), baca_harian(CONTOH_LOGBOOK), baca_umpan(CONTOH_LOGBOOK)
    det = peringatan.siapkan(log, h, u, M, CFG)
    assert det["A"][1]["S"].fillna(0).max() == 0
    # gas hari d baru boleh dipakai saat pembacaan hari berikutnya
    res = det["C"][1].dropna(subset=["S"])
    assert all(ta > tb for ta, tb in zip(res["t_tersedia"], res["t_baca"]))


if __name__ == "__main__":
    n = 0
    for nama, fn in list(globals().items()):
        if nama.startswith("test_"):
            fn(); n += 1
            print("ok ", nama)
    print(f"{n} tes lulus")
