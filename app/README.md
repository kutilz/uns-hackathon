# Aplikasi DIGESTRA (Android + Windows)

Versi aplikasi dari dasbor demo. **Satu UI** di `www/` (HTML/CSS/JS biasa, tanpa CDN), dibungkus:

- **Android**: Capacitor 8 → `android/app/build/outputs/apk/debug/app-debug.apk` (pasang manual, tanpa Play Store)
- **Windows**: Electron 39 → `dist/DIGESTRA-win32-x64/DIGESTRA.exe` (portable, tanpa installer)

iOS tidak dibuat (butuh Mac). `../dashboard/` (versi lama) tidak diubah dan tetap bisa dipakai di peramban sebagai cadangan.

## Build

```
npm install
npm run build:win        # Windows .exe (folder dist/)
npm run build:android    # APK debug; butuh JAVA_HOME = Android Studio/jbr (JDK 21) dan Android SDK 36
npm run desktop          # jalankan versi desktop tanpa build
```

`npm run data` menyalin `../dashboard/data/dataset.js` (hasil `dashboard/tools/build_dataset.py`) dan font
Plus Jakarta Sans ke `www/`. Jalankan builder dataset dulu kalau log berubah. Ikon: `node tools/make-icons.js`
lalu `python tools/make_icons.py` (logo diambil dari `../brand/`, lihat `brand/README.md`).

## Sumber data

- **Bawaan** (default): dataset yang ikut dibundel saat build. Jalan offline.
- **Raspberry Pi**: Setelan → isi alamat Pi (mis. `192.168.4.1` atau `192.168.4.1:8000`) → Uji sambungan → Simpan.
  Aplikasi mengambil `http://<pi>:8000/dataset.js` tiap 30 dtk. Di Pi:

  ```
  python tools/build_dataset.py --label uji --log ... --logbook ... --watch 60   # di dashboard/
  python -m http.server 8000 -d dashboard/data
  ```

  HP/laptop dan Pi harus di WiFi atau hotspot yang sama. Kalau Pi putus, titik status jadi merah dan data
  terakhir tetap tampil.

Badge "DATA CONTOH" tetap tampil selama dataset berlabel contoh. Aplikasi hanya membaca, tidak ada kendali
aktuator. Pesan WhatsApp hanya pratinjau, dan tombol timbang masih simulasi (berat acak).

## Navigasi

Desktop: sidebar, `←`/`→`, `1`–`8`, Spasi (putar), `B` (mode booth), F11 (layar penuh). HP: bar bawah
(4 layar + Lainnya), geser kiri/kanan, tombol kembali Android. Tema terang/gelap mengikuti sistem, bisa diganti.
Di Android tombol Cetak disembunyikan (WebView tidak bisa mencetak); pakai versi Windows untuk cetak laporan.
