# Booth DIGESTRA (pameran 18–20 Des 2026)

Tiga layar pengunjung (laptop, iPad, LCD alat) dan satu panel kendali di HP. Dibuat 17 Des 2026.

**Semua angka adalah simulasi.** Layarnya sengaja tidak diberi tulisan "simulasi" (keputusan tim 17 Des), jadi
**orang di booth wajib mengatakannya di awal**, sebelum ditanya:

> "Ini prototipe sistemnya. Angka di layar kami simulasikan supaya Bapak/Ibu bisa lihat satu siklus penuh dalam
> satu menit, karena aslinya butuh berhari-hari."

Jangan menyebut angka di layar sebagai hasil uji atau hasil pengukuran. Jangan memakai foto atau rekaman layar ini
di dokumen, video, atau SPJ tanpa keterangan "simulasi", karena di sana tidak ada yang menjelaskan.

## Persiapan (sekali, sebelum berangkat)

1. **Firewall laptop:** klik dua kali `izinkan_firewall.bat`, pilih Yes. Tanpa ini HP dan iPad tidak bisa masuk.
2. **Hotspot:** nama `DIGESTRA`, password `digestra123`, **2,4 GHz** (ESP32 tidak bisa 5 GHz; di iPhone nyalakan
   "Maximize Compatibility"). Tidak perlu kuota. Sambungkan laptop dan iPad ke sana.
3. **Alat:** colok ESP32 stasiun timbang, lalu dari folder `firmware/`:
   `pio run -e timbang_booth -t upload`
4. **Laptop:** matikan sleep dan layar mati saat dicolok. **iPad:** Settings > Display > Auto-Lock > Never.

## Di booth

1. Nyalakan hotspot, sambungkan laptop, klik dua kali `mulai.bat`. Jendela hitamnya jangan ditutup.
2. Laptop membuka halaman alamat dan layar laptop. Tekan F11 di layar laptop.
3. HP dan iPad memindai QR di halaman alamat. Di iPad: Share > Add to Home Screen, buka dari ikonnya supaya layar
   penuh. Lalu kunci dengan **Guided Access** (Settings > Accessibility > Guided Access, klik tombol samping 3 kali)
   supaya pengunjung tidak menutupnya. Halaman yang dimuat ulang saat laptop tidak ada akan kosong.
4. Nyalakan alat. Laptop ditemukan sendiri dalam ±5 detik. Empat titik di panel HP harus hijau.

Pilihan jaringan di halaman alamat harus yang hotspot, bukan Tailscale.

## Panel HP

| Tombol | Yang terjadi |
|---|---|
| **Otomatis** | Satu cerita 96 detik berulang sendiri: aman, mulai asam, asam, pulih, plus 3 kali timbang |
| **Mulai asam** | ±2 detik kemudian peringatan muncul dan **berhenti di situ**, jadi bisa dijelaskan dulu |
| **Sudah asam** | pH turun lewat 6,5 |
| **Dipulihkan** | pH dan gas naik lagi |
| **Pemanas mati / Gas berlebih / Listrik padam** | Suhu turun / pipa air membuang gas / katup menutup. Laptop pindah ke layar Pengaman |
| **Taruh ember**, lalu **Catat** | Angka naik di alat dan laptop, lalu tercatat (iPad tetap promo) |
| **Yang tampil di layar** | "Ikut" = mengikuti skenario. Pilihan lain mengunci satu tampilan |

Skenario yang dipilih bertahan sampai diganti. Selesai menjelaskan, tekan **Otomatis**.

Alur demo yang disarankan (±1 menit): Normal → Mulai asam ("gasnya turun, dari luar belum kelihatan") →
Dipulihkan → minta pengunjung menekan OK di alat.

**Tombol di alat** juga berfungsi dan hasilnya muncul di semua layar: **TARE** menaruh atau mengangkat ember contoh,
▲▼ memilih isi, **OK** mencatat. Load cell tidak dibaca, jadi benda yang ditaruh pengunjung di timbangan tidak
mengubah angka. Kalau mau timbangan sungguhan, upload `pio run -e timbang -t upload` (tidak ikut panel HP).

## Kalau ada yang mati

| Yang mati | Akibat |
|---|---|
| HP / hotspot / laptop | iPad dan alat tetap jalan. Promo di iPad tidak terpengaruh, alat setelah 8 detik. Tersambung lagi sendiri |
| Laptop dipakai pitching | Sama seperti di atas. iPad dan alat cukup untuk menjaga booth |
| Server galat | `mulai.bat` menyalakannya lagi sendiri dan skenario terakhir diingat |
| iPad termuat ulang saat laptop mati | Halaman kosong. Nyalakan laptop, atau buka `digestra.pages.dev/demo` |
| Titik "Alat" merah | Layar alat tetap jalan sendiri. Cek hotspot 2,4 GHz. Lewat Serial: `status`, atau `hub <IP laptop>` |

Beberapa hotspot melarang perangkat saling bicara ("client isolation"). Kalau HP lain tidak bisa membuka alamat
padahal firewall sudah dibuka, pakai hotspot dari HP lain. **Coba di rumah dengan HP dan iPad yang sama.**

Sudah diuji 17 Des: PC lain bisa membuka layar dan mengirim perintah ke laptop Ilyas (lewat Tailscale).
Belum diuji: HP/iPad sungguhan lewat hotspot, dan firmware booth di papan ESP32 asli (baru lolos
compile dan simulator layar).

## Untuk pengembang

- `www/engine.js`: mesin skenario, dipakai server dan semua layar. Target dan kecepatan skenario ada di `SKENARIO`,
  putaran otomatis di `AUTO_SEG` / `AUTO_TIMBANG`. Kalau diubah, samakan `Lokal` di `firmware/src/booth/booth.h`.
- `server.js`: Node tanpa npm install. `www/layar.*` layar pengunjung, `www/hp.html` panel.
- Uji: `node uji.js`.
- Laptop lain tanpa Node: salin `node.exe` ke folder ini.
- 1 detik = 2 jam tangki. Jarak peringatan ke asam di putaran otomatis ±14 jam, mengikuti hasil aturan AI pada data
  contoh (13,4 jam, `ai/README.md`). Angka jam itu tidak ditampilkan, dan jangan disebut sebagai hasil uji.
- Rentang angka mengikuti `Logbook Digestra` (data contoh, lihat `BACA_DULU.md` di sana).

## Promo di iPad

iPad memutar motion graphics ±42 detik berulang: logo, dapur (SPPG, kantin, hotel, restoran), ompreng, sisa makanan, diolah, tiga langkah,
AI, laporan, aman, ajakan + QR. Tidak memakai data atau angka hasil uji, jadi tidak ikut berubah saat skenario diganti.
Di panel HP, baris iPad: **Promo** (bawaan), Info, Timbang, Aman, Video. Pilih **Info** kalau iPad perlu ikut skenario.

- Kecepatan: `TEMPO` di `www/promo.js` (1,4; angka lebih besar = lebih cepat).
- Gambar dapur, ompreng, dan anak digambar sendiri di berkas yang sama; sengaja tanpa logo BGN dan tanpa foto anak.
- Lihat semua layar sekaligus di laptop: `http://localhost:8080/pratinjau`.
- Versi video (tanpa suara): `video/DIGESTRA_promo_mendatar.mp4` (1080p60) dan `video/DIGESTRA_promo_tegak.mp4`
  (1080×1920, 30 fps). Setelah mengubah promo, render ulang dengan `python render_video.py www 1920 1080 <keluaran.mp4> 60 1`.
