"""(d) Peringatan dini pengasaman: CUSUM selisih gas (model - ukur) + kemiringan pH 48 jam.

Aturan (sheet 7_Model_dan_CUSUM Logbook, dibekukan 9 Des 2026, lihat konfig.json):
    sigma_d = maks(sigma_min; sigma_rel x model_d)
    z_d     = (model_d - gas_d) / sigma_d
    S_d     = maks(0; S_{d-1} + z_d - k)
    PERINGATAN DINI  bila S >= h  DAN  slope pH 48 j <= ambang
    WASPADA          bila salah satunya
Pembanding tanpa AI: alarm ambang pH < 6,5 (dikonfirmasi N baris berturut-turut).

Gas diukur manual sekali sehari, jadi nilai S hanya berubah saat pembacaan gas berikutnya masuk
(t_tersedia). Kemiringan pH dihitung ulang tiap baris log 5 menit.
"""
from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timedelta

import numpy as np
import pandas as pd

from .reaktor import ModelOrde1, deret_sel

STATUS_URUT = {"AMAN": 0, "WASPADA": 1, "PERINGATAN": 2}


def tabel_residu(deret: pd.DataFrame, model: ModelOrde1, cfg: dict,
                 acuan: pd.DataFrame | None = None, det_acuan: "DetektorSel | None" = None) -> pd.DataFrame:
    """Residu harian satu sel.

    acuan = tabel residu sel acuan (Sel A) bila konfig peringatan.acuan == "sel_A":
        harapan_X(d) = gas_A(d) x model_X(d) / model_A(d)
    Hari tanpa gas acuan, atau saat pH Sel A sendiri turun (slope <= ambang), dilewati: S tidak berubah.
    """
    p = cfg["peringatan"]
    d = deret.copy()
    if d.empty:
        return d.assign(model_nml=[], harapan_nml=[], defisit=[], sigma=[], z=[], S=[], ket=[])
    d["model_nml"] = model.gas_harian(d["umpan_g"].to_numpy(float), d["vs_frac"].to_numpy(float))
    pakai_acuan = p.get("acuan") == "sel_A" and acuan is not None
    ref = acuan.set_index("tgl") if pakai_acuan and not acuan.empty else None
    harapan, tersedia, ket = [], [], []
    for tgl, mdl, t_x in zip(d["tgl"], d["model_nml"], d["t_tersedia"]):
        if not pakai_acuan:
            harapan.append(mdl); tersedia.append(t_x); ket.append("")
            continue
        if ref is None or tgl not in ref.index or pd.isna(ref.at[tgl, "gas_nml"]) or ref.at[tgl, "model_nml"] <= 0:
            harapan.append(np.nan); tersedia.append(t_x); ket.append("acuan A tidak ada")
            continue
        t_a = ref.at[tgl, "t_tersedia"]
        t_ok = max(t_x, t_a) if t_x is not None and t_a is not None else (t_x or t_a)
        if det_acuan is not None and t_ok is not None:
            sl, _ = det_acuan.slope(t_ok.timestamp())
            if sl is not None and sl <= p["slope_ambang_per_hari"]:
                harapan.append(np.nan); tersedia.append(t_ok); ket.append("acuan A sedang turun pH")
                continue
        harapan.append(ref.at[tgl, "gas_nml"] * mdl / ref.at[tgl, "model_nml"]); tersedia.append(t_ok); ket.append("")
    d["harapan_nml"], d["t_tersedia"], d["ket"] = harapan, tersedia, ket
    S, out_S, out_z, out_sig = 0.0, [], [], []
    for h, gas in zip(d["harapan_nml"], d["gas_nml"]):
        if h is None or pd.isna(h) or gas is None or pd.isna(gas):
            out_S.append(np.nan); out_z.append(np.nan); out_sig.append(np.nan)
            continue
        sig = max(p["sigma_min_nml"], p["sigma_rel"] * h)
        z = (h - gas) / sig
        S = max(0.0, S + z - p["cusum_k"])
        out_S.append(S); out_z.append(z); out_sig.append(sig)
    d["defisit"] = d["harapan_nml"] - d["gas_nml"]
    d["sigma"], d["z"], d["S"] = out_sig, out_z, out_S
    return d


@dataclass
class Status:
    sel: str
    t: datetime
    status: str
    risiko: float
    S: float
    slope: float | None
    ph: float | None
    defisit_pct: float | None
    data_lengkap: bool
    alasan_data: str
    cusum_lewat: bool
    slope_lewat: bool

    def ke_dict(self):
        d = self.__dict__.copy()
        d["t"] = self.t.isoformat(timespec="seconds")
        return d


class DetektorSel:
    """Status satu sel pada waktu sembarang t, hanya memakai data yang sudah ada pada t."""

    def __init__(self, sel: str, log: pd.DataFrame, residu: pd.DataFrame, cfg: dict):
        self.sel, self.p = sel, cfg["peringatan"]
        v = log[(log["sel"] == sel) & log["valid"]].sort_values("t")
        self.t = v["t"].to_list()
        self.ts = np.array([x.timestamp() for x in self.t], dtype=float)
        x = (self.ts - (self.ts[0] if len(self.ts) else 0)) / 86400.0
        y = v["ph"].to_numpy(float)
        self.ph = y
        # jumlah prefix untuk regresi jendela geser
        self.cx, self.cy = np.concatenate([[0], np.cumsum(x)]), np.concatenate([[0], np.cumsum(y)])
        self.cxx, self.cxy = np.concatenate([[0], np.cumsum(x * x)]), np.concatenate([[0], np.cumsum(x * y)])
        r = residu[residu["S"].notna()].sort_values("t_tersedia") if not residu.empty else residu
        self.r_t = np.array([t.timestamp() for t in r["t_tersedia"]]) if len(r) else np.array([])
        self.r = r.reset_index(drop=True)
        # awal operasi sel: baris harian pertama, atau baris log pertama bila belum ada logbook
        self._mulai = residu["t_baca"].iloc[0] if not residu.empty else (self.t[0] if self.t else None)

    def slope(self, ts: float) -> tuple[float | None, int]:
        w = self.p["jendela_slope_jam"] * 3600
        i1 = int(np.searchsorted(self.ts, ts, side="right"))
        i0 = int(np.searchsorted(self.ts, ts - w, side="right"))
        n = i1 - i0
        harap = w / 300.0  # log 5 menit
        if n < max(10, self.p["min_cakupan_slope"] * harap):
            return None, n
        sx, sy = self.cx[i1] - self.cx[i0], self.cy[i1] - self.cy[i0]
        sxx, sxy = self.cxx[i1] - self.cxx[i0], self.cxy[i1] - self.cxy[i0]
        den = n * sxx - sx * sx
        if den <= 0:
            return None, n
        return float((n * sxy - sx * sy) / den), n  # pH per hari

    def status(self, t: datetime) -> Status:
        p, ts = self.p, t.timestamp()
        i = int(np.searchsorted(self.r_t, ts, side="right")) - 1 if len(self.r_t) else -1
        S = float(self.r["S"].iloc[i]) if i >= 0 else 0.0
        defisit = None
        if i >= 0 and self.r["harapan_nml"].iloc[i] > 0:
            defisit = float(self.r["defisit"].iloc[i] / self.r["harapan_nml"].iloc[i])
        sl, _ = self.slope(ts)
        j = int(np.searchsorted(self.ts, ts, side="right")) - 1
        ph = float(self.ph[j]) if j >= 0 else None

        # kelengkapan data: pH segar dan gas tidak basi (kecuali 2 hari pertama, gas memang belum ada)
        alasan = []
        if j < 0 or ts - self.ts[j] > p["data_basi_menit"] * 60:
            alasan.append("pH tidak masuk > %d menit" % p["data_basi_menit"])
        awal = self._mulai is not None and (t - self._mulai) < timedelta(hours=48)
        if not awal and (i < 0 or ts - self.r_t[i] > p["gas_basi_jam"] * 3600):
            alasan.append("data gas manual > %d jam" % p["gas_basi_jam"])

        c_lewat = S >= p["cusum_h"]
        s_lewat = sl is not None and sl <= p["slope_ambang_per_hari"]
        st = "PERINGATAN" if (c_lewat and s_lewat) else ("WASPADA" if (c_lewat or s_lewat) else "AMAN")
        r_s = max(0.0, (sl or 0.0) / p["slope_ambang_per_hari"]) if sl is not None and sl < 0 else 0.0
        # satu sinyal (WASPADA) hanya menurunkan takaran; risiko 1 (tahan umpan) hanya saat PERINGATAN
        risiko = 1.0 if st == "PERINGATAN" else p["risiko_maks_tanpa_peringatan"] * min(1.0, max(S / p["cusum_h"], r_s))
        return Status(self.sel, t, st, round(risiko, 3), round(S, 3), None if sl is None else round(sl, 4), ph,
                      None if defisit is None else round(defisit, 3), not alasan, "; ".join(alasan), c_lewat, s_lewat)


def siapkan(log: pd.DataFrame, harian: pd.DataFrame, umpan_lab: pd.DataFrame, model: ModelOrde1, cfg: dict):
    """Kembalikan {sel: (DetektorSel, tabel_residu)}. Sel acuan (A) disiapkan lebih dulu."""
    sels = sorted(set(log["sel"]) | set(harian["sel"] if not harian.empty else []))
    a = cfg["peringatan"].get("sel_acuan", "A")
    urut = ([a] if a in sels else []) + [s for s in sels if s != a]
    out, res_a, det_a = {}, None, None
    for sel in urut:
        if harian.empty:
            res = pd.DataFrame()
        else:
            deret = deret_sel(harian, sel, umpan_lab)
            res = tabel_residu(deret, model, cfg, res_a if sel != a else deret.assign(
                model_nml=model.gas_harian(deret["umpan_g"].to_numpy(float), deret["vs_frac"].to_numpy(float))),
                det_a if sel != a else None)
        det = DetektorSel(sel, log, res, cfg)
        if sel == a:
            res_a, det_a = res, det
        out[sel] = (det, res)
    return dict(sorted(out.items()))


# ---------------------------------------------------------------- putar ulang & evaluasi

def putar_ulang(det: DetektorSel) -> pd.DataFrame:
    """Status di setiap baris log valid (grid 5 menit)."""
    rows = [det.status(t).ke_dict() for t in det.t]
    df = pd.DataFrame(rows)
    if not df.empty:
        df["t"] = pd.to_datetime(df["t"])
    return df


def alarm_ph(log: pd.DataFrame, sel: str, cfg: dict) -> list[tuple[datetime, float]]:
    """Pembanding tanpa AI: pH < ambang selama N baris valid berturut-turut. Re-arm setelah pH pulih."""
    p = cfg["peringatan"]
    v = log[(log["sel"] == sel) & log["valid"]].sort_values("t")
    out, run, aktif = [], 0, False
    for t, ph in zip(v["t"], v["ph"]):
        if ph < p["ph_alarm"]:
            run += 1
            if run >= p["ph_alarm_konfirmasi_baris"] and not aktif:
                out.append((t, ph)); aktif = True
        else:
            run = 0
            if ph >= p["ph_alarm"] + 0.1:
                aktif = False
    return out


def episode(tl: pd.DataFrame, kolom: str, cfg: dict) -> list[datetime]:
    """Waktu mulai tiap episode `kolom` bernilai True; episode baru setelah False >= jeda_ulang_jam."""
    if tl.empty:
        return []
    jeda = timedelta(hours=cfg["peringatan"]["jeda_ulang_jam"])
    out, aktif, t_off = [], False, None
    for t, v in zip(tl["t"], tl[kolom]):
        t = t.to_pydatetime()
        if v:
            if not aktif:
                out.append(t); aktif = True
            t_off = None
        elif aktif:
            t_off = t_off or t
            if t - t_off >= jeda:
                aktif = False
    return out


def evaluasi_sel(tl: pd.DataFrame, alarm: list, cfg: dict) -> dict:
    """Bandingkan 3 detektor dengan alarm pH biasa (selang peringatan & alarm palsu)."""
    tl = tl.copy()
    if not tl.empty:
        tl["gabungan"] = tl["status"] == "PERINGATAN"
    t_alarm = alarm[0][0] if alarm else None
    hasil = {"alarm_ph_pertama": t_alarm.isoformat() if t_alarm else None, "detektor": {}}
    for nama, kol in (("AI: CUSUM + slope pH", "gabungan"), ("CUSUM gas saja", "cusum_lewat"),
                      ("Slope pH saja", "slope_lewat")):
        ep = episode(tl, kol, cfg) if not tl.empty else []
        sebelum = [e for e in ep if t_alarm is None or e < t_alarm]
        lead = (t_alarm - sebelum[0]).total_seconds() / 3600 if (t_alarm and sebelum) else None
        # palsu: episode yang tidak diikuti alarm pH dalam 72 jam
        pulih = timedelta(hours=cfg["peringatan"]["jendela_pemulihan_jam"])
        palsu = [e for e in ep if not any(timedelta(0) <= a[0] - e <= timedelta(hours=72) for a in alarm)
                 and not any(timedelta(0) <= e - a[0] <= pulih for a in alarm)]
        hasil["detektor"][nama] = {
            "episode": [e.isoformat() for e in ep],
            "pertama_sebelum_alarm": sebelum[0].isoformat() if sebelum else None,
            "selang_jam": None if lead is None else round(lead, 1),
            "alarm_palsu": len(palsu),
        }
    hasil["detektor"]["Alarm pH < %s (tanpa AI)" % cfg["peringatan"]["ph_alarm"]] = {
        "episode": [a[0].isoformat() for a in alarm], "pertama_sebelum_alarm": None,
        "selang_jam": 0.0 if alarm else None, "alarm_palsu": 0}
    return hasil
