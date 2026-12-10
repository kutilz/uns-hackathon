"""CLI AI DIGESTRA. Jalankan dari folder ai/:  python -m digestra_ai <perintah> [opsi]

  evaluasi   putar ulang seluruh log: peringatan dini AI vs alarm pH biasa, alarm palsu, gas B vs A
  kalibrasi  kalibrasi k model orde satu pada Sel A (kontrol), simpan ke <out>/model_reaktor.json
  pantau     cek status tiap sel sekarang (atau --pada); tulis kejadian + pesan saat status berubah
  harian     resep isian hari ini + prediksi sisa H+1 + rekap timbang + pesan WhatsApp (outbox)
  laporan    rekap timbang harian/bulanan 4 kategori Perban + non-pangan
  lanjutan   status gerbang model 2027 (GPR, LightGBM, logistik)

Bawaan: data CONTOH di capstone_2026-11-28/pengumpulan/Logbook Digestra (label 'contoh').
Data uji asli: --label uji --data data_digestra --logbook PATH/Logbook_SelABC.xlsx
"""
from __future__ import annotations

import argparse
import json
import sys
import time
from datetime import date, datetime, timedelta
from pathlib import Path

import pandas as pd

from . import asisten, laporan, lanjutan, peringatan, prediksi, reaktor, resep
from .data import (CONTOH_LOG, CONTOH_LOGBOOK, LOG_HEADER, ROOT, WIB, baca_harian, baca_log, baca_menu, baca_timbang,
                   baca_umpan, cek_label, muat_konfig, tulis_csv_tambah, tulis_json)

AI_DIR = Path(__file__).resolve().parents[1]


# ---------------------------------------------------------------- konteks bersama

def argumen_umum(p: argparse.ArgumentParser):
    p.add_argument("--label", choices=["contoh", "uji"], default="contoh",
                   help="contoh = data contoh/latihan; uji = log uji asli (ditolak bila membaca folder contoh)")
    p.add_argument("--data", help="folder keluaran logger (berisi log_esp32/ dan timbang/); mengisi --log dan --timbang")
    p.add_argument("--log", help="folder Sel*_YYYY-MM-DD.csv")
    p.add_argument("--logbook", help="Logbook_SelABC.xlsx atau CSV gas manual (tanggal,jam,sel,umpan_g,gas_nml)")
    p.add_argument("--timbang", help="folder Timbang_*.csv")
    p.add_argument("--menu", help="menu_rencana.csv (tanggal,porsi,karbohidrat,protein,sayur,buah)")
    p.add_argument("--out", help="folder keluaran AI (bawaan: ai/keluaran_contoh atau data_digestra/ai_out)")
    p.add_argument("--konfig", help="konfig.json lain (bawaan ai/konfig.json)")


def konteks(a) -> dict:
    if a.data:
        a.log = a.log or str(Path(a.data) / "log_esp32")
        a.timbang = a.timbang or str(Path(a.data) / "timbang")
    a.log = a.log or str(CONTOH_LOG)
    a.logbook = a.logbook or str(CONTOH_LOGBOOK)
    a.menu = a.menu or str(AI_DIR / "contoh" / "menu_rencana_contoh.csv")
    a.timbang = a.timbang or str(AI_DIR / "contoh" / "timbang")
    cek_label(a.label, a.log, a.logbook)
    out = Path(a.out or (AI_DIR / "keluaran_contoh" if a.label == "contoh" else Path("data_digestra") / "ai_out"))
    cfg = muat_konfig(a.konfig)
    log = baca_log(a.log)
    harian = baca_harian(a.logbook) if Path(a.logbook).exists() else pd.DataFrame(
        columns=["tgl", "t_baca", "sel", "umpan_g", "gas_nml", "ph"])
    umpan_lab = baca_umpan(a.logbook)
    kal = reaktor.muat_kalibrasi(out / "model_reaktor.json")
    if kal and kal.get("label") != a.label:
        print(f"! kalibrasi di {out} berlabel '{kal.get('label')}', bukan '{a.label}': diabaikan", file=sys.stderr)
        kal = None
    model = reaktor.ModelOrde1.dari_konfig(cfg, kal)
    return {"cfg": cfg, "log": log, "harian": harian, "umpan_lab": umpan_lab, "out": out, "model": model,
            "label": a.label, "kal": kal}


def waktu(s: str | None) -> datetime:
    if not s:
        return datetime.now(WIB)
    t = datetime.fromisoformat(s)
    return t if t.tzinfo else t.replace(tzinfo=WIB)


def baris_kejadian(log: pd.DataFrame, sel: str, t: datetime, ph, catatan: str) -> list:
    """Baris format LOG_HEADER untuk kejadian AI; suhu/tekanan diambil dari baris log terakhir."""
    v = log[(log["sel"] == sel) & (log["t"] <= t)]
    r = v.iloc[-1] if len(v) else None
    g = lambda k, nd: "" if r is None or pd.isna(r[k]) else f"{r[k]:.{nd}f}"
    return [t.isoformat(timespec="seconds"), sel, "" if ph is None else f"{ph:.2f}", g("suhu", 1), g("tekanan", 1),
            "", "0", catatan]


def teks_peringatan(st) -> str:
    d = st.ke_dict() if hasattr(st, "ke_dict") else st
    bag = [f"S={d['S']:.2f}"]
    if d.get("slope") is not None:
        bag.append(f"slope pH {d['slope']:+.3f}/hari")
    if d.get("defisit_pct") is not None:
        bag.append(f"gas {d['defisit_pct'] * 100:.0f}% di bawah model")
    return "PERINGATAN DINI CUSUM [AI]: risiko pengasaman (" + "; ".join(bag) + ")"


# ---------------------------------------------------------------- perintah

def cmd_kalibrasi(a):
    k = konteks(a)
    hasil = reaktor.kalibrasi_dari_data(k["cfg"], k["harian"], k["umpan_lab"], k["label"])
    reaktor.simpan_kalibrasi(k["out"] / "model_reaktor.json", hasil)
    print(f"k = {hasil['k_per_hari']} /hari (RMSE {hasil['rmse_nml']} NmL, {hasil['n_hari']} hari Sel {hasil['sel']}, "
          f"{hasil['dari_tgl']}..{hasil['sampai_tgl']})")
    if not hasil["dalam_rentang_literatur"]:
        print("! k di luar rentang literatur 0,05-0,65 /hari: periksa data gas/umpan sebelum dipakai")
    print(f"tersimpan: {k['out'] / 'model_reaktor.json'}")


def cmd_evaluasi(a):
    k = konteks(a)
    cfg, log, harian = k["cfg"], k["log"], k["harian"]
    out = k["out"] / "evaluasi"
    for f in (out / "kejadian").glob("AI_Sel*.csv"):
        f.unlink()
    kal, model = k["kal"], k["model"]
    det = peringatan.siapkan(log, harian, k["umpan_lab"], model, cfg)
    hasil = {"label": k["label"], "dibuat": datetime.now(WIB).isoformat(timespec="seconds"),
             "konfig_dibekukan": cfg.get("dibekukan"), "model": {"k_per_hari": model.k, "sumber_k": model.sumber_k,
             "y_nml_per_gvs": round(model.y_nml_per_gvs, 1), "kalibrasi": kal}, "sel": {}}
    for sel, (d, res) in det.items():
        tl = peringatan.putar_ulang(d)
        al = peringatan.alarm_ph(log, sel, cfg)
        ev = peringatan.evaluasi_sel(tl, al, cfg)
        kol = ["tgl", "umpan_g", "gas_nml", "model_nml", "harapan_nml", "z", "S", "ket"]
        ev["residu_harian"] = [] if res.empty else res[kol].round(2).astype(object).where(res[kol].notna(), None) \
            .to_dict("records")
        ev["acuan"] = (cfg["peringatan"].get("acuan") == "sel_A"
                       and sel == cfg["peringatan"].get("sel_acuan", "A"))
        hasil["sel"][sel] = ev
        if not tl.empty:
            out.mkdir(parents=True, exist_ok=True)
            tl.to_csv(out / f"linimasa_Sel{sel}.csv", index=False)
        # kejadian AI (format log ESP32) untuk dasbor: --kejadian-ai <out>/evaluasi/kejadian
        for t0 in peringatan.episode(tl.assign(g=tl["status"] == "PERINGATAN") if not tl.empty else tl, "g", cfg):
            st = d.status(t0)
            tulis_csv_tambah(out / "kejadian" / f"AI_Sel{sel}_{t0:%Y-%m-%d}.csv", LOG_HEADER,
                             baris_kejadian(log, sel, t0, st.ph, teks_peringatan(st)))
        for t0, ph in al:
            tulis_csv_tambah(out / "kejadian" / f"AI_Sel{sel}_{t0:%Y-%m-%d}.csv", LOG_HEADER,
                             baris_kejadian(log, sel, t0, ph, f"ALARM ASAM [ambang pH, tanpa AI]: pH {ph:.2f} < "
                                            f"{cfg['peringatan']['ph_alarm']}"))
    hasil["gas_B_vs_A"] = banding_gas(harian, model)
    tb, mn = baca_timbang(a.timbang), baca_menu(a.menu)
    hasil["prediksi_sisa"] = prediksi.evaluasi(prediksi.riwayat_dari_timbang(tb, mn), cfg)
    if hasil["prediksi_sisa"]:
        sint = tb["catatan"].str.contains("SINTETIS").any() or Path(a.timbang).resolve().is_relative_to(AI_DIR / "contoh")
        hasil["prediksi_sisa"]["sintetis"] = bool(sint)
    tulis_json(out / "evaluasi.json", hasil)
    md = ringkas_md(hasil, cfg)
    (out / "evaluasi.md").write_text(md, encoding="utf-8")
    print(md)
    print(f"\nberkas: {out}")


def banding_gas(harian: pd.DataFrame, model) -> dict | None:
    if harian.empty or not {"A", "B"} <= set(harian["sel"]):
        return None
    out = {}
    tgl = sorted(set(harian[harian.sel == "A"].tgl) & set(harian[harian.sel == "B"].tgl))
    for s in ("A", "B"):
        h = harian[(harian.sel == s) & harian.tgl.isin(tgl)]
        gas, um = float(h["gas_nml"].sum()), float(h["umpan_g"].sum())
        gvs = um * model.vs_frac
        out[s] = {"hari": len(h), "umpan_g": round(um), "gas_nml": round(gas),
                  "nml_per_g_umpan": round(gas / um, 2) if um else None,
                  "nml_per_g_vs": round(gas / gvs, 1) if gvs else None}
    if out["A"]["nml_per_g_vs"]:
        out["selisih_per_g_vs_pct"] = round((out["B"]["nml_per_g_vs"] / out["A"]["nml_per_g_vs"] - 1) * 100, 1)
    out["catatan"] = "Satu sel per perlakuan: indikasi awal, bukan bukti statistik (Dokumen Teknis, Tabel 10)."
    return out


def ringkas_md(h: dict, cfg: dict) -> str:
    p = cfg["peringatan"]
    L = [f"# Evaluasi AI DIGESTRA ({'DATA CONTOH, bukan hasil uji' if h['label'] != 'uji' else 'data uji'})", "",
         f"Dibuat {h['dibuat']}. Parameter peringatan dibekukan {h['konfig_dibekukan']}: S >= {p['cusum_h']} dan "
         f"slope pH {p['jendela_slope_jam']} j <= {p['slope_ambang_per_hari']}/hari.",
         f"Model gas orde satu: k = {h['model']['k_per_hari']:.4f} /hari ({h['model']['sumber_k']}), "
         f"Y = {h['model']['y_nml_per_gvs']} NmL/g VS. Gas harapan: "
         + ("gas Sel A hari yang sama x model_X/model_A (Sel A = acuan, CUSUM-nya selalu 0)."
            if p.get("acuan") == "sel_A" else "model absolut."), "",
         "## Peringatan dini vs alarm pH biasa", "",
         "| Sel | Detektor | Pertama sebelum alarm | Selang (jam) | Episode | Alarm palsu |", "|---|---|---|---|---|---|"]
    for sel, ev in h["sel"].items():
        for nama, d in ev["detektor"].items():
            if ev.get("acuan") and nama.startswith(("AI", "CUSUM")):
                L.append(f"| {sel} | {nama} | acuan gas, tidak diuji | - | - | - |")
                continue
            L.append(f"| {sel} | {nama} | {d['pertama_sebelum_alarm'] or '-'} | "
                     f"{'-' if d['selang_jam'] is None else str(d['selang_jam']).replace('.', ',')} | "
                     f"{len(d['episode'])} | {d['alarm_palsu']} |")
    L += ["", "Alarm palsu = episode peringatan yang tidak diikuti pH < %s dalam 72 jam (episode dalam %d jam setelah "
          "alarm dihitung masa pemulihan)." % (p["ph_alarm"], p["jendela_pemulihan_jam"]),
          "Gas manual dibaca sekali sehari, jadi CUSUM baru berubah saat pembacaan berikutnya masuk.", ""]
    g = h.get("gas_B_vs_A")
    if g:
        L += ["## Sel B (resep AI) vs Sel A (tanpa AI)", "", "| Sel | Hari | Umpan (g) | Gas (NmL) | NmL/g umpan | NmL/g VS |",
              "|---|---|---|---|---|---|"]
        for s in ("A", "B"):
            x = g[s]
            L.append(f"| {s} | {x['hari']} | {x['umpan_g']} | {x['gas_nml']} | {x['nml_per_g_umpan']} | {x['nml_per_g_vs']} |")
        L += ["", f"Selisih per g VS: {g.get('selisih_per_g_vs_pct')}%. {g['catatan']}", ""]
    ps = h.get("prediksi_sisa")
    L += ["## Prediksi sisa H+1", ""]
    if ps:
        L += [("**Timbang SINTETIS (ai/contoh), bukan data SPPG.** " if ps.get("sintetis") else "")
              + f"Uji maju {ps['n_hari_uji']} hari. MAE (kg):", "", "| Kategori | Rata-rata per menu | Sama dengan kemarin |",
              "|---|---|---|"] + [f"| {k} | {v['rata2_per_menu']} | {v['sama_dengan_kemarin']} |" for k, v in ps["mae_kg"].items()]
    else:
        L.append("Belum bisa dievaluasi: butuh data timbang harian + menu_rencana.csv (> 3 hari).")
    return "\n".join(L) + "\n"


def cmd_pantau(a):
    while True:
        k = konteks(a)
        pantau_sekali(k, waktu(a.pada), a.llm)
        if not a.interval:
            break
        time.sleep(a.interval)


def pantau_sekali(k: dict, t: datetime, llm: str | None):
    cfg, log, out, label = k["cfg"], k["log"], k["out"], k["label"]
    det = peringatan.siapkan(log, k["harian"], k["umpan_lab"], k["model"], cfg)
    state_p = out / "state_pantau.json"
    state = json.loads(state_p.read_text(encoding="utf-8")) if state_p.exists() else {}
    semua = {}
    for sel, (d, _) in det.items():
        st = d.status(t)
        semua[sel] = st.ke_dict()
        s0 = state.get(sel, {})
        # peringatan baru: masuk PERINGATAN dan peringatan terakhir sudah lewat jeda
        terakhir = s0.get("t_peringatan")
        jeda_ok = not terakhir or (t - datetime.fromisoformat(terakhir)) >= timedelta(hours=cfg["peringatan"]["jeda_ulang_jam"])
        if st.status == "PERINGATAN" and s0.get("status") != "PERINGATAN" and jeda_ok:
            tulis_csv_tambah(out / "kejadian" / f"AI_Sel{sel}_{t:%Y-%m-%d}.csv", LOG_HEADER,
                             baris_kejadian(log, sel, t, st.ph, teks_peringatan(st)))
            teks = asisten.pesan_peringatan(st.ke_dict(), label)
            teks, sumber = asisten.tulis_ulang_llm(teks, llm) if llm else (teks, "templat")
            asisten.ke_outbox(out, "peringatan", teks, sumber, t=t)
            s0["t_peringatan"] = t.isoformat()
            print(f"[{t:%Y-%m-%d %H:%M}] Sel {sel}: PERINGATAN DINI -> kejadian + pesan")
        # alarm pH (pembanding tanpa AI)
        al = [x for x in peringatan.alarm_ph(log[log["t"] <= t], sel, cfg)]
        aktif = bool(al) and (t - al[-1][0]) < timedelta(hours=72)
        if aktif and not s0.get("alarm"):
            tulis_csv_tambah(out / "kejadian" / f"AI_Sel{sel}_{t:%Y-%m-%d}.csv", LOG_HEADER,
                             baris_kejadian(log, sel, al[-1][0], al[-1][1],
                                            f"ALARM ASAM [ambang pH, tanpa AI]: pH {al[-1][1]:.2f}"))
            asisten.ke_outbox(out, "alarm", asisten.pesan_alarm(sel, al[-1][1], label), "templat", t=t)
            print(f"[{t:%Y-%m-%d %H:%M}] Sel {sel}: ALARM pH {al[-1][1]:.2f}")
        s0.update({"status": st.status, "alarm": aktif})
        state[sel] = s0
    tulis_json(state_p, state)
    tulis_json(out / "status_terkini.json", {"label": label, "t": t.isoformat(timespec="seconds"),
                                             "model_k": k["model"].k, "sumber_k": k["model"].sumber_k, "sel": semua})
    for sel, s in semua.items():
        sl = "-" if s["slope"] is None else f"{s['slope']:+.3f}"
        kurang = "" if s["data_lengkap"] else f"  [DATA KURANG: {s['alasan_data']}]"
        print(f"Sel {sel}: {s['status']:<10} risiko {s['risiko']:.2f}  S {s['S']:.2f}  slope {sl}  pH {s['ph']}{kurang}")


def parse_kv(s: str | None, kecil: bool = True) -> dict:
    out = {}
    for bag in (s or "").split(","):
        if "=" in bag:
            kk, vv = bag.split("=", 1)
            out[kk.strip().lower() if kecil else kk.strip().upper()] = float(vv)
    return out


def cmd_harian(a):
    k = konteks(a)
    cfg, out, label = k["cfg"], k["out"], k["label"]
    tgl = date.fromisoformat(a.tanggal) if a.tanggal else datetime.now(WIB).date()
    t = waktu(a.pada) if a.pada else datetime.combine(tgl, datetime.min.time()).replace(hour=7, minute=30, tzinfo=WIB)
    det = peringatan.siapkan(k["log"], k["harian"], k["umpan_lab"], k["model"], cfg)
    status = {sel: d.status(t).ke_dict() for sel, (d, _) in det.items()}

    stok = parse_kv(a.stok)
    sumber_stok = "--stok"
    if not stok:
        u = k["umpan_lab"]
        r = u[u["tgl"] == tgl]
        if len(r):
            stok = {kat: float(r.iloc[0][kat] or 0) * 1000 for kat in cfg["resep"]["kategori"]}
            sumber_stok = "Logbook 3_Umpan"
    if not stok:
        sys.exit(f"Tidak ada stok sisa untuk {tgl}. Isi --stok karbohidrat=1200,protein=600,sayur=500,buah=300 (gram)")
    rs = resep.susun_resep(stok, cfg, k["model"].g_per_gvs_24j(), k["model"].vs_frac, status, parse_kv(a.tetap, kecil=False))
    rs["sumber_stok"] = sumber_stok
    teks = asisten.pesan_resep(rs, tgl.strftime("%d/%m/%Y"), label)
    teks, sumber = asisten.tulis_ulang_llm(teks, a.llm) if a.llm else (teks, "templat")
    asisten.ke_outbox(out, "resep", teks, sumber, t=t)

    tb, mn = baca_timbang(a.timbang), baca_menu(a.menu)
    besok = tgl + timedelta(days=1)
    mb = mn[mn["tgl"] == besok]
    pred = None
    if len(mb):
        pred = prediksi.prediksi(prediksi.riwayat_dari_timbang(tb[tb["tgl"] <= tgl], mn), mb.iloc[0].to_dict(), cfg)
    rek = laporan.rekap_harian(tb[tb["tgl"] == tgl])
    ring = {"label": label, "tanggal": str(tgl), "dihitung_pada": t.isoformat(timespec="seconds"),
            "status": status, "resep": rs, "pesan": {"teks": teks, "sumber": sumber},
            "prediksi_besok": pred, "timbang_hari_ini": rek.astype(object).to_dict("records")}
    tulis_json(out / "harian" / f"ringkasan_{tgl}.json", ring)
    print(teks)
    if pred:
        print("\nPrediksi sisa %s (P50, kg): " % besok + ", ".join(
            f"{kk} {v['p50_kg']}" for kk, v in pred["kategori"].items() if v))
    print(f"\nringkasan: {out / 'harian' / f'ringkasan_{tgl}.json'}")


def cmd_laporan(a):
    k = konteks(a)
    tb = baca_timbang(a.timbang)
    h = laporan.rekap_harian(tb)
    b = laporan.rekap_bulanan(h)
    d = k["out"] / "laporan"
    d.mkdir(parents=True, exist_ok=True)
    h.to_csv(d / "rekap_harian.csv", index=False)
    b.to_csv(d / "rekap_bulanan.csv", index=False)
    md = laporan.teks_markdown(h, k["label"])
    (d / "rekap_harian.md").write_text(md, encoding="utf-8")
    print(md)
    print(f"berkas: {d}")


def cmd_lanjutan(a):
    k = konteks(a)
    h = k["harian"]
    n_gas = int(h.groupby("sel")["gas_nml"].count().min()) if not h.empty else 0
    n_tb = baca_timbang(a.timbang)["tgl"].nunique() if Path(a.timbang).exists() else 0
    for g in lanjutan.status_gerbang(k["label"], n_gas, n_tb, 0, k["cfg"]):
        print(f"{'TERBUKA' if g['terbuka'] else 'terkunci':<9} {g['model']:<38} {g['punya']}/{g['butuh']}  (label {g['label']})")


def main(argv=None):
    ap = argparse.ArgumentParser(prog="python -m digestra_ai", description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    for nama, fn in (("evaluasi", cmd_evaluasi), ("kalibrasi", cmd_kalibrasi), ("pantau", cmd_pantau),
                     ("harian", cmd_harian), ("laporan", cmd_laporan), ("lanjutan", cmd_lanjutan)):
        p = sub.add_parser(nama)
        argumen_umum(p)
        p.set_defaults(fn=fn)
        if nama == "pantau":
            p.add_argument("--pada", help="waktu evaluasi ISO (bawaan: sekarang)")
            p.add_argument("--interval", type=int, default=0, help="detik; 0 = sekali jalan")
            p.add_argument("--llm", help="URL llama.cpp server untuk menulis ulang pesan (opsional)")
        if nama == "harian":
            p.add_argument("--tanggal", help="YYYY-MM-DD (bawaan: hari ini)")
            p.add_argument("--pada", help="waktu status sensor ISO (bawaan: tanggal 07:30)")
            p.add_argument("--stok", help="gram per kategori, mis. karbohidrat=1200,protein=600,sayur=500,buah=300")
            p.add_argument("--tetap", help="umpan modul tetap hari ini, mis. C=450")
            p.add_argument("--llm", help="URL llama.cpp server (opsional)")
    a = ap.parse_args(argv)
    a.fn(a)


if __name__ == "__main__":
    main()
