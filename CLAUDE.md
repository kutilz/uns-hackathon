# DIGESTRA — UNS Innovation Hackathon 2026

Berkas pendaftaran tim DIGESTRA untuk UNS Innovation Hackathon 2026 (Energy Track,
**Sub-tema B**: Pengelolaan Sampah dan Ekonomi Sirkular untuk Energi dan Produk Bernilai).

DIGESTRA = digester anaerob 1 tote IBC (1.000 L) + kontroler ESP32 + analitik AI di
Raspberry Pi, mengolah sisa pangan SPPG Cibabat 3 (Cimahi) jadi biogas untuk kompor.
Turunan dari proyek **SafeServe** (`../safeserve`, hibah EPICS in IEEE USD 6.450,
Agu 2026, mitra dan PI yang sama). Lihat bagian "Hubungan dengan SafeServe".

**Repo ini PRIVAT.** Dokumen memuat NIK, NIM, NIP, alamat rumah, dan nomor HP anggota.
Jangan push ke remote publik.

## Berkas

| Berkas                                   | Isi                                                                  |
| ---------------------------------------- | -------------------------------------------------------------------- |
Hanya versi terbaru tiap dokumen yang disimpan (dirapikan 30 Nov 2026; versi lama ada di
riwayat git commit 44f9b47 atau sudah dibuang).

| Berkas / folder                          | Isi                                                                  |
| ---------------------------------------- | -------------------------------------------------------------------- |
| `pendaftaran_2026-11-09/`                | Berkas pendaftaran final (9 Nov): `Proposal DIGESTRA.docx`, `Dokumen Teknis DIGESTRA.docx` (jaringan modul Tote/Drum/Mini + AI pembagi umpan), PDF-nya di `pdf/` (= berkas yang dikirim). Catatan 10 Des: paragraf kategori di `Dokumen Teknis DIGESTRA.docx` sudah diganti ke 4 kategori Perban + non-pangan, jadi docx tidak lagi sama dengan PDF; versi kiriman ada di git `2e2599c`. `build/`: `gambar1_arsitektur.py` (Gambar 1; `--teknis` untuk versi dokumen teknis), `gambar_peta_ai.py`, `export_pdf.ps1` (docx → PDF lewat Word) |
| `pendanaan_TOP30/`                       | Proposal pendanaan fakultas TOP 30 (versi revisi)                     |
| `capstone_2026-11-28/`                   | Capstone luring Surakarta 28 Nov: `DIGESTRA_Lembar_Kerja_update.docx` (Lembar 1–5, versi terbaru), `pengumpulan/` (PDF per lembar `DIGESTRA_02.pdf` + contoh folder `Logbook Digestra`), `materi/` (PPT/PDF pemateri), `transkrip_mentoring/` (sesi Pak Ben), `arsip_chat/` (chat claude.ai pendamping) |
| `pitch/`                                 | `DIGESTRA_PitchDeck_8slide_rev.pptx` (deck terbaru, batas 8 slide; slide 8: "Sebelum final" + 18–20 Des); `naskah_pitch.md` (rundown 5 menit + naskah per slide + aba-aba demo, versi 3/7 menit, daftar "jangan diucapkan"; angka uji masih `[ ___ ]`); `animasi/` (animasi v2 + skrip Blender + model `biodigester 1 tote.glb`) |
| `prototipe_3d/`                          | Model 3D Three.js prototipe hackathon (3 sel 30 L + stasiun timbang + meja demo) untuk estimasi dimensi total, plus tata letak **booth 1,5 × 1,5 m** (12 Des; 1 sel vs 3 sel, gambar di `hackathon_2026-12-18/booth_*_sel.png`). Buka `digestra_prototipe_3d.html` (offline); sumber di `src/`, build `npm run build` |
| `perakitan/`                             | Panduan rakit: `daftar_alat_perakitan.md`, `pinout_solder.md`, `pengaduk/` (impeller cetak, FreeCAD), `casing/` (16 Des: box stasiun timbang untuk PCB lubang 18×13 cm dengan 5 tombol arcade 30 mm (navigasi menu: MENU/KEMBALI ▲ ▼ OK TARE) + TFT, dan casing modul pH HW-828 ×3; dinding 1,2 mm + rusuk untuk Bambu P2S). Ukuran di `casing/buat_casing.py`, jalankan lewat `freecadcmd`; tinggi tombol, TFT, dan sumbu BNC masih estimasi. Lihat `casing/README.md` |
| `firmware/`                              | Firmware ESP32 (PlatformIO, 9 Des): env `sel_a/b/c` (pH PH-4502C, DS18B20, BMP280, motor aduk D4184) dan `timbang` (HX711, menu di TFT ST7735S 1,8" SPI + 5 tombol navigasi sejak 16 Des, kategori dipilih di layar, RTC); semua pin di `include/pins.h` (usulan, belum dicek ke rangkaian). `logger/digestra_logger.py` MQTT/Serial → CSV format logbook; `pi/` Mosquitto + service. Panduan di `firmware/README.md`. Firmware tidak mengendalikan pemanas dan tidak subscribe MQTT (AI tidak menyentuh aktuator) |
| `booth/`                                 | Layar pameran (17 Des): server Node di laptop + layar laptop, iPad, LCD alat (`firmware` env `timbang_booth`), dikendalikan dari panel HP `/hp` (skenario, timbang, pilihan layar). **Semua angka simulasi**; layarnya sengaja tanpa tulisan "simulasi", jadi wajib disampaikan lisan di awal. Jalankan `mulai.bat`; tiap layar tetap jalan sendiri kalau putus. Lihat `booth/README.md` |
| `dashboard/`                             | Dasbor demo/booth (HTML/JS offline, buka `index.html`): Peringatan Dini (pH A/B/C, selang peringatan vs alarm biasa, pratinjau WA), Timbang & Laporan Perban, Gas & Dampak. Data dari `tools/build_dataset.py` (log ESP32 + Logbook); log sekarang masih **contoh**, ganti `--label uji` setelah ada log asli. Lihat `dashboard/README.md` |
| `app/`                                   | Aplikasi (9 Des): UI dasbor dirombak di `www/`, dibungkus Capacitor 8 (APK Android, `npm run build:android`) dan Electron (exe Windows portable, `npm run build:win`). Data bawaan atau alamat Pi di Setelan (`http://<pi>:8000/dataset.js`). `dashboard/` lama tetap sebagai cadangan. Lihat `app/README.md` |
| `web/`                                   | Web pitching (10 Des), live di **https://digestra.pages.dev** (Cloudflare Pages; Vercel tim kutilz diblokir fair-use): landing minim teks + `/demo/` (salinan `app/www`, DATA CONTOH) + unduh APK + video animasi + QR. Sumber `web/src/`, rakit `python web/build.py` → `web/public/` (gitignored), deploy `npx wrangler pages deploy web/public --project-name digestra --branch main`. Deploy **hanya** `web/public/`. Zip Windows (125 MB) di GitHub Release repo publik `kutilz/digestra-app` (isi berkas rilis saja) |
| `brand/`                                 | Logo DIGESTRA sebagai kode (9 Des): `make_logo.py` trace tanda dari `sumber/logo_chatgpt.png` (potrace) + wordmark Montserrat → SVG (mark/lockup/icon, biru `#2358A4` & putih), `render_png.js` → PNG/PDF, `pelat_nama.py` → pelat nama DGS-M30 (spek belum terukur = `[ ___ ]`). App, dasbor, ikon APK/exe, deck slide 1, dan overlay animasi memakai logo ini; app/dasbor sudah berpalet biru. Lihat `brand/README.md` |
| `ai/`                                    | Lapisan AI (9 Des, Python, jalan di Pi tanpa internet): `python -m digestra_ai evaluasi/pantau/harian/laporan/lanjutan`. Peringatan dini CUSUM gas (acuan Sel A hari yang sama) + slope pH 48 j vs alarm pH < 6,5; resep Sel B (LP HiGHS, batas OLR ≈ 200 g); prediksi sisa H+1 per menu; rekap timbang; pesan WA ke outbox (tidak dikirim). Ambang **dibekukan 9 Des** di `konfig.json`, jangan disetel ke hasil Sel C. Model 2027 (GPR/LightGBM/logistik) terkunci. Pada data contoh: selang 13,4 jam, bukan 31,4 (gas manual 1×/hari). Lihat `ai/README.md` |
| `kunjungan_sppg_2026-12/`                | Kunjungan SPPG Cibabat 3 jelang final (rencana Selasa/Rabu 8–9 Des): `LOI_dan_Lembar_Kunjungan_SPPG.docx/.pdf` (hlm. 1 surat pernyataan dukungan untuk ditandatangani Kepala SPPG, butir dicentang; hlm. 2 lembar wawancara + timbang + dokumentasi, pegangan tim). Dibuat `buat_kunjungan.py`; kalau sudah diedit di Word, jangan dibuat ulang |
| `hackathon_2026-12-18/`                  | Hackathon 3 hari 18–20 Des (info panitia 11 Des): `catatan.md` (diperbarui 17 Des: perubahan info 16 Des, 4 orang yang berangkat, barang bawaan, tabel T0 → T1, SPJ, booth, pitching, dresscode, kamar, kunjungan Putri Cempo), `More Info UNS Innovation Hackathon.pdf`, `RUNDOWN PESERTA 3 DAYS.xlsx`, `PEMBAGIAN KUNJUNGAN MITRA.xlsx` |
| `riset/`                                 | Catatan riset sumber dengan label keyakinan [T]/[S]/[X]. `kajian_2026-12-05/`: kajian jelang final (`01_` prediksi rubrik demo day + rundown + bank pertanyaan, `02_` profil problem owner/mentor/juri, peta pesaing Tema 02, skor pesimis, positioning Solo), ringkasan guidebook hackathon saudara, indeks sumber pemenang. PDF Panduan DHK di sana tidak di-commit |
| `Guidebook Lomba Hackathon UNS 2026.pdf` | Guidebook resmi. **Tidak di-commit** (40 MB); ringkasan di bawah     |

`git diff` pada .docx menampilkan teks lewat pandoc. Setelah clone, set sekali:
`git config diff.pandoc.textconv "pandoc --to=plain --wrap=none"`.

## Fakta lomba (dari guidebook; jangan ditulis ulang dari ingatan)

- **Deadline pendaftaran: diperpanjang sampai Senin 9 Nov 2026, 16.00** (awalnya 7 Nov).
- Penyelenggara: Unit Hilirisasi & Komersialisasi Produk Penelitian, LPPM UNS, skema
  Program Hilirisasi Riset Strategis Kemdiktisaintek. Tema: *Akselerasi Solusi Deeptech
  EBT Berbasis AI Menuju Kemandirian Energi*.
- Problem owner resmi: **DLH Kota Surakarta** dan **Disperinaker Kab. Sukoharjo**, plus
  tenant energi Inkubator Bisnis UNS Innovation Hub.
- Target hasil Sub-tema B: prototipe diuji pada sampel sampah/limbah nyata, disertai
  **data kapasitas olah, akurasi pemilahan, atau nilai ekonomi hasil olahan**.

### Syarat tim
- 3–6 orang. Wajib minimal 1 **dosen sebagai ketua**: dosen tetap yang dibuktikan
  **NIDN/NIDK/NUPTK di PDDIKTI**, bidang relevan, berperan sebagai mentor.
- Mahasiswa aktif, hanya boleh di 1 tim. TKT diutamakan **3–6**.
- Peran wajib dijelaskan: Koordinator teknis; Koordinator bisnis & hilirisasi;
  Koordinator validasi pengguna; Koordinator operasional/regulasi (opsional, relevan
  untuk tema energi).
- Mitra industri sebagai co-innovator (jika ada): jelaskan perannya (pemilik masalah,
  pemasok data, penyedia fasilitas uji, atau calon pengguna awal).

### Dokumen pendaftaran
1. Daftar riwayat hidup ketua + semua anggota (tanpa template)
2. Portofolio/sertifikat (opsional, nilai tambah)
3. Pakta Integritas (Lampiran 2), ditandatangani semua anggota: orisinalitas, **belum
   pernah memenangkan pendanaan/kompetisi sejenis dalam 2 tahun terakhir**, komitmen ikut
   semua rangkaian
4. Bukti purwarupa/desain awal (foto, desain, hasil uji awal, atau gambar 3D)
5. Proposal purwarupa awal, **maks. 3 halaman A4** (Lampiran 1, format Lampiran 3).
   Di template: Deskripsi Inovasi maks. 2 halaman, Pembagian Tugas maks. 1 halaman.

### Kriteria penilaian dokumen
1. Kejelasan problem statement dan kekonkretan masalah
2. Bukti/basis kebutuhan pengguna (data atau hasil diskusi dengan mitra)
3. Kesesuaian kompetensi dan komposisi tim dengan tantangan
4. Kesiapan awal hilirisasi, termasuk dukungan/minat mitra industri atau pengguna

### Timeline
Seleksi administrasi & substansi 8 Nov · Essential Training (60 tim) 14 Nov ·
Problem-Owner Clinic (30 tim) 20 Nov · Practitioner Training 21 Nov · Capstone
Prototyping 28 Nov · **Hackathon (30 tim) 4–6 Des 2026** · Inkubasi Jan–Mei 2027.
(Tanggal di guidebook belum menyesuaikan perpanjangan pendaftaran.)

**Status: DIGESTRA lolos TOP 60 semifinalis** (pengumuman di portal, keikutsertaan sudah
dikonfirmasi). Essential Training via Zoom: **Sabtu 14 Nov 2026, 08.30–15.10 WIB**
(pembekalan) dan **Minggu 15 Nov 2026, 08.30–12.00 WIB (pitching)**. Tautan Zoom dikirim
ke email ketua tim dan grup WhatsApp TOP 60.

**Update 19 Nov 2026: DIGESTRA lolos TOP 30 finalis.** Konfirmasi Bersedia/Tidak Bersedia di
portal paling lambat **Sabtu 21 Nov 2026, 12.00 WIB**. Jadwal baru (menggantikan guidebook):
Problem Owner Clinic + Practitioner Training + Capstone Project **28–30 Nov 2026** dan
Hackathon **11–13 Des 2026**, semua luring di Surakarta (2 kali berangkat); Inkubasi daring
Jan–Mei 2027. **Koreksi user 24 Nov 2026: jadwal yang berlaku 27–28 Nov (perjalanan 26–29 Nov)
dan Hackathon 4–6 Des (perjalanan 3–7 Des)**, sesuai proposal pendanaan fakultas
(`Proposal TOP30 UNS Innovation Hackathon 2026.docx`). **Update user 29 Nov 2026 (berlaku, menggantikan
semua tanggal di atas): batas akhir prototyping 10 Des 2026, Hackathon day 11–13 Des 2026.** **Update user 9 Des 2026 (berlaku): Hackathon diundur ke 18–19–20 Des 2026; batas prototyping baru belum diketahui.** **Info panitia 11 Des 2026: 3-Day Hackathon Jumat–Minggu 18–20 Des 2026 di The Royal Surakarta Heritage, luring; penginapan ditanggung panitia, transport ditanggung peserta. Day 1 09.00 loading prototipe + verifikasi SPJ; Day 2 kunjungan mitra pagi, pitching Tema 02 16.15–18.05; Day 3 awarding 10.00. Detail di `hackathon_2026-12-18/catatan.md`.** **Info panitia 12 Des 2026: pitch 5 menit + 5 menit TJ + 1 menit transisi, dibawakan 1 orang; booth 1,5 × 1,5 m, meja 120 × 51 × 80 cm, stopkontak 2 A (±440 W, 3 pemanas 300 W tidak bisa menyala); wajib video demo/uji 1–3 menit kalau tidak bisa uji langsung; SPJ: SPTJM asli, RAB awal, RAB perubahan, kuitansi bertanda tangan, invoice asli.** **Info panitia 16 Des 2026: DIGESTRA masuk rombongan DLH Kota Surakarta, kunjungan ke TPA Putri Cempo Sabtu 19 Des (wajib payung, sandal, masker); TV booth dihapus, bawa laptop sendiri; penilaian membandingkan proposal awal (T0) dengan T1 setelah dana prototipe dan pitching final; check-in Jumat 14.00. Yang hadir 4 orang: Nando, Dauzan, Pixel, Ilyasa.** Capstone luring
28 Nov sudah lewat (`capstone_2026-11-28/`). Pakta Integritas TOP 30 (template di Downloads, bermeterai, ditandatangani ketua
+ anggota): transport dan akomodasi **ditanggung peserta/instansi asal**; dana Rp4,5 jt
**dilarang** untuk transport/akomodasi/honor, wajib SPJ; absen tanpa alasan sah (sakit/musibah,
bukti ≤1×24 jam sebelumnya) dapat dianggap mundur; pelanggaran pakta → diskualifikasi,
kembalikan dana, daftar hitam Kemdiktisaintek dan LPDP. Pakta TOP 30 tidak memuat klausul
"belum pernah menang pendanaan sejenis".

### Intel jelang final (kajian 5–6 Des 2026, `riset/kajian_2026-12-05/`)
Ini **inferensi**, bukan pengumuman panitia UNS. Pakai sebagai pegangan, sebut statusnya kalau dikutip.
- UNS adalah 1 dari 20 hackathon skema Pendanaan Hackathon Deeptech 2026 (DHK Kemdiktisaintek + LPDP).
  UMS menulis bobotnya "mengikuti rubrik nasional". **Prediksi rubrik demo day** (skor 1–4, ≥3 juri):
  Fungsionalitas 25, Kesesuaian masalah–solusi 20, Inovasi 15, Dampak & skalabilitas 15, TKDN & KI 10,
  Kesiapan hilirisasi 10, Presentasi 5. Pola UMS: NA = 0,2 proposal + 0,8 demo, ambang 2,80.
- Tema 02 berisi **10 tim** (139 proposal → 30 finalis). Klaster WtE: Syncoal, PITARA, GASIKOM, PlasmaFuels,
  DIGESTRA. Pemilahan AI: Delta-Waste, SirkuLarp. Upcycling: Lamina Tech, SPAMCAT, Fiscycle. Isi solusi
  mereka belum diketahui.
- Deck Disperinaker ("5 Gerbang Validasi"): problem statement wajib data kuantitatif, pitch maks 8 slide,
  tiap klaim berbukti, TKT jujur, purwarupa cukup membuktikan **1 klaim fungsional**. Dr. Faisal (Tema 03):
  AI wajib dibandingkan dengan metode non-AI. Rasio yang dipakai Pak Budi: ±0,1 Nm³ biogas/kg sisa makanan.
- Lubang terbesar menurut kajian: mitra di Cimahi sedangkan problem owner di Solo/Sukoharjo; sisa SPPG se-Solo
  < 1% timbulan Putri Cempo; angka 25 kg/hari belum ditimbang. Kajian menyarankan The Ask ke DLH (1 SPPG +
  1 kelurahan sebagai titik uji) dan jalur limbah cair industri etanol Bekonang sebagai roadmap saja (selalu
  sebut "limbah industri etanol", bukan "ciu").
- Deck Disperinaker menulis live demo 18–20 Des. **Update user 9 Des 2026: Hackathon memang diundur ke 18–20 Des.**

Hadiah per sub-tema: Juara 1 Rp40 jt, Juara 2 Rp30 jt, Juara 3 Rp12 jt; 30 tim dapat
dana pengembangan prototipe Rp4,5 jt.

Manfaat per tingkat (guidebook hlm. 10): TOP 60 dapat bootcamp, LMS, dan sertifikat. TOP 30
dapat tambahan dana pengembangan prototipe, Final Pitch, dan business matching. **Inkubasi
1-on-1 (Jan–Mei 2027) hanya untuk TOP 3.** Guidebook tidak menyebut tanggal pengumuman juara.

## Tim (sesuai proposal)

| Nama | Asal | Peran di proposal |
| --- | --- | --- |
| Ayu Laksmi Padmadewi, S.T., M.T. | Dosen UPI | Ketua / dosen pembimbing |
| Nando Febriano Seva | Teknik Energi Terbarukan UPI | Koord. teknis: proses biogas & integrasi |
| Ilyasa Nafan Faza | Pend. Teknik Otomasi Industri UPI | Instrumentasi & pengaman (interlock) |
| Pixel Muhammad Januar Rizqi | Teknik Elektro UPI | Kelistrikan & PCB |
| Dauzan Zaldy Saputro | Informatika ITENAS | IoT, data, AI |
| Rasya Arfa Alveriyan | Ilmu Ekonomi UNDIP | Keekonomian, mitra, validasi pengguna |

Mitra: SPPG Unit Kota Cimahi – Cimahi Utara (Cibabat 3), Badan Gizi Nasional.

## Hubungan dengan SafeServe

SafeServe (`../safeserve/CLAUDE.md`) adalah sistem dua subsistem (keamanan pangan +
digester anaerob) di SPPG yang sama, didanai EPICS in IEEE. DIGESTRA mengambil
subsistem digester, mengecilkan skala ke 1 tote, dan menambah lapisan AI (prakiraan
produksi, deteksi anomali, dukungan keputusan). Komponen yang tumpang tindih: Atlas
EZO-pH/RTD, SPEC DGS-H2S, scrubber iron-sponge, solenoid NC, kantong gas 200 L,
Raspberry Pi edge.

Dua hal yang harus dijaga konsisten:
- **Pakta integritas** menyatakan belum pernah memenangkan pendanaan sejenis dalam 2
  tahun. Hibah EPICS untuk SafeServe perlu dipertimbangkan terhadap klausul ini.
- **Tidak boleh double funding.** Anggaran EPICS terikat BOM yang disetujui; dana
  hackathon jangan dipakai untuk line item yang sama tanpa pemisahan yang jelas.

## Konvensi

- Proposal dan dokumen teknis diedit langsung di Word (skrip build v2 sudah dihapus). Penomoran
  gambar/tabel manual; setelah edit, cek ulang nomor rujukan dan batas halaman proposal (butir 6
  pas di halaman 4–5, Tabel 1 tidak terpotong).

- Teks dokumen: Bahasa Indonesia baku, angka desimal pakai koma (0,97 m³/hari).
- Semua angka produksi biogas adalah **hasil simulasi** sampai digester mini 30 L
  menghasilkan data. Jangan menulisnya sebagai hasil pengukuran.
- Fungsi keselamatan (katup NC, water seal, termostat) deterministik dan independen
  dari AI. Klaim ini dipakai di proposal dan dokumen teknis; jangan dilemahkan.
