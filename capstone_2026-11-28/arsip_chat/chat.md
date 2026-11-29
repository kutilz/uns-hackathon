# TPA di Indonesia — Arsip Chat

- **URL:** https://claude.ai/chat/edfcbea1-4f4b-457d-9aee-db3ae35d23eb
- **Terakhir diperbarui:** 2026-11-28 07:24 UTC
- **Konteks:** UNS Innovation Hackathon 2026 — tim DIGESTRA (Tema 02)
- **Diarsipkan:** 2026-11-29

> Catatan: pemanggilan tool (perintah Bash, baca file, web search) diringkas jadi satu baris *[tools: …]*. Teks percakapan disalin utuh.

---

### 🧑 Ilyas
Aku nitip file ini dulu mau minta buat bantu asistenin selama materi

*Lampiran: DIGESTRA_PitchDeck.pptx, Dokumen Teknis DIGESTRA.docx, Proposal DIGESTRA.docx, (PDF undangan)*

### 🤖 Claude
*[tools: ekstrak teks deck, proposal, dokumen teknis; baca memori UNS Hackathon]*

Semua udah kubaca: deck 25 slide, proposal, dokumen teknis, sama undangannya. Kirim aja foto slide, catatan, atau pertanyaan mentor kapan pun.

**Jadwal hari ini (Tema 02, mentor: Ben Robani dari LindungiHutan dan Dr. I.F. Nurcahyo dari UNS)**
- 10–11: Validasi problem statement
- 11–12: Lembar Arsitektur Solusi
- 13–14: Pitching
- 14–15: Self-assessment TKT + formulir invensi
- 15–16: RAB

**Yang paling mungkin ditanyain mentor:**
1. **Kenapa Cimahi?** Problem owner-nya DLH Surakarta sama Disperinaker Sukoharjo. Siapin cerita replikasi di Soloraya yang konkret, terus sambungin ke paparan DLH kemarin.
2. **Perban cuma minta "sarana pengomposan", komposter kan lebih murah?** Jawab: sisa matang kadar airnya 74–90%, jadi butuh penyerap, dan garamnya bikin maggot mati. Terus tekankan produk pembukanya itu stasiun timbang + laporan. Ini argumen paling kuat kalian.
3. **Neraca energi:** pemanas 300 W itu 7,2 kWh/hari, lebih gede dari energi biogasnya yang 5,3 kWh/hari. Jawab duluan sebelum ditanya: duty cycle di bawah 74%, insulasi 50 mm, Drum nggak pakai pemanas, dan nilai utamanya pengalihan sampah. Proposal kalian sendiri juga bilang gitu.
4. **Bukti TKT 3:** TKT 3 butuh data eksperimen. Kamu PIC sel Mini bareng Nando, jadi data hari ke berapa, L/kg, sama pH pasti ditanyain ke kamu.
5. **Interlock (bidangmu):** ESP32 bukan perangkat safety-rated. Jawab: Lapis 1 pasif (water seal 18 cm, katup NC yang nutup sendiri pas mati listrik, termostat bimetal, FFD) yang nanggung kondisi terburuk. Firmware cuma Lapis 2, dan AI nggak nyentuh aktuator sama sekali.
6. **Hasil Monte Carlo 75,1%** artinya kira-kira 1 dari 4 hari gasnya kurang buat masak 3 jam. Jadi LPG tetap jadi cadangan.

**Benerin deck sebelum jam 13.00:**
- **Slide 14, pupuk cair Rp15–25 jt:** ini sekitar 70% dari total valuasi, padahal dok teknis bilang nilainya *belum dihitung*. Kasih label "asumsi" + sumber harganya.
- **Slide 14, "9,125 ton teralihkan":** angka ini ngitung semua 25 kg/hari, padahal slide 13 dan 15 targetnya ≥14 kg/hari, kira-kira 5,1 ton/tahun. Aritmetika slide ini sendiri udah kucek, bener.
- **Slide 13–14, Drum Rp41rb/bln:** ini pakai harga LPG nonsubsidi, padahal warga pakai LPG 3 kg subsidi, jadi hemat riilnya lebih kecil.
- **Slide 11:** "Liu dkk., 2020" padahal di daftar pustaka tahunnya 2025.
- **Slide 5:** "0 Sanksi BGN" kelewat mengklaim. Mending ganti jadi "laporan wajib otomatis".

**Formulir invensi:** kandidat klaim kebaruannya metode alokasi umpan ke jaringan digester modular, berdasarkan prediksi sisa dari menu H-1 (LightGBM kuantil, lalu LP dengan batas OLR). Software-nya bisa didaftarin hak cipta, nama "DIGESTRA" jadi merek.

**RAB:** dokumennya cuma nyebut total Rp4,5 jt, nggak ada rinciannya. Kalau dapet format resminya, kirim ya, nanti kususunin.

Biar bantuanku pas, aku perlu tahu dua hal: (1) sel Mini udah jalan dan udah ada data belum? (2) kemarin DLH Surakarta minta atau nyebut apa aja?

---

### 🧑 Ilyas
Ai yang kita pake apa aja

### 🤖 Claude
Ada 5, semuanya jalan offline di Raspberry Pi:

1. **LightGBM (regresi kuantil):** prediksi kg sisa besok per kategori dari menu dan porsi H-1. Keluarannya P10, P50, P90.
2. **Grey-box + Gaussian Process (GPR):** prediksi biogas tiap modul. Dasarnya kinetika orde-1 (k = 0,06/jam), terus dikoreksi GPR pakai data sensor.
3. **Linear programming (SciPy HiGHS):** nyusun resep umpan, yaitu berapa kg masuk ke modul mana. Batasannya OLR dan skor risiko, fraksi serat dibuang ke komposter.
4. **CUSUM + regresi logistik:** peringatan dini pengasaman. Mantau penyimpangan produksi gas dan tren pH selama 48 jam, terus keluar instruksi tahan umpan atau tambah NaHCO₃.
5. **Gemma 3 1B (4-bit, LLM lokal):** nerjemahin resep jadi pesan WhatsApp harian dan jawab pertanyaan operator. Angkanya nggak diubah.

Penting buat sesi TKT nanti: pas hackathon, yang dipakai baru versi model fisik (orde-1 + parameter literatur + batas OLR + skor risiko sederhana). Koreksi ML-nya (GPR, dan LightGBM yang penuh) baru jalan setelah data pilot cukup, sekitar Apr–Mei 2027, dalam shadow mode. Itu pun baru dipakai kalau terbukti lebih bagus dari model fisik. Jadi kalau ditanya "AI-nya udah dilatih pakai data apa?", jawab jujur sesuai ini.

---

### 🧑 Ilyas
Kami akancl disuruh bercerita tentabg topik ini karena kami daei bandung, pokoknya ttg sampah, bagusnya ceritain apa

### 🤖 Claude
Ceritain **Leuwigajah**. Ini paling kuat karena langsung nyambung ke mitra kalian.

**Alurnya (±1 menit):**
1. **Hook:** "21 Februari 2005, TPA Leuwigajah di Cimahi longsor. Sekitar 157 orang meninggal, dua kampung tertimbun. Tanggal itu sekarang jadi Hari Peduli Sampah Nasional."
2. **Dampaknya ke Bandung:** TPA-nya tutup, sampah numpuk di jalan-jalan kota sampai Bandung dijuluki "Bandung Lautan Sampah". Dari situ kelihatan sistem yang cuma "angkut lalu buang" itu rapuh banget. Satu TPA kena masalah, satu kota lumpuh.
3. **Masalahnya masih ada, sekarang bentuknya baru:** dapur MBG. Kata DLH, SPPG di Kota Bandung aja nyumbang sekitar 60 ton sampah per hari (detikJabar, Mei 2026), dan sebagian besar organik yang masih dibawa ke TPA.
4. **Masuk ke kalian:** "Mitra kami, SPPG Cibabat 3, juga ada di Cimahi, kota yang sama dengan Leuwigajah. Tiap hari sekitar 25 kg sisa pangan diserahkan ke DLH tanpa diolah. Kami nggak mau mengulang pola yang sama. Sisa pangan sebaiknya diolah sedekat mungkin dengan sumbernya."
5. **Jembatan ke Solo:** "Surakarta juga bergantung ke satu TPA, Putri Cempo, yang nerima sekitar 405 ton per hari. Pelajaran dari Bandung berlaku juga di sini."

Penutup nomor 5 itu penting, soalnya mentor sama problem owner-nya orang Solo. Jadi ceritanya nggak berhenti sebagai kisah Bandung, tapi jadi peringatan buat mereka juga.

---

### 🧑 Ilyas
Tpa apa yang longsor di cimahi

### 🤖 Claude
TPA Leuwigajah, di Kecamatan Cimahi Selatan, Kota Cimahi, pas di perbatasan sama Kabupaten Bandung (Batujajar).

Kejadiannya dini hari 21 Februari 2005. Hujan deras berhari-hari ditambah ledakan gas metana dari timbunan sampah bikin gunungan sampahnya longsor. Dua kampung tertimbun, yaitu Cilimus dan Pojok. Korbannya sekitar 157 orang meninggal, walaupun ada sumber yang nyebut 143.

Detail metana ini bagus buat cerita kalian: gas yang dulu jadi pemicu bencana, sekarang kalian tangkap di digester dan dipakai buat masak.

---

### 🧑 Ilyas
Apakah di solo tpa satu satunya putri cempo saja

### 🤖 Claude
*[tools: web search "TPA Putri Cempo satu-satunya TPA Surakarta"]*

Iya. Untuk Kota Surakarta, Putri Cempo menjadi satu-satunya TPA yang ada di Kota Surakarta sehingga terjadi overload sejak Tahun 2007. Pengelolaan akhir sampah yang tadinya menggunakan sistem sanitary landfill berubah menjadi open dumping. Lokasinya di Mojosongo, Jebres, luasnya 17 ha, dan berbatasan langsung dengan kawasan permukiman di Kelurahan Mojosongo (Surakarta) dan Desa Plesungan (Kabupaten Karanganyar).

Ada dua berita tahun ini yang bisa kamu pakai sebagai penutup cerita Leuwigajah:
- Februari 2026: ada blokade TPA. Pengelolaan TPA Putri Cempo Solo menjadi polemik dengan warga sekitar menjadi sorotan DPRD Solo.
- Mei 2026: hunian warga di kawasan sekitar TPA Putri Cempo siap direlokasi atau dibeli Pemkot.

Kalimat jembatannya bisa begini: "Solo cuma punya satu TPA, statusnya overload sejak 2007 dan sekarang open dumping, rumah warga nempel langsung di sebelahnya. Itu kondisi yang mirip Leuwigajah sebelum 2005." Satu catatan: soal "mirip Leuwigajah" itu analogi kamu, jangan diomongin seolah-olah Putri Cempo pasti bakal longsor.

*(Sumber yang dikutip di chat asli: surakarta, undip, rri)*

---

### 🧑 Ilyas
Mantap. Ini aku tambahin ppt materinya

*Lampiran: DLH Surakarta- Inovasi Kolaboratif Kota Surakarta.pptx, Disnaker Sukoharjo- UNS_Deeptech_Hackathon_2026_2.pptx, Materi Hackaton Pengelolaan Sampah (Budi Kristiawan).pdf*

### 🤖 Claude
*[tools: ekstrak teks 3 materi, render slide jadi contact sheet, baca 11 gambar]*

Udah kubaca ketiganya. Yang paling penting justru PPT Disnaker, karena isinya **kerangka penilaian** buat kalian. DIGESTRA juga disebut di slide portofolio Tema 02, masuk kategori "Konversi Energi".

**Aturan main baru yang belum ada di proposal:**
- **Pitch maksimal 8 slide.** Deck kalian sekarang 16 slide utama, jadi harus dipotong setengah.
- **Timeline:** barang wajib sudah tiba **3 Des**, perakitan dan stress-test 4–6 Des, live demo dan final pitching **18–20 Des**. Batas belanjanya Rp4,5 jt.
- **Yang dinilai: satu klaim fungsional utama di desktop demo**, bukan fitur yang banyak. Klaim TKT jangan digelembungkan.
- **Gerbang 2 minta pembanding non-AI vs AI.** Sel A (kontrol) vs Sel B (resep AI) kalian udah pas banget buat ini, jadi tonjolkan.
- **Syarat absolut Tema 02:** karakterisasi bahan baku yang akurat, manajemen residu yang aman, dan **neraca massa + energi yang terukur dan tertutup**. Harus ada juga pembeli hasil olahannya (offtaker).
- **IP:** jangan dipublikasikan sebelum didaftarkan.

**Dampaknya ke DIGESTRA:**
1. **Masalah pemanas sekarang jadi kriteria wajib.** Neraca energi harus tertutup, sedangkan pemanas 7,2 kWh lebih gede dari biogasnya yang 5,3 kWh. Bikin satu tabel neraca massa + energi per hari buat Tote. Di dok kalian, angka pengenceran air belum ditetapkan, jadi itu PR.
2. **Angka kalian konsisten sama contoh Pak Budi.** Contoh dia 1 ton sisa makanan → 100 Nm³ biogas (60% CH₄) ≈ 597 kWh. Hitungan kalian 0,117 m³/kg → 117 m³/ton ≈ 640 kWh. Ini bisa dipakai buat jawab "angka simulasimu masuk akal nggak?".
3. **Pupuk cair:** Pak Budi menekankan digestat wajib diuji hara, patogen, dan logam berat dulu. Ini nguatin catatanku tadi: klaim Rp15–25 jt itu belum boleh dianggap pendapatan, karena offtaker-nya juga belum ada.

**Celah posisi yang kuat buat Solo:** Putri Cempo menerima 300–400 ton/hari, yang diolah PLTSa cuma 50–80 ton, sekitar 245 ton menumpuk, dan **55–60% organik**. PLTSa-nya pakai gasifikasi RDF yang butuh sampah *kering*. Jadi fraksi organik basah justru beban buat jalur RDF, dan di situ DIGESTRA masuk. Kalimat siapnya: "PLTSa ngurus yang kering, kami ngurus yang basah, langsung di sumbernya."

**Dari DLH:** mereka mau pengelolaan sampah mandiri berbasis warga, dengan titik uji di Laweyan, Ngarsopuro, Gatsu, Ketandan, plus validasi di CFD atau festival kuliner, lalu dilanjutkan lewat koperasi lokal setelah kompetisi. Modul Drum warga kalian pas di sini. Usulin satu Drum di salah satu titik itu sebagai rencana replikasi Solo.

Mau kubikinin draf struktur deck 8 slide sama tabel neraca massa–energinya sekarang, sebelum sesi pitching jam 13.00?

---

### 🧑 Ilyas
Jadi hari ini ngapain aja abis ini? Ini masih materi sih tentang sampah

### 🤖 Claude
Sampai jam 10 ini masih materi Pak Budi. Habis itu masuk 5 sesi mentoring, dan tiap sesi bedah satu lembar kerja (sesuai 5 gerbang di PPT Disnaker). Mentor Tema 02: Ben Robani (CEO LindungiHutan) dan Dr. I.F. Nurcahyo (UNS).

| Jam | Sesi | Yang perlu kalian bawa |
|---|---|---|
| 10–11 | Validasi problem statement | Baseline angka: 25 kg/hari di Cibabat 3, Putri Cempo 55–60% organik, Perban BGN 1/2026 |
| 11–12 | Lembar Arsitektur Solusi | Komponen kritis, BOM, pembanding non-AI vs AI (Sel A vs B) |
| 12–13 | ISHOMA | Sempatin potong deck jadi 8 slide |
| 13–14 | Pitching & pitchdeck | Deck 8 slide, satu klaim utama |
| 14–15 | TKT + formulir invensi | Bukti TKT 3 (data sel Mini), klaim kebaruan |
| 15–16 | Mekanisme dana & RAB | RAB maks Rp4,5 jt, barang tiba sebelum 3 Des |
| 16.00 | Penutup | |

Yang paling mepet itu jeda ISHOMA 12–13, karena deck harus udah 8 slide sebelum sesi pitching. Mau kusiapin draf 8 slide-nya dari sekarang, biar pas istirahat tinggal kamu cek?

---

### 🧑 Ilyas
Udah siap kok. Aku minta asistenin aja kalo misal aku mau tanya atau jawab di pematerian, kaya tadi ide tentang leuwigajah udah jenius. Nanti aku bilang lagi

### 🤖 Claude
Siap, aku standby. Kirim aja pertanyaan, jawaban, atau foto slide kapan pun, nanti kubalas singkat biar bisa langsung kamu pakai.

Kalau ada kesempatan tanya ke Pak Budi, ini pertanyaan yang langsung nguatin posisi kalian: *"Fraksi organik basah yang 55–60% di Putri Cempo itu sekarang diapakan, Pak? Ikut dikeringkan jadi RDF, atau tetap ditimbun?"* Jawabannya bisa jadi bahan buat sesi problem statement nanti.

---

### 🧑 Ilyas
Btw kata pak budi kalo digester termasuk rendah sekali neraca energinya

### 🤖 Claude
Itu bener, dan justru sejalan sama posisi kalian. Proposal kalian sendiri bilang manfaat utamanya pengalihan sampah dan kepatuhan, bukan hemat LPG. Jadi jangan dibantah, tapi diakui terus dibelokkan ke situ.

**Kalau diangkat ke tim kalian, jawab gini:**
"Setuju, Pak. Kami nggak jual DIGESTRA sebagai pembangkit energi. Di simulasi kami, satu Tote cuma setara ±0,4 kg LPG/hari. Nilai utamanya ada di 8–14 kg sisa basah per hari yang nggak jadi ke TPA, plus laporan wajib BGN yang jalan otomatis. Biogasnya itu bonus."

**Dua poin teknis yang bikin posisi kalian lebih baik dari contoh Pak Budi:**
1. **Gasnya langsung dibakar buat masak, nggak dijadiin listrik.** Contoh Pak Budi lewat mesin gas, efisiensinya 35%, lalu dipotong pemakaian internal, jadi dari ≈597 kWh tinggal ≈179 kWh listrik bersih (sekitar 30%). Pemakaian termal langsung buat kompor efisiensinya lebih tinggi, karena nggak ada rugi konversi ke listrik.
2. **Modul Drum nggak pakai pemanas.** Neraca energi listriknya nyaris nol, cuma kontroler.

**Celah yang tetap harus kalian tutup:** pemanas 300 W di Tote. Kalau mentor nanya neraca energi tertutup, angka 7,2 kWh vs 5,3 kWh itu yang bakal kena. Jawabannya duty cycle di bawah 74% dan insulasi 50 mm, tapi itu belum diukur. Jadi bilang jujur: "Ini yang akan kami ukur di pilot."

---
### 🧑 Ilyas
Tabung gas sppg yang gede buat mereka masak itu biasanya berapa 1 tabungnya

### 🤖 Claude
*[tools: web search "SPPG dapur MBG pakai LPG 50 kg", "harga LPG 50 kg Pertamina 2026 Jawa Barat"]*

Biasanya **LPG 50 kg**, dan kalau yang 50 kg nggak ada, pakai 12 kg. Contohnya di Batam, arahannya gasnya harus pakai instalasi dengan lokasi tabung di luar ruangan, pilihannya LPG 50 kg, atau kalau tidak tersedia boleh pakai LPG 12 kg. Tapi di NTT, sebagian besar SPPG pakai LPG 12 kg untuk produksi harian. Jadi praktiknya campur. Yang jelas wajib nonsubsidi: BGN melarang SPPG memakai Minyakita, LPG 3 kg, maupun beras SPHP.

**Harga:** 12 kg di Jawa Barat turun jadi Rp220.000 mulai 14 Juli 2026, jadi angka Rp220rb di deck kalian udah bener. Harga 50 kg belum nemu dari sumber resmi Pertamina. Ada satu media yang nyebut sekitar Rp2,3 jt, tapi itu kemahalan per kg dibanding yang 12 kg, jadi jangan dikutip.

**Buat pitch:** satu Tote setara ±12,5 kg LPG/bulan, atau kira-kira **1 tabung 12 kg per bulan**. Kalau dibandingkan tabung 50 kg, satu tabung baru tergantikan tiap 4 bulan. Ini sekalian nguatin poin Pak Budi tadi: jual DIGESTRA dari sisi sampah dan kepatuhan, jangan dari LPG-nya.

*(Sumber yang dikutip di chat asli: voi.id, bisnis)*

---

### 🧑 Ilyas
Coba kira kira kita ruh bikin mereka hemat berapa dalam bulanan hinggabtahunan

### 🤖 Claude
Jujur aja: **penghematan tunainya kecil, sekitar Rp100–250 ribu/bulan, atau Rp1,3–3 juta/tahun.** Bahkan bisa nyaris nol kalau pemanasnya nyala terus.

**Hitungan untuk satu Tote di SPPG:**

| Komponen | Per bulan | Per tahun |
|---|---|---|
| LPG tergantikan (12,5 kg × Rp18.300/kg) | +Rp229rb | +Rp2,75 jt |
| Biaya angkut sampah dihindari (14 kg/hari × Rp79–427/kg, basis slide 14 kalian) | +Rp33–179rb | +Rp0,4–2,15 jt |
| Listrik pemanas 300 W, nyala 50% (asumsi tarif ±Rp1.445/kWh) | −Rp156rb | −Rp1,87 jt |
| **Bersih** | **±Rp106–252rb** | **±Rp1,3–3,0 jt** |

Kalau pemanasnya nyala 100%, biaya listriknya Rp312rb/bulan, jadi hasil bersihnya cuma sekitar −Rp50rb sampai +Rp96rb/bulan. Itu persis poin Pak Budi tadi.

Pupuk cair sengaja nggak kumasukkan, karena belum ada pembelinya dan belum ada uji mutunya.

**Cara ngomongnya ke mentor:**
"Penghematan tunai buat SPPG kecil, sekitar Rp1–3 juta per tahun, dan kami nggak menjual itu. Yang kami jual itu SPPG terhindar dari sanksi yang bisa menghentikan operasional dan dananya, plus pencatatan 5 kategori yang jalan otomatis tanpa nambah beban petugas."

Kalau ditanya angka slide 14 (Rp21–35 jt), bilang aja itu valuasi ekonomi satu klaster termasuk warga dan pupuk cair, bukan penghematan langsung SPPG.

---

### 🧑 Ilyas
Tapi kan dikali ribuan sppg

### 🤖 Claude
Bener, angkanya jadi gede. Tapi ada jebakan yang pasti ditanya mentor.

**Kalau dikali 19.188 SPPG:**
- Hemat tunai: Rp1,3–3 jt × 19.188 ≈ **Rp25–58 miliar/tahun**
- Sampah dialihkan dari TPA: 14 kg/hari × 365 × 19.188 ≈ **98 ribu ton/tahun**
- LPG tergantikan: ±150 kg/tahun × 19.188 ≈ 2.900 ton/tahun, cuma **0,04%** dari impor LPG yang 6,7 juta ton

**Jebakannya:** kalau dikali ribuan, biaya pasangnya juga dikali ribuan. Mentor pasti nanya "satu Tote modalnya berapa, balik modal berapa tahun?", dan angka itu belum ada di dokumen kalian. Misalnya satu unit Rp15 jt dengan hemat Rp1,3–3 jt/tahun, balik modalnya 5–11 tahun. Itu lemah kalau dijual sebagai penghematan.

Jadi untuk skala nasional, yang paling kuat itu **98 ribu ton sampah per tahun yang nggak masuk TPA**. Itu kira-kira setara 240 hari timbulan sampah Putri Cempo (di ±400 ton/hari). Kalimat yang bisa kamu pakai:

"Kalau diterapkan di seluruh 19.188 SPPG, DIGESTRA mengalihkan sekitar 98 ribu ton sisa pangan per tahun dari TPA. Itu setara 8 bulan timbulan sampah Putri Cempo."

Angka miliarannya simpan aja sebagai pendukung, jangan dijadikan judul.

---

### 🧑 Ilyas
Tapi katanya kalo mitra nya pemerintah butuhnya impact iya ga sih?

*Lampiran: PPT_Pitching_Startup_UNS.pdf*

### 🤖 Claude
*[tools: ekstrak teks PDF materi pitching]*

Iya, bener. Materinya sendiri bilang begitu: untuk audiens **pemerintah**, pertanyaannya *"How does it contribute to society?"* dan *"Is it aligned with my agenda?"*, bukan "is it worth to invest in?" (itu pertanyaan investor).

Jadi framing-nya geser dari hemat rupiah ke **dampak + selaras sama agenda mereka**:

| Pemerintah | Agenda mereka | Dampak DIGESTRA |
|---|---|---|
| BGN | Perban 1/2026: catat 5 kategori, lapor, olah organik | Pencatatan dan laporan jalan otomatis dari timbangan |
| DLH Surakarta | Beban Putri Cempo, sampah mandiri berbasis warga | Organik basah diolah di sumbernya, modul Drum dikelola warga |
| Nasional | Pengurangan sampah ke TPA, impor LPG | ±98 ribu ton/tahun kalau diterapkan di semua SPPG |

**Satu jebakan:** jangan sampai jadi impact doang tanpa ada yang bayar. PPT Disnaker tadi tetap minta ada pihak yang membiayai operasional dan ada pembeli hasil olahannya. Jawaban siapnya: "Yang membayar SPPG dari anggaran operasionalnya, karena laporan sisa pangan memang kewajiban mereka. Produk pembukanya stasiun timbang + laporan, harganya murah. Digesternya menyusul."

**Kalimat pembuka pakai rumus dari materinya** ("We solve [problem] by providing [advantage] to help [target] accomplish [goal]"):

"Kami membantu SPPG memenuhi kewajiban Perban BGN 1/2026 dengan stasiun timbang dan digester cerdas yang mencatat, melaporkan, dan mengolah sisa pangan langsung di dapur, supaya sisa makan anak sekolah nggak lagi berakhir di TPA."

---

### 🧑 Ilyas
Coba, kresek plastik dan totebag belanja, apakah titebag bener bener gampang terurai

### 🤖 Claude
Nggak selalu. Tergantung bahannya:

- **Totebag spunbond** (yang kain tipis kayak kertas, sering dibagi gratis di minimarket atau seminar) itu **plastik polipropilena**. Nggak terurai, sama aja kayak kresek, cuma lebih tebal.
- **Totebag katun/kanvas** memang bisa terurai, kira-kira hitungan bulan sampai beberapa tahun kalau di tanah atau kompos. Tapi sablon, lapisan, dan jahitan benang poliesternya tetap tertinggal.

**Yang sering dilupain itu jejak produksinya.** Totebag katun butuh banyak air, lahan, dan energi. Kajian LCA Badan Lingkungan Denmark (2018) kira-kira bilang totebag katun harus dipakai **puluhan kali** dulu baru dampak iklimnya setara sama kresek, dan kalau semua dampak lingkungan dihitung, jumlahnya jadi **ribuan kali**.

**Kesimpulannya:** yang bikin ramah lingkungan itu **berapa kali dipakai ulang**, bukan bahannya. Kresek yang dipakai berkali-kali lalu jadi kantong sampah bisa lebih baik daripada totebag yang cuma dipakai dua kali terus numpuk di lemari.

Kalau mau dikaitkan ke DIGESTRA, logikanya sama: solusi yang kelihatan hijau belum tentu hijau kalau neraca massa dan energinya nggak dihitung. Itu juga yang bikin kalian beda, karena kalian menghitungnya.

---

### 🧑 Ilyas
Bata plastik sebutanya apa? Exo brick bukan

### 🤖 Claude
**Ecobrick**, bukan exo brick. Itu botol plastik PET yang dipadatkan isi sampah plastik kering sampai keras, terus dipakai kayak bata buat bangku, meja, atau dinding taman.

Kalau yang dimaksud bata atau paving dari plastik yang **dilelehkan** dan dicampur pasir, sebutannya **paving block plastik** atau bata plastik. Itu beda lagi.

Kalau mentor atau pemateri nyinggung ini: ecobrick sering dikritik karena sebenarnya cuma **memindahkan** plastik, bukan mengolahnya. Plastiknya tetap utuh dan bisa jadi mikroplastik pas botolnya rusak kena matahari. Bata plastik leleh juga punya risiko emisi waktu pelelehan kalau prosesnya nggak terkontrol.

---

### 🧑 Ilyas
Di bandung ada pemanfatan paving blok plastik untuk jalan ga

### 🤖 Claude
*[tools: web search "paving block plastik Bandung jalan"]*

Ada, tapi sejauh yang kutemukan masih skala riset dan pengabdian masyarakat, belum jalan umum skala kota:

- **ITB, tim GaneOpTic:** mengembangkan teknologi yang mengubah sampah plastik jadi paving block ramah lingkungan.
- **Kabupaten Bandung:** ada program pengabdian di Desa Cileunyi Kulon dan sosialisasi daur ulang sampah plastik menjadi paving blok di Desa Bojongloa, Kecamatan Rancaekek.
- **Kota Bandung:** ITB juga meneliti pengaruhnya ke drainase, diterapkan pada masalah drainase perkotaan di wilayah Kelurahan Cipamokolan.

**Catatan teknis:** kebanyakan hasilnya masuk mutu C, contohnya paving block mutu C dengan f'c 12,5–15 MPa. Menurut SNI, mutu C itu untuk trotoar dan area pejalan kaki, belum untuk jalan raya, yang butuh mutu A dengan rata-rata 40 MPa. Jadi kalau ada yang bilang "jalan dari plastik", lebih tepatnya trotoar, halaman, atau jalan lingkungan ringan.

---
### 🧑 Ilyas
coba beri lagi teks tentang sharing saya yang tadi ada tanggal hari sampah nasional kesini

### 🤖 Claude
**Teks sharing (±1 menit):**

"Kami dari Bandung, dan kalau ngomongin sampah, kami punya cerita yang nggak bisa dilupakan.

21 Februari 2005, dini hari, TPA Leuwigajah di Cimahi longsor. Hujan deras berhari-hari ditambah ledakan gas metana dari timbunan sampah. Dua kampung, Cilimus dan Pojok, tertimbun. Sekitar 157 orang meninggal. Tanggal itu sekarang kita peringati sebagai Hari Peduli Sampah Nasional.

Setelah itu TPA-nya ditutup, dan sampah menumpuk di jalan-jalan sampai Bandung dijuluki 'Bandung Lautan Sampah'. Pelajarannya: kalau sistemnya cuma angkut lalu buang, satu TPA bermasalah bisa bikin satu kota lumpuh.

Sekarang masalah yang sama muncul dalam bentuk baru, yaitu dapur MBG. Di Kota Bandung saja, SPPG menyumbang sekitar 60 ton sampah per hari, sebagian besar organik. Mitra kami, SPPG Cibabat 3, kebetulan juga di Cimahi, kota yang sama dengan Leuwigajah. Tiap hari sekitar 25 kg sisa pangannya diserahkan ke DLH tanpa diolah.

Solo juga punya cerita yang mirip. Putri Cempo adalah satu-satunya TPA di Kota Surakarta, overload sejak 2007, dan sekarang open dumping dengan rumah warga tepat di sebelahnya. Dari 300–400 ton yang masuk tiap hari, 55–60% organik basah.

Metana yang dulu jadi pemicu bencana di Leuwigajah, itulah yang ingin kami tangkap, langsung di dapur, sebelum sampahnya sampai ke TPA."

Kalimat terakhir itu jembatan langsung ke DIGESTRA, jadi kalau habis ini kamu pitching, tinggal nyambung: "Itulah DIGESTRA."

---

### 🧑 Ilyas
kalo sekarang emangnya ga bergantung sama tpa itu lagi atau gimana

### 🤖 Claude
*[tools: web search "TPA Sarimukti Kota Bandung 2026 kuota sampah Legok Nangka"]*

Leuwigajah udah ditutup sejak longsor 2005. Sekarang sampah Bandung Raya bergantung ke **TPA Sarimukti** di Bandung Barat, dan Sarimukti juga lagi krisis. Ini malah bikin cerita kalian makin kuat:

- **Kuotanya nggak cukup.** Kiriman sampah ke TPA Sarimukti dari Kota Bandung dibatasi hanya 981 ton per hari, padahal total produksi sampah kota mencapai 1.500 ton setiap harinya.
- **Hampir penuh.** DLH Jabar memperkirakan kapasitas TPA Sarimukti hanya mampu menampung sampah hingga Oktober 2026.
- **Penggantinya masih lama.** TPPAS Legok Nangka di Nagreg ditargetkan mulai beroperasi pada akhir 2029.
- **Arahnya ke organik.** TPA Sarimukti ke depan direncanakan akan difungsikan sebagai lokasi pengolahan sampah organik.

Ada kutipan Wali Kota Bandung yang pas banget buat kalian: "Paradigma lama harus kita ubah. Sampah tidak cukup hanya diangkut, tetapi harus habis dan diolah pada hari yang sama".

**Tambahan buat teks sharing-mu**, taruh setelah bagian "Bandung Lautan Sampah":
"Dua puluh tahun kemudian, Bandung masih bergantung pada satu TPA. Sekarang Sarimukti, dan kuotanya cuma 981 ton dari 1.500 ton sampah per hari. Wali Kota kami sendiri bilang sampah harus habis diolah di hari yang sama. Itu yang kami coba lakukan di dapur SPPG."

---

### 🧑 Ilyas
cimahi dulunya bandung apa gimana sih lupa saya

### 🤖 Claude
Iya, dulunya bagian dari **Kabupaten Bandung**. Tahun 1975 jadi kota administratif, terus resmi jadi **Kota Cimahi** yang otonom tahun 2001 (UU No. 9/2001).

Jadi pas longsor 2005, Leuwigajah udah masuk wilayah Kota Cimahi. Tapi TPA itu dipakai bareng: sampah Kota Bandung, Kota Cimahi, dan Kabupaten Bandung dibuang ke sana. Makanya waktu longsor dan TPA-nya ditutup, yang lumpuh justru Kota Bandung.

Detail ini bisa kamu selipin: "TPA-nya ada di Cimahi, tapi yang jadi 'lautan sampah' Bandung." Ini nunjukin satu TPA yang dipakai banyak daerah itu rapuh, persis kayak Sarimukti sekarang.

---

### 🧑 Ilyas
Emang kalo tpa yang solo dipake apa aja

### 🤖 Claude
*[tools: web search "PLTSa Putri Cempo sampah dari Sukoharjo Karanganyar Soloraya"]*

Utamanya buat sampah **Kota Surakarta** aja. Tapi sejak ada PLTSa, Putri Cempo dirancang buat **Soloraya**. Waktu PLTSa diresmikan tahun 2023, dilaksanakan juga penandatanganan kerja sama dengan kabupaten sekitar di Solo Raya untuk kesepakatan pengiriman sampah, mengingat PLTSa Putri Cempo merupakan solusi pengolahan sampah untuk wilayah Solo Raya.

Alasannya, PLTSa-nya justru **kekurangan sampah**. Menurut kajian BRIDA Solo, kebutuhan sampah untuk operasional PLTSa sebesar 545 ton setiap harinya, namun saat ini sampah yang tersedia sebesar 404,7 ton per hari. Sehingga ada kekurangan sampah sebesar 140,3 ton per hari dan bisa diadakan dari Kabupaten Sukoharjo (Kecamatan Kartasura, Grogol, Baki), Kabupaten Karanganyar (Kecamatan Colomadu, Jaten, Gondangrejo, Kebakkramat) dan Kabupaten Boyolali (Kecamatan Ngemplak).

**Ini bisa jadi pertanyaan jebakan buat kalian:** "Kalau PLTSa malah butuh sampah, kenapa organiknya mau kalian alihkan?" Jawabannya: PLTSa itu jalurnya gasifikasi RDF, yang butuh sampah **kering**. Organik basah 55–60% justru beban, karena harus dikeringkan dulu. Jadi DIGESTRA nggak merebut umpan PLTSa, malah bikin umpannya lebih kering dan lebih bagus. Operasional PLTSa-nya sendiri juga belum optimal, sampai Wakil Menteri LH meninjau langsung pada 15 Januari 2026 untuk melihat berbagai masalah yang dihadapi.

---

### 🧑 Ilyas
Jadi intinya ai di digestra tuh buat apa

### 🤖 Claude
Intinya: **AI-nya ngasih tahu operator berapa sisa pangan yang aman dimasukkan ke tiap digester hari ini, supaya digesternya nggak "asam" lalu mati.**

Masalahnya, digester kecil gampang gagal kalau umpannya nggak stabil. Kebanyakan atau salah jenis sedikit aja, pH-nya turun, bakterinya mati, dan biogasnya berhenti. Padahal petugas SPPG sering gonta-ganti dan pelatihannya cuma sehari.

AI-nya ngerjain tiga hal:
1. **Prediksi:** dari menu besok, kira-kira berapa kg sisa yang bakal ada.
2. **Resep:** sisa itu dibagi ke Tote, Drum, dan komposter sesuai kapasitasnya.
3. **Peringatan dini:** kalau tanda-tanda asam mulai muncul, operator disuruh tahan umpan atau tambah soda kue (NaHCO₃) sebelum terlambat.

Semuanya dikirim ke petugas lewat WhatsApp pakai bahasa sehari-hari.

**Versi satu kalimat buat pitch:** "AI kami membuat digester bisa dioperasikan petugas yang baru dilatih sehari, tanpa harus jadi ahli biogas."

Yang perlu kamu ingat: AI-nya cuma memberi saran. Pengaman gasnya tetap mekanis, jalan tanpa AI dan tanpa listrik.

---

### 🧑 Ilyas
Ai nya bisa dibikin juga ga buat kalkulasi data lpg nya misal dari sehari 2 ember

### 🤖 Claude
Bisa, dan sebenarnya ini nggak perlu AI. Cukup kalkulasi biasa dari data timbangan, jadi malah lebih bisa dipercaya. Bagian AI-nya baru masuk kalau mau **memprediksi besok**: "besok kira-kira 2 ember, setara sekian LPG".

**Rumusnya (pakai angka simulasi kalian):**
- 1 kg sisa → 0,117 m³ biogas → **0,050 kg LPG** → **±Rp920**

**Contoh: 2 ember, masing-masing ±10 kg (20 kg):**
- Biogas ≈ 2,3 m³
- Setara LPG ≈ **1 kg**
- Nilai ≈ **Rp18.400** (harga LPG 12 kg Rp220rb)

Catatan: satu Tote cuma kuat makan ±8,3 kg/hari. Jadi dari 2 ember itu, yang masuk Tote 8,3 kg, sisanya ke Drum warga atau komposter. Biar jujur, yang ditampilkan sebaiknya cuma yang benar-benar masuk digester.

**Jadi fitur di dasbor/WA:**
> "Hari ini: 20 kg sisa ditimbang. 8,3 kg masuk digester ≈ 0,42 kg LPG (±Rp7.700). Bulan ini: 12,4 kg LPG tergantikan."

Ini bagus buat mentor, karena angka abstrak jadi kelihatan nyata buat petugas SPPG. Satu hal: tulis label "estimasi", karena konversinya masih dari simulasi, belum hasil ukur meteran gas.

---
### 🧑 Ilyas
*(pesan berisi lampiran — transkrip sesi mentoring dengan Pak Ben; teks pesan kosong)*

### 🤖 Claude
*[tools: web search "SPPG ditutup sanksi pengelolaan sampah sisa pangan BGN 2026"]*

Udah kubaca transkripnya. Ringkasnya, mentor (Pak Ben) minta satu hal: **pilih satu fokus.** Dia sendiri udah ngarahin ke kepatuhan Perban BGN. Kalau menurutku, ambil itu.

**Kenapa kepatuhan, bukan gas:**
- Gasnya lemah. Pak Budi udah bilang neraca energinya rendah, dan hitungan kita cuma ±1 tabung 12 kg per bulan.
- Pengolahan organik udah ada di SPPG, yaitu maggot. Jadi "bisa ngolah" doang bukan nilai tambah.
- Ancaman ditutup itu nyata. Pak Ben nanya "ada buktinya?", dan ada:
  - BGN menutup 27 SPPG di Kabupaten Sampang, Jawa Timur, karena tidak mengantongi IPAL.
  - Dari 833 dapur yang ditutup permanen Juli lalu, pelanggarannya termasuk soal higienitas, sanitasi, hingga IPAL yang telah ditetapkan BGN, dan dapur yang ditutup tidak menerima pembayaran apapun.

  Satu catatan biar jujur: kasus-kasus itu soal air limbah (IPAL), bukan sisa pangan. Tapi dua-duanya diatur di Perban 1/2026 yang sama, jadi tetap bisa dipakai sebagai bukti kalau BGN serius menegakkan aturan limbah.

**Problem statement versi satu fokus:**
"SPPG wajib mencatat sisa pangan per kategori dan mengolahnya (Perban BGN 1/2026), dengan sanksi sampai penutupan. Di SPPG Cibabat 3, pencatatannya masih manual dan sisa ±25 kg/hari diserahkan ke DLH tanpa diolah. Maggot terhambat oleh garam, dan petugasnya sering berganti."

**Ada omongan tadi yang nggak sesuai dokumen. Luruskan di sesi berikutnya:**
- **"Digesternya di warga"**: di dokumen, digester utama (Tote) di SPPG, area 4×3 m. Yang di warga cuma Drum tambahan.
- **"AI ngitung kapan gas bisa didistribusiin / nabung gas"**: bukan itu. AI-nya nyusun resep umpan dan ngasih peringatan dini asam.
- **"Pelatihan warga, lapangan kerja, 5–10 warga"**: nggak ada di dokumen, jangan dijanjiin.
- **"Kepala SPPG bilang bagus buat subsidi gas bulanan"**: kalau ini dijadikan nilai utama, malah bertentangan sama fokus kepatuhan.
- **Tes kebasian makanan**: buang aja, Pak Ben udah negur.

**PR dari Pak Ben (tanya ke SPPG kalau bisa via WA hari ini):**
1. **Penyusutan:** dari 25 kg, berapa yang benar-benar bisa masuk digester setelah ditiriskan dan dipilah? Di dokumen kalian, yang masuk Tote 8,3 kg, sisanya serat ke kompos dan non-olah balik ke sampah.
2. **Beban administrasi:** sekarang berapa orang dan berapa jam per hari buat pencatatan? Ini angka paling kuat buat fokus kepatuhan.
3. **Biaya ke DLH:** bayar retribusi berapa per bulan?

Sesi berikutnya (11–12, Lembar Arsitektur Solusi) tinggal nyambungin: timbangan → laporan otomatis (wajib), digester → olah organik (wajib), AI → biar petugas baru tetap bisa ngoperasiin. Gasnya jadi bonus.

---

### 🧑 Ilyas
Lalu untuk kedepannya bagusnya kita fokus di mana agar poin menjualnya itu sangat tinggi gitu untuk potensi keberhasilan di lomba ini gitu, sesuai judul kami dan sesuai judul lombanya.

### 🤖 Claude
Rekomendasiku: **fokus jualan di deteksi dini pengasaman.** Pernyataannya kira-kira: "AI kami membuat digester kecil nggak gagal walau dioperasikan petugas awam." Kepatuhan Perban dipakai sebagai *alasan* SPPG butuh ini, bukan sebagai produknya.

**Kenapa ini, bukan kepatuhan murni:**
- Ini lomba **deeptech + AI**, Tema 02 sampah jadi energi. Timbangan + laporan otomatis itu bagus buat SPPG, tapi bukan deeptech, jadi juri nggak bakal kagum di situ.
- **Judul kalian sendiri** udah nyebut "deteksi anomali". Jadi ini bukan belok, malah lurus sama judul.
- Kriteria Disnaker minta **satu klaim fungsional yang terbukti di desktop demo** dan **pembanding non-AI vs AI**. Sel A/B/C kalian memang dirancang persis buat ini.
- **Prediksi biogas** (bagian lain dari judul) butuh data berbulan-bulan, jadi belum bisa dibuktikan per 18 Des. Kalau deteksi asam, bisa dibuktikan dalam 3 minggu.

**Alur ceritanya jadi satu garis:**
1. **Masalah:** SPPG wajib mengolah sisa organik, kalau nggak bisa ditutup. Maggot gagal karena garam, kompos butuh penyerap.
2. **Kenapa digester gagal:** digester kecil gampang asam kalau umpannya fluktuatif, dan petugasnya ganti-ganti dengan pelatihan cuma sehari.
3. **Solusi inti:** AI membaca tren pH dan gas, lalu memberi peringatan *sebelum* reaktor asam, plus resep umpan lewat WA.
4. **Bukti:** Sel C (sengaja dibebani berlebih), alarm muncul X jam sebelum pH < 6,5. Sel B (pakai resep AI) lebih stabil dari Sel A (kontrol).
5. **Bonus:** laporan Perban otomatis dari timbangan, dan gas buat dapur.

**Klaim tunggal buat demo 18–20 Des:**
"Sistem kami mendeteksi pengasaman **[X] jam lebih awal** dibanding indikator pH biasa, dengan **[Y] alarm palsu**."

Isi X dan Y dari data asli. Itu satu angka yang bisa dibuktikan langsung di meja juri pakai sel Mini + dasbor.

**Yang harus dikorbankan:** angka valuasi Rp21–35 jt, klaim "0 sanksi", modul Drum warga, tes kebasian, dan prediksi biogas sebagai klaim utama. Semuanya pindah ke "versi 2.0" atau lampiran. Deck 8 slide jadi gampang disusun.

**Risiko terbesarnya cuma satu:** semua ini bergantung pada sel Mini yang beneran jalan dan Sel C yang beneran sampai asam sebelum 18 Des. Kalau sel Mini belum diinokulasi, itu prioritas nomor satu tim minggu ini, di atas apa pun.

---

### 🧑 Ilyas
ini mau ngobrol

### 🧑 Ilyas
Jadi kan gini, kita tuh nggak akan fokus ke alat tes MBG-nya. Jadi kita pasti fokus di return-nya gitu, karena judul kita aja di digester-nya gitu kan, si digester biogasnya aja sama monitoring. Nah kira-kira orang yang paling terdampak oleh return si alatnya ini tuh siapa dan bagaimana detailnya?

### 🤖 Claude
Yang paling terdampak return-nya: **SPPG-nya sendiri**, dan yang ngambil keputusan **kepala SPPG**. Mereka yang nanggung biaya LPG dan sampah tiap hari, dan mereka juga yang menentukan alatnya dipasang atau nggak. Yang lain penerima manfaat sekunder.

**Detail return per pihak (per 1 SPPG, angka simulasi):**

| Pihak | Return | Besarnya |
|---|---|---|
| **SPPG** (utama) | LPG tergantikan | ±12,5 kg/bulan ≈ 1 tabung 12 kg ≈ **Rp229rb/bulan** |
| | Biaya angkut sampah berkurang | ±Rp33–179rb/bulan |
| | Dikurangi listrik pemanas | −Rp156–312rb/bulan |
| | **Bersih** | **±Rp1,3–3 jt/tahun** |
| **Petugas SPPG** | Pencatatan sisa otomatis | jam kerja hemat, *perlu ditanya ke SPPG* |
| **DLH** | Sampah yang diangkut berkurang | ±14 kg/hari ≈ 5,1 ton/tahun per SPPG |
| **Warga (Drum)** | Gas masak | ±45 menit kompor/hari ≈ 2,3 kg LPG/bulan |

**Dua hal yang harus kamu pegang:**

1. **Cek dulu siapa yang sebenarnya bayar LPG.** Biaya operasional SPPG ditanggung dana BGN, yayasan mitra, atau kepala SPPG? Yang bayar LPG itulah yang ngerasain return-nya. Tanya ke Cibabat 3 lewat WA. Ini pasti ditanya mentor.

2. **Return rupiahnya kecil**, dan Pak Ben bilang solusi harus lebih unggul dari status quo (buang ke DLH). Jadi hitung juga return **non-rupiah** buat kepala SPPG: jam kerja pencatatan yang hemat, sama risiko ditutup yang berkurang.

**Jembatan ke judul kalian:** return itu cuma ada kalau digesternya **tetap hidup**. Digester yang asam itu return-nya nol, bahkan minus karena listrik pemanas tetap jalan. Di situ AI monitoring-nya masuk: AI menjaga digester tetap produktif, jadi return-nya beneran kejadian. Jadi fokus return dan judul "digester + monitoring" nyambung dalam satu cerita.

---
### 🧑 Ilyas
Tolong update dokumennya, sekalian isi yang ...orang, kalo 1 sppg tuh biasanya 40-50 orang pekerja

*Lampiran: DOC-20261128-WA0006.docx (lembar kerja)*

### 🤖 Claude
*[tools: baca lembar kerja, muat skill docx, edit XML dokumen (Lembar 1 + header semua lembar), validasi, render & cek halaman 1–2, kirim file]*

📎 *File dikirim: DIGESTRA_Lembar_Kerja_update.docx*

Lembar 1 udah kuperbarui sesuai masukan Pak Ben tadi, filenya DIGESTRA_Lembar_Kerja_update.docx.

**Isian per baris:**
- **Siapa terdampak:** jumlah pekerjanya kuisi ±40–50 orang. Kutambahkan juga pengelola SPPG yang membiayai LPG nonsubsidi, karena ini yang nyambung ke return yang kalian fokuskan.
- **Masalah:** kutambah satu kalimat soal alternatif yang ada belum cocok (maggot terhambat garam, kompos butuh penyerap) dan dapur yang tetap beli LPG tiap hari. Kata "melanggar" kuganti jadi "belum memenuhi" supaya nggak menyudutkan mitra kalian sendiri.
- **Dampak terukur:** "0 dari 5 kategori" yang bikin Pak Ben bingung kutulis ulang biar jelas. Kutambah harga LPG Rp220rb/tabung 12 kg, plus pengakuan jujur bahwa konsumsi LPG dan penyusutan sisa belum diukur. Ini jawaban langsung buat pertanyaan Pak Ben soal susut.
- **Sumber data:** ditambah sumber harga LPG, larangan LPG 3 kg, dan sesi mentoring hari ini.
- **Bukti kebutuhan:** ada baris ke-3, yaitu bukti BGN benar-benar menutup SPPG (833 dapur, dan 27 SPPG di Sampang karena IPAL). Ini yang tadi ditanya Pak Ben.

Header semua lembar (nama tim, ketua, sub-tema) juga udah kuisi. Mentor Lembar 1 kuisi Pak Ben, Lembar 5 Bu Dien. Mentor Lembar 2–4 masih kosong karena belum tahu siapa.

Karena baris ke-3 itu, Lembar 1 sekarang lebih sedikit dari satu halaman, jadi baris itu tumpah ke halaman 2. Kalau wajib pas satu halaman, baris 3 bisa dihapus, karena minimal buktinya cuma 2.

---
### 🧑 Ilyas
Bikin lembar 2 nya, masih pak ben

### 🤖 Claude
*[tools: isi 56 placeholder Lembar 2 di XML dokumen, validasi, render & cek halaman 3–4, kirim file]*

📎 *File dikirim: DIGESTRA_Lembar_Kerja_update.docx*

Lembar 2 udah kuisi di file yang sama (DIGESTRA_Lembar_Kerja_update.docx), dan Lembar 1-nya tetap ada di situ. Mentornya kuisi Pak Ben.

**Garis besarnya:**
- **Solusi satu kalimat:** digester modular + monitoring IoT + AI lokal: olah sisa jadi biogas, peringatan dini sebelum gagal asam, pencatatan Perban otomatis.
- **Pembeda (dengan angka):** digester biasa baru ketahuan gagal setelah pH < 6,5. DIGESTRA menargetkan peringatan **≥24 jam lebih awal**, jadi digesternya tetap menghasilkan (±12,5 kg LPG/bulan, angka simulasi). Ini nyambungin return ke AI.
- **3 kebutuhan:** (1) sisa diolah dan menghasilkan nilai, (2) digester tetap stabil walau petugasnya ganti-ganti, (3) pencatatan 5 kategori otomatis. Masing-masing udah ada fungsi, komponen, dan cara ujinya. Sel A/B/C dipakai sebagai pembanding non-AI vs AI.
- **Target teknis:** peringatan ≥24 jam, biogas ≥50 L/kg di minggu ke-3 (≈Rp390/kg), dan galat timbang ≤2% dengan akurasi pilah ≥90%.
- **BOM:** total Rp3,35 jt dari batas Rp4,5 jt.

**Cek ini dulu sebelum disetor ke Pak Ben:**
1. **Harga di BOM itu perkiraanku**, bukan harga toko. Ganti pakai harga asli yang kalian beli atau rencanakan.
2. **Raspberry Pi kutulis "Pinjam, Rp0".** Kalau ternyata harus beli (sekitar Rp1–1,5 jt), totalnya mepet ke Rp4,5 jt.
3. **Target ≥24 jam dan ≥50 L/kg itu target yang kupasang**, belum dari data. Sesuaikan sama yang realistis menurut Nando dan Dauzan, apalagi kalau sel Mini baru jalan.

<details><summary>Isi Lembar 2 yang dimasukkan ke dokumen (dari skrip pengisian)</summary>

**Solusi satu kalimat:** DIGESTRA adalah digester anaerob modular dengan monitoring IoT dan AI lokal yang mengolah sisa pangan SPPG menjadi biogas untuk memasak, memberi peringatan dini sebelum reaktor gagal asam, dan mencatat sisa per kategori Perban BGN secara otomatis.

**Pembeda:** Digester biasa baru ketahuan gagal setelah pH turun di bawah 6,5 dan gas berhenti. DIGESTRA menargetkan peringatan ≥24 jam lebih awal, sehingga digester tetap produktif (Tote 1.000 L: ±0,97 m³ biogas/hari ≈ 12,5 kg LPG/bulan, simulasi) walau dioperasikan petugas dengan pelatihan 1 hari.

| Kebutuhan | Fungsi | Komponen | Cara uji |
|---|---|---|---|
| Sisa pangan basah diolah di SPPG, tidak diserahkan ke DLH, dan menghasilkan nilai bagi dapur | Mencerna sisa kategori 1–3 menjadi biogas pada 35 °C; serat ke komposter | Sel digester 30 L (×3), pemanas 300 W bertermostat, pengaduk motor DC 12 V, pengukur gas metode perpindahan larutan garam jenuh | Volume biogas harian dinormalkan per kg umpan selama ±3 minggu; dikonversi ke setara LPG (Rp/kg sisa) |
| Digester tetap stabil walau petugas sering berganti dan pelatihan hanya 1 hari | Deteksi dini pengasaman dan resep umpan harian yang dikirim ke operator lewat WhatsApp | Sensor pH, suhu (DS18B20), tekanan (BMP280) → ESP32 → Raspberry Pi offline: CUSUM + regresi logistik, LP resep umpan, Gemma 3 1B | Sel A (kontrol) vs Sel B (resep AI) vs Sel C (beban +50%/3 hari); ukur selang peringatan sebelum pH < 6,5 dan alarm palsu |
| Sisa pangan tercatat per 5 kategori sesuai format Perban BGN tanpa menambah beban petugas | Timbang per kategori, rekap harian dan bulanan otomatis untuk laporan ke pemda | Load cell 60 kg + HX711, tombol kategori, ESP32, basis data lokal | Berat dibandingkan timbangan acuan; audit pemilahan manual mingguan (% benar per kategori) |

**Diagram alur:**
```
Sisa pangan SPPG → Stasiun timbang-pilah (load cell + ESP32, 5 kategori)
   → Kat. 1–3 → Digester 35 °C + pengaduk → Biogas → penangkap air → penyaring H₂S (wol baja) → kantong gas → kompor
   → Kat. 4 (serat) → Komposter      → Kat. 5 (non-olah) → alur sampah SPPG
Sensor pH, suhu, tekanan, gas → ESP32 → Raspberry Pi (offline)
   → prediksi sisa H+1 · resep umpan · deteksi dini asam · asisten bahasa (Gemma 3 1B)
   → pesan WhatsApp ke operator + laporan Perban BGN otomatis
Pengaman (water seal, katup NC, termostat) bekerja terpisah dari AI dan tanpa listrik.
Prototipe hackathon: 3 sel Mini 30 L; biogas diukur dengan botol perpindahan, tidak disalurkan ke kompor.
```

**Target teknis:**

| Parameter | Satuan | Baseline | Target | Cara ukur |
|---|---|---|---|---|
| Selang peringatan dini sebelum pH < 6,5 (Sel C) | jam | 0 jam (alarm ambang pH biasa) | ≥24 jam; alarm palsu ≤1/minggu di Sel A dan B | Log pH ESP32 dan log alarm; bandingkan waktu alarm dengan waktu pH < 6,5 |
| Produksi biogas per kg sisa (normal, 35 °C) | L/kg umpan | 0 (sisa diserahkan ke DLH); simulasi 117 L/kg | ≥50 L/kg pada minggu ke-3 (≈ setara Rp390/kg sisa) | Botol perpindahan larutan garam jenuh, koreksi suhu, tekanan, dan uap air; umpan ditimbang |
| Ketelitian pencatatan sisa per kategori | % dan kategori | Manual; 0 dari 5 kategori | Galat berat ≤2%; 5/5 kategori; akurasi pemilahan ≥90% | Timbangan acuan; audit sampel ember mingguan |

**BOM:**

| Komponen | Qty | Harga satuan (Rp) | Total (Rp) | Asal | Status |
|---|---|---|---|---|---|
| Set sel digester Mini 30 L: drum, pemanas akuarium 300 W bertermostat, motor DC 12 V gearbox, fitting PVC, botol perpindahan gas | 3 | 450.000 | 1.350.000 | Lokal (pemanas impor) | Beli |
| Set sensor dan kontroler per sel: ESP32, modul + elektroda pH, DS18B20, BMP280, PSU 12 V, larutan buffer pH | 3 | 500.000 | 1.500.000 | Impor | Beli |
| Stasiun timbang-pilah: load cell 60 kg, HX711, platform, tombol kategori, ESP32 | 1 | 500.000 | 500.000 | Impor (platform lokal) | Beli |
| Raspberry Pi 4/5 + kartu SD + adaptor (AI lokal) | 1 | 0 | 0 | Impor | Pinjam (lab UPI, konfirmasi) |
| **Total** | | | **Rp3.350.000** (sisa Rp1.150.000 untuk inokulum, NaHCO₃, cadangan) | | |

</details>

---
### 🧑 Ilyas
*(pesan berisi lampiran — catatan/transkrip masukan Pak Ben untuk Lembar 1–2; teks pesan kosong)*

### 🤖 Claude
Pak Ben intinya ngasih 3 catatan, dan yang paling berat yang pertama.

**1. Ceritanya lompat.** Lembar 1 bilang "25 kg sisa dibuang ke DLH", terus Lembar 2 tiba-tiba "AI deteksi gagal asam". Pembaca nggak pernah dikasih tahu kalau alat biogas itu bisa gagal. Jadi ada mata rantai yang hilang di tengah.

**Perbaikannya, cerita 4 langkah pakai bahasa awam:**
1. SPPG wajib mengolah sisa makanan, kalau nggak bisa ditutup. Sekarang 25 kg/hari masih dibuang.
2. Sisa makanan basah dan berkuah paling cocok diolah jadi biogas. Maggot mati kena garam, kompos butuh bahan kering.
3. **Masalahnya, alat biogas kecil gampang "masam" lalu berhenti produksi kalau isiannya salah, dan petugas SPPG bukan ahli biogas, sering ganti-ganti.** ← ini yang hilang
4. DIGESTRA: alat biogas yang ngasih tahu petugas lewat WA berapa sisa yang boleh dimasukkan, dan bunyi sebelum alatnya rusak. Bonusnya: sisa tercatat otomatis buat laporan BGN, dan gasnya bisa dipakai masak.

**2. Terlalu teknis.** Ganti istilahnya pas ngomong:
- Digester → "tangki biogas"
- Anaerob → nggak usah disebut
- Asidifikasi / pH < 6,5 → "alatnya masam lalu berhenti produksi"
- IoT, AI, Raspberry, LightGBM → "sensor + sistem yang kasih tahu lewat WA". Detail teknisnya pindahin ke lampiran.

Satu kalimat buat pembuka: **"DIGESTRA mengubah SPPG jadi Eco SPPG: sisa makan anak sekolah habis diolah di dapur sendiri jadi gas masak, dan laporannya ke BGN jalan otomatis."**

**3. Judulnya beda-beda.** Di deck tertulis "jaringan digester... deteksi anomali sisa pangan", sedangkan di proposal "digester anaerob cerdas... deteksi anomali pada pengolahan sisa pangan SPPG". Pakai judul proposal persis, karena itu yang terdaftar di daftar Top 30. "Eco SPPG" taruh di bawahnya sebagai tagline.

**Lampu merah: ini udah dua kali kejadian.** Teman kamu bilang **"digesternya di warga, gasnya dikirim ke SPPG dalam bentuk tabung"**. Ini bertentangan sama semua dokumen kalian: di dokumen, Tote ada di SPPG dan gasnya dialirkan lewat kantong ke kompor, sedangkan Drum di warga dipakai warga sendiri. Selain itu, **biogas nggak bisa ditabung kayak LPG**. Metana nggak mencair di suhu ruang, jadi harus dimurnikan dan dikompres ke tekanan sangat tinggi, yang mahal dan berbahaya. Kalau juri energi dengar kata "tabung", itu bakal langsung diserang.

Sebelum jam 13.00, sepakati satu versi di tim dan semua ngomong yang sama.

Mau kuupdate kalimat solusi dan pembeda di Lembar 2 ke versi awam ini, sekalian kubikinin kerangka deck 8 slide, sebelum sesi pitching jam 13.00?

---

### 🧑 Ilyas
Ini menurut Anda gimana ya? Soalnya menurut kepala SPPG, realnya mereka itu nggak mau ada tangki atau digester di dalam SPPG. Mereka pengennya bentuk tabung tuh di SPPG gitu. Jadi istilahnya digesternya beda tempat gitu. Tapi karena laporannya udah terlanjur gini, mendingan kayak gimana?

### 🤖 Claude
*(balasan kosong / terputus)*

### 🧑 Ilyas
Menurut Anda bagusnya bagaimana? Soalnya menurut kepala SPPG, realnya mereka itu nggak mau ada tangki atau digester di dalam SPPG karena bakal jadi pertanyaan untuk inspeksi itu tentang sterilisasi gitu. Nah, jadi mereka pengennya tuh digesternya di luar, di tempat yang berbeda dari SPPG gitu ya, di warga. Nah, tapi kan kita udah bikin laporan yang seperti ini. Jadi mending bagaimana

### 🤖 Claude
Ikuti kondisi nyatanya. Pindahkan digesternya ke luar SPPG, dan **jadikan perubahan ini kekuatan, bukan kelemahan**. Ini justru bukti validasi dari pengguna langsung, yang dicari Pak Ben dan juri.

**Kenapa nggak masalah walau laporan udah terlanjur:**
- Proposal itu dokumen masuk. Hackathon menilai perkembangan setelahnya, dan berubah desain karena masukan mitra itu poin plus. Cukup bilang: *"Setelah validasi dengan kepala SPPG, kami memindahkan digester ke luar dapur karena alasan inspeksi sterilisasi."*
- **Arsitektur kalian sebenarnya udah siap buat ini.** Modul Drum di warga, ember tertutup berlabel, dan LoRa jarak ±1 km itu semua udah ada di dokumen teknis. Yang berubah cuma satu: Tote pindah dari "area 4×3 m di SPPG" ke titik warga atau komunitas dalam radius ±1 km.
- BGN sendiri mendorong kerja sama antara SPPG, pemerintah daerah, dan pihak ketiga untuk mengoptimalkan pengelolaan limbah. Jadi pengolahan di luar SPPG tetap sah secara aturan.

**Bentuk barunya:**
- **Di SPPG:** cuma stasiun timbang dan ember tertutup. Bersih, aman buat inspeksi, dan laporan Perban jalan otomatis.
- **Di warga:** Tote dan Drum. Gasnya dipakai di situ buat kompor warga, warung, atau dapur komunitas.

**Yang jangan dijanjikan: gas balik ke SPPG dalam bentuk tabung.** Biogas nggak bisa ditabung kayak LPG. Harus dimurnikan dan dikompres ke tekanan sangat tinggi, dan itu nggak masuk akal di skala ini. Kalau kepala SPPG nanya, jawabannya: "Gasnya untuk warga sekitar, Pak. Yang SPPG dapat itu sampahnya beres dan laporannya otomatis."

**Efeknya ke cerita kalian, malah lebih rapi:**
- **Return buat SPPG:** kepatuhan dan dapur bersih. Ini sesuai yang diarahkan Pak Ben tadi.
- **Return buat warga:** gas masak. Ini sesuai keinginan DLH Solo soal pengelolaan sampah berbasis warga.
- **Bonus:** kalau di lokasi warga pemanas 300 W dihilangkan, neraca energinya nggak minus lagi, jadi sekalian ngejawab kritik Pak Budi. Gasnya lebih sedikit, tapi tanpa biaya listrik.

Yang tetap harus kalian siapkan: siapa pemilik lahan di warga, dan siapa yang bawa ember tiap hari.

Mau kuupdate Lembar 1 dan 2 sekarang dengan lokasi baru dan bahasa awam ini?

---

### 🧑 Ilyas
Tapi kalo sekarang kan udah ada pengolahan ke maggot, itu gimana

### 🤖 Claude
Jangan dilawan, jadikan **pasangan**. Maggot dan digester itu cocoknya ke jenis sisa yang beda:

| Jenis sisa | Cocok ke |
|---|---|
| Sisa persiapan: kupasan sayur dan buah, mentah, nggak asin | **Maggot** |
| Sisa piring: nasi, lauk berkuah, asin, berminyak | **Digester** |
| Serat keras: tongkol, batang | Kompos |

Stasiun timbang-pilah kalian udah memisahkan sisa ke kategori-kategori itu. Jadi DIGESTRA bukan pengganti maggot, tapi **yang mengarahkan tiap jenis sisa ke pengolahan yang paling cocok**, dan mengurus bagian yang maggot nggak sanggup.

**Jawaban kalau ditanya:**
"Maggot bagus untuk sisa mentah, Pak. Masalahnya, sebagian besar sisa SPPG itu sisa piring yang sudah dimasak, asin, dan berkuah, dan itu yang menghambat maggot. Sistem kami memilah sisanya: yang mentah tetap ke maggot, yang berkuah ke biogas. Jadi SPPG yang sudah pakai maggot nggak perlu berhenti, malah maggotnya jadi lebih sehat."

Ini sekalian ngejawab pertanyaan Pak Ben tadi soal "nilai tambahnya apa kalau mereka sudah punya maggot".

**Dua hal yang perlu kalian cek:**
1. Klaim "maggot terhambat garam" sejauh ini cuma dari omongan tim. Cari satu jurnal soal larva BSF dan kadar garam atau minyak, biar ada sumbernya.
2. Sisa berminyak (kategori 3) juga nggak boleh banyak-banyak masuk digester. Di dokumen kalian porsinya memang dibatasi lewat resep, jadi jangan bilang digester bisa makan semuanya.

---

### 🧑 Ilyas
Maksud aku kalo maggot tuh di sppg juga langsung atau area terpisah, sistem distribusi pengolahan limbah saat ini kondisinya gimana

### 🤖 Claude
*[tools: web search "SPPG sisa makanan maggot diambil peternak dikirim ke luar dapur MBG"]*

Umumnya **di luar SPPG**. Pola yang paling sering muncul: SPPG cuma menyerahkan sisanya, terus pengolahannya di tempat lain.

- **Jakarta, lewat DLH:** "Sampah organik dari dapur SPPG akan kami tangani untuk selanjutnya dibawa ke TPS 3R dan didistribusikan ke penggiat biokonversi maggot Black Soldier Fly (BSF)," kata Kepala DLH Jakarta. Ada juga Rumah Maggot Satpel Cempaka Putih yang mengolah sampah dari program MBG.
- **Maros, lewat peternak:** tiga SPPG kerja sama dengan kelompok peternak binaan Pertamina. Sebagian limbah makanan yang tidak langsung digunakan sebagai pakan bebek juga dimanfaatkan untuk budidaya maggot.
- **Ada juga yang di lokasi SPPG**, contohnya SPPG Pulogebang yang berinisiatif memanfaatkan sisa makanan MBG sebagai limbah organik dalam budi daya maggot untuk kebutuhan pakan ikan. Tapi ini lebih jarang.

**Artinya buat kalian, ini kabar bagus.** Alurnya sama persis dengan keinginan kepala SPPG Cibabat 3: **SPPG pilah dan serahkan → diangkut → diolah di luar dapur.** Model DIGESTRA yang digesternya di warga nggak aneh, karena pola itu memang udah jalan.

**Tapi ada yang harus diwaspadai.** Kepala SPPG di Jakarta bilang soal maggot: "Alhamdulillah, maggot bisa mencakup seluruh sampah harian dapur kami". Jadi klaim "maggot gagal karena garam" bisa dipatahkan juri. Jangan jadikan argumen utama.

**Posisi yang lebih aman:**
"Di kota yang DLH-nya punya program maggot, sistemnya udah jalan. Di Cimahi belum ada: sisanya cuma ditimbun. DIGESTRA mengisi celah di daerah yang belum punya pengolahan, dan bisa dipasang di titik pengumpulan yang sama dengan maggot, misalnya TPS 3R, khusus untuk sisa berkuah. Ditambah pencatatan otomatis yang nggak dimiliki sistem maggot."

---
### 🧑 Ilyas
update lagi dokumennya dan tambah ke bagian 3
Tapi bahasanya perbaiki dikit:
Asam jangan masam

### 🤖 Claude
*[tools: revisi Lembar 1–2 (lokasi pengolahan di luar dapur, bahasa awam), isi 22 placeholder Lembar 3, validasi, render & cek halaman, kirim file]*

📎 *File dikirim: DIGESTRA_Lembar_Kerja_update.docx*

Lembar 1–3 di DIGESTRA_Lembar_Kerja_update.docx udah kuperbarui. Istilahnya pakai "asam", nggak ada "masam" sama sekali.

**Lembar 1, sekarang ada mata rantai yang tadi hilang:**
- Ada keterangan kepala SPPG: pengolahan harus di luar dapur karena urusan inspeksi higiene. Di daerah lain sisa SPPG diolah di luar dapur, sedangkan di Cimahi belum ada jalurnya, jadi sisanya ditimbun.
- Ada kalimat jembatan: tangki biogas kecil gampang gagal karena isinya jadi asam, dan pengelolanya bukan ahli.
- Klaim maggot terhambat garam kuhapus, karena bisa dipatahkan juri. Baris LPG juga kuhapus.

**Lembar 2, bahasa awam dan lokasi baru:**
- Solusi: "DIGESTRA mengubah SPPG menjadi Eco SPPG: sisa ditimbang dan dicatat otomatis di dapur, lalu diolah jadi gas masak di tangki biogas warga sekitar yang dijaga sensor agar tidak gagal."
- Diagramnya dipisah jadi dua bagian, **Di SPPG** dan **Di lokasi warga (±1 km)**.

**Lembar 3, peta kriteria Demo Day:** buktinya kuisi per kriteria dan kupetakan ke slide 1–8, plus target skornya. Kalau semua target tercapai, nilainya sekitar **2,95**, sedikit di atas batas lulus 2,80. Kriteria terlemah ada di hilirisasi: kuberi target 2, karena skor 4 butuh TKT 5 sementara kalian masih TKT 3.

**Cek sebelum disetor:**
- **"±30% nilai BOM lokal" itu perkiraan kasarku.** Hitung ulang setelah harga BOM-nya asli.
- **Tabel slide di Lembar 3 bagian B cuma ada 7 baris di template**, padahal judulnya "delapan slide". Itu bawaan template, jadi tanya panitia slide ke-8 isinya apa. Biasanya penutup atau permintaan dukungan.
- **Lokasi tangki di warga belum ada.** Pas ditanya, jawab jujur: "sedang dicari bersama SPPG".

<details><summary>Isi Lembar 3 yang dimasukkan (bukti · slide · target skor)</summary>

| Kriteria | Bukti | Slide | Target |
|---|---|---|---|
| Demo fungsional | Live: stasiun timbang mencatat per kategori ke dasbor; sel 30 L dengan sensor pH, suhu, tekanan; peringatan dini muncul di WhatsApp; hasil uji dibandingkan target Lembar 2 bagian D | 4 | 3 |
| Validasi masalah | Keterangan Kepala SPPG Cibabat 3 (bersedia mengalihkan sisa, pengolahan di luar dapur, berbagi data menu); data timbang harian; Perban BGN 1/2026; bukti penutupan SPPG oleh BGN | 2 | 3 |
| Peran AI | Takaran isian dari prediksi menu H-1 dan peringatan dini asam ≥24 jam; pembanding Sel A (tanpa AI) vs Sel B (dengan AI); tabel pembanding dengan komposter, maggot, dan tangki biogas biasa | 3 | 3 |
| Dampak | Per SPPG ±14 kg/hari (±5,1 ton/tahun) tidak ditimbun; skala 19.188 SPPG ≈ 98 ribu ton/tahun; gas masak untuk warga; replikasi Soloraya lewat titik uji komunitas DLH Surakarta | 5 | 3 |
| Kandungan lokal | PCB kontroler CP-101, firmware, model AI, dan dasbor dirancang tim; tangki, pipa, dan rangka lokal; ±30% nilai BOM lokal (perkiraan dari Lembar 2), elektronika impor diganti bertahap | 6 | 3 |
| Hilirisasi | TKT 3 (target TKT 4 Jan 2027, TKT 5 Mei 2027); mitra pilot SPPG Cibabat 3; lokasi tangki warga radius ±1 km sedang dicari; 3 gerbang verifikasi keselamatan | 7 | 2 |
| Penyampaian | Alur 4 langkah: wajib olah sisa → sisa basah cocok jadi biogas → tangki kecil gampang asam → DIGESTRA; bahasa awam; jawaban teknis oleh tim teknik, bisnis oleh tim ekonomi | 1–8 | 3 |

</details>

---
### 🧑 Ilyas
Yang soal komenan ai gausah dianggap dulu, yang penting lanjut progress dulu aja. Yang penting beres dulu, baru aku poles lagi

*Lampiran: DOC-20261128-WA0008.pptx (deck 8 slide + masukan Pak Ben)*

### 🤖 Claude
*[tools: muat skill pptx, ekstrak & render 8 slide, edit isi slide 1–8 + catatan pembicara, validasi, render ulang, kirim file]*

📎 *File dikirim: DIGESTRA_PitchDeck_8slide_rev.pptx*

Masukan Pak Ben yang soal isi udah kumasukkan ke DIGESTRA_PitchDeck_8slide_rev.pptx. Komentar soal "gaya AI" kulewati dulu, sesuai permintaanmu. Desainnya nggak kuubah, cuma isinya.

**Yang berubah:**
- **Slide 1, Leuwigajah:** sekarang jelas fakta. Ada label "FAKTA · TPA LEUWIGAJAH, CIMAHI · 21 FEBRUARI 2005", dan "157 jiwa" kuganti jadi "157 orang meninggal saat…". Ada kotak putus-putus **"Tempel screenshot berita di sini"**. Aku nggak bisa ambil gambar berita, jadi screenshot-nya kamu yang tempel. Frasa "isi tabung biogas" kubuang.
- **Slide 3, jembatan cerita yang hilang:** judulnya sekarang "Sisa basah paling cocok jadi biogas, tapi tangki kecil gampang gagal asam". Klaim maggot terhambat garam kuganti jadi "butuh pengolah di luar dapur; di Cimahi belum tersedia".
- **Slide 2, 4, 6, 8, lokasi baru:** tangki ada di lokasi warga ±1 km, dan di SPPG cuma stasiun timbang. Kesimpulan simulasi sekarang ditulis "±3 jam nyala kompor per hari", bukan "masak subuh SPPG". Penutupnya jadi "metana yang sama tertangkap aman dan menyalakan kompor warga".
- **Slide 5, nyambungin Leuwigajah ke keamanan:** "Pelajaran Leuwigajah: metana tidak boleh bergantung pada software."
- **Slide 7, dampak dan TKDN (yang tadi kurang menurut Pak Ben):** grafik pupuk cair Rp21–35 jt kuhapus, diganti tiga angka besar: **±14 kg/hari per SPPG → ±1.000 ton/tahun (Bandung) → ±98 ribu ton/tahun (nasional)**. Ditambah baris TKDN: PCB, firmware, model AI, tangki, dan rangka dirancang lokal.
- **Catatan pembicara** di slide yang berubah udah kusesuaikan semua.

**Masih harus kamu isi atau cek:**
1. **Screenshot berita** di slide 1.
2. **Grafik di slide 6** masih ada tulisan "periode memasak 03.00–06.00", jejak skenario SPPG yang lama. Itu gambar, jadi nggak bisa kuedit. Ganti grafiknya, atau biarin dulu.
3. **Slide 6 "Sedang berjalan: 3 sel mini…"**: tadi temanmu bilang ke Pak Ben uji yang jalan baru digester di lab. Pastikan tulisan ini sesuai kondisi sebenarnya.
4. **Hasil uji (demo)** belum ada. Ini yang tadi dijanjikan bakal ditambah setelah prototipe jadi.

<details><summary>Catatan pembicara baru (dari skrip edit)</summary>

**Slide 1:** Buka dengan fakta, beri jeda setelah angka 157.
21 Februari 2005, di Cimahi. Gunungan sampah setinggi 60 meter di TPA Leuwigajah longsor setelah hujan semalaman dan ledakan gas metana. 157 orang meninggal, Kampung Cilimus dan Kampung Pojok tertimbun. Ini kejadian nyata, dan dari tragedi inilah lahir Hari Peduli Sampah Nasional.
Pemicunya metana dari sampah organik yang membusuk, lepas tanpa kendali. Gas yang sama sebenarnya adalah biogas, yang bisa ditangkap dan dipakai. Pertanyaannya: 21 tahun kemudian, apakah kita sudah berhenti menimbun metana?

**Slide 3:** Kenapa tidak dikompos atau dikasih maggot saja? Sisa pangan matang itu basah, 74 sampai 90 persen air. Kompos butuh bahan penyerap kering. Maggot butuh pengolah di luar dapur, dan di Cimahi jalur seperti itu belum ada.
Untuk sisa basah, biogas paling cocok. Masalahnya, tangki biogas kecil gampang gagal: kalau isiannya naik-turun, isinya jadi asam dan gasnya berhenti. Pengelolanya juga bukan ahli biogas, pelatihannya cuma sehari.
Tapi SPPG punya satu hal yang tidak dimiliki dapur lain: menunya sudah direncanakan H-1. Jadi sisa pangan bisa kita prediksi sebelum sisa itu ada, dan isian tangki bisa diatur sebelum tangki jadi asam.

**Slide 4:** Jawaban kami: metana yang dulu lepas di gunungan sampah, kami tangkap di tangki tertutup.
Di SPPG hanya ada stasiun timbang-pilah. Sisa ditimbang per kategori dan laporan BGN tersusun otomatis. Tidak ada tangki di dapur, sesuai permintaan kepala SPPG karena inspeksi higiene.
Sisa dibawa dalam ember tertutup ke tangki biogas 1.000 liter di lokasi warga, sekitar 1 km dari SPPG, ditambah drum 220 liter di rumah warga. Tiga tangki uji 30 liter dipakai untuk melatih AI.
Dengan isian 8,3 kg per hari, simulasi kami memperkirakan tangki 1.000 liter menghasilkan sekitar 0,97 meter kubik biogas per hari.

**Slide 6:** Bukti kami saat ini masih di tingkat simulasi, dan kami jujur soal itu. Median produksi tangki 1.000 liter 0,97 meter kubik per hari. Dari 2.000 iterasi Monte Carlo, 75,1 persen cukup untuk sekitar 3 jam nyala kompor per hari. Setara sekitar 0,42 kg LPG per hari.
Karena itu kami menjalankan tiga tangki uji dengan sisa pangan asli SPPG: sel A tanpa AI, sel B diatur AI, sel C sengaja diisi berlebih untuk menguji seberapa awal alarm asam muncul. Hasilnya kami tunjukkan saat demo.

**Slide 7:** Kalau dihitung energi saja, nilainya kecil. Dampak terbesarnya ada di sampah yang tidak lagi ditimbun: sekitar 14 kg per hari per SPPG, atau 5 ton per tahun. Kalau diterapkan di sekitar 200 SPPG di Kota Bandung, itu sekitar seribu ton per tahun; di seluruh 19.188 SPPG, sekitar 98 ribu ton per tahun.
Model bisnisnya dua tahap. Produk pembuka: stasiun timbang dan laporan BGN otomatis, langsung menjawab kewajiban Perban. Produk lanjutan: tangki biogas dan AI di lokasi warga, yang memberi gas masak untuk warga sekitar.
Untuk Soloraya, kami menyiapkan replikasi lewat titik uji komunitas DLH Surakarta. Kontroler, firmware, model AI, tangki, dan rangkanya dirancang dan dibuat lokal.

**Slide 8:** Peta jalannya enam bulan. November: tiga tangki uji dan stasiun timbang, TKT 3. Desember di hackathon: uji sel A, B, C dan demo laporan BGN otomatis. Januari: pengaman lulus uji lab, TKT 4. Februari sampai Maret: pilot tangki 1.000 liter di lokasi warga dekat SPPG. April sampai Mei: empat drum warga dan AI aktif, target 14 kg per hari teralihkan dari TPA, TKT 5.
Kami tim enam orang dari UPI, ITENAS, dan UNDIP, dari proses biogas sampai keekonomian.
Penutup: Tahun 2005, metana mengubur dua kampung di Cimahi. Kami ingin metana yang sama tertangkap aman dan menyalakan kompor warga. Terima kasih.

</details>

---
### 🧑 Ilyas
Saran pertanyaan abis ini

### 🤖 Claude
Habis ini jam 14.00 sesi **TKT + formulir invensi**, lalu jam 15.00 **RAB** sama Bu Dien. Ini pertanyaan yang paling berguna buat kalian, urut dari yang paling penting.

**Sesi TKT dan invensi (14.00):**
1. "Kami punya simulasi lengkap dan 3 tangki uji yang baru mulai. Itu cukup buat klaim TKT 3, atau baru TKT 2 sampai ada data uji?" *Jawabannya nentuin isi slide dan Lembar 4.*
2. "Yang paling layak dipatenkan dari sistem kami itu metode pengaturan isian tangki dari prediksi menu H-1. Itu masuk paten sederhana, atau cukup hak cipta software?"
3. "Kami mau demo di acara publik 18–20 Des. Apa yang boleh ditunjukkan sebelum KI didaftarkan, supaya nggak dianggap sudah diungkap ke publik?"
4. "Dosen pembimbing, lab Energi Terbarukan UPI (pemberi dana digester awal), dan SPPG mitra itu masuk 'pihak lain yang berhak' di formulir invensi, atau nggak?"

**Sesi RAB (15.00):**
5. "Digesternya sudah didanai lab sebelumnya. Boleh nggak dana Rp4,5 jt dipakai full buat sistem otomasinya (sensor, kontroler, stasiun timbang)?"
6. "Raspberry Pi kami pinjam dari lab. Itu tetap ditulis di RAB dengan nilai Rp0, atau nggak usah ditulis?"
7. "Belanja online dari luar kota yang tibanya mepet 3 Des, bukti pembeliannya pakai invoice marketplace cukup?"
8. "Pembelian bahan habis pakai seperti inokulum, soda kue (NaHCO₃), dan larutan buffer pH boleh masuk RAB?"

**Kalau masih ada waktu sama Pak Ben:**
9. "Untuk SPPG, Bapak lebih yakin kami jual sebagai alat kepatuhan, atau sebagai Eco SPPG yang bisa dipamerkan ke BGN?" *Jawabannya nentuin judul slide 1–2.*

---

### 🧑 Ilyas
Ini tanya jawabnya masih sama pak ben

### 🤖 Claude
Kalau masih sama Pak Ben, pakai pertanyaan bisnis dan pitching, karena itu keahliannya. Soal teknis dan TKT simpan buat sesi berikutnya.

1. **"Kalau Bapak jadi kepala SPPG, berapa yang wajar dibayar untuk stasiun timbang + laporan otomatis: beli putus, sewa bulanan, atau dibayar per laporan?"** *Ini nentuin model harga kalian, yang sekarang belum ada.*
2. **"Yang bayar sebaiknya siapa, Pak: SPPG, yayasan mitra, DLH, atau BGN langsung?"** *Ini nentuin target pembeli di pitch.*
3. **"Untuk SPPG, Bapak lebih yakin kami jual sebagai alat kepatuhan, atau sebagai Eco SPPG yang bisa dipamerkan ke BGN?"** *Jawabannya nentuin judul dan slide pembuka.*
4. **"Kalau juri cuma ingat satu angka dari pitch kami, sebaiknya angka yang mana?"** *Biar slide-nya fokus.*
5. **"Gas sekarang untuk warga, bukan SPPG. Itu melemahkan cerita return untuk SPPG, atau justru bagus sebagai dampak sosial?"**
6. **"Dari 8 slide tadi, slide mana yang paling bisa dibuang atau digabung?"**

Kalau waktunya cuma cukup buat satu, tanya nomor 1. Itu lubang terbesar di deck kalian, karena belum ada harga dan belum jelas siapa yang bayar.

---
### 🧑 Ilyas
Tolong beresin lembar docx tadi

### 🤖 Claude
*[tools: isi placeholder Lembar 4 & 5, tambah baris inventor 4–6, centang jenis KI, validasi, render & cek halaman 7–10, kirim file]*

📎 *File dikirim: DIGESTRA_Lembar_Kerja_update.docx*

Kelima lembar di DIGESTRA_Lembar_Kerja_update.docx udah terisi semua.

**Lembar 4, TKT dan invensi:**
- **TKT:** kuisi jujur. Indikator 3a "Ya" karena ada simulasinya. Indikator 3b masih "Belum" karena nunggu data sel uji, jadi statusnya **"TKT 3 dalam proses"**. TKT 4–6 kuisi "Tidak".
- **Formulir invensi:** keenam inventor ada beserta NIM/NIDN-nya. Judul invensinya soal metode pengaturan isian dari menu H-1 plus peringatan dini asam. Jenis KI yang kucentang: paten sederhana, hak cipta, dan merek. Isinya juga mencakup tiga ciri pembeda, dua pembanding dari jurnal, pengungkapan sebelumnya ("sudah, terbatas"), dan pihak lain yang berhak.

**Lembar 5, purwarupa dan RAB:**
- Tujuan, target, apa yang dibangun vs ditunda, dan definisi selesai udah terisi.
- **Jadwal:** pesan barang 28 Nov–1 Des, barang tiba sebelum 3 Des, perakitan 4–6 Des, uji 7–17 Des.
- **RAB:** 10 baris, totalnya **Rp3.650.000**, jadi **sisa Rp850.000**. Angkanya sama dengan BOM di Lembar 2 ditambah bahan habis pakai Rp300 ribu.

**Yang masih harus diisi tim:**
1. **Kontribusi (%) tiap inventor.** Itu keputusan tim, jadi sengaja nggak kuisi. Totalnya harus 100%.
2. **Kontak HP/email** semua anggota selain Bu Ayu.
3. **Semua harga di RAB itu perkiraanku.** Ganti pakai harga marketplace asli sebelum sesi Bu Dien jam 15.00.
4. **PIC di jadwal kerja** kuisi sesuai peran di proposal. Sesuaikan kalau pembagiannya beda.
5. **Penelusuran paten di PDKI atau Google Patents** belum dilakukan, dan itu udah kutulis terang-terangan di formulir.

<details><summary>Isi Lembar 4 & 5 yang dimasukkan (dari skrip pengisian)</summary>

**Lembar 4 — TKT**
- 3a: Ya — Dokumen Teknis DIGESTRA, bagian Model Simulasi (0,97 m³/hari; Monte Carlo 2.000 iterasi)
- 3b: Belum — menunggu data sel uji 30 L A/B/C (logbook dan log ESP32); percobaan digester di Lab Energi Terbarukan UPI
- TKT 4–6: Tidak
- Kesimpulan: TKT 3 dalam proses: 3a terpenuhi (simulasi), 3b menunggu data uji sel 30 L

**Lembar 4 — Inventor** (kontribusi % disepakati tim; kontak tidak disalin ke arsip ini)
1. Ayu Laksmi Padmadewi, S.T., M.T. (NIDN)
2. Nando Febriano Seva (NIM 2508962)
3. Dauzan Zaldy Saputro (NIM 152026080)
4. Ilyasa Nafan Faza (NIM 2205965)
5. Pixel Muhammad Januar Rizqi (NIM 2309858)
6. Rasya Arfa Alveriyan (NIM 12020125120060)

**Judul invensi:** Sistem dan metode pengaturan isian digester anaerob skala kecil berbasis prediksi sisa pangan dari rencana menu H-1 dan peringatan dini pengasaman

**Jenis KI:** ☑ Paten sederhana ☑ Hak cipta ☑ Merek

**Ciri pembeda:**
1. Takaran isian harian tiap tangki dihitung dari prediksi sisa per kategori berdasarkan rencana menu H-1 dan batas beban organik.
2. Peringatan dini pengasaman dari selisih produksi gas aktual terhadap model dan tren pH (CUSUM), sebelum pH < 6,5.
3. Pengaman gas (water seal, katup NC, termostat) terpisah dari AI; AI hanya mengirim saran berbahasa sehari-hari tanpa mengubah angka.

**Pembanding:**
1. Logan dkk. (2019), PSEP 127: pemantauan digester sisa makanan berbasis IoT; tanpa prediksi isian dari menu dan tanpa peringatan dini berbasis model.
2. Tiong dkk. (2024), J. Cleaner Production 437: digester sisa makanan terdesentralisasi; tanpa AI pengatur isian. Penelusuran paten (PDKI, Google Patents) belum dilakukan.

**Pengungkapan sebelumnya:** Sudah (terbatas) — proposal ke panitia (7 Nov 2026); sesi mentoring (27–28 Nov 2026); judul tercantum di surat undangan Top 30 (23 Nov 2026); belum dipublikasikan terbuka

**Pihak lain yang berhak:** Universitas Pendidikan Indonesia (Lab Energi Terbarukan: digester dan inokulum); ITENAS dan UNDIP (institusi anggota); SPPG Cibabat 3 (mitra data); LPDP/Kemdiktisaintek (pendanaan Hackathon)

**Lembar 5 — Purwarupa**
- **Tujuan:** Pada 4 Des: 3 tangki uji 30 L berjalan dengan sensor pH, suhu, tekanan → ESP32 → Raspberry Pi; stasiun timbang mencatat per kategori; peringatan dini terkirim ke WhatsApp. Bukti: log data, rekaman dasbor, grafik sel A/B/C.
- **Target:** TKT 3 dengan data eksperimen (Lembar 4). Metrik Lembar 2 D: peringatan ≥24 jam sebelum pH < 6,5; biogas ≥50 L/kg; galat timbang ≤2%, akurasi pilah ≥90%.
- **Dibangun vs ditunda:** dibangun = 3 tangki uji 30 L + sensor, stasiun timbang, dasbor dan laporan otomatis, peringatan dini + pesan WhatsApp; ditunda/disimulasikan = tangki 1.000 L dan drum warga, prediksi ML (LightGBM/GPR), LoRa, penyaluran gas ke kompor.
- **Definisi selesai:** Data sel A/B/C ≥14 hari tersimpan; minimal satu peringatan dini tercatat di sel C sebelum pH < 6,5; laporan 5 kategori tersusun otomatis dari timbangan; demo berjalan 30 menit tanpa intervensi manual.

**Jadwal kerja:**

| Tanggal | Kegiatan | Bukti | PIC |
|---|---|---|---|
| 28 Nov–1 Des 2026 | Finalisasi BOM dan pemesanan komponen | Bukti pemesanan, tanggal tiba ≤3 Des | Pixel M. J. Rizqi |
| 1–3 Des 2026 | Penerimaan komponen; perakitan sensor dan stasiun timbang | Foto barang dan rangkaian; daftar cek | Pixel M. J. Rizqi, Ilyasa N. Faza |
| 4–6 Des 2026 | Integrasi, kalibrasi sensor, uji bocor dan tekanan, mulai uji sel A/B/C | Log kalibrasi; logbook uji | Nando F. Seva, Ilyasa N. Faza |
| 7–17 Des 2026 | Uji berjalan; dasbor, laporan otomatis, peringatan WhatsApp; analisis hasil | Grafik A/B/C; hasil uji vs target Lembar 2 D | Dauzan Z. Saputro, Nando F. Seva |

**RAB (perkiraan):**

| Kategori | Item | Qty | Satuan | Harga (Rp) | Total (Rp) | Asal | Prioritas |
|---|---|---|---|---|---|---|---|
| Alat | Drum HDPE 30 L tutup ulir (tangki uji) | 3 | unit | 75.000 | 225.000 | Lokal | 2 |
| Alat | Pemanas akuarium 300 W bertermostat | 3 | unit | 120.000 | 360.000 | Impor | 3 |
| Alat | Motor DC 12 V bergearbox + poros pengaduk | 3 | unit | 120.000 | 360.000 | Impor | 3 |
| Bahan | Paket fitting PVC, selang, keran, botol perpindahan gas, garam | 3 | paket | 135.000 | 405.000 | Lokal | 2 |
| Alat | ESP32 DevKit (3 tangki uji + 1 stasiun timbang) | 4 | unit | 75.000 | 300.000 | Impor | 3 |
| Alat | Modul pH + elektroda | 3 | set | 250.000 | 750.000 | Impor | 3 |
| Alat | Sensor suhu DS18B20 tahan air + sensor tekanan BMP280 | 3 | set | 45.000 | 135.000 | Impor | 3 |
| Alat | Catu daya 12 V 5 A + kabel dan konektor | 3 | set | 130.000 | 390.000 | Impor | 3 |
| Alat | Stasiun timbang: load cell 60 kg, HX711, platform, tombol kategori | 1 | set | 425.000 | 425.000 | Impor (platform lokal) | 3 |
| BHP | Larutan buffer pH 4 dan 7, NaHCO₃, inokulum aktif | 1 | paket | 300.000 | 300.000 | Lokal | 2 |
| | **Total** | | | | **3.650.000** | sisa **850.000** | |

</details>

---
### 🧑 Ilyas
Ada lagi yang mau ditanya ke pak ben?

### 🤖 Claude
Ada. Ini yang masih bolong dan cocok ditanyain ke Pak Ben. Kalau yang tadi (harga dan siapa yang bayar) belum sempat ditanya, itu tetap nomor satu.

1. **"Lokasi tangki di warga belum ada, Pak. Lebih meyakinkan kalau kami gandeng RW atau bank sampah, atau cukup satu rumah warga dulu?"** Ini nentuin siapa mitra kedua kalian.
2. **"Data kami sekarang masih simulasi. Di pitch, lebih baik kami jujur bilang 'simulasi', atau tunggu hasil uji dulu baru tampilkan angka?"** Ini pengaruh ke slide 6.
3. **"Pembuka Leuwigajah tadi, menurut Bapak masih terlalu menyeramkan, atau udah pas kalau ditutup dengan 'metana sekarang kami tangkap'?"** Biar slide 1 nggak perlu ditebak-tebak lagi.
4. **"Anggota tim ekonomi kami nggak bisa hadir di sini. Yang pitching sebaiknya tetap orang teknik, atau dia tetap pitching walau latihannya online?"**

Kalau waktunya cuma cukup buat satu, tanya **nomor 1**. Mitra lokasi itu bukti paling cepat buat naikin skor hilirisasi kalian, yang sekarang targetnya paling rendah.

---

*— Akhir percakapan (77 giliran) —*

**File yang dihasilkan di chat asli** (tidak ikut di zip ini; unduh dari panel Outputs di chat): DIGESTRA_Lembar_Kerja_update.docx, DIGESTRA_PitchDeck_8slide_rev.pptx
