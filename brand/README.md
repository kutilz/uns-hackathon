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

Spek hanya diisi kalau ada dasarnya di repo. Yang belum diukur dibiarkan `[ ___ ]`: tegangan pemanas,
tekanan gas maksimum sel 30 L, dan berat kosong. Angka 1,8 kPa (water seal 18 cm) milik rancangan Tote,
bukan sel mini. Selama `QR_URL = None`, QR berisi teks model + SN; isi URL kalau manual/data sudah punya alamat.
