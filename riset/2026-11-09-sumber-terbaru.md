# Riset sumber terbaru untuk DIGESTRA (9 Nov 2026)

Dikumpulkan untuk memperbarui gagasan sebelum deadline pendaftaran 9 Nov 16.00.
Label keyakinan: **[T]** = dibaca langsung dari sumber primer, **[S]** = dari ringkasan
hasil pencarian / berita sekunder (cek dulu sebelum dikutip), **[X]** = belum
terverifikasi, jangan dikutip.

## Ringkasan: apa yang berubah pada gagasan

1. **Masalahnya sudah jadi regulasi yang ditegakkan, bukan sekadar potensi.**
   Perban BGN 1/2026 berlaku sejak 11 Feb 2026 dan punya sanksi sampai penghentian
   permanen (Pasal 17). Penegakannya nyata: 8 SPPG di Solo di-suspend Juni 2026
   (soal IPAL). Ini menaikkan urgensi problem statement.
2. **Estimasi 25 kg/hari dari SPPG Cibabat 3 sekarang punya pembanding resmi.**
   Kepala DLH Kota Bandung menyebut 20–30 kg/hari per SPPG. Bukti kebutuhan pengguna
   (kriteria penilaian #2) jadi lebih kuat.
3. **Pesaing utamanya kompos dan maggot, karena keduanya disebut eksplisit di
   regulasi.** Biogas tidak disebut sama sekali di Perban BGN 1/2026. Proposal wajib
   menjawab "kenapa bukan kompos/maggot?". Jawabannya: sisa pangan basah dan berminyak.
   Pemerintah sendiri menyebut limbah cair berlemak sebagai tantangan utama maggot.
4. **Kewajiban pencatatan berat sampah adalah peluang fitur.** Pasal 6 dan 10
   mewajibkan pencatatan berat per kategori dan pelaporan ke pemda. Load cell dan data
   logger DIGESTRA bisa membuat laporan itu otomatis. Data yang sama dipakai AI.
5. **Literatur mendukung pendekatan AI dengan data kecil.** Tisocco dkk. (2026) menunjukkan
   LSTM setara ADM1 sederhana hanya dengan input jumlah umpan. Deteksi dini
   ketidakstabilan (asidifikasi) adalah topik riset aktif (Liu dkk., 2025). Kami tidak
   menemukan studi federated/fleet learning lintas banyak digester kecil. Ini celah
   kebaruan untuk varian modular, tapi klaimnya harus hati-hati.
6. **Data skala rumah tangga mendukung angka kita dan juga memberi peringatan.**
   HomeBiogas 2.0 di Nepal: ~201 L/hari, setara ~3,06 kg LPG/bulan. Angka ini cocok
   dengan hitungan "2 kg sisa makanan ≈ 1 tabung 3 kg/bulan". Tapi umpan sisa dapur
   saja menurunkan pH sampai perlu kotoran ternak. Di Ethiopia hanya 30% digester rumah
   tangga yang berfungsi tanpa masalah berarti. Kesimpulannya, AI penasihat umpan
   memang dibutuhkan, dan pemasangan per rumah sebaiknya fase lanjut.
7. **Konteks Solo cocok untuk "olah di sumber".** TPA Putri Cempo menerima ±405 t/hari
   (2023), 71% organik. PLTSa operator SCMPP baru mengolah ~60 t/hari dari target 200
   t/hari. KLH sudah memberi komposter ke 2 SPPG di Surakarta (Jan 2026).

## 1. Regulasi: Peraturan BGN No. 1 Tahun 2026 [T]

Judul: *Sisa Pangan, Sampah, dan Air Limbah Domestik Program Makan Bergizi Gratis*.
Ditetapkan 11 Feb 2026 (Dadan Hindayana). Dasar: Perpres 115/2025 Pasal 39 ayat (4).
Teks dibaca dari PDF resmi peraturan.go.id.

| Pasal | Isi | Relevansi DIGESTRA |
| --- | --- | --- |
| 2 | SPPG bertanggung jawab atas sisa pangan, sampah, air limbah; **dapat bekerja sama dengan pemda dan/atau pihak ketiga** | DIGESTRA bisa masuk sebagai pihak ketiga |
| 6 (3) | Data sisa pangan wajib: tanggal, **berat per kategori (kg)**, berat total, keterangan | Load cell + logger otomatis |
| 10 (2) | Pengelolaan sampah dengan **prinsip ekonomi sirkular** | Biogas + digestat = sirkular |
| 10 (3) e | Perencanaan mencakup **sarana pengomposan dan budidaya maggot** secara mandiri atau kerja sama | Pesaing yang disebut eksplisit |
| 10 (6)–(7) | Hitung dan catat volume/berat sampah per jenis; laporan ke pemda | Laporan otomatis |
| 14 (2) d | Sarana minimum SPPG termasuk **sarana pengomposan** | Posisikan DIGESTRA sebagai pelengkap untuk fraksi basah |
| 17 | Sanksi: teguran tertulis, penghentian sementara, penghentian permanen | Urgensi |
| 18 | Pendanaan dari **APBN, APBD**, dan sumber sah lain | Jalur pembeli/hilirisasi |

**Kategori resmi (dibaca ulang dari PDF, 29 Nov 2026) [T]:**
- Lampiran A (sisa di dapur SPPG) dan Lampiran B (sisa dari wadah/ompreng yang kembali):
  kolom "Berat per Kategori (kg)" hanya **4 kategori**: Sumber Karbohidrat, Sumber Protein,
  Sayur, Buah; lalu Total (kg) dan Keterangan Bahan Sisa. **Tidak ada "5 kategori"** di
  Perban. "5 kategori" di Dokumen Teknis v2 adalah kategori operasional DIGESTRA.
- Pasal 3 (1): jenis sisa pangan = segar, olahan, olahan siap saji. Pasal 11 (1): jenis
  sampah = organik, anorganik, residu, mengandung B3.
- Pasal 17 sanksi: teguran tertulis, penghentian operasional sementara, penghentian
  permanen. **Tidak menyebut penghentian pendanaan.**
- Pelaporan ke pemda ada di Pasal 10 (7) (pengelolaan sampah), bukan Pasal 6. Pelaporan
  penyelamatan pangan lewat platform Stop Boros Pangan (Pasal 8).
- Pasal 19: berlaku sejak diundangkan; PDF hanya memuat tanggal ditetapkan 11 Feb 2026.

Catatan: Pasal 7 (penyelamatan pangan) membolehkan makanan layak disalurkan ke
masyarakat. Hierarkinya cegah → selamatkan → olah, jadi biogas berada di urutan
setelah pencegahan dan penyelamatan. Tulis begitu di proposal supaya tidak terkesan
"mendorong sisa makanan".

## 2. Timbulan sampah SPPG

- **[T] DLH Kota Bandung (detikJabar, 6 Mei 2026):** Kepala DLH Darto menyebut 20–30
  kg/hari per SPPG, total 50–60 t/hari dari SPPG di Kota Bandung, mayoritas organik,
  masih dibuang ke TPA Sarimukti. DLH mendorong pengolahan mandiri dan compost pit di
  tiap SPPG. (Artikel menyebut 270 SPPG menurut data BGN, tapi Darto menghitung dengan
  200 SPPG. Pakai angka per SPPG saja.)
- **Hitungan konservatif untuk proposal:** 19.188 SPPG (BGN, Jan 2026, sudah ada di
  ref [1]) × 20–30 kg = **±380–580 ton/hari**. Semua komponennya bersumber.
- **[S] Menteri LH Hanif:** timbulan MBG 2.000–3.500 t/hari (VOI). Halaman tidak bisa
  dibuka (403), jadi tanggal dan konteks belum dicek.
- **[S] KLH (Sep 2025):** 800 t/hari, berbasis target 30.000 SPPG.
- **[X] Walhi 25–50 g/porsi → 1.425–2.850 t/hari dan 27.022 SPPG per 4 Okt 2026.**
  Tidak ditemukan di sumber yang diklaim. Jangan dikutip.
- **[X] Tempo "200–300 kg/SPPG/hari".** Bertentangan 10× dengan DLH Bandung.
  Jangan dikutip.
- **[S] Jumlah SPPG terbaru:** total November 2026 belum ketemu. BGN mengaktivasi ±1.460
  SPPG di Oktober dan 953 SPPG baru pada 4–5 Nov 2026 (CNN Indonesia).
- **[S] Risiko volume umpan:** BGN menguji MBG prasmanan di 62–66 SPPG, target
  1.000–5.000 dapur akhir 2026. Sisa piring bisa turun, sisa persiapan tetap ada.
  Argumen untuk desain modular yang bisa diskalakan turun.

## 3. Pesaing dan inisiatif serupa

- **[T] KLH, 15 Jan 2026:** Wamen LH menyerahkan 3 komposter ke masing-masing SPPG
  Banyuanyar dan SPPG Busukan, **Surakarta**.
- **[S] ITB (Pikiran Rakyat, 28 Jun 2026):** pelatihan pengolahan sampah organik
  **berbasis biodigester** di SPPG Cimaung 03, Kab. Bandung, untuk 20 pekerja dapur.
  Artikel 403, jadi detail unit belum dicek. Ini pesaing atau prior art terdekat.
  Pembeda DIGESTRA: instrumentasi, interlock keselamatan, data, dan AI.
- **[S] DKI Jakarta:** sampah organik SPPG dibawa ke TPS 3R lalu ke pegiat maggot BSF.
- **[S] Pemerintah (Bisnis, 28 Apr 2026):** KLH mengkaji maggot skala besar untuk limbah
  MBG. Tantangan utamanya **limbah cair berlemak**.
- **[S] Bank sampah kewalahan** menangani limbah MBG (RRI Semarang, Feb 2026).
- **[S] Surabaya:** ±60 rumah maggot, 12 TPS 3R (Juli 2026).

## 4. Konteks problem owner

**DLH Kota Surakarta**
- [S] TPA Putri Cempo: 404,7 t/hari (2023), komposisi 71% organik (studi kampus berbasis
  data DLH). Angka 2026 belum ditemukan.
- [S] PT SCMPP (PLTSa Putri Cempo) baru mengolah ±60 t/hari, target 200 t/hari, MoU
  awal 545 t/hari. DLH dan DPRD Solo sedang mengevaluasi (RRI Surakarta, Agu 2026).
- [S] Wali Kota Respati menjadikan MBG dan pengelolaan sampah program prioritas RKPD
  2026 (RRI, Mar 2026). 8 SPPG Solo di-suspend Juni 2026 karena IPAL.

**Disperinaker Kab. Sukoharjo** (limbah UMKM)
- [S] Limbah ciu/etanol Bekonang (Polokarto, Mojolaban) mencemari Kali Samin dan
  Bengawan Solo. DLH Sukoharjo sudah menyurati produsen (detikJateng, 2024).
- [S] ±312 unit usaha tahu di Sukoharjo (data lama, dikutip laporan Undip).
- Catatan teknis: vinasse ciu dan whey tahu adalah **limbah cair** volume besar dan
  butuh tipe reaktor berbeda (mis. UASB), bukan digester sisa makanan padat. Sebut
  sebagai arah ekspansi, jangan diklaim desain saat ini cocok.

## 5. LPG

- **[S] IEEFA, Briefing Note Juli 2026:** konsumsi LPG 2025 sebesar 9,24 juta ton, lebih
  dari 80% impor. Ini menggantikan angka ESDM di ref [6] proposal.
- [S] Subsidi LPG 3 kg: outlook 2026 ±Rp90,4 T; RAPBN 2027 Rp114,1 T (Jakarta Post,
  Sep 2026). CNBC (5 Mei 2026): harga LPG 3 kg tidak berubah sejak 2007, subsidi ±Rp87
  T/tahun. Angka antarsumber berbeda; kutip satu sumber saja dan sebut tahunnya.
- Implikasi: nilai LPG bagi negara besar karena impor dan subsidi. Nilai per rumah
  tangga kecil karena LPG 3 kg disubsidi. Pitch ekonomi sebaiknya di level SPPG/pemda,
  bukan per rumah.

## 6. Digester skala kecil / rumah tangga

- [S] **HomeBiogas 2.0, tesis Pulchowk Campus (Nepal):** unit 2 m³ (ruang digester 1.200 L,
  kantong gas 800 L), umpan kotoran sapi + sisa dapur. Rata-rata 201 L biogas/hari,
  CH₄ 58,1%, setara ±3,06 kg LPG/bulan. **Umpan sisa dapur saja menurunkan pH sehingga
  perlu tambahan kotoran sapi.**
- [S] Cornell M.Eng. (reaktor 9 L sisa dapur): VFA menumpuk setelah satu waktu retensi.
  Beban harus dibatasi.
- [S] Ethiopia (tesis AAU): hanya ±30% digester rumah tangga berfungsi tanpa masalah
  berarti (umpan kotoran sapi).
- Implikasi: kegagalan utama digester kecil terjadi saat operasi (overfeeding,
  asidifikasi, ditinggalkan), bukan saat konstruksi. Itulah ruang AI "penasihat umpan".

## 7. AI untuk digester anaerob

- **[T] Tisocco dkk. 2026**, *Environ. Sci. Ecotechnol.* 29:100662: ADM1-R3 vs random
  forest vs LSTM di plant skala penuh Denmark (latih 2023, uji 2024). LSTM menyamai ADM1
  **hanya dengan input jumlah umpan**, tapi waktu latihnya 141× lebih lama. NSE harian
  0,54–0,63, mingguan 0,70–0,84. Mendukung strategi "model fisik sebagai baseline + ML",
  dan angka NSE ini realistis sebagai target.
- **[T] Liu dkk. 2025**, *Renew. Sustain. Energy Rev.* 224:116101: review deteksi,
  prediksi, dan kendali ketidakstabilan AD (asidifikasi, inhibisi amonia), termasuk
  peran ML untuk peringatan dini. Abstrak tidak menyebut algoritma spesifik.
- [S] Rutland dkk. 2023, *Bioengineering*: systematic review ML di AD.
- [S] Studi FOS/TAC soft sensor dengan ML (*Molecules* 2025, 30:1092), tapi di sistem
  bio-elektrokimia, jadi transfernya terbatas.
- [S] Transfer learning untuk prediksi biogas di IPAL (*Expert Systems*, exsy.70235):
  hasil sangat bergantung pada strategi transfer.
- Celah: penelusuran kami tidak menemukan federated/fleet learning lintas banyak
  digester kecil. Tulis "belum banyak dieksplorasi", bukan "belum pernah ada".

## Usulan pembaruan daftar pustaka proposal

- Ganti [2] (siaran pers) dengan teks resmi: Peraturan Badan Gizi Nasional Nomor 1 Tahun
  2026 tentang Sisa Pangan, Sampah, dan Air Limbah Domestik Program Makan Bergizi Gratis,
  ditetapkan 11 Februari 2026. https://www.peraturan.go.id/files/perbagi-no-1-tahun-2026.pdf
- Ganti [6] (ESDM Cilamaya) dengan IEEFA, "Solving Indonesia's LPG subsidy challenge
  requires induction, not swapping fuels," Briefing Note, Juli 2026.
- Tambah: R. Alhamidi, "SPPG di Bandung Sumbang 60 Ton Sampah Per Hari," detikJabar,
  6 Mei 2026. https://www.detik.com/jabar/berita/d-8476444/sppg-di-bandung-sumbang-60-ton-sampah-per-hari
- Tambah (dokumen teknis, bagian AI): S. Tisocco, S. Weinrich, H. B. Møller, A. J. Ward,
  L. Kilmartin, X. Zhan, and P. Crosson, "Machine learning vs. ADM1: Reliable biogas
  prediction with minimal data requirements in full-scale plants," *Environmental Science
  and Ecotechnology*, vol. 29, Art. no. 100662, 2026, doi: 10.1016/j.ese.2026.100662.
- Tambah: Z. Liu *et al.*, "Proactive detection, prediction, and control of instabilities
  in anaerobic digestion systems," *Renewable and Sustainable Energy Reviews*, vol. 224,
  Art. no. 116101, 2025, doi: 10.1016/j.rser.2025.116101.

## Tambahan saat menulis proposal v2 (9 Nov, 04.00–08.00)

- **[T] Template resmi** (uns.id/template-hackathon → folder Google Drive, "Final Lampiran 1
  _ Format Proposal Peserta Hackathon Deeptech.docx"): penomoran memang lompat dari butir 2
  ke butir 5. Butir 6 dan 7 wajib Times New Roman 12, spasi 1,15. Butir 6.1 harus memuat
  masalah, sasaran pengguna, bukti kebutuhan, target kinerja, dan potensi hilirisasi.
- **[T] TPA Putri Cempo 404,7 ton/hari (2023):** Balitbangda Kota Surakarta, *Executive
  Summary Kajian Dampak Pembangunan PLTSa di Kota Surakarta Tahun 2023*. Kebutuhan PLTSa
  545 t/hari. Angka "71% organik" **tidak ada** di dokumen ini, jadi jangan dikutip dari
  sumber ini.
- **[T] RRI Surakarta, 3 Agu 2026:** Wabup Karanganyar Adhe Eliana menegaskan dapur MBG di
  Karanganyar tidak boleh memakai LPG 3 kg ("gas melon"). Artikel tidak menyebut LPG
  penggantinya.
- **[S] Harga Bright Gas 12 kg di Jawa:** Rp220.000 (14 Jul 2026), lalu Rp218.000 (Agu 2026),
  menurut ringkasan pencarian. Halaman Bisnis.com 403, belum dibaca langsung.
- **[S] Konsumsi gas SPPG besar.** SPPG di Magelang yang memakai CNG menghabiskan ±800–1.000
  m³/bulan. Artinya biogas dari 25 kg sisa/hari hanya menutup sebagian kecil kebutuhan dapur
  SPPG. Ini dasar argumen "biogas lebih berarti di rumah tangga" di proposal v2.
- **[S] BGN dilaporkan melarang dapur MBG memakai komoditas bersubsidi** (termasuk LPG 3 kg).
  Sumber primer belum dicek.

## Belum dicari / masih terbuka

- Harga pasar pupuk organik cair (nilai digestat).
- Biaya angkut / retribusi DLH per ton (nilai pengalihan dari TPA).
- Jumlah SPPG di Kota Surakarta (pencarian 9 Nov tidak menemukan angka).
- Total SPPG nasional terbaru. Ringkasan Antara menyebut 21.102 unit per 19 Jan 2026 [S].
