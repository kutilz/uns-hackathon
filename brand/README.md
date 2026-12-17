# Identitas visual DIGESTRA

Logo dan pelat nama dibuat dari kode, dari konsep gambar ChatGPT (9 Des 2026) yang disimpan di `sumber/`.
Tanda (kubah + tutup, api, daun, garis tanah, dua busur sinyal) **di-trace** dari `sumber/logo_chatgpt.png`
dengan potrace, bukan digambar ulang. Hasilnya satu path `evenodd`, satu warna. Wordmark = Montserrat Bold
(OFL, `fonts/`); posisi dan lebar tiap huruf diukur dari `sumber/lockup_chatgpt.png`.

Kecocokan dengan gambar ChatGPT (`python brand/make_logo.py --cek`, IoU piksel putih): tanda 0,950,
wordmark 0,903. Perbandingan berdampingan: `sumber/banding_tanda.png`, `sumber/banding_lockup.png`.

| Warna | Hex | Dipakai untuk |
| --- | --- | --- |
| Biru DIGESTRA | `#2358A4` | logo, `--brand` app/dasbor, latar ikon APK/exe |
| Biru tua | `#17579F` | kepala dan kaki pelat nama |
| Latar terang | `#F1F4F9` | badan pelat nama, latar dasbor |

## Buat ulang

```
python brand/make_logo.py      # SVG: mark, lockup, icon; varian biru & putih (--cek: skor IoU)
node brand/render_png.js       # PNG ke brand/png/ (Chromium headless, gambar statis)
python brand/make_lencana.py   # 4 lencana fitur -> brand/lencana/*.svg (trace dari sumber/lencana_gemini.jpg)
python brand/pelat_nama.py     # pelat nama 3 sel uji -> brand/pelat_nama/*.svg + cetak.html
node brand/render_png.js --pdf brand/pelat_nama/cetak.html brand/pelat_nama/pelat_nama.pdf
```

- Butuh `pip install potracer fonttools pillow numpy`. Parameter trace (`UP`, `BLUR`, `THRESH`, `TRACE`) ada di
  atas `make_logo.py`. Font sudah ada di `fonts/`, jadi hasil SVG tidak butuh font terpasang.
- `render_png.js` memakai playwright-core + Chromium yang sama dengan `app/tools/make-icons.js`.
- Pelat nama butuh `pip install qrcode python-barcode` serta font Windows Bahnschrift dan Consolas.

## Berkas

- `digestra-mark*.svg`: tanda saja, viewBox persegi. `-small` saat ini sama persis dengan mark (nama dipertahankan
  karena dipakai app/dasbor/animasi). Di 16 px tanda jadi padat; 32 px ke atas masih terbaca.
- `digestra-lockup*.svg`: tanda + wordmark. `digestra-icon.svg`: tanda putih di kotak biru membulat.
- `preview-1280.svg`: lockup di posisi yang sama dengan gambar acuan 1280×640, untuk dibandingkan.

## Yang memakai logo ini

- `app/www/img/logo.svg` (= icon) dan `logo-w.svg` (= mark-small-white). Ikon APK/exe dibuat dari
  `app/tools/make-icons.js` lalu `make_icons.py`.
- `dashboard/img/` (salinan yang sama).
- `pitch/DIGESTRA_PitchDeck_8slide_rev.pptx` slide 1 (lockup putih, `png/digestra-lockup-white-2000.png`).
- `pitch/animasi/overlay.py`, `overlay2.py`, `phone.py` (membaca PNG di `brand/png/`).

Kalau logo diubah: jalankan ulang dua perintah pertama, salin SVG ke `app/www/img/` dan `dashboard/img/`,
lalu buat ulang ikon aplikasi. Gambar di deck harus diganti manual.

## Pelat nama

Tegangan pemanas (220 V AC), tekanan gas maksimum (1,5 kPa), dan berat kosong (6,5 kg) adalah **asumsi
generik** (11 Des 2026) untuk cetak foto dokumentasi saja, belum diukur. Jangan dikutip sebagai spek di
proposal/pitch; ganti dengan hasil ukur. Angka 1,8 kPa (water seal 18 cm) milik rancangan Tote, bukan sel mini.
QR mengarah ke https://digestra.pages.dev (`QR_URL`; `None` → teks model + SN).
Di atas kaki ada 4 lencana fitur buatan sendiri (EDGE AI, IoT MONITORING, FAIL-SAFE, WASTE-TO-ENERGY;
di-trace dari konsep Gemini, Alternatif A segel bulat, diwarnai hitam dan ditebalkan supaya mencolok, `make_lencana.py`). Baris standar hanya rujukan simbol/material (ISO 7010, ISO 7000/IEC 60417, kode resin HDPE 2), sengaja **tanpa**
tanda SNI/CE/TKDN karena alat belum disertifikasi. Kaki label: pita, bendera, dan hati merah putih.
Cetak A4: `brand/pelat_nama/pelat_nama_A4.pdf` (A4 tegak, 2 pelat per halaman, dilebarkan maksimal: kartu ~187 × 133 mm, cetak skala 100%), dari `cetak_A4.html`.
