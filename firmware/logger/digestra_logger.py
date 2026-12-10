#!/usr/bin/env python3
"""Logger DIGESTRA: data ESP32 -> CSV format logbook.

Sumber data (pilih satu atau lebih):
  --mqtt HOST            berlangganan digestra/# di broker Mosquitto (Raspberry Pi)
  --serial PORT          baca langsung dari ESP32 lewat USB (boleh diulang: --serial COM3 --serial COM5)
  --replay FILE          baca baris '@topik json' dari file (untuk uji)

Keluaran (folder --out, bawaan ./data_digestra):
  log_esp32/SelA_2026-12-09.csv     baris 5 menit, header sama dengan logbook:
                                    timestamp,sel,ph,suhu_c,tekanan_hpa,pemanas_on,pengaduk_on,catatan
  live/SelA_live_2026-12-09.csv     semua data live (tiap ~10 s) untuk grafik/CUSUM
  timbang/Timbang_2026-12-09.csv    satu baris per penimbangan

Kolom pemanas_on sengaja kosong: pemanas memakai termostat bawaannya sendiri dan tidak diukur.
Jangan arahkan --out ke folder pengumpulan Logbook sebelum datanya diperiksa.
"""
from __future__ import annotations

import argparse
import csv
import json
import queue
import sys
import threading
import time
from datetime import datetime, timedelta, timezone
from pathlib import Path

WIB = timezone(timedelta(hours=7))
LOG_HEADER = ["timestamp", "sel", "ph", "suhu_c", "tekanan_hpa", "pemanas_on", "pengaduk_on", "catatan"]
LIVE_HEADER = ["timestamp", "sel", "ph", "ph_mv", "suhu_c", "tekanan_hpa", "pengaduk_on", "ph_kal", "catatan", "rssi"]
TIMBANG_HEADER = ["timestamp", "boot", "seq", "kategori", "netto_kg", "ember_kg", "bruto_kg", "terkalibrasi", "catatan"]


def iso(dt: datetime) -> str:
    return dt.astimezone(WIB).replace(microsecond=0).isoformat()


def num(v, nd):
    if v is None or v == "":
        return ""
    try:
        return f"{float(v):.{nd}f}"
    except (TypeError, ValueError):
        return ""


class Writer:
    def __init__(self, out: Path, quiet_live: bool):
        self.out = out
        self.quiet_live = quiet_live
        self.seen_log: set[tuple] = set()
        self.seen_timbang: set[tuple] = set()
        self.lock = threading.Lock()
        for f in (out / "timbang").glob("Timbang_*.csv"):
            with f.open(newline="", encoding="utf-8") as fh:
                for r in csv.DictReader(fh):
                    if r.get("seq", "").isdigit():
                        self.seen_timbang.add((r.get("boot", ""), int(r["seq"])))

    def _append(self, path: Path, header: list[str], row: list):
        path.parent.mkdir(parents=True, exist_ok=True)
        new = not path.exists()
        with path.open("a", newline="", encoding="utf-8") as fh:
            w = csv.writer(fh)
            if new:
                w.writerow(header)
            w.writerow(row)

    @staticmethod
    def _when(d: dict, recv: datetime) -> tuple[datetime, str]:
        """Cap waktu: pakai jam ESP32 (NTP/RTC) kalau ada, kalau tidak waktu terima - age_s."""
        ts = d.get("ts") or ""
        if ts:
            try:
                return datetime.fromisoformat(ts), ""
            except ValueError:
                pass
        age = d.get("age_s")
        if isinstance(age, (int, float)) and age >= 0:
            return recv - timedelta(seconds=age), ""
        return recv, "waktu = saat diterima logger"

    def handle(self, topic: str, payload: str, recv: datetime | None = None):
        recv = recv or datetime.now(WIB)
        parts = topic.split("/")
        if len(parts) < 3 or parts[0] != "digestra":
            return
        if parts[-1] == "status":
            print(f"[{iso(recv)}] {'/'.join(parts[1:-1])}: {payload}")
            return
        try:
            d = json.loads(payload)
        except json.JSONDecodeError:
            print(f"! JSON rusak di {topic}: {payload[:80]}", file=sys.stderr)
            return
        with self.lock:
            if parts[1] == "sel" and len(parts) == 4:
                sel = parts[2]
                if parts[3] == "log":
                    self._sel_log(sel, d, recv)
                elif parts[3] == "live":
                    self._sel_live(sel, d, recv)
            elif parts[1] == "timbang" and parts[2] == "rekaman":
                self._timbang(d, recv)

    def _sel_log(self, sel, d, recv):
        key = (sel, d.get("boot"), d.get("seq"))
        if key in self.seen_log:
            return
        self.seen_log.add(key)
        when, extra = self._when(d, recv)
        note = "; ".join(x for x in (d.get("catatan") or "", extra) if x)
        row = [iso(when), sel, num(d.get("ph"), 2), num(d.get("suhu_c"), 1), num(d.get("tekanan_hpa"), 1),
               "", d.get("pengaduk_on", ""), note]
        self._append(self.out / "log_esp32" / f"Sel{sel}_{when.astimezone(WIB):%Y-%m-%d}.csv", LOG_HEADER, row)
        print(f"[{row[0]}] Sel {sel}: pH {row[2] or '-'}  suhu {row[3] or '-'} C  "
              f"tekanan {row[4] or '-'} hPa  aduk {row[6]}  {note}")

    def _sel_live(self, sel, d, recv):
        row = [iso(recv), sel, num(d.get("ph"), 2), num(d.get("ph_mv"), 1), num(d.get("suhu_c"), 2),
               num(d.get("tekanan_hpa"), 2), d.get("pengaduk_on", ""), d.get("ph_kal", ""),
               d.get("catatan", ""), d.get("rssi", "")]
        self._append(self.out / "live" / f"Sel{sel}_live_{recv:%Y-%m-%d}.csv", LIVE_HEADER, row)
        if not self.quiet_live:
            print(f"  live Sel {sel}: pH {row[2] or '-'}  {row[4] or '-'} C  {row[5] or '-'} hPa")

    def _timbang(self, d, recv):
        # (boot, seq): boot ikut tersimpan per baris di flash, jadi kiriman ulang tetap terbuang,
        # sedangkan ESP32 pengganti / flash dihapus (seq mulai lagi dari 1) tidak ikut terbuang
        seq = d.get("seq")
        key = (d.get("boot", ""), seq)
        if not isinstance(seq, int) or key in self.seen_timbang:
            return
        self.seen_timbang.add(key)
        when, extra = self._when(d, recv)
        notes = [extra] if extra else []
        if not d.get("kal"):
            notes.append("timbangan belum dikalibrasi")
        g = lambda k: num((d.get(k) or 0) / 1000, 3)
        row = [iso(when), d.get("boot", ""), seq, d.get("kategori", ""), g("netto_g"), g("ember_g"), g("bruto_g"),
               d.get("kal", ""), "; ".join(notes)]
        self._append(self.out / "timbang" / f"Timbang_{when.astimezone(WIB):%Y-%m-%d}.csv", TIMBANG_HEADER, row)
        print(f"[{row[0]}] TIMBANG #{seq} {row[3]}: {row[4]} kg  {row[8]}")


def parse_line(line: str):
    line = line.strip()
    if not line.startswith("@") or " " not in line:
        return None
    topic, payload = line[1:].split(" ", 1)
    return topic, payload


def run_serial(port: str, baud: int, q: queue.Queue, echo: bool):
    import serial  # pyserial

    while True:
        try:
            s = serial.Serial(baudrate=baud, timeout=1)
            s.port = port
            s.dtr = False  # jangan me-reset ESP32 saat port dibuka (uji sel sedang berjalan)
            s.rts = False
            s.open()
            with s:
                print(f"# serial {port} terbuka")
                while True:
                    raw = s.readline()
                    if not raw:
                        continue
                    line = raw.decode("utf-8", "replace").rstrip()
                    if echo and line.startswith("#"):
                        print(f"{port} {line}")
                    p = parse_line(line)
                    if p:
                        q.put(p)
        except Exception as e:  # port dicabut, dsb.
            print(f"! serial {port}: {e}; coba lagi 5 s", file=sys.stderr)
            time.sleep(5)


def run_mqtt(host: str, port: int, q: queue.Queue):
    import paho.mqtt.client as mqtt

    def on_connect(c, userdata, flags, rc, *args):
        print(f"# MQTT tersambung ke {host}:{port} (rc={rc})")
        c.subscribe("digestra/#", qos=0)

    def on_message(c, userdata, msg):
        q.put((msg.topic, msg.payload.decode("utf-8", "replace")))

    try:  # paho-mqtt 2.x
        c = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2, client_id="digestra-logger")
    except AttributeError:  # paho-mqtt 1.x
        c = mqtt.Client(client_id="digestra-logger")
    c.on_connect = on_connect
    c.on_message = on_message
    c.reconnect_delay_set(1, 30)
    c.connect_async(host, port, keepalive=30)
    c.loop_start()


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--mqtt", metavar="HOST")
    ap.add_argument("--port", type=int, default=1883)
    ap.add_argument("--serial", action="append", default=[], metavar="PORT")
    ap.add_argument("--baud", type=int, default=115200)
    ap.add_argument("--replay", metavar="FILE")
    ap.add_argument("--out", default="data_digestra")
    ap.add_argument("--quiet-live", action="store_true", help="jangan cetak data live ke layar")
    ap.add_argument("--echo", action="store_true", help="cetak juga pesan '#' dari ESP32 (mode serial)")
    a = ap.parse_args()

    if not (a.mqtt or a.serial or a.replay):
        ap.error("pilih --mqtt HOST, --serial PORT, atau --replay FILE")
    if datetime.now().year < 2026:
        print("!!! Jam komputer ini belum benar (tahun < 2026). Raspberry Pi tanpa internet tidak punya RTC:"
              "\n!!! setel dulu: sudo date -s '2026-12-11 08:00:00'  lalu jalankan ulang logger.", file=sys.stderr)

    out = Path(a.out)
    w = Writer(out, a.quiet_live)
    print(f"# keluaran: {out.resolve()}")

    if a.replay:
        with open(a.replay, encoding="utf-8") as fh:
            for line in fh:
                p = parse_line(line)
                if p:
                    w.handle(*p)
        if not (a.mqtt or a.serial):
            return

    q: queue.Queue = queue.Queue()
    for p in a.serial:
        threading.Thread(target=run_serial, args=(p, a.baud, q, a.echo), daemon=True).start()
    if a.mqtt:
        run_mqtt(a.mqtt, a.port, q)
    try:
        while True:
            try:
                topic, payload = q.get(timeout=1)
            except queue.Empty:
                continue
            w.handle(topic, payload)
    except KeyboardInterrupt:
        print("\n# berhenti")


if __name__ == "__main__":
    main()
