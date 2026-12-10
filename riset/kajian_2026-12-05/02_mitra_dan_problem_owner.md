# Kajian Mitra & Problem Owner — DIGESTRA @ UNS Innovation Hackathon 2026

Dec 5, 2026 · @Ilyas

## TL;DR (versi pesimis)

Kalau framing-nya tidak berubah, DIGESTRA kemungkinan besar **tidak masuk 3 besar** dari 10 tim Tema 02. Teknisnya rapi, tapi kecocokannya dengan problem owner lemah, dan juri skema ini menilai market-pull, bukan kecanggihan.

1. **Lokasi tidak nyambung.** Problem owner resmi adalah DLH Kota Surakarta dan Disperinaker Kabupaten Sukoharjo. Mitra DIGESTRA adalah SPPG Cibabat 3 di Cimahi. Deck Disperinaker menulis terang: masalah nyata daerah yang mendikte spesifikasi teknologi. Ini lubang terbesar.
2. **Skala kecil di mata DLH.** Seluruh SPPG Solo (kebutuhan ideal ±81 unit × 20–30 kg/hari) hanya ±1,6–2,4 ton/hari, kurang dari 1% timbulan kota 300–400 ton/hari. DIGESTRA bukan jawaban krisis TPA Putri Cempo.
3. **Nilai energinya tipis.** Hitungan tim sendiri: ±12,5 kg LPG/bulan (simulasi), setara ±Rp2,7 juta/tahun per SPPG. Dari 25 kg sisa, hanya ±8,3 kg (33%) yang masuk Tote. Pak Budi Kristiawan sudah bilang neraca energinya rendah.
4. **Pesaing termurah sudah ada di Solo.** KLH menyerahkan komposter ke SPPG Banyuanyar dan Busukan (Jan 2026). Maggot BSF dipakai DLH daerah lain. Klaim "maggot terhambat garam" belum punya sumber.
5. **AI rawan kena "Jebakan 2".** Narasumber Tema 03 mewajibkan pembanding non-AI. LightGBM/GPR di atas data mini-cell ±3 minggu sulit dipertahankan di depan juri.
6. **Bukti lapangan masih tipis.** Angka 25 kg/hari masih estimasi pengelola, belum timbangan. Gas ±0,97 m³/hari masih simulasi.
7. **Satu peluang nyata yang belum dipakai: limbah cair industri etanol (vinasse) Bekonang, Sukoharjo.** Ini sektor 01 di deck Disperinaker. Vinasse adalah umpan anaerob yang sangat asam, jadi gagal-asam adalah risiko utamanya. Itu persis yang dideteksi DIGESTRA. Limbah ini juga mencemari Kali Samin sampai ke intake PDAM Solo, jadi nyambung ke kedua problem owner. Pakai sebagai roadmap, jangan sebagai klaim. Topiknya sensitif karena April 2026 Bupati menindak perajin yang menyalahi izin, jadi selalu sebut "limbah industri etanol", bukan "ciu".
8. **Cek jadwal.** Deck Disperinaker menulis live demonstration 18–20 Des. Info terakhir tim: final 11–13 Des. Konfirmasi ke panitia hari ini.

## Temuan dari materi mentoring 27–28 Nov

Materi narasumber membuka dua hal yang dulu cuma tebakan: siapa pesaing DIGESTRA, dan aturan main penilaian per tema. Rubrik nasional di kajian pertama tetap berlaku. Materi ini menambah syarat yang lebih spesifik.

| Materi | Temuan penting | Implikasi untuk DIGESTRA |
| --- | --- | --- |
| [Deck Disperinaker Sukoharjo](https://drive.google.com/file/d/1oOHjsHs6HXEPCUJgqHIuAilWbXLNuzUU/view) | 139 proposal → 30 finalis. Tema 02 berisi 10 tim; DIGESTRA ada di klaster Waste-to-Energy bersama Syncoal, PITARA, GASIKOM, PlasmaFuels. | Peluang 3 dari 10 di sub-tema. Klaster WtE paling ramai. |
| Deck Disperinaker, "5 Gerbang Validasi" | Problem statement wajib pakai data kuantitatif. Pitch maksimal 8 slide, tiap klaim berbukti. TKT jujur. Barang tiba sebelum 3 Des. | Estimasi 25 kg/hari tanpa timbangan tidak lolos gerbang 1. |
| Deck Disperinaker, "Anatomi Purwarupa" | Purwarupa cukup membuktikan **1 klaim fungsional** saat desktop demo. Dasar piramida: neraca massa & energi tertutup, harus ada yang membiayai operasional dan pembeli hasil olahan (*offtaker*). | Siapa offtaker biogas dan digestat? Saat ini belum ada jawaban. |
| Deck Disperinaker, portofolio Tema 02 | "Syarat absolut": tekno-ekonomi dengan karakterisasi bahan baku akurat dan manajemen residu aman. | 67% sisa yang tidak masuk Tote wajib dijelaskan ke mana. |
| Deck Disperinaker, "Model Kolaborasi" | Pemda membuka TPS, IKM, TPA sebagai living lab untuk pilot. AI diposisikan sebagai pendukung, bukan pengganti keahlian manusia. | Undangan pilot di wilayah Solo/Sukoharjo terbuka. Mitra Cimahi tidak memanfaatkannya. |
| [Paparan DLH Surakarta](https://drive.google.com/file/d/1Z-eba5g3TXaRDzSWD9KJDjtbI_FKPtqg/view) | Fokus: TPA Putri Cempo, smart waste IoT (sensor kapasitas kontainer, rute truk), ekonomi sirkular komunitas, living lab di Laweyan, Ngarsopuro, Gatsu, Ketandan. | Kata kunci DLH: "pengelolaan sampah mandiri berbasis warga". Digester di warga cocok dengan ini. |
| [Materi Pak Budi Kristiawan (sub-tema B)](https://drive.google.com/file/d/1n760eabjZ7meanE7BxDvwUeUPC5zPcpn/view) | TPA Putri Cempo 300–400 t/hari, ±245 t menumpuk, PLTSa olah 50–80 t/hari, 55–60% organik. Contoh digester: 1.000 kg sisa makanan → ±100 Nm³ biogas → ±179 kWh listrik bersih. Fokus besar ke RDF dan gasifikasi. | Rasio 0,1 m³/kg dipakai juri. Pakai angka yang sama di pitch. Fokus Pak Budi menguntungkan tim gasifikasi/RDF. |
| [Paparan Tema 03 (Dr. Faisal Rahutomo)](https://drive.google.com/file/d/1clECEzuGmlzG3iutOfWXSKR_eshzADUC/view) | 4 jebakan: dashboard tanpa aksi, AI untuk masalah sederhana, abaikan kalibrasi & drift (sensor MQ-4 drift), over-engineering. Aturan main: AI wajib diuji melawan metode non-AI. | Berlaku juga untuk DIGESTRA. CUSUM vs ambang pH tetap, dengan angka. |
| [Klinik IP & Readiness (Dr. Ahmad Marzuki)](https://drive.google.com/file/d/1PWJ2o-_dgi6dsa_BAluju1x5jIo7rfTx/view) | TKT dinilai dari bukti yang bisa diperiksa, ambang ≥80% indikator. TKT 5 = komponen di lingkungan relevan; 6 = prototipe di kondisi relevan. Jangan pamer detail sebelum ada pengamanan KI. | Klaim TKT 5–6 butuh uji di lokasi, bukan di lab/kos. |
| [Format RAB](https://drive.google.com/file/d/1viZZBMFj5AMImEII8MlDJUNN5we81rUK/view) | Rp4,5 juta per tim, belanja PKP >Rp2 juta wajib faktur, tidak boleh honor/laptop/konsumsi. | Simpan semua nota. Laporan dana ikut dinilai di inkubasi. |

Catatan: deck Disperinaker dan paparan Tema 03 sama-sama ditulis untuk demo 4–6 Des, lalu Disperinaker menulis 18–20 Des. Aturan mainnya kemungkinan tidak berubah walaupun tanggal bergeser.

## Siapa yang akan menilai dan apa yang mereka pedulikan

Orang yang paling menentukan bukan juri akademik, tapi DLH Surakarta. Tema 02 adalah masalah DLH, dan DLH sedang dikejar darurat sampah dengan target selesai akhir 2026. Siapa persisnya yang duduk sebagai juri belum diumumkan. Panel di bawah ini adalah kandidat terkuat berdasarkan narasumber dan problem owner.

### Problem owner

| Pihak | Kondisi 2026 yang relevan | Yang mereka mau dengar | Yang bikin mereka kehilangan minat |
| --- | --- | --- | --- |
| **DLH Kota Surakarta** (Kepala: Herwin Tri Nugroho) | Wali Kota Respati menyebut 77% sampah Solo organik dan tidak akan mengambil sampah tanpa pemilahan (Feb 2026). APBD Perubahan 2026 diprioritaskan untuk darurat sampah karena ada sanksi. DLH memanggil SCMPP soal target olah 200 t/hari (Agt 2026). TPA Putri Cempo terbakar, lalu masuk masa transisi pemulihan (Sep 2026). | Berapa ton yang tidak lagi masuk Putri Cempo. Bisa dijalankan warga/PKK tanpa teknisi. Murah, bisa direplikasi per kelurahan. | Angka dari kota lain. Teknologi yang butuh operator khusus. Solusi yang skalanya kilogram. |
| **Disperinaker Kab. Sukoharjo** | Empat sektor prioritas: industri alkohol/ciu (limbah tak terkelola), gamelan Wirun, efisiensi mebel, residu TPS. | Resource recovery limbah ciu, efisiensi energi IKM. | SPPG dan MBG bukan urusan mereka. Tanpa jembatan, DIGESTRA nyaris nol relevansi bagi Disperinaker. |
| **Tenant energi Inkubator UNS Innovation Hub** | Disebut di guidebook sebagai mitra pendukung. Nama tenant belum terlihat di materi. | Peluang jadi pemasok atau mitra produksi. | — |

### Mentor dan narasumber (kandidat juri)

| Orang | Latar | Kemungkinan pertanyaan | Cara bicara ke beliau |
| --- | --- | --- | --- |
| **Miftachur "Ben" Robani** (mentor Tema 02) | CEO LindungiHutan, startup *crowdplanting* asal Semarang sejak 2016. Klaimnya ±805 ribu pohon di 50 lokasi dan 517 brand/perusahaan klien ([dailysocial](https://en.dailysocial.id/post/Get-to-know-the-forest-protection-startup-from-Semarang-which-consistently-carries-out-environmental-conservation)). Pikirannya: siapa yang bayar, CSR/ESG korporat, metrik dampak. | Siapa pembelinya, berapa harganya, kenapa tidak maggot saja, mana buktinya. | Satu fokus, satu angka. Dari sesi 28 Nov beliau sudah mengarahkan ke kepatuhan Perban BGN 1/2026, menanyakan bukti sanksi, menanyakan susut sisa, beban administrasi pencatatan, dan retribusi ke DLH, serta menegur ide tes kebasian. |
| **Dr. I.F. Nurcahyo** (mentor Tema 02) | Dosen Kimia FMIPA UNS. Publikasi soal katalis perovskit KCaF₃ ([Garuda](https://garuda.kemdiktisaintek.go.id/author/view/7123845)) dan pengabdian arang tempurung di CV Solo Button. | Komposisi biogas (CH₄, CO₂, H₂S), kapasitas buffer, alkalinitas, kalibrasi sensor gas, mutu digestat. | Bahasa kimia proses, bukan bahasa AI. Siapkan rasio VFA/alkalinitas atau minimal tren pH + suhu + gas. |
| **Prof. Budi Kristiawan** (narasumber sub-tema B) | Teknik Mesin UNS, perpindahan panas dan konversi energi ([profil](https://mesin.ft.uns.ac.id/?p=649)). Materinya menekankan neraca massa-energi, RDF, gasifikasi. | Neraca massa & energi tertutup, efisiensi bersih setelah konsumsi internal alat. | Tunjukkan neraca dari 25 kg sampai residu, termasuk listrik yang dipakai sensor dan pompa. |
| **Dr. Eng. Faisal Rahutomo** (narasumber Tema 03) | Penulis aturan "AI wajib diuji melawan non-AI" dan daftar jebakan IoT. | Apa baseline non-AI-nya, berapa selisih performanya, sudah kalibrasi sensor? | Satu tabel: metode ambang vs CUSUM vs model, dengan lead time dan false alarm. |
| **Dr. Ahmad Marzuki** (Klinik IP & Readiness) | TKT berbasis bukti dan strategi KI. | Bukti TKT apa, sudah ada formulir invensi? | Sebut TKT 4 dengan bukti, target 5. Jangan klaim 6. |

Pola umum: semua orang di tabel ini datang dari Solo atau bekerja untuk masalah Solo dan Sukoharjo. Tim yang bisa menyambungkan solusinya ke sana punya keunggulan yang tidak bisa ditutup dengan teknologi.

### Profil mendalam: ringkasan

Tiga orang paling menentukan nasib DIGESTRA: perwakilan DLH Surakarta (pemilik masalah Tema 02), Pak Ben (sudah mengenal DIGESTRA dan punya pendapat), dan Dr. Nurcahyo (satu-satunya mentor Tema 02 yang bisa menguji kimia prosesnya). Masing-masing mencari bukti yang berbeda.

| Pihak | Pertanyaan yang ada di kepala mereka | Bukti yang mereka percaya | Titik lemah DIGESTRA di mata mereka |
| --- | --- | --- | --- |
| DLH Surakarta | Apakah ini mengurangi sampah ke Putri Cempo dan meredam tekanan KLH, DPRD, warga? | Ton per hari, lokasi uji di Solo, operator warga | Mitra di Cimahi, skala kilogram |
| Disperinaker Sukoharjo | Apa manfaatnya untuk IKM dan tenaga kerja Sukoharjo? | Komponen lokal, sektor prioritas mereka | Tidak ada kaitan langsung |
| Pak Ben | Siapa pembelinya, berapa harganya, dampaknya dilaporkan bagaimana? | Paket, harga, persona, laporan dampak | Belum ada harga dan pembayar |
| Dr. Nurcahyo | Apakah tim paham kimia digester dan batas sensornya? | Data mentah, komposisi gas, alkalinitas | Klaim gas masih simulasi, sensor belum dikalibrasi |
| Prof. Budi | Apakah neraca massa dan energinya tertutup? | Neraca dari input sampai residu | 67% sisa tidak masuk digester |
| Dr. Faisal | Apakah AI-nya lebih baik dari metode biasa? | Tabel pembanding non-AI | Model besar di atas data kecil |
| Dr. Marzuki | Apa yang bisa dilindungi dan TKT-nya berapa? | Bukti per indikator TKT | Klaim TKT yang terlalu tinggi |
| Unit hilirisasi & Innovation Hub | Apakah tim ini akan hidup sampai inkubasi selesai? | Komitmen tim, rencana 6 bulan, laporan dana rapi | Tim di Bandung, inkubasi di Solo |

### Profil: DLH Kota Surakarta dan Wali Kota

DLH Solo sedang dalam mode krisis, bukan mode inovasi. Semua yang mereka dengar akan diukur dengan satu pertanyaan: apakah ini mengurangi sampah yang masuk Putri Cempo dan meredam tekanan dari KLH, DPRD, dan warga Mojosongo.

| Orang / unit | Peran | Rekam jejak dan ucapan publik 2026 | Artinya buat DIGESTRA |
| --- | --- | --- | --- |
| **Herwin Tri Nugroho (Adi)** | Kepala DLH Kota Surakarta | Feb 2026: menjelaskan krisis Putri Cempo terutama karena alat berat rusak ([Jakarta Post](https://www.thejakartapost.com/indonesia/2026/02/11/surakarta-landfill-crisis-highlights-indonesias-growing-waste-problem)). Mar 2026: menyiapkan alur sampah diolah dulu di kelurahan, lalu kecamatan, baru sisanya ke TPA ([RRI](https://rri.co.id/surakarta/info-pemda/2228125/wali-kota-solo-tegaskan-tidak-akan-mengambil-sampah-tanpa-pemilahan)). Agt 2026: memanggil SCMPP dan mengkaji bersama tenaga ahli apakah target olah 200 t/hari realistis ([RRI](https://rri.co.id/surakarta/regional/2618983/dlh-solo-evaluasi-target-scmpp-agar-olah-200-ton-sampah-per-hari)). | Gayanya birokrat-operasional: alat, armada, jadwal, kapasitas. Ia skeptis pada klaim kapasitas (lihat sikapnya ke SCMPP). Jangan janji angka yang tidak bisa dibuktikan. Bingkai DIGESTRA sebagai alat untuk tingkat kelurahan dalam alur kelurahan → kecamatan → TPA. |
| **Respati Ardi** | Wali Kota Surakarta sejak 20 Feb 2025, mantan Ketua HIPMI Solo, Ketua DPC Gerindra Solo sejak Des 2026 | Menyebut sampah Solo 77% organik dan akan mengubah Perda serta menerbitkan Perwali wajib pilah ([RRI](https://rri.co.id/surakarta/info-pemda/2228125/wali-kota-solo-tegaskan-tidak-akan-mengambil-sampah-tanpa-pemilahan)). Menjadikan MBG dan pengelolaan sampah dua dari empat program prioritas Pemkot ([RRI](https://rri.co.id/surakarta/info-pemda/2294481/respati-tekankan-mbg-hingga-pengelolaan-sampah-jadi-program-prioritas-pemkot)). Meminta maaf atas antrean truk 2 km di Putri Cempo dan menjanjikan road map sampah ([detik](https://www.detik.com/jateng/berita/d-8349742/walkot-solo-minta-maaf-mobil-sampah-ngular-2-km-di-tpa-putri-cempo)). Menekankan perubahan perilaku dan PKK sebagai garda depan. | Respati jarang jadi juri hackathon, tapi agendanya menentukan apa yang DLH cari. Irisan **MBG × sampah** adalah dua prioritas beliau sekaligus. Itu satu-satunya kalimat yang membuat DIGESTRA terasa relevan bagi Pemkot. |
| **Bidang PSLB3 DLH** | Bidang Pengelolaan Sampah dan Limbah B3, unit teknis yang paling mungkin dikirim sebagai perwakilan juri atau mentor | Nama pejabat saat ini belum terverifikasi. | Kemungkinan bertanya teknis operasional: jumlah titik, armada, siapa operator. |

**Tekanan yang sedang mereka hadapi (2026):** blokade warga Mojosongo (Feb), sanksi KLH karena open dumping, audiensi DPRD dengan BEM Solo Raya dan warga (Jul), kebakaran TPA (Sep), APBD Perubahan yang digeser ke darurat sampah (Agt), target DPRD tuntas akhir 2026. KLH juga menegaskan bahwa tanggung jawab penuh, bahkan risiko pidana, ada di wali kota.

**Cara bicara ke DLH:**

- Buka dengan Putri Cempo dan alur kelurahan → kecamatan → TPA, bukan dengan teknologi.
- Akui skala kecil, lalu tunjukkan bahwa sisa MBG adalah sumber sampah organik baru yang terus bertambah seiring jumlah SPPG.
- Tawarkan data: timbulan sisa per SPPG per hari, yang bisa masuk ke laporan DLH.
- Minta satu hal konkret: satu kelurahan dan satu SPPG untuk uji di masa inkubasi.

### Profil: Disperinaker Kabupaten Sukoharjo

Disperinaker datang dengan kacamata industri dan tenaga kerja, bukan sampah kota. Pemkab-nya juga sedang dalam masa transisi kepemimpinan, jadi perwakilan dinas kemungkinan berhati-hati dan tidak akan menjanjikan kerja sama besar.

| Orang / unit | Peran | Rekam jejak | Artinya buat DIGESTRA |
| --- | --- | --- | --- |
| **Sumarno** | Kepala Dispernaker Sukoharjo (tercatat di acara business matching P3DN 2025; perlu dicek apakah masih menjabat) | Menggelar business matching P3DN untuk memperkuat pemasaran produk lokal dan penggunaan produk dalam negeri ([portal Sukoharjo](https://portal.sukoharjokab.go.id/blog/berita/dispernaker-sukoharjo-gelar-business-matching-p3dn-2025-bupati-dorong-penggunaan-produk-lokal/)). | Kata kunci beliau: produk lokal, TKDN, pasar. Aspek TKDN di rubrik nasional cocok dengan bahasa ini. |
| **Eko Sapto Purnomo** | Plt Bupati Sukoharjo sejak 13 Jul 2026 | Ditunjuk setelah Bupati Etik Suryani terjaring OTT KPK pada 9 Jul 2026 ([Metro TV](https://www.metrotvnews.com/read/kWDCzQDY-wabup-eko-sapto-ditunjuk-jadi-plt-bupati-sukoharjo)). | Dinas sedang menjaga stabilitas. Jangan berharap komitmen anggaran. LOI atau undangan penjajakan sudah merupakan hasil bagus. |
| **Deck Disperinaker di klinik 27 Nov** | Disusun dinas untuk hackathon ini | Empat sektor: alkohol/ciu, gamelan Wirun, efisiensi mebel, residu TPS. Menekankan market-pull, living lab, TKDN, dan perlindungan KI sebelum pameran. | Deck ini kemungkinan juga menjadi kacamata mereka saat menilai. Tim yang menyebut salah satu dari empat sektor itu akan diingat. |

**Peringatan soal jalur vinasse:** April 2026, Bupati Sukoharjo menegaskan akan menutup sementara atau permanen perajin alkohol yang izinnya etanol tapi memproduksi ciu ([RRI](https://rri.co.id/surakarta/regional/2352053/bupati-sukoharjo-ancam-tutup-usaha-perajin-ciu-yang-menyalahi-izin)). Artinya topik ini sensitif secara hukum dan sosial. Kalau dibawa, pakai istilah **"limbah cair industri etanol"** atau vinasse, bicarakan sebagai masalah pencemaran sungai, dan jangan terkesan membantu produksi ciu.

**Dokumen yang bisa dikutip:** Sukoharjo punya Perda Rencana Pembangunan Industri 2024–2044 dan rancangan Rencana Induk Pengelolaan Sampah 2025–2044. Satu kalimat yang merujuk dokumen daerah mereka sendiri menunjukkan tim mengerjakan PR.

**Cara bicara ke Disperinaker:**

- Akui DIGESTRA belum relevan langsung untuk Sukoharjo.
- Tawarkan satu jembatan: logika peringatan dini gagal-asam untuk digester limbah cair industri etanol.
- Tekankan komponen lokal dan perakitan sendiri (bahasa P3DN/TKDN).

### Profil: Miftachur "Ben" Robani

Pak Ben berpikir seperti penjual program dampak ke korporat: siapa pembelinya, paket apa, harga berapa, dan laporan dampak apa yang bisa mereka pamerkan. Feedback beliau ke DIGESTRA (pilih satu fokus, siapa yang bayar, mana buktinya) konsisten dengan pola itu.

| Aspek | Fakta | Sumber |
| --- | --- | --- |
| Peran | CEO dan co-founder LindungiHutan, Semarang. Tahun 2017 masih tercatat sebagai Chief Marketing Officer, peserta Gerakan Nasional 1000 Startup Digital Semarang. | [Selular.id 2017](https://selular.id/news/startup/2017/04/peduli-lingkungan-pria-asal-semarang-ini-bangun-startup-lindungi-hutan/) |
| Asal usaha | Didirikan 2016 bersama Chashif Syadzali setelah mendengar keluhan petani pesisir Semarang soal rob dan abrasi. Masalah datang dulu, produk menyusul. | [GNFI 2025](https://www.goodnewsfromindonesia.id/2025/10/04/lindungihutan-rawat-bumi-gerakan-reboisasi-tanam-lebih-dari-1-juta-pohon) |
| Model bisnis | Perusahaan for-profit. Katalog 2026 menjual paket berharga tetap: CollaboraTree dan EducaTree mulai Rp10 juta, CorporaTree, SustainabiliTree, dan offset karbon IMBANGI mulai Rp50 juta, Impact Report mulai Rp4,5 juta. Tiap paket punya persona pembeli (CSR Fulfiller, Green Branding Seeker, Sustainability Communicator). | [Menu Book 2026](https://lindungihutan.com/public/menubook/Menu_Book_LindungiHutan_26.pdf) |
| Skala | Klaim katalog 2026: lebih dari 1,1 juta pohon, lebih dari 650 klien korporat, 38+ lokasi tanam. | Menu Book 2026 |
| Produk digital | Dashboard PANTAU untuk memantau penanaman secara real-time, Impact Dashboard, laporan terverifikasi yang bisa diunduh. Program kolaborasinya juga mencakup waste collection dan pengelolaan sampah end-to-end. | Menu Book 2026 |
| Peran publik | Koordinator Hari Hutan Indonesia 2022. | [Hukumonline](https://www.hukumonline.com/berita/a/masyarakat-sipil-usul-7-agustus-sebagai-hari-hutan-indonesia-lt62f0885fb885e) |

**Pola feedback beliau di sesi 28 Nov (dari catatan tim):** minta satu fokus dan mengarahkan ke kepatuhan Perban BGN 1/2026; menanyakan bukti bahwa sanksi benar-benar ada; menanyakan susut sisa, beban administrasi pencatatan, dan retribusi ke DLH; menanyakan nilai tambah kalau SPPG sudah punya maggot; menegur ide tes kebasian.

**Yang kemungkinan beliau tanyakan di final:**

1. "Paketnya apa dan harganya berapa?" Beliau sendiri menjual paket dengan harga tertulis.
2. "Siapa persona pembelinya?" SPPG yang takut sanksi, yayasan mitra yang butuh citra, atau korporat yang butuh CSR.
3. "Dampaknya dilaporkan bagaimana?" Beliau menjual laporan dampak sebagai produk.

**Peluang yang cocok dengan cara pikir beliau:** jalur pembiayaan CSR. Korporat sudah terbiasa membayar Rp10–70 juta untuk program lingkungan yang terdokumentasi. Satu unit DIGESTRA plus laporan kepatuhan dan dampak bisa dikemas sebagai paket "Eco SPPG" yang disponsori CSR. Dashboard DIGESTRA berfungsi seperti PANTAU: bukti yang bisa dipamerkan sponsor. Ini jawaban alternatif untuk "siapa yang bayar" kalau SPPG keberatan.

**Cara bicara ke beliau:** satu kalimat masalah, satu persona pembeli, satu harga, satu angka dampak. Jangan masuk ke detail model AI kecuali ditanya.

### Profil: Dr. I.F. Nurcahyo

Dr. Nurcahyo adalah kimiawan bioenergi, bukan orang IoT atau AI. Pertanyaan beliau kemungkinan besar akan menguji apakah tim paham kimia proses di dalam digester, dan apakah data sensornya bisa dipercaya.

| Aspek | Fakta | Sumber |
| --- | --- | --- |
| Afiliasi | Departemen Kimia, FMIPA Universitas Sebelas Maret | [Garuda](https://garuda.kemdiktisaintek.go.id/author/view/7123845) |
| Disertasi doktoral | Katalis superbasa Ca(OH)₂-alam/KF untuk transesterifikasi minyak kelapa sawit, yaitu produksi biodiesel (UGM, promotor Karna Wijaya, Triyono, Arief Budiman) | [ETD UGM](https://etd.repository.ugm.ac.id/home/detail_pencarian_downloadfiles/195361) |
| Riset terbaru | Sintesis katalis perovskit KCaF₃ dari batu kapur alam dan KF (2024); simulasi DFTB doping sulfur pada grafena (2022) | Garuda |
| Kerja dengan UMKM | Pengabdian ke CV Solo Button: meningkatkan luas permukaan dan ukuran pori arang tempurung kelapa supaya layak jadi adsorben (2019) | [Garuda](https://garuda.kemdiktisaintek.go.id/author/view/3807509) |

**Yang bisa disimpulkan:** beliau terbiasa dengan karakterisasi material dan uji mutu, berpikir dari bahan baku sampai produk, dan pernah menaikkan nilai limbah UMKM. Beliau kemungkinan menghargai tim yang tahu batas alat ukurnya.

**Pertanyaan yang perlu disiapkan:**

1. Komposisi biogas: berapa CH₄, CO₂, H₂S, dan diukur dengan apa?
2. Kenapa pH, padahal pH turun terlambat setelah buffer habis? Apakah ada pengukuran alkalinitas atau rasio VFA/alkalinitas, minimal secara manual?
3. Mutu digestat: sudah diuji unsur hara, patogen, atau logam? Kalau belum, jangan sebut "pupuk".
4. Bagaimana sisa berminyak ditangani, karena minyak berlebih mengganggu digester?

**Peluang yang cocok dengan bidang beliau:** minyak jelantah. SPPG di Solo sudah memisahkan jelantah (SPPG Banyuanyar disebut KLH memanfaatkan minyak jelantah). Kalau stasiun pilah DIGESTRA memisahkan fraksi berminyak agar tidak masuk digester, fraksi itu bisa diarahkan ke jalur biodiesel. Ini menutup neraca massa sekaligus menyentuh keahlian beliau. Sebut sebagai rencana, bukan fitur yang sudah ada.

**Cara bicara ke beliau:** pakai istilah kimia dengan benar (asidogenesis, metanogenesis, alkalinitas, VFA). Akui keterbatasan sensor murah. Tunjukkan data mentah, bukan hanya dashboard.

### Profil: narasumber UNS lain (kandidat juri teknis)

Keempat narasumber ini dosen UNS dengan bidang yang berbeda-beda. Kalau satu atau dua dari mereka masuk panel, pertanyaannya akan datang dari bidang masing-masing, bukan dari sub-tema DIGESTRA.

| Orang | Bidang dan rekam jejak | Kemungkinan pertanyaan ke DIGESTRA | Persiapan |
| --- | --- | --- | --- |
| **Prof. Dr. Budi Kristiawan** (narasumber sub-tema B) | Teknik Mesin UNS sejak 1999, doktor UGM 2015. Perpindahan panas, nanofluida, material konversi energi. Kepala Lab Perpindahan Panas dan Termodinamika ([profil](https://mesin.ft.uns.ac.id/?p=649), [lab](https://mesin.ft.uns.ac.id/?p=7986)). Materinya untuk sub-tema B penuh neraca massa dan energi, RDF, gasifikasi, dan contoh machine learning untuk optimasi rotary kiln. | Neraca massa dan energi tertutup. Efisiensi bersih setelah dikurangi konsumsi alat. Suhu digester: mesofilik atau termofilik, dan bagaimana dijaga. | Satu slide neraca dari 25 kg sampai residu. Data suhu harian digester. |
| **Dr. Eng. Faisal Rahutomo** (narasumber Tema 03) | Teknik Elektro UNS, S3 Kumamoto University 2014. Rekayasa perangkat lunak, data & knowledge engineering. Anggota Lab IoT FT UNS, penulis buku praktik IoT (2024), punya hak cipta sistem smart building dan pompa air tenaga surya berbasis IoT ([profil](https://elektro.ft.uns.ac.id/faisal-rahutomo), [lab IoT](https://elektro.ft.uns.ac.id/en/?p=1310)). Materinya mewajibkan pembanding non-AI dan kalibrasi sensor. | Kenapa perlu AI? Bagaimana menangani data hilang saat sinyal putus? Sensor MQ drift, dikompensasi bagaimana? | Tabel ambang vs CUSUM vs model. Penyimpanan lokal (SD card) saat offline. Catatan kalibrasi sensor. |
| **Prof. Dr. Endah Retno Dyartanti** (narasumber sub-tema A) | Teknik Kimia UNS, peneliti di Pusat Unggulan IPTEK Teknologi Penyimpanan Energi Listrik UNS. Riset baterai lithium-ion dan daur ulang baterai, juga pernah menulis review produksi etanol dari pati (2020) ([Garuda](https://garuda.kemdiktisaintek.go.id/author/view/3542081), [publikasi FT UNS](https://ft.uns.ac.id/publikasi-dosen/1628/2024)). | Kalau ada baterai di sistem: keamanan, kapasitas, berapa jam bertahan saat listrik padam. | Spesifikasi catu daya dan baterai cadangan. Kalau membawa jalur limbah etanol, beliau paham proses fermentasi etanol. |
| **Dr. Ahmad Marzuki** (Klinik IP & Readiness) | Fisika FMIPA UNS, bidang material dan instrumentasi optik ([SINTA](https://sinta.kemdikbud.go.id/subjects/detail/39194)). Pernah menjadi pemateri teknik penulisan dokumen paten untuk program Ditjen Dikti ([materi 2022](https://lppm.umj.ac.id/storage/Rev2-Materi-teknik-penulisan-2022.pdf)). | Fitur teknis apa yang baru dan bisa diklaim? Sudah ada penelusuran paten? Apakah detail sudah dipublikasikan sebelum didaftarkan? | Satu kalimat klaim KI yang realistis, misalnya hak cipta perangkat lunak dashboard dan algoritma peringatan. Daftar dokumen pembanding dari Google Patents. Jangan pamer skema detail di poster sebelum ada pengamanan KI. |

Pola umum dari narasumber UNS: semuanya menuntut bukti yang bisa diperiksa. Tidak ada satu pun yang materinya memuji teknologi canggih tanpa data.

### Profil: calon juri lain dan pihak penyelenggara

Selain problem owner dan narasumber, ada tiga kelompok yang mungkin duduk di panel atau menentukan siapa yang lanjut ke inkubasi: mentor ekosistem startup, unit hilirisasi UNS, dan inkubator UNS.

| Pihak | Yang diketahui | Yang mereka nilai | Persiapan |
| --- | --- | --- | --- |
| **Emir Hartri Putra** (mentor Tema 01, Director of People and Community, Impala Network) | Membangun ekosistem kewirausahaan di Semarang bersama Impala Network sejak 2018. Hetero Incubator, milik bersama Impala dan Pemprov Jawa Tengah, disebut sebagai inkubator berbasis pemda terbaik nasional 2023. Bersertifikat design thinking ([LinkedIn](https://id.linkedin.com/in/mireputra)). | Kesiapan tim jadi usaha, kecocokan dengan program pemda, kualitas validasi pengguna. | Tunjukkan proses validasi (wawancara, perubahan desain karena penolakan kepala SPPG). Itu bahasa design thinking. |
| **Imam Subchan** (mentor Tema 01, Advisor Nyalanesia) | Profil publiknya belum bisa diverifikasi. | — | Anggap sebagai praktisi startup: siapkan jawaban model bisnis yang sama dengan untuk Pak Ben. |
| **Unit Hilirisasi dan Komersialisasi Produk Penelitian, LPPM UNS** | Penyelenggara resmi hackathon menurut guidebook. Program ini didanai skema Hilirisasi Riset Strategis Kemdiktisaintek, jadi unit ini dinilai dari jumlah purwarupa yang lanjut ke hilirisasi. | Potensi lanjut ke inkubasi dan pendanaan, kerapian laporan dana Rp4,5 juta. | Simpan semua nota sesuai format RAB. Tunjukkan rencana 6 bulan yang realistis. |
| **UNS Innovation Hub** (Divisi Startup dan Inkubasi, Direktorat Inovasi dan Hilirisasi UNS) | Pemilik file materi di folder narasumber. Pernah menjalankan Sebelas Maret Startup Academy khusus energi baru terbarukan (SEMESTA NRE 2022) ([panduan](https://lppm.uns.ac.id/wp-content/uploads/2022/08/Panduan-SEMESTA-NRE-Batch-2.pdf)). Tenant energi binaannya disebut guidebook sebagai mitra pendukung. | Apakah tim bisa jadi tenant yang hidup setelah hackathon. Inkubasi berjalan Jan–Mei 2027. | Siapkan jawaban jujur soal komitmen tim: siapa yang tetap mengerjakan DIGESTRA setelah lulus, dan apakah tim berbasis di Bandung bisa ikut inkubasi di Solo. |

**Risiko tersembunyi:** inkubasi berlangsung di UNS, sedangkan tim dan mitra ada di Bandung dan Cimahi. Penyelenggara bisa ragu memilih tim yang secara geografis sulit didampingi. Siapkan jawabannya: jadwal kunjungan, mentoring daring, dan pilot di Solo sebagai alasan hadir di sana.

### Sistem yang sudah dimiliki dan gap-nya

Dari berita 2026, Solo sudah punya jalur pengolahan organik berbasis warga (maggot dan kompos di TPS3R), tapi kapasitasnya sekitar 1% dari sampah organik kota. Data timbulan per sumber juga belum terlihat ada. DIGESTRA tidak menutup gap kapasitas. Yang realistis diisi adalah gap data dan jalur khusus untuk sisa MBG.

#### Kota Surakarta (DLH)

| Sistem yang sudah ada | Kondisi menurut berita | Sumber |
| --- | --- | --- |
| TPA Putri Cempo | Satu-satunya TPA kota, menerima sekitar 300 ton/hari dari Solo dan kota satelit. Antrean truk 2 km dan blokade warga (Feb 2026), kebakaran (Sep 2026). | [Jakarta Post](https://www.thejakartapost.com/indonesia/2026/02/11/surakarta-landfill-crisis-highlights-indonesias-growing-waste-problem), [Metro TV](https://www.metrotvnews.com/read/Ky6C5673-truk-sampah-mengular-2-km-di-tpa-putri-cempo-warga-keluhkan-bau-menyengat) |
| PLTSa Putri Cempo (PT SCMPP, gasifikasi) | DLH masih mengkaji apakah target olah 200 t/hari realistis. DPRD menilai banyak poin kontrak tidak dipenuhi. | [RRI Agt](https://rri.co.id/surakarta/regional/2618983/dlh-solo-evaluasi-target-scmpp-agar-olah-200-ton-sampah-per-hari), [RRI Jul](https://rri.co.id/surakarta/regional/2596979/dprd-solo-soroti-kontrak-scmpp-dan-pemkot-nilai-banyak-poin-tak-dipenuhi) |
| TPS3R Ngipang, Kadipiro | Paguyuban warga mengolah sekitar 2 ton organik/hari menjadi pakan maggot. Target 4–5 ton/hari dari 15 kelurahan di Banjarsari. | [RRI Agt](https://rri.co.id/surakarta/asta-cita/2618311/tps3r-ngipang-olah-dua-ton-sampah-organik-per-hari) |
| TPS3R Mojo Makmur, Jebres | Berdiri 2021. Kompos dijual Rp6 ribu per kantong; sampah rumah tangga ke maggot dan pakan unggas. | [RRI Feb](https://rri.co.id/surakarta/regional/2220577/tps-3r-mojo-makmur-ubah-sampah-organik-jadi-bernilai-ekonomi) |
| Kebijakan pilah | Perwali wajib pilah sedang disiapkan, jadwal angkut organik dan anorganik terpisah, alur kelurahan → kecamatan → TPA, edukasi PKK dan eco enzyme. | [RRI Mar](https://rri.co.id/surakarta/info-pemda/2228125/wali-kota-solo-tegaskan-tidak-akan-mengambil-sampah-tanpa-pemilahan) |
| SPPG di Solo | SPPG Banyuanyar dan Busukan sudah punya IPAL, grease trap, pengolahan organik, pemanfaatan jelantah, dan masing-masing menerima 3 komposter dari KLH (Jan 2026). | [KLH](https://www.kemenlh.go.id/news/detail/wamen-lh-pastikan-program-makan-bergizi-gratis-berjalan-dengan-prinsip-zero-waste-dan-pengendalian-limbah-tepat-guna) |

| Gap | Seberapa besar | Apakah DIGESTRA mengisi |
| --- | --- | --- |
| Kapasitas olah organik | 77% dari ±300 t/hari ≈ 230 t organik/hari, sedangkan TPS3R terbesar mengolah 2 t/hari | **Tidak.** Skala DIGESTRA kilogram per SPPG. |
| Data timbulan per sumber | Tidak terlihat ada sistem data real-time per sumber di berita. Yang terlihat adalah penjadwalan truk. | **Ya, sebagian.** Timbangan per SPPG menghasilkan data harian per kategori. Ini klaim paling kuat ke DLH. |
| Jalur khusus untuk sumber non-rumah tangga baru (dapur MBG) | Belum terlihat aturan khusus Pemkot untuk sisa SPPG. SPPG yang maju (Banyuanyar, Busukan) mengurus sendiri dengan bantuan KLH. | **Ya**, sebagai model yang bisa diikuti SPPG lain. |
| Ketergantungan pada relawan dan paguyuban | TPS3R dikelola paguyuban warga | **Mungkin.** Peringatan dini membantu operator awam, tapi belum terbukti di lapangan. |

**Implikasi penting:** maggot dan kompos sudah menjadi jalur andalan Solo, dan pemkot mendorongnya. Jangan memposisikan DIGESTRA sebagai pengganti. Posisikan sebagai pelengkap yang memberi data dan menangani fraksi yang tidak cocok untuk maggot atau komposter. Klaim soal fraksi mana yang tidak cocok harus punya sumber.

#### Kabupaten Sukoharjo

| Sistem yang sudah ada | Kondisi menurut sumber | Sumber |
| --- | --- | --- |
| TPA Mojorejo | Satu-satunya TPA kabupaten, tercatat terisi 99,54% dengan sekitar 204 ton/hari masuk (dikutip dari Kepala DLH Sukoharjo dalam skripsi Undip). Pola masih kumpul-angkut-buang. | [Undip](https://eprints2.undip.ac.id/id/eprint/23229/1/Repository_Baina%20Allafa%20Adiba.pdf) |
| Rancangan Rencana Induk Pengelolaan Sampah 2025–2044 | Dokumen pemkab sendiri menyatakan pola kumpul-angkut-buang harus diubah dan mendorong teknologi pengurangan sampah. | [JDIH Sukoharjo](https://jdih.sukoharjokab.go.id/file/monografi/5c9cf4b40083f106281ca2b752b33218.pdf) |
| Industri etanol rumah tangga Bekonang | Sekitar 84 produsen rumah tangga (studi Undip, tahun tidak tercantum). Limbahnya pernah diukur BOD 55.000 mg/L dan COD 170.316 mg/L (studi lama). IPAL direncanakan di Polokarto; desain IPAL komunal ITS 2022 butuh 246 m² dan ±Rp208 juta. | [Undip](https://ejournal3.undip.ac.id/index.php/jpgs/article/download/37358/28387), [FKIP UNS](https://media.neliti.com/media/publications/169971-ID-pengolahan-limbah-cair-industri-alkohol.pdf), [ITS](https://ejurnal.its.ac.id/index.php/teknik/article/view/90983) |
| Penegakan izin | April 2026 Bupati mengancam menutup perajin yang menyalahi izin etanol. | [RRI](https://rri.co.id/surakarta/regional/2352053/bupati-sukoharjo-ancam-tutup-usaha-perajin-ciu-yang-menyalahi-izin) |

| Gap | Apakah DIGESTRA mengisi |
| --- | --- |
| TPA hampir penuh tanpa TPST | Tidak langsung. Ini urusan DLH Sukoharjo, bukan Disperinaker. |
| Limbah etanol berkekuatan sangat tinggi, IPAL belum terlihat berjalan penuh | Berpotensi untuk modul pemantauan. Limbah sepekat ini rawan gagal asam di digester, dan itu fungsi utama DIGESTRA. Belum ada uji. |
| Efisiensi energi IKM mebel tidak terukur | Tidak. Itu wilayah sub-tema C. |

## Seberapa solving DIGESTRA sejauh ini

Dengan bukti per 28 Nov, estimasi nilai demo day DIGESTRA ±2,05 dari 4. Ambang lolos di pola rubrik nasional (UMS) adalah 2,80. Skor di bawah ini sengaja pesimis dan berbasis dokumen terakhir yang saya lihat (Lembar Kerja dan pitch deck 8 slide). Kalau data mini-cell atau surat dukungan sudah ada, naikkan skornya.

### Skor per aspek rubrik

| Aspek (bobot) | Status sekarang | Skor pesimis | Yang menaikkan ke 3 |
| --- | --- | --- | --- |
| Fungsionalitas (25%) | Mini-cell jalan sejak pertengahan Nov. Belum ada bukti peringatan dini asam yang benar-benar terjadi lebih awal dari ambang pH. | 2 | Satu kejadian asam (sengaja dibebani berlebih di mini-cell) dengan grafik: kapan CUSUM bunyi vs kapan pH < 6,5. |
| Kesesuaian masalah–solusi (20%) | Validasi kuat di SPPG Cibabat 3: kepala SPPG menolak digester di dapur, desain dipindah ke warga. Tapi itu Cimahi, dan 25 kg/hari masih estimasi. | 2 | Timbangan 5–7 hari di SPPG mitra + satu data atau kontak SPPG di Solo. |
| Inovasi & kebaruan (15%) | Monitoring IoT digester sudah banyak di literatur. Kebaruan ada di peringatan dini untuk operator awam, tapi belum dibandingkan dengan metode non-AI. | 2 | Tabel ambang vs CUSUM vs model: lead time dan false alarm. |
| Dampak & skalabilitas (15%) | Per unit kecil (±8,3 kg/hari diolah). Framing nasional 19 ribu SPPG terdengar besar tapi bukan hitungan Solo. | 2 | Angka Solo: 81 SPPG × sisa terukur, ton/tahun yang tidak masuk Putri Cempo, ditandai mana asumsi. |
| TKDN & KI (10%) | Rakitan lokal, firmware dan dashboard sendiri. | 3 | BOM dengan persentase lokal + rencana hak cipta software. |
| Kesiapan hilirisasi (10%) | Belum ada pembayar, harga, offtaker digestat, atau surat dukungan. | 1 | LOI SPPG Cibabat 3 + harga per unit + siapa yang bayar. |
| Presentasi (5%) | Deck 8 slide sudah ada dan sudah direvisi. | 3 | Latihan dengan pertanyaan di bagian akhir kajian ini. |
| **Nilai tertimbang** |  | **±2,05** | **±2,80** kalau semua kolom kanan terpenuhi |

Artinya: walaupun semua perbaikan realistis H-6 dikerjakan, DIGESTRA baru menyentuh ambang, belum unggul. Inovasi dan dampak sulit naik jauh karena dibatasi skala dan nilai gas.

### Masalah mana yang benar-benar terpecahkan

| Masalah | Pemilik masalah | Porsi yang diselesaikan DIGESTRA | Catatan jujur |
| --- | --- | --- | --- |
| Pencatatan sisa pangan per kategori (Perban BGN 1/2026) | SPPG / BGN | Besar, kalau stasiun timbang jalan | Ini nilai paling nyata. Tapi bagian ini timbangan + form, bukan deeptech, dan BGN bukan problem owner hackathon ini. |
| Sisa SPPG tidak diolah | SPPG | ±33% masuk digester (8,3 dari 25 kg) | Sisanya ke kompos atau kembali jadi sampah. Harus ada di neraca. |
| Digester gagal karena operator awam | Pengelola digester warga | Belum terbukti | Inilah klaim fungsional utama yang wajib dibuktikan di demo. |
| Biaya energi | SPPG / warga | ±Rp2,7 juta/tahun (simulasi) | Gasnya untuk warga, bukan untuk SPPG, jadi SPPG tidak menikmati penghematan ini. |
| Krisis TPA Putri Cempo | DLH Surakarta | < 1% bahkan kalau semua SPPG Solo ikut | Jangan dijual sebagai solusi TPA. |
| Limbah IKM Sukoharjo | Disperinaker | 0% saat ini | Bisa nyambung lewat limbah industri etanol, tapi baru sebatas peluang. |

## Potensi DIGESTRA bagi tiap problem owner

Potensi terbesar DIGESTRA ada di SPPG sebagai alat kepatuhan, padahal SPPG bukan problem owner hackathon ini. Bagi DLH potensinya rendah–sedang. Bagi Disperinaker nol, kecuali tim berani membuka jalur limbah ciu.

### Hitungan dasar untuk Solo

| Besaran | Nilai | Dasar |
| --- | --- | --- |
| SPPG di Solo (kebutuhan ideal menurut Pemkot) | ±81 unit | [RRI, Mar 2026](https://rri.co.id/surakarta/regional/2232355/wali-kota-surakarta-minta-bgn-intervensi-menu-mbg-selama-ramadan) |
| Sisa organik per SPPG | 20–30 kg/hari | DLH Kota Bandung untuk 270 SPPG ([detik, Mei 2026](https://www.detik.com/jabar/berita/d-8476444/sppg-di-bandung-sumbang-60-ton-sampah-per-hari)); Bengkulu 18–24 kg |
| Total sisa SPPG Solo | ±1,6–2,4 ton/hari | 81 × 20–30 kg (asumsi) |
| Timbulan yang masuk Putri Cempo | 300–400 ton/hari | Materi Pak Budi, mengutip kajian BRIDA Surakarta 2026 |
| Porsi SPPG terhadap timbulan kota | ±0,4–0,8% | hitungan |
| Yang benar-benar masuk digester (33%) | ±0,5–0,8 ton/hari se-Solo | rasio Lembar Kerja tim (8,3 dari 25 kg) |
| Gas per SPPG | ±0,8–1,0 m³/hari | 0,1 m³/kg (materi Pak Budi) dan simulasi tim 0,97 m³/hari |
| Setara LPG per SPPG | ±12,5 kg/bulan ≈ Rp2,7 juta/tahun | LPG 12 kg Rp220 ribu (data harga di sesi mentoring) |
| Setara LPG kalau 81 SPPG ikut | ±Rp220 juta/tahun | hitungan, belum dikurangi biaya operasi |

### Potensi per pihak

| Pihak | Bentuk nilai yang realistis | Potensi | Syarat agar nilai ini dipercaya |
| --- | --- | --- | --- |
| **DLH Surakarta** | (1) Model pengolahan di sumber "SPPG + kampung" yang cocok dengan program pilah sampah PKK dan ekonomi sirkular komunitas. (2) Data timbulan sisa MBG per SPPG per hari, sumber sampah baru yang belum dipetakan DLH. (3) Pengurangan beban angkut, walau kecil. | Rendah–sedang | Ada satu SPPG Solo dan satu kelurahan yang mau jadi lokasi uji. Biaya per unit di bawah biaya angkut + retribusi yang sekarang dibayar SPPG. |
| **Disperinaker Sukoharjo** | Modul pemantauan dan peringatan dini gagal-asam untuk digester vinasse ciu Bekonang. Riset digester vinasse skala kecil sudah ada ([skripsi UMS 2019](https://eprints.ums.ac.id/79945)). Limbah ciu pernah mencemari Kali Samin sampai IPAL Semanggi berhenti operasi ([Mongabay 2019](https://mongabay.co.id/2019/09/11/limbah-ciu-cemari-sumber-air-pdam-solo/amp/)). | Sedang, tapi spekulatif | Jangan klaim digester DIGESTRA bisa mengolah vinasse. Klaim yang aman: logika peringatan dini asam bisa dipindah ke umpan lain. Vinasse butuh netralisasi dan penanganan H₂S. |
| **SPPG / BGN** (bukan problem owner) | Kepatuhan Perban BGN 1/2026: pencatatan sisa per kategori dan bukti pengolahan. | Tertinggi secara komersial | Harga, pembayar (SPPG, yayasan, atau dana BGN), dan bukti bahwa pencatatan manual memang membebani petugas. |
| **Warga penerima digester** | Gas masak ±12,5 kg LPG/bulan dan pupuk cair. | Sedang untuk 1–2 KK | Siapa yang mengangkut sisa ±1 km tiap hari, dan siapa yang menanggung jika bau atau lalat dikeluhkan tetangga. |

Dua angka yang belum diketahui dan sangat menentukan: biaya retribusi atau angkut sampah yang sekarang dibayar SPPG, dan biaya DLH per ton sampah sampai ke TPA. Pak Ben sudah menanyakan yang pertama.

## Peta pesaing Tema 02

DIGESTRA bersaing dengan 9 tim untuk 3 juara, dan klaster WtE-nya paling padat (5 tim). Nama tim diambil dari slide portofolio Tema 02 di deck Disperinaker. Isi solusi tiap tim **belum diketahui**; kolom "dugaan" hanya tebakan dari nama.

| Klaster | Tim | Dugaan dari nama | Kenapa bisa lebih disukai problem owner |
| --- | --- | --- | --- |
| Pemilahan AI | Delta-Waste, SirkuLarp | Pemilahan otomatis berbasis visi komputer | Cocok dengan kebijakan Wali Kota soal wajib pilah, Disperinaker sektor 04 ("AI sorting"), dan contoh AI di materi Pak Budi. |
| Waste-to-Energy | Syncoal, PITARA, GASIKOM, PlasmaFuels | Syngas/arang, pirolisis, gasifikasi, plasma | Langsung menyambung ke PLTSa Putri Cempo (gasifikasi RDF), yang dibahas panjang di materi Pak Budi. Skalanya ton, bukan kilogram. |
| Waste-to-Energy | **DIGESTRA** | Digester anaerob + peringatan dini | Satu-satunya jalur biologis untuk organik basah di klaster ini (sejauh terlihat dari nama). |
| Upcycling | Lamina Tech, SPAMCAT, Fiscycle | Produk dari limbah | Nilai ekonomi hasil olahan lebih mudah ditunjukkan. |

Keunggulan DIGESTRA yang bisa dipertahankan hanya satu: sampah Solo 55–77% organik basah, dan sampah basah adalah titik lemah jalur termal (kadar air tinggi menurunkan nilai kalor, RDF harus dikeringkan dulu). Jadi DIGESTRA sebaiknya tampil sebagai pelengkap jalur termal untuk fraksi basah dari sumber, bukan pesaing PLTSa.

Yang perlu dicek saat hari 1: tim mana di klaster WtE yang sudah punya data dari Putri Cempo atau mitra di Solo. Kalau ada, tim itu pesaing utama.

## Positioning yang disarankan

Posisikan DIGESTRA sebagai **pengolah fraksi basah di sumber untuk dapur MBG di kota yang sedang darurat sampah**. Pembeli adalah SPPG karena wajib patuh Perban BGN. Penerima manfaat sekaligus pembuka lokasi uji adalah DLH Surakarta. Ini menyatukan arahan Pak Ben (fokus kepatuhan) dengan problem owner resmi (DLH).

**Kalimat satu napas (format UPN):** "Sekitar 81 dapur MBG di Solo menghasilkan sisa makanan basah setiap hari, yang selama ini ikut terangkut ke TPA Putri Cempo yang sedang darurat. Padahal SPPG wajib mengolah dan mencatatnya menurut Perban BGN 1/2026. DIGESTRA menimbang dan mencatat sisa di dapur, lalu menjaga digester di kampung agar tidak gagal asam walau dikelola warga yang baru dilatih."

### Yang ditonjolkan

1. **Satu klaim fungsional:** peringatan dini gagal asam lebih cepat dari ambang pH biasa, dibuktikan dengan data mini-cell. Ini sesuai syarat "1 klaim fungsional" di deck Disperinaker.
2. **Satu angka dampak untuk Solo:** ton/tahun sisa MBG yang bisa ditahan di sumber, dengan asumsi ditandai.
3. **Jalur biologis untuk fraksi basah** sebagai pelengkap PLTSa dan pesaing termal, bukan lawannya.
4. **Kejujuran soal lokasi:** validasi dilakukan di Cimahi karena tim berbasis di Bandung. Masalah dan aturannya sama di Solo. Permintaan (The Ask) ke DLH: satu SPPG dan satu kelurahan sebagai titik uji.
5. **Roadmap:** Cimahi (sekarang) → pilot Solo lewat living lab DLH (inkubasi Jan–Mei 2027) → modul peringatan dini untuk digester vinasse Bekonang bersama Disperinaker.

### Yang dibuang atau diturunkan

| Hal | Alasan |
| --- | --- |
| Gas sebagai nilai utama atau "subsidi gas bulanan" | Nilainya ±Rp2,7 juta/tahun dan gasnya untuk warga, bukan SPPG. Jadikan bonus. |
| Angka nasional 19 ribu SPPG sebagai angka pembuka | Juri problem owner mencari angka Solo. Simpan untuk slide skalabilitas. |
| Nama-nama model (LightGBM, GPR, Gemma) di slide | Mengundang pertanyaan "kenapa perlu AI". Cukup sebut "model prediksi" dan tunjukkan perbandingan dengan metode ambang. |
| Janji pelatihan warga dan lapangan kerja | Tidak ada di dokumen dan tidak terukur. |
| Tes kebasian makanan | Sudah ditegur Pak Ben. |
| "Maggot terhambat garam" sebagai fakta | Belum bersumber. Ganti dengan "maggot cocok untuk sisa mentah; sisa piring berkuah kami arahkan ke digester", lalu cari satu jurnal pendukung. |

## Yang harus disiapkan untuk problem owner (H-6)

Prioritasnya: bukti dulu, Solo kedua, kosmetik terakhir. Kalau waktu cuma cukup untuk tiga hal, kerjakan nomor 2, 3, dan 4.

### Wajib

- [ ] **1. Konfirmasi jadwal final ke panitia.** Deck Disperinaker menulis 18–20 Des, info tim 11–13 Des. Tanyakan juga durasi pitch, format booth, dan apakah problem owner ikut menilai.
- [ ] **2. Timbang sisa di SPPG Cibabat 3 setiap hari sampai H-1.** Pisahkan per kategori Perban BGN. Lima hari data timbangan lebih kuat dari angka 25 kg mana pun.
- [ ] **3. Buktikan satu klaim di mini-cell.** Beri umpan berlebih dengan sengaja sampai mulai asam. Rekam jam CUSUM berbunyi vs jam pH turun di bawah 6,5. Itu satu grafik untuk slide demo.
- [ ] **4. Tabel pembanding non-AI.** Metode ambang pH tetap vs CUSUM vs model: lead time (jam) dan jumlah alarm palsu. Kalau model tidak lebih baik dari CUSUM, katakan itu dan pakai CUSUM.
- [ ] **5. Neraca massa & energi tertutup.** Dari 25 kg: berapa ke Tote, ke kompos, kembali ke sampah, air tiris. Dari sisi energi: gas yang dihasilkan dikurangi listrik sensor, pompa, dan mikrokontroler.
- [ ] **6. Jawab PR Pak Ben.** Susut setelah ditiriskan dan dipilah, jumlah orang dan jam per hari untuk pencatatan, biaya retribusi atau angkut sampah per bulan.
- [ ] **7. Surat dukungan.** LOI dari Kepala SPPG Cibabat 3 dan pernyataan kesediaan dari warga penerima digester.
- [ ] **8. Satu slide "Solo".** 81 SPPG, kisaran ton/tahun, porsi terhadap Putri Cempo (jujur < 1%), dan permintaan titik uji ke DLH.
- [ ] **9. Rencana K3.** Biogas mudah terbakar dan mengandung H₂S. Siapkan jawaban soal filter H₂S, katup pelepas tekanan, dan larangan api terbuka saat demo.

### Sangat membantu

- [ ] **10. Hubungi satu SPPG di Solo** lewat koordinator SPPG Kota Surakarta atau SPPG yang sudah dikunjungi Wamen LH (Banyuanyar, Busukan). Cukup tiga angka: kg sisa/hari, dibuang ke mana, bayar berapa. Peluang dijawab dalam 5 hari kecil, tapi satu angka Solo mengubah cerita.
- [ ] **11. Satu baris roadmap vinasse Bekonang** di slide roadmap, ditulis sebagai rencana penjajakan dengan Disperinaker.
- [ ] **12. One-pager versi DLH**: masalah sisa MBG di kota darurat sampah, apa yang diminta dari DLH, apa yang DLH dapat (data timbulan + pengurangan angkut).

### Pertanyaan untuk diajukan ke problem owner di hari 1

Problem owner yang ditanya balik dengan pertanyaan tepat biasanya ingat timnya. Siapkan empat ini:

1. "Apakah DLH sudah punya data timbulan sisa dari dapur MBG di Solo?"
2. "Sisa SPPG sekarang diangkut DLH sebagai sampah biasa atau ada perlakuan khusus? Biayanya ditanggung siapa?"
3. "Kelurahan atau kampung mana yang paling siap jadi lokasi uji pengolahan organik berbasis warga?"
4. (ke Disperinaker) "Apakah pelaku industri etanol rumah tangga di Bekonang pernah mencoba digester, dan kenapa tidak berlanjut?"

## Pertanyaan tajam dan jawaban jujur

Pertanyaan nomor 1 hampir pasti keluar dan paling berbahaya. Jawaban di bawah sengaja mengakui kelemahan dulu, lalu menunjukkan jalan keluar. Isi angka dalam kurung setelah data terkumpul.

| Kemungkinan dari | Pertanyaan | Jawaban 30 detik |
| --- | --- | --- |
| DLH | "Mitra kalian di Cimahi. Apa hubungannya dengan Solo?" | "Betul, validasi kami di Cimahi karena tim berbasis di Bandung. Aturan BGN dan karakter sisa MBG sama di Solo. Di Solo ada sekitar 81 SPPG, dan kami minta satu SPPG dan satu kelurahan sebagai titik uji di masa inkubasi." |
| DLH | "Berapa ton yang bisa kalian kurangi dari Putri Cempo?" | "Kecil, Pak/Bu. Kalau seluruh SPPG Solo ikut, sekitar 1,6–2,4 ton/hari, di bawah 1% timbulan kota. Kami bukan solusi TPA. Kami memastikan sumber sampah organik baru dari MBG tidak ikut menambah beban." |
| Pak Ben | "Siapa yang bayar, berapa?" | "SPPG, karena wajib patuh Perban BGN 1/2026. Biaya alat (Rp…) dibandingkan biaya angkut dan retribusi sekarang (Rp…/bulan) dan jam kerja pencatatan (… jam/hari)." Kalau angka belum ada, bilang belum ada dan sedang diukur. |
| Pak Ben | "SPPG sudah bisa pakai maggot atau komposter. Nilai tambahnya?" | "Maggot cocok untuk sisa mentah dan kami tidak menggantinya. Sisa piring yang berkuah dan berminyak kami arahkan ke digester. Nilai utama kami pencatatan otomatis per kategori dan digester yang tidak gagal walau operatornya awam." |
| Pak Budi | "Neraca energinya bagaimana? Sensor kalian makan listrik berapa?" | "Dari 25 kg, ±8,3 kg masuk digester, menghasilkan sekitar 0,8–1 m³ biogas/hari. Konsumsi alat (… W, … Wh/hari). Gas bersih setara ±12 kg LPG/bulan. Kecil, karena itu gas bukan nilai utama kami." |
| Dr. Nurcahyo | "Kenapa pakai pH? pH itu indikator terlambat." | "Betul, pH baru turun setelah kapasitas buffer habis. Karena itu kami memadukan tren pH, suhu, dan laju gas, dan menguji apakah gabungan itu memberi tanda lebih awal. Hasil mini-cell: (… jam lebih awal)." |
| Dr. Nurcahyo | "Sensor gas kalian dikalibrasi terhadap apa?" | Jawab apa adanya. Kalau belum dikalibrasi terhadap gas analyzer, katakan: "Belum. Kami pakai tren relatif, bukan angka absolut CH₄. Kalibrasi masuk rencana inkubasi." |
| Dr. Faisal / juri teknis | "Kenapa perlu AI? Ambang pH saja cukup?" | Tunjukkan tabel pembanding. Kalau model tidak lebih baik dari CUSUM, katakan: "Untuk peringatan asam, CUSUM sudah cukup dan itu yang kami pakai. Model prediksi kami pakai untuk menyusun takaran umpan, dan itu masih butuh data lebih banyak." |
| Disperinaker | "Apa manfaatnya untuk Sukoharjo?" | "Saat ini belum ada, jujur. Satu peluang yang ingin kami jajaki: limbah cair industri etanol di Bekonang sudah diteliti bisa jadi biogas, tapi umpannya sangat asam. Peringatan dini gagal asam adalah modul kami." |
| Juri integritas | "Proyek ini terkait pendanaan lain?" | Siapkan jawaban yang konsisten soal hubungan dengan proyek SafeServe/EPICS IEEE, kalau ada irisan komponen atau tim. Pakta integritas menyebut belum pernah menang kompetisi sejenis. |

## Batas kajian dan sumber

- Status DIGESTRA diambil dari Lembar Kerja, pitch deck, dan catatan sesi mentoring sampai 28 Nov. Kemajuan setelah itu belum tercermin.
- Skor rubrik adalah estimasi pesimis saya, bukan nilai panitia. Rubrik UNS sendiri belum dikonfirmasi (lihat kajian pertama).
- Isi solusi 9 tim pesaing tidak diketahui. Pengelompokan hanya dari slide portofolio Disperinaker.
- Daftar juri belum diumumkan. Profil di atas adalah kandidat dari narasumber dan problem owner.
- Angka 20–30 kg/SPPG berasal dari Bandung dan Bengkulu, bukan Solo. Data limbah ciu Bekonang berasal dari sumber 2019–2020.

**Materi mentoring (Drive narasumber):** [Disperinaker Sukoharjo](https://drive.google.com/file/d/1oOHjsHs6HXEPCUJgqHIuAilWbXLNuzUU/view) · [DLH Surakarta](https://drive.google.com/file/d/1Z-eba5g3TXaRDzSWD9KJDjtbI_FKPtqg/view) · [Budi Kristiawan, sub-tema B](https://drive.google.com/file/d/1n760eabjZ7meanE7BxDvwUeUPC5zPcpn/view) · [Faisal Rahutomo, Tema 03](https://drive.google.com/file/d/1clECEzuGmlzG3iutOfWXSKR_eshzADUC/view) · [Klinik IP & Readiness](https://drive.google.com/file/d/1PWJ2o-_dgi6dsa_BAluju1x5jIo7rfTx/view) · [Format RAB](https://drive.google.com/file/d/1viZZBMFj5AMImEII8MlDJUNN5we81rUK/view) · [Pitching Startup](https://drive.google.com/file/d/1biB6OSfPaqnGdJ5pdrefC9w4Mf7pqJBk/view) · [Energi Terbarukan, sub-tema A](https://drive.google.com/file/d/1OfPSC504xk_NCU1EFpzk97-kfvhXAwq4/view)

**Sumber luar:**

- Kebijakan sampah Solo: [RRI, Wali Kota soal pemilahan](https://rri.co.id/surakarta/info-pemda/2228125/wali-kota-solo-tegaskan-tidak-akan-mengambil-sampah-tanpa-pemilahan) · [RRI, evaluasi SCMPP](https://rri.co.id/surakarta/regional/2618983/dlh-solo-evaluasi-target-scmpp-agar-olah-200-ton-sampah-per-hari) · [RRI, APBD-P darurat sampah](https://rri.co.id/surakarta/regional/2623179/perubahan-apbd-2026-pemkot-solo-prioritaskan-tangani-darurat-sampah) · [Journalarta, PLTSa pasca kebakaran](https://journalarta.com/news/2026/09/18/pltsa-putri-cempo-bisa-kembali-beroperasi-pasca-kebakaran-tpa/) · [RMOL, kapasitas PLTSa](https://rmol.id/bisnis/read/2026/04/22/704692/dikejar-target-2029-proyek-pltsa-baru-jalan-di-dua-lokasi)
- SPPG dan sisa MBG: [Kemen LH, SPPG Banyuanyar & Busukan](https://www.kemenlh.go.id/news/detail/wamen-lh-pastikan-program-makan-bergizi-gratis-berjalan-dengan-prinsip-zero-waste-dan-pengendalian-limbah-tepat-guna) · [Peraturan BGN 1/2026](https://www.peraturan.go.id/files/perbagi-no-1-tahun-2026.pdf) · [detik, 270 SPPG Bandung](https://www.detik.com/jabar/berita/d-8476444/sppg-di-bandung-sumbang-60-ton-sampah-per-hari) · [RRI, sampah SPPG Bengkulu](https://rri.co.id/bengkulu/berita-lain/2711980/sampah-organik-sppg-di-kota-bengkulu-mencapai-lebih-dari-900-kg-per-hari) · [RRI, kebutuhan 81 SPPG Solo](https://rri.co.id/surakarta/regional/2232355/wali-kota-surakarta-minta-bgn-intervensi-menu-mbg-selama-ramadan) · [Bisnis, maggot DLH Jakarta](https://kabar24.bisnis.com/read/20251016/15/1920708/antisipasi-food-waste-program-mbg-berantas-masalah-sampah) · [Jurnal biogas sisa SPPG Banyuwangi](https://journal.unilak.ac.id/index.php/BL/article/view/35904) · [Antara, kredit karbon sisa MBG](https://en.antaranews.com/news/396772/indonesia-explores-monetizing-mbg-food-waste-as-carbon-credits)
- Limbah ciu Bekonang: [Skripsi UMS, biogas limbah ciu](https://eprints.ums.ac.id/79945) · [Mongabay, limbah ciu cemari sumber air PDAM Solo](https://mongabay.co.id/2019/09/11/limbah-ciu-cemari-sumber-air-pdam-solo/amp/) · [UNNES, pupuk cair vinasse](https://journal.unnes.ac.id/nju/rekayasa/article/view/12579)
- Profil orang: [Dailysocial, LindungiHutan](https://en.dailysocial.id/post/Get-to-know-the-forest-protection-startup-from-Semarang-which-consistently-carries-out-environmental-conservation) · [Garuda, I.F. Nurcahyo](https://garuda.kemdiktisaintek.go.id/author/view/7123845) · [Teknik Mesin UNS, Budi Kristiawan](https://mesin.ft.uns.ac.id/?p=649)
