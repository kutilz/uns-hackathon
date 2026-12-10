"""(g) Asisten bahasa: pesan WhatsApp untuk pengelola.

Pesan disusun dari templat dengan angka hasil langkah (c) resep dan (d) peringatan. LLM lokal
(Gemma 3 1B lewat llama.cpp server, opsional) hanya boleh menulis ulang kalimatnya: kalau angka di
teks LLM tidak persis sama dengan angka di templat, teks LLM dibuang dan templat yang dipakai.

Pesan hanya ditulis ke outbox (berkas). Pengiriman WhatsApp sungguhan belum dibuat.
"""
from __future__ import annotations

import json
import re
import urllib.request
from collections import Counter
from datetime import datetime
from pathlib import Path

from .data import WIB

NAMA_KAT = {"karbohidrat": "nasi", "protein": "lauk", "sayur": "sayur", "buah": "buah"}
NAMA_TANGKI = {"A": "Tangki A", "B": "Tangki B", "C": "Tangki C"}


def f(x, nd=0):
    if x is None:
        return "-"
    s = f"{x:,.{nd}f}".replace(",", "_").replace(".", ",").replace("_", ".")
    return s


def pesan_resep(resep: dict, tgl: str, label: str) -> str:
    bar = [f"DIGESTRA, isian {tgl}"]
    for nama, m in resep["modul"].items():
        t = NAMA_TANGKI.get(nama, nama)
        if m["mode"] == "tahan":
            bar.append(f"{t}: TAHAN, jangan diisi hari ini. Alasan: {m['keterangan']}.")
            continue
        isi = ", ".join(f"{NAMA_KAT.get(k, k)} {f(v)} g" for k, v in m["per_kategori_g"].items() if v > 0)
        bar.append(f"{t}: isi {f(m['total_g'])} g ({isi}).")
    kom = sum(resep["komposter_g"].values())
    if kom > 0:
        bar.append(f"Sisa {f(kom)} g ke komposter.")
    if label != "uji":
        bar.append("(contoh, bukan data uji)")
    return "\n".join(bar)


def pesan_peringatan(st: dict, label: str) -> str:
    t = NAMA_TANGKI.get(st["sel"], st["sel"])
    bagian = []
    if st.get("slope") is not None:
        bagian.append(f"pH turun {f(abs(st['slope']), 2)} per hari (sekarang {f(st['ph'], 2)})")
    if st.get("defisit_pct") is not None and st["defisit_pct"] > 0:
        bagian.append(f"gas {f(st['defisit_pct'] * 100)}% di bawah perkiraan")
    teks = (f"PERINGATAN DINI {t}: isi tangki mulai asam. " + "; ".join(bagian) +
            ". Saran: tahan isian dulu, cek bau dan buih, kabari tim.")
    return teks + ("" if label == "uji" else " (contoh, bukan data uji)")


def pesan_alarm(sel: str, ph: float, label: str) -> str:
    t = NAMA_TANGKI.get(sel, sel)
    return (f"ALARM {t}: pH {f(ph, 2)}, sudah di bawah 6,5. Hentikan isian dan hubungi tim."
            + ("" if label == "uji" else " (contoh, bukan data uji)"))


# ---------------------------------------------------------------- LLM opsional + penjaga angka

_ANGKA = re.compile(r"\d+(?:[.,]\d+)*")


def angka(teks: str) -> Counter:
    return Counter(a.rstrip(".,") for a in _ANGKA.findall(teks))


def tulis_ulang_llm(templat: str, url: str, timeout: float = 60.0) -> tuple[str, str]:
    """Kembalikan (teks, sumber). sumber = 'llm' bila lolos penjaga angka, selain itu 'templat'."""
    body = {"messages": [
        {"role": "system", "content": "Tulis ulang pesan untuk pengelola tangki biogas dalam bahasa Indonesia "
                                      "sehari-hari yang ramah dan singkat. JANGAN mengubah, menambah, atau "
                                      "menghapus angka apa pun. Jangan menambah saran baru."},
        {"role": "user", "content": templat}], "temperature": 0.2, "max_tokens": 300}
    try:
        req = urllib.request.Request(url.rstrip("/") + "/v1/chat/completions", data=json.dumps(body).encode(),
                                     headers={"Content-Type": "application/json"})
        with urllib.request.urlopen(req, timeout=timeout) as r:
            teks = json.loads(r.read())["choices"][0]["message"]["content"].strip()
    except Exception as e:  # LLM mati / lambat: pakai templat
        return templat, f"templat (LLM gagal: {type(e).__name__})"
    if angka(teks) != angka(templat):
        return templat, "templat (angka LLM tidak cocok, dibuang)"
    return teks, "llm"


def ke_outbox(out_dir: Path, jenis: str, teks: str, sumber: str, ke: str = "pengelola", t: datetime | None = None):
    t = t or datetime.now(WIB)
    p = out_dir / "pesan" / f"outbox_{t:%Y-%m-%d}.jsonl"
    p.parent.mkdir(parents=True, exist_ok=True)
    with p.open("a", encoding="utf-8") as fh:
        fh.write(json.dumps({"t": t.isoformat(timespec="seconds"), "ke": ke, "jenis": jenis, "teks": teks,
                             "sumber": sumber, "terkirim": False}, ensure_ascii=False) + "\n")
    return p
