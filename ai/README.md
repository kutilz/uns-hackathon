# AI DIGESTRA (prototipe hackathon, Des 2026)

Lapisan AI yang membaca data logger ESP32 + Logbook dan mengeluarkan **saran**: takaran isian Sel B,
peringatan dini asam, prediksi sisa besok, rekap timbang, dan pesan WhatsApp (ke outbox).
Jalan di CPU Raspberry Pi tanpa internet. Hanya numpy, scipy, pandas, openpyxl.

**AI tidak menyentuh aktuator.** Kode ini hanya membaca CSV dan menulis berkas. Tidak ada publish
MQTT, dan ESP32 juga tidak subscribe (lihat `firmware/README.md`). Pengaman gas tetap fisik.

## Isi, mengikuti Tabel 13 Dokumen Teknis (kolom "Des 2026, sel Mini")

| Fungsi | Berkas | Metode sekarang | Pembanding tanpa AI |
|---|---|---|---|
| a. Prediksi sisa H+1 | `prediksi.py` | rata-rata sisa per porsi per hidangan × porsi besok | sama dengan kemarin |
| b. Model per reaktor | `reaktor.py` | kinetika orde satu, parameter Tabel 5–6 | |
| c. Resep umpan | `resep.py` | linear programming (SciPy HiGHS), batas OLR, batas lauk 35 % | Sel A tetap 200 g |
| d. Peringatan dini | `peringatan.py` | CUSUM selisih gas + kemiringan pH 48 jam | alarm pH < 6,5 |
| e. Laporan | `laporan.py` | rekap timbang 4 kategori Perban + non-pangan | |
| g. Asisten bahasa | `asisten.py` | templat; LLM lokal opsional dengan penjaga angka | |
| 2027 | `lanjutan.py` | GPR, LightGBM, logistik: **terkunci** sampai data uji cukup | |

Semua parameter ada di `konfig.json`, masing-masing dengan sumbernya (`sumber`).

## Menjalankan (data contoh)

```powershell
cd ai
pip install -r requirements.txt
python contoh/buat_contoh_sintetis.py          # sekali: menu + timbang SINTETIS untuk prediksi/laporan
python -m digestra_ai evaluasi                 # AI vs tanpa AI pada log contoh -> keluaran_contoh/evaluasi/evaluasi.md
python -m digestra_ai harian --tanggal 2026-11-27 --tetap C=450
python -m digestra_ai pantau --pada 2026-11-27T12:00
python -m digestra_ai laporan
python -m digestra_ai lanjutan
python tests/test_inti.py
```

Di Windows, kalau muncul `UnicodeEncodeError`, set dulu `$env:PYTHONIOENCODING="utf-8"`.

## Data uji asli (mulai 10 Des)

```powershell
python -m digestra_ai pantau  --label uji --data data_digestra --logbook PATH\Logbook_SelABC.xlsx --interval 300
python -m digestra_ai harian  --label uji --data data_digestra --logbook PATH\Logbook_SelABC.xlsx --stok karbohidrat=1200,protein=600,sayur=500,buah=300
python -m digestra_ai evaluasi --label uji --data data_digestra --logbook PATH\Logbook_SelABC.xlsx
```

- `--data` = folder keluaran logger (`log_esp32/`, `timbang/`). Keluaran AI ke `data_digestra/ai_out/`.
- Gas diukur manual (larutan garam). Sumbernya sheet `2_Harian` Logbook, **atau** CSV
  (`contoh/gas_manual_template.csv`: `tanggal,jam,sel,umpan_g,gas_ml,suhu_ruang_c,tekanan_hpa`;
  gas dinormalkan dengan rumus Logbook). CSV lebih mudah diisi langsung di Pi.
- Stok sisa hari itu: `--stok` (gram), atau baris tanggal itu di sheet `3_Umpan`.
- Prediksi sisa butuh `menu_rencana.csv` dari SPPG (H-1): `tanggal,porsi,karbohidrat,protein,sayur,buah`
  (nama hidangan), lewat `--menu`.
- `--label uji` ditolak kalau `--log/--logbook` menunjuk folder contoh.
- Raspberry Pi: `pi/digestra-ai-pantau.service` (cek tiap 5 menit). `harian` dijalankan manual tiap pagi
  sebelum mengisi, karena butuh stok hari itu.

## Aturan main (supaya klaim tetap jujur)

1. **Ambang peringatan dibekukan 9 Des 2026** sebelum ada data uji asli: S ≥ 2,5 dan slope pH 48 jam
   ≤ −0,10/hari (aturan sheet `7_Model_dan_CUSUM`). Jangan disetel ulang supaya cocok dengan hasil Sel C.
   Kalau harus diubah, ubah di `konfig.json` dengan tanggal dan alasan, lalu laporkan hasil sebelum dan sesudah.
2. **Gas harapan memakai Sel A sebagai acuan** (`peringatan.acuan = "sel_A"`): harapan sel X = gas Sel A
   hari yang sama × model_X/model_A. Model orde satu saja (k dikalibrasi 4 hari start-up lalu dibekukan)
   meleset ±40 % di Sel A sendiri pada hari ke-9, jadi residunya lebih banyak galat model daripada tanda asam.
   Akibatnya: **Sel A tidak diuji untuk CUSUM** (S-nya selalu 0). Alarm palsu CUSUM diuji di Sel B,
   alarm palsu slope di A dan B, selang peringatan di Sel C (Tabel 10). Tote/Drum 2027 tidak punya sel
   kontrol, jadi di sana dipakai `acuan = "model"`.
3. **Tidak mengintip masa depan.** Gas baris hari d (24 jam sesudah umpan d) baru dipakai saat pembacaan
   hari berikutnya. Catatan `PERINGATAN DINI`/`ALARM ASAM` yang sudah tertulis di log dibuang sebelum deteksi.
4. **Label ikut ke semua keluaran.** Data contoh selalu bertanda "contoh, bukan data uji".

## Hasil pada data contoh (9 Des 2026, bukan hasil uji)

`python -m digestra_ai evaluasi`:

| Detektor | Sel C: selang sebelum pH < 6,5 | Alarm palsu A / B |
|---|---|---|
| AI: CUSUM + slope pH | 13,4 jam | – / 0 |
| CUSUM gas saja | 13,4 jam | – / 0 |
| Slope pH saja | 60,8 jam | 1 / 0 |
| Alarm pH < 6,5 (tanpa AI) | 0 jam | 0 / 0 |

Yang perlu diketahui tim:
- **Angka 31,4 jam di log contoh dan layar Peringatan dasbor tidak bisa dicapai dengan aturan ini.** Sheet 7
  menulis CUSUM lewat ambang 26 Nov 14.15, padahal gas 26 Nov baru terbaca 27 Nov 08.20. Pada 26 Nov
  14.15 baris gas terbaru adalah 25 Nov dengan S = 1,34 (< 2,5).
- Karena gas dibaca manual sekali sehari, separuh "gas" dari aturan DAN selalu terlambat ≥ 24 jam.
  Slope pH saja lebih cepat tetapi memberi alarm palsu di Sel A. Inilah perbandingan AI vs non-AI yang
  diminta juri; jangan menyebut "≥ 24 jam" (Lembar 2) sebagai hasil sebelum data uji membuktikannya.
- Cara sah mempercepat di data asli: baca gas 2–3× sehari (seperti 5_Kejadian). Saat ini beberapa
  pembacaan per hari masih dijumlah per tanggal; memakai tiap pembacaan sebagai titik CUSUM sendiri
  belum dibuat.
- Data asli belum ada. Slope butuh ±29 jam data pH valid (60 % dari 48 jam) dan CUSUM butuh pembacaan gas
  hari berikutnya, jadi **±1,5 hari pertama status selalu AMAN / data belum cukup**. Demo peringatan
  dini selama hackathon = putar ulang data contoh (dengan badge contoh) atau data uji kalau sempat terjadi.
- Satu sel per perlakuan: semua angka B vs A dan C adalah indikasi awal, bukan bukti statistik.

## Keluaran

| Berkas | Isi |
|---|---|
| `<out>/status_terkini.json` | status tiap sel (AMAN/WASPADA/PERINGATAN), risiko 0–1, S, slope, kelengkapan data |
| `<out>/kejadian/AI_Sel*_YYYY-MM-DD.csv` | kejadian AI, header sama dengan log ESP32 |
| `<out>/pesan/outbox_YYYY-MM-DD.jsonl` | pesan WhatsApp (belum terkirim; pengirim WA belum dibuat) |
| `<out>/harian/ringkasan_YYYY-MM-DD.json` | resep, status, prediksi besok, timbang hari itu |
| `<out>/evaluasi/` | `evaluasi.md/.json`, linimasa per sel, kejadian hasil putar ulang |
| `<out>/laporan/` | rekap timbang harian/bulanan (CSV + markdown) |

Status → resep: PERINGATAN (dua sinyal) atau data kurang → **tahan umpan**. WASPADA (satu sinyal) hanya
menurunkan batas OLR (risiko maks 0,5 → batas × 0,75).

## Dasbor

Bawaan dasbor tetap memakai catatan di log. Untuk memakai kejadian AI (opt-in):

```
python dashboard/tools/build_dataset.py --kejadian-ai ai/keluaran_contoh/evaluasi/kejadian
```

Pada data contoh ini mengganti "31,4 jam" dengan hasil detektor (13,4 jam).

## LLM lokal (opsional)

Gemma 3 1B 4-bit lewat llama.cpp server (`llama-server -m gemma-3-1b-it-Q4_K_M.gguf --port 8080`), lalu
tambah `--llm http://127.0.0.1:8080` ke `pantau`/`harian`. LLM hanya menulis ulang kalimat. Kalau angka di
jawabannya tidak persis sama dengan templat, jawaban dibuang dan templat yang dipakai (`sumber` di outbox).
Belum diuji di Pi.
