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
| `Proposal_DIGESTRA_Final_clean.docx`     | Proposal (sampul, lembar identitas, substansi, pakta integritas)     |
| `Dokumen_Teknis_DIGESTRA_Final_clean.docx` | Lampiran "Desain dan Status Pengembangan" (P&ID, PCB, simulasi, AI) |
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

Hadiah per sub-tema: Juara 1 Rp40 jt, Juara 2 Rp30 jt, Juara 3 Rp12 jt; 30 tim dapat
dana pengembangan prototipe Rp4,5 jt.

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

- Teks dokumen: Bahasa Indonesia baku, angka desimal pakai koma (0,97 m³/hari).
- Semua angka produksi biogas adalah **hasil simulasi** sampai digester mini 30 L
  menghasilkan data. Jangan menulisnya sebagai hasil pengukuran.
- Fungsi keselamatan (katup NC, water seal, termostat) deterministik dan independen
  dari AI. Klaim ini dipakai di proposal dan dokumen teknis; jangan dilemahkan.
