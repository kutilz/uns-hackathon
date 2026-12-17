# Daftar alat perakitan DIGESTRA (prototipe hackathon)

Dibuat 4 Des 2026. Bahan dan komponen sudah ada di RAB Lembar 5
(`capstone_2026-11-28/DIGESTRA_Lembar_Kerja_update.docx`); daftar ini isinya **perkakas** untuk
merakit 3 tangki uji 30 L (Sel A/B/C) + stasiun timbang. Urutannya mengikuti jadwal Lembar 5:
Sel A/B/C mulai diisi 4 Des, jadi perkakas untuk menyegel drum, uji bocor, dan menyalakan sensor ditaruh di atas.

Sisa dana RAB tinggal Rp76.603, jadi sebagian besar perkakas sebaiknya **dipinjam** (Lab ET UPI,
bengkel, punya anggota), bukan dibeli dari dana hackathon.

## 1. Tangki uji 30 L (mekanik)

| Cek | Alat                                               | Untuk apa                                                                                           | Status   | PIC |
| --- | -------------------------------------------------- | --------------------------------------------------------------------------------------------------- | -------- | --- |
| [ ] | Bor listrik + **1 mata bor step/tirus** (±4–32 mm) | Lubang di tutup/badan drum HDPE dan akrilik. Cukup satu mata bor ini, tidak perlu satu set hole saw | wajib    |     |
| [ ] | Mata bor besi kecil (3–8 mm)                       | Lubang tutup jerigen, lubang baut akrilik                                                           | wajib    |     |
| [ ] | Jangka sorong + meteran + spidol                   | Ukur fitting/probe sebelum mengebor                                                                 | wajib    |     |
| [ ] | Cutter + kikir/amplas                              | Merapikan tepi lubang supaya karet seal rapat                                                       | wajib    |     |
| [ ] | Obeng set (+ / −)                                  | Klem selang, terminal                                                                               | wajib    |     |
| [ ] | Kunci L (hex)                                      | Baut pengunci coupling poros 8 mm                                                                   | wajib    |     |
| [ ] | Gunting besar                                      | Memotong foil bubble isolasi                                                                        | wajib    |     |
| [ ] | Kunci inggris / tang buaya                         | Mengencangkan ball valve dan lock nut                                                               | wajib    |     |
| [ ] | Heat gun / air panas                               | Melunakkan selang silikon supaya masuk ke nipple                                                    | opsional |     |

## 2. Elektronik

| Cek | Alat                                           | Untuk apa                                                                                                        | Status    | PIC |
| --- | ---------------------------------------------- | ---------------------------------------------------------------------------------------------------------------- | --------- | --- |
| [ ] | **Multimeter**                                 | **Setel tiap LM2596 ke 5 V dulu, baru sambungkan ke ESP32.** Juga untuk cek sambungan dan polaritas adaptor 12 V | **wajib** |     |
| [ ] | Solder 40–60 W + dudukan + spons               | PCB lubang, PCB CP-101, header                                                                                   | wajib     |     |
| [ ] | Flux/pasta solder + penyedot timah/solder wick | Memperbaiki solderan                                                                                             | wajib     |     |
| [ ] | Tang potong, tang lancip, tang kupas kabel     | Perkabelan AWG22 dan sensor                                                                                      | wajib     |     |
| [ ] | Obeng mini (minus kecil)                       | Trimpot LM2596 dan offset PH-4502C                                                                               | wajib     |     |
| [ ] | Heat gun / korek                               | Heat shrink                                                                                                      | wajib     |     |
| [ ] | Kabel ties, isolasi listrik, double tape       | Merapikan kabel di casing                                                                                        | wajib     |     |
| [ ] | Helping hands / penjepit PCB                   | Memudahkan solder                                                                                                | opsional  |     |

## 3. Uji dan kalibrasi

| Cek | Alat                                          | Untuk apa                                                                        | Status      | PIC |
| --- | --------------------------------------------- | -------------------------------------------------------------------------------- | ----------- | --- |
| [ ] | Air sabun + botol semprot                     | Mencari bocor di sambungan gas                                                   | wajib       |     |
| [ ] | Pompa tangan kecil (pompa bola/sepeda)        | Memberi tekanan ke drum saat uji bocor                                           | wajib       |     |
| [ ] | Manometer U (selang bening + air + penggaris) | Memeriksa apakah tekanan turun (bocor)                                           | wajib       |     |
| [ ] | **Aquades** (± 1–2 L)                         | Melarutkan bubuk buffer pH dan membilas probe. Air keran bikin kalibrasi meleset | wajib, beli |     |
| [ ] | Gelas plastik kecil + tisu                    | Wadah buffer saat kalibrasi pH                                                   | wajib       |     |
| [ ] | Corong besar + ember                          | Mengisi drum dengan inokulum dan umpan, membuat larutan garam jenuh              | wajib       |     |
| [ ] | Pisau + talenan / blender                     | Mencacah sisa pangan sebelum dimasukkan                                          | wajib       |     |
| [ ] | Timbangan dapur digital                       | Menimbang umpan per sel (pembanding load cell)                                   | opsional    |     |
| [ ] | pH meter pena                                 | Pembanding pembacaan PH-4502C                                                    | opsional    |     |

Batu timbang 5 kg, buffer pH, dan gelas ukur 1.000 ml sudah ada di RAB (no. 17–18).

## 4. Komputer dan jaringan

- [ ] Laptop dengan driver CP210x dan Arduino IDE atau PlatformIO
- [ ] **4 kabel micro-USB yang bisa transfer data.** Kabel khusus charge tidak bisa dipakai untuk flash ESP32
- [ ] Raspberry Pi: microSD + card reader + adaptor Pi. Di RAB Pi tertulis pinjam Rp0, jadi perlengkapan ini tidak ada dananya
- [ ] Router atau hotspot WiFi untuk jaringan ESP32 ke Pi
- [ ] **Kabel rol / stop kontak minimal 10 A.** Total bebannya sekitar 1 kW (3 pemanas 300 W + 3 adaptor + Pi + laptop). **Angka ini untuk di lab.** Di booth hackathon hanya ada 1 stopkontak 2 A (±440 W), jadi 3 pemanas tidak bisa menyala bersamaan; lihat `hackathon_2026-12-18/catatan.md`. Kabel rol tetap dibawa untuk jumlah colokan, bukan untuk menambah daya

## 5. APD

- [ ] Sarung tangan nitril (inokulum dan lumpur)
- [ ] Masker
- [ ] Kacamata safety saat mengebor

- **Jangan ada api terbuka** di dekat saluran gas.

## Bahan yang tidak ada di RAB, padahal perakitan bisa macet tanpanya

1. [ ] **Dudukan ball valve di dinding drum.** Ball valve PVC 1/2" perlu *tank connector*/bulkhead
   (karet seal + lock nut) untuk menembus dinding HDPE yang tipis. RAB hanya memuat nipple dan valve.
   Catatan: sealant silikon dan lem tembak **tidak menempel kuat di HDPE**, jadi kekedapannya harus dari
   karet seal yang dijepit, bukan dari lem.
2. [ ] **Jalur masuk kabel dan probe.** Kabel pemanas, DS18B20, dan elektroda pH perlu cable gland atau
   port yang disegel. Ukur dulu diameter probe **beserta ujung BNC/colokannya** sebelum mengebor, karena
   ujung itu harus bisa lewat lubang.
3. [ ] **Poros pengaduk yang menembus tutup.** Poros yang berputar akan membocorkan gas kalau tidak diberi
   seal. Contohnya selongsong pipa dari tutup sampai di bawah permukaan cairan, supaya cairan jadi water
   seal. Bilah pengaduk (paddle) juga tidak ada di RAB.
4. [ ] **Baut, mur, dan spacer** untuk memasang load cell di antara dua lembar akrilik, ditambah
   **standoff M3** untuk PCB di casing cetak 3D.
5. [ ] **Lakban aluminium** untuk merekatkan foil bubble di drum.

## Pertanyaan terbuka

- BMP280 adalah modul barometer biasa, jadi tidak bisa ditaruh langsung di ruang gas yang lembap dan
  mengandung H₂S. Kemungkinan perlu cabang tertutup dari saluran gas. Perlu diputuskan oleh yang memegang
  bagian gas.
