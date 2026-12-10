# Dasbor DIGESTRA

Antarmuka demo dan operasional untuk prototipe hackathon (Sel A/B/C 30 L + stasiun timbang).
HTML/CSS/JS biasa: tanpa CDN, tanpa build, tanpa server. Bisa dibuka langsung dari file
(`index.html`) di laptop atau Raspberry Pi, jadi tetap jalan kalau WiFi venue mati.

## Menjalankan

```
python tools/build_dataset.py      # sekali, membuat data/dataset.js dari log contoh
start index.html                   # atau klik dua kali; Chrome/Edge
```

| Tombol | Fungsi |
| --- | --- |
| `←` `→` / `1`–`8` | Pindah layar |
| Spasi | Putar/jeda putar ulang data (layar Tangki, Peringatan, Pesan) |
| `B` / Esc | Mode booth (layar penuh, berputar otomatis) / keluar |

## Delapan layar, satu hal per layar

1. **Tangki**: tiga tangki, warna isi = status, angka pH. Klik tangki untuk suhu/tekanan/gas.
2. **Peringatan**: grafik pH + angka besar "jam lebih awal" (dihitung dari data, bukan diketik).
3. **Pesan**: HP dengan pesan WhatsApp ke pengelola, muncul sesuai waktu putar ulang.
4. **Timbang**: ompreng = 4 kategori Perban + tombol non-pangan. Masih **simulasi** (berat acak).
5. **Laporan**: grafik batang per kategori; tombol *Tabel* dan *Cetak*.
6. **AI vs tanpa AI**: total gas Tangki B vs A.
7. **Dampak**: tiga angka besar, masing-masing berlabel Target / Proyeksi / Simulasi.
8. **Pengaman**: water seal, katup NC, termostat (tanpa listrik, tanpa AI; hanya tampilan).

Mode booth: putar ulang di layar Peringatan (±40 dtk, melambat di peringatan dan alarm), lalu
Pesan → Tangki → Timbang (menimbang otomatis) → Laporan → AI → Dampak → Pengaman → ulang. Sentuhan
menghentikan putaran; lanjut lagi setelah 45 dtk. Timbangan selama booth tidak disimpan.

## Data

`tools/build_dataset.py` membaca:

- `log_esp32/Sel{A,B,C}_YYYY-MM-DD.csv` (berkas `CONTOH_*` dilewati), kolom
  `timestamp,sel,ph,suhu_c,tekanan_hpa,pemanas_on,pengaduk_on,catatan`
  (timestamp ISO dengan `+07:00`).
- `Logbook_SelABC.xlsx` sheet `2_Harian` (gas harian, kolom J = gas normal) dan `3_Umpan`
  (berat per kategori). Opsional; butuh `openpyxl`.
- `timbang/Timbang_YYYY-MM-DD.csv` keluaran logger (bawaan: folder `timbang/` di sebelah `--log`,
  atau `--timbang DIR`). Kalau ada, rekap hariannya menggantikan `3_Umpan` sebagai sumber layar
  **Laporan**, dan layar **Timbang** menampilkan chip "Stasiun timbang" (total pangan hari terakhir,
  jumlah penimbangan, tanda belum kalibrasi). Tombol ompreng di layar tetap simulasi.
- Kolom `pemanas_on` yang kosong (logger tidak mengukur pemanas) ditulis `null`, bukan 0.

Kejadian dibaca dari kolom `catatan`:

| Isi catatan memuat | Jenis | Dipakai untuk |
| --- | --- | --- |
| `PERINGATAN DINI` | peringatan | penanda kuning, awal selang waktu, pesan WA |
| `ALARM ASAM` | alarm | penanda merah, akhir selang waktu (kalau tidak ada, dipakai pH pertama < 6,5) |
| `pemulihan` / `NaHCO3` | pemulihan | status "Pulih", pesan konfirmasi |
| `listrik` (`padam`/`pulih`) | daya | pita "listrik padam", pesan info |
| `umpan ... N g` | umpan | takaran harian (pesan takaran untuk Tangki B) |

Detektor CUSUM ada di `ai/` dan menulis kejadiannya ke berkas terpisah (`AI_Sel*.csv`, header sama).
Opt-in: `python tools/build_dataset.py --kejadian-ai ../ai/keluaran_contoh/evaluasi/kejadian` (atau
`data_digestra/ai_out/kejadian` saat uji). Dengan opsi ini, peringatan/alarm diambil dari AI, bukan dari
catatan di log. Tanpa opsi, perilaku lama (catatan log) tetap. Lihat `ai/README.md`.

### Ganti ke data uji asli (4–10 Des)

Log di `capstone_2026-11-28/pengumpulan/Logbook Digestra/log_esp32/` masih **contoh format**
(lihat `BACA_DULU.md`), karena itu badge di dasbor berbunyi "Data contoh · bukan hasil uji".
Setelah log asli ada:

```
python tools/build_dataset.py --label uji --log PATH/log_esp32 --logbook PATH/Logbook_SelABC.xlsx
```

Jangan pakai `--label uji` untuk data contoh. Dengan label `uji`, dasbor langsung menampilkan
kondisi terakhir (bukan mulai dari awal) dan memuat ulang `data/dataset.js` tiap 60 dtk.

### Mode langsung di Raspberry Pi

```
python tools/build_dataset.py --label uji --log /home/pi/log_esp32 --logbook ... --watch 60
chromium-browser --kiosk --allow-file-access-from-files file:///home/pi/dashboard/index.html
```

ESP32 cukup menambahkan baris ke CSV harian (lewat penerima di Pi); skrip menulis ulang
`dataset.js` tiap 60 dtk dan dasbor memuatnya ulang. Rekaman stasiun timbang ikut terbaca kalau
logger menulis `timbang/` di sebelah `log_esp32/`. Belum ada: pengirim WhatsApp sungguhan.

## Angka rujukan

Konstanta `REF` di awal `js/app.js`: target 50 L/kg, Rp390/kg sisa, 14 kg/hari per SPPG,
19.188 SPPG, simulasi 0,97 m³/hari dan 75,1%. Semuanya dari Lembar Kerja/Dokumen Teknis; ubah di
sana kalau dokumen berubah.
