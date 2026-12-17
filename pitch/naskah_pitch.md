# Naskah pitch DIGESTRA (deck 8 slide, final 18–20 Des 2026)

Untuk `DIGESTRA_PitchDeck_8slide_rev.pptx`. Durasi **5 menit + 5 menit tanya jawab + 1 menit
transisi**, dibawakan **1 orang** (ketentuan panitia 12 Des, `hackathon_2026-12-18/catatan.md`). Versi 3
dan 7 menit di bawah hanya cadangan.

Tanda di naskah:
- `[ ___ ]` = angka yang **harus** diisi dari data uji Sel A/B/C atau timbang asli. Kalau belum ada,
  pakai kalimat cadangan di sebelahnya. Jangan diisi angka simulasi.
- **[KLIK]** = pindah slide. **[DEMO]** = pindah ke aplikasi/dasbor.
- Kecepatan bicara ±130 kata/menit. Jumlah kata tiap slide sudah dihitung supaya total pas 5 menit.

## Pembagian peran (usulan, sesuaikan)

| Peran | Siapa | Bagian |
|---|---|---|
| Pembicara (satu-satunya) | **belum dipilih**; yang hadir hanya Nando, Dauzan, Pixel, Ilyasa | Slide 1–8 dan demo |
| Operator laptop demo | Dauzan (IoT & AI), **kalau diizinkan panitia** | Pindah layar sesuai aba-aba, tidak bicara |
| Penjawab soal bisnis dan mitra (TJ) | **belum dipilih** (Rasya tidak hadir) | Slide 7, model bisnis, Perban, The Ask |

Panitia hanya membolehkan 1 orang presentasi. Kalau operator tidak diizinkan, pembicara menekan tombol
demo sendiri atau memutar rekaman layar demo ±50 detik. Siapkan rekaman itu sebelum berangkat.

---

## Rundown 5 menit

| Waktu | Slide | Isi | Rubrik (prediksi) |
|---|---|---|---|
| 0:00–0:30 | 1 | Hook Leuwigajah | Masalah |
| 0:30–1:05 | 2 | Masalah hari ini + Perban BGN | Kesesuaian masalah–solusi 20 |
| 1:05–1:30 | 3 | Kenapa cara lama belum cukup, keunggulan menu H-1 | Kesesuaian 20 |
| 1:30–2:00 | 4 | Solusi: timbang di SPPG, tangki di warga | Inovasi 15 |
| 2:00–2:35 | 5 | AI + pengaman fisik | Inovasi 15, keselamatan |
| 2:35–3:50 | 6 + DEMO | Bukti simulasi, lalu demo dasbor (±50 dtk) | **Fungsionalitas 25** |
| 3:50–4:30 | 7 | Dampak + model bisnis | Dampak 15, hilirisasi 10 |
| 4:30–5:00 | 8 | Peta jalan, TKT, tim, permintaan, penutup | Hilirisasi 10, TKDN |

---

## Naskah per slide

### Slide 1 · Hook (30 dtk, ±60 kata)

> Dua puluh satu Februari 2005, di Cimahi. Gunungan sampah setinggi enam puluh meter di TPA
> Leuwigajah longsor setelah ledakan gas metana.
>
> *(jeda 2 detik)* **Seratus lima puluh tujuh orang** meninggal.
>
> Pemicunya metana dari sampah organik yang membusuk tanpa udara. Gas yang sama sebenarnya adalah
> biogas, yang bisa ditangkap dan dipakai. Dua puluh satu tahun kemudian, apakah kita sudah berhenti
> menimbun metana?

**[KLIK]**

### Slide 2 · Masalah hari ini (35 dtk, ±75 kata)

> Belum. Enam puluh tiga persen TPA kita masih *open dumping*. Di Solo, sekitar dua ratus empat
> puluh lima ton per hari menumpuk di Putri Cempo, lebih dari separuhnya organik.
>
> Sekarang ada sumber baru: sembilan belas ribu dapur MBG. Perban BGN 1/2026 mewajibkan setiap SPPG
> mencatat sisa pangan per empat kategori, melapor, dan mengolahnya.
>
> Mitra kami, SPPG Cibabat 3, ada di Cimahi, kota yang sama dengan Leuwigajah. Sisa pangannya
> sekitar dua puluh lima kilogram per hari, dan masih dibuang tanpa diolah.

Kalau sudah ada hasil timbang kunjungan SPPG: ganti "sekitar dua puluh lima kilogram" dengan
"**[ ___ ] kilogram**, kami timbang sendiri tanggal [ ___ ]". Angka terukur lebih kuat dari angka
perkiraan.

**[KLIK]**

### Slide 3 · Kenapa cara lama belum cukup (25 dtk, ±60 kata)

> Sisa pangan matang itu basah, sampai sembilan puluh persen air. Kompos butuh bahan penyerap
> kering, dan maggot butuh pengolah yang di Cimahi belum ada. Untuk sisa basah,
> biogas paling cocok, tapi tangki kecil gampang gagal: isian naik-turun, isinya jadi asam, gasnya
> berhenti.
>
> SPPG punya satu keunggulan: **menunya sudah direncanakan sehari sebelumnya.** Sisa pangan bisa
> diprediksi sebelum sisa itu ada.

**[KLIK]**

### Slide 4 · Solusi (30 dtk, ±65 kata)

> DIGESTRA menangkap metana itu di tangki tertutup. Kepala SPPG tidak mau ada tangki di dapur karena
> inspeksi higiene, jadi di SPPG hanya ada **stasiun timbang-pilah**: sisa ditimbang per empat
> kategori Perban, laporannya tersusun otomatis.
>
> Sisa dibawa dalam ember tertutup ke tangki seribu liter di lokasi warga, sekitar satu kilometer
> dari dapur. Menurut simulasi kami, isian delapan koma tiga kilogram per hari menghasilkan sekitar
> satu meter kubik biogas per hari.

Jangan sebut LoRa sebagai hal yang sudah jalan. Prototipe hackathon memakai WiFi + MQTT ke Raspberry
Pi. LoRa adalah rancangan untuk drum warga 2027.

**[KLIK]**

### Slide 5 · Otak dan pengaman (35 dtk, ±75 kata)

> Otaknya di Raspberry Pi, sepenuhnya offline. Setiap hari AI memprediksi sisa besok dari menu,
> menghitung takaran isian tiap tangki di bawah batas beban organik, dan memantau tanda asam dari
> produksi gas dan tren pH. Hasilnya dikirim sebagai satu pesan singkat untuk petugas.
>
> Dan ini pelajaran dari Leuwigajah: **metana tidak boleh bergantung pada software.** AI hanya memberi
> saran. Water seal, katup normally-closed, termostat, dan pemutus api bekerja tanpa listrik dan
> tanpa AI.

Kalau juri menunjuk tulisan LightGBM/GPR/Gemma di slide, jawab jujur: *"Di prototipe hari ini
prediksinya rata-rata per menu, model reaktornya orde satu, resepnya linear programming, deteksinya
CUSUM, dan pesannya templat. LightGBM dan GPR kami kunci sampai data uji cukup, supaya tidak
overfitting pada data [ ___ ] hari."* Ini sesuai `ai/README.md` dan sekaligus menjawab "AI
dibandingkan dengan apa".

**[KLIK]**

### Slide 6 · Bukti awal + DEMO (75 dtk) · operator laptop kalau diizinkan

**Slide (20 dtk, ±45 kata):**

> Bukti kami masih dua lapis, dan kami jujur soal itu. Lapis pertama simulasi: tangki seribu liter
> cukup untuk sekitar tiga jam nyala kompor per hari di tujuh puluh lima persen skenario. Lapis kedua
> sedang berjalan: tiga sel tiga puluh liter dengan sisa pangan asli SPPG, hari ke-[ ___ ]. Saya
> tunjukkan datanya.

**[DEMO] (50 dtk).** Operator membuka aplikasi DIGESTRA. Pakai **exe di laptop** supaya tombol
keyboard jalan (`1` Tangki, `2` Peringatan, `3` Pesan, `4` Timbang, `5` Laporan, `6` AI, `7` Dampak,
`8` Pengaman, `Spasi` putar/jeda, `B` mode booth). Kalau pakai APK di HP, ketuk ikon di rail
(Peringatan → Timbang → Laporan) dan tombol ▶. Cadangan: `dashboard/index.html`.

| Detik | Operator (atau pembicara sendiri) | Pembicara |
|---|---|---|
| 0–20 | Tekan `2` (Peringatan), lalu `Spasi` untuk putar ulang | "Sel A tanpa AI, Sel B diatur AI, Sel C sengaja diisi berlebih. Garis kuning: peringatan dini dari AI. Garis merah: pH turun di bawah 6,5. Peringatan muncul **[ ___ ] jam** lebih awal daripada alarm pH biasa." |
| 20–35 | Tekan `4` (Timbang), ketuk sekat nasi lalu lauk | "Di SPPG, petugas cukup menuang dan menekan satu tombol." |
| 35–50 | Tekan `5` (Laporan), lalu `Tabel` | "Rekap empat kategori Perban langsung jadi, siap dicetak untuk laporan ke pemda." |

Kalimat cadangan kalau uji Sel A/B/C **belum mulai** atau baru jalan beberapa hari: ganti "sedang
berjalan… hari ke-[ ___ ]" dengan *"Lapis kedua adalah tiga sel uji tiga puluh liter yang sedang kami
rakit. Ini dasbornya, dengan data contoh yang formatnya sama dengan log alat kami."* Jangan bilang
"sedang berjalan" kalau sel belum diisi.

Kalimat cadangan kalau data Sel C belum menunjukkan asam: *"Sel C belum turun di bawah 6,5. Grafik
ini memakai data contoh yang formatnya sama dengan log alat kami."* Badge "DATA CONTOH" di layar
harus tetap terlihat. **Jangan** menyebut data contoh sebagai hasil uji.

Kalau yang ditampilkan **layar booth** (`booth/`, tanpa badge): pembicara wajib mengatakannya begitu layar muncul,
*"Ini simulasi alur kerjanya, supaya siklus beberapa hari bisa dilihat dalam satu menit."* Aplikasi dan web publik
tetap memakai badge.

Kalau ada data gas Sel A vs B: tambahkan layar `6` (AI vs tanpa AI): "Dengan isian yang sama, Sel B
menghasilkan **[ ___ ] liter** gas, Sel A **[ ___ ] liter**." Kalau selisihnya kecil atau terbalik,
jangan ditampilkan saat pitch. Simpan untuk tanya jawab dan jelaskan apa adanya.

Kalau laptop/HP mati: putar `pitch/animasi/DIGESTRA_animasi_v2.mp4` dan bilang "demo langsung ada
di booth kami".

**[KLIK]**

### Slide 7 · Dampak dan model bisnis (40 dtk, ±90 kata)

> Kalau dihitung energinya saja, nilainya kecil, dan kami tidak menutupinya. Nilai terbesarnya ada
> di sampah yang tidak lagi ditimbun: targetnya empat belas kilogram per hari per SPPG, lima ton per
> tahun. Di dua ratus SPPG Kota Bandung, sekitar seribu ton per tahun.
>
> Model bisnisnya dua tahap. **Produk pembuka**: stasiun timbang dan laporan BGN otomatis. Ini
> langsung menjawab kewajiban Perban, tanpa menunggu reaktor. Bagi kepala SPPG, laporan rapi berarti
> dapurnya aman dari sanksi. **Produk lanjutan**: tangki biogas dan AI di lokasi warga. Setelah SPPG,
> pasar berikutnya katering, hotel, resto, dan pasar.

**[KLIK]**

### Slide 8 · Peta jalan, tim, permintaan, penutup (30 dtk, ±65 kata)

> Hari ini kami di TKT tiga. Januari, pengaman lulus uji lab. Februari sampai Maret, pilot tangki di
> lokasi warga. Mei, empat drum warga dengan AI aktif, TKT lima.
>
> Permintaan kami: **satu SPPG dan satu kelurahan di Solo sebagai titik uji bersama DLH Surakarta.**
>
> *(pelan)* Tahun 2005, metana mengubur dua kampung di Cimahi. Kami ingin metana yang sama tertangkap
> aman dan menyalakan kompor warga. Terima kasih.

Kalimat permintaan tidak tertulis di slide 8. Itu saran kajian (`riset/kajian_2026-12-05/`), dan
slide 7 sudah memuat "titik uji komunitas DLH Surakarta". Hapus kalau tim belum sepakat.

---

## Versi 3 menit (kalau waktu dipotong)

| Waktu | Slide | Potongan |
|---|---|---|
| 0:00–0:20 | 1 | Hanya tanggal, 157 orang, "gas yang sama adalah biogas" |
| 0:20–0:45 | 2 | Perban BGN + SPPG Cibabat 3 saja; angka nasional dilewati |
| — | 3 | **Lewati**; satu kalimat "menu H-1 membuat sisa bisa diprediksi" dipindah ke slide 4 |
| 0:45–1:10 | 4 | Timbang di SPPG, tangki di warga |
| 1:10–1:30 | 5 | Satu kalimat AI + satu kalimat pengaman fisik |
| 1:30–2:20 | 6 + DEMO | Demo layar Peringatan dan Laporan saja (30 dtk) |
| 2:20–2:45 | 7 | Produk pembuka + 14 kg/hari |
| 2:45–3:00 | 8 | Permintaan + kalimat penutup |

## Versi 7 menit (kalau waktu lebih)

Tambahan di atas versi 5 menit, urut prioritas:
1. **Demo +60 dtk:** layar `1` (Tangki, ketuk tangki untuk suhu/tekanan), `3` (Pesan WhatsApp), `8`
   (Pengaman).
2. **Slide 3 +20 dtk:** pengelola digester kecil biasanya hanya dilatih satu hari. Karena itu
   instruksinya harus satu pesan sederhana, bukan grafik.
3. **Slide 5 +20 dtk:** AI dibandingkan dengan cara tanpa AI. Prediksi dibandingkan dengan "sama
   dengan kemarin", resep dengan "umpan tetap" (Sel A), peringatan dengan "alarm pH < 6,5". Ambang
   dibekukan 9 Desember, sebelum data uji keluar.
4. **Slide 7 +20 dtk:** TKDN. PCB kontroler, firmware, model AI, tangki, dan rangka dirancang dan
   dibuat lokal.

---

## Jangan diucapkan

| Jangan | Gantinya |
|---|---|
| "hasil uji kami menunjukkan 0,97 m³" | "simulasi kami memperkirakan…" |
| "14 kg/hari dialihkan" sebagai fakta | "target 14 kg/hari" (belum ada klaster yang jalan) |
| "AI mengendalikan tangki / katup" | "AI memberi saran; aktuator dan pengaman tidak disentuh AI" |
| "lima kategori Perban" | "empat kategori Perban, ditambah non-pangan" |
| "pendanaan SPPG dihentikan" | "sanksi sampai penghentian operasional" (Pasal 17) |
| "ciu" | "limbah industri etanol" (kalau Bekonang disinggung) |
| angka data contoh disebut "hasil" | "data contoh, formatnya sama dengan log alat" |
| "LoRa" sebagai fitur yang sudah jalan | "WiFi ke Raspberry Pi; LoRa untuk drum warga 2027" |

## Cek sebelum naik panggung

- [ ] Pembicara tunggal sudah dipilih; aturan operator, laptop, dan siapa yang boleh menjawab TJ sudah ditanyakan
- [ ] Siap ditanya "apa yang berubah sejak proposal?": panitia menilai dari proposal awal (T0) ke T1, tabelnya di `hackathon_2026-12-18/catatan.md`
- [ ] Temuan kunjungan Putri Cempo (Sabtu pagi) sudah dipertimbangkan untuk slide 2 atau permintaan di slide 8
- [ ] Almamater dibawa (dresscode saat final presentation)
- [ ] Rekaman layar demo ±50 detik ada di laptop
- [ ] `[ ___ ]` sudah terisi dari data asli, atau kalimat cadangannya sudah dihafal
- [ ] Aplikasi dibuka sekali sebelum giliran (data termuat, badge label benar: `uji` atau `contoh`)
- [ ] Mode pesawat / WiFi mati tidak masalah (aplikasi offline)
- [ ] Video animasi v2 ada di laptop sebagai cadangan
- [ ] Latihan dengan stopwatch minimal 3 kali; target 4:45, sisakan 15 detik
