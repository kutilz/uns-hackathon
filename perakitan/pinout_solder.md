# Pinout untuk menyolder (ESP32 DIGESTRA)

Dibuat 15 Des 2026 dari `firmware/include/pins.h`. **File acuannya tetap `pins.h`.** Pin di sini masih
usulan dan belum dicocokkan ke rangkaian. Kalau saat menyolder ada pin yang dipindah, ubah `pins.h`,
build ulang (`pio run`), lalu perbarui file ini.

Papan yang dibuat: **3 kontroler sel** (Sel A, B, C, rangkaiannya sama persis) dan **1 stasiun timbang**.

Papan ESP32 yang dipakai: **ESP-WROOM-32 Development Board versi 38 pin** (modul ESP32-WROOM-32D,
USB CP2102, regulator AMS1117). Tulisan pin di papannya berawalan **G** (G4, G25, G34), dan pin 5 V
ditulis **V5**, bukan VIN. Gambar acuan: `robotic-arm/schematics/components/ESP32-38p.jpeg`.
Target firmware `esp32doit-devkit-v1` tetap cocok untuk papan ini (sama-sama WROOM-32), jadi tidak perlu diubah.

## 0. Sebelum mulai

- [ ] **ESP32 jangan disolder langsung ke PCB.** Solder 2 baris **header female 19 pin** lalu tancapkan
  
      ESP32, supaya bisa dicabut untuk flash atau diganti kalau rusak. Papan 38 pin ini lebar, jadi ukur
      dulu jarak antarbaris kakinya di PCB lubang sebelum menyolder header.

- [ ] **Setel LM2596 ke 5,0 V pakai multimeter dulu**, sebelum keluarannya disambung ke apa pun.
  
      Bawaan pabrik bisa 12 V atau lebih, dan itu langsung merusak ESP32.

- [ ] Buat 3 jalur di PCB lubang: **GND** (satu jalur untuk semua), **3V3**, dan **5 V**.
  
      GND adaptor 12 V, GND LM2596, GND ESP32, GND D4184, dan GND semua sensor harus nyambung.

## 1. Letak pin di papan

Posisi: **antena di atas, colokan USB di bawah, sisi komponen (modul logam) menghadap kita.**
Nomor kaki dihitung dari atas (1 = paling atas).

```
                     ┌──── antena ────┐
          3V3   1 ●  │                │  ● 1   GND
           EN   2 ○  │                │  ● 2   G23  T:TFT SDA
           SP   3 ○  │    ESP32-      │  ● 3   G22  I2C SCL  (sel + timbang)
           SN   4 ○  │    WROOM-32D   │  ○ 4   TXD
 S:pH     G34   5 ●  │                │  ○ 5   RXD
          G35   6 ○  │                │  ● 6   G21  I2C SDA  (sel + timbang)
 T:Menu   G32   7 ●  │                │  ○ 7   GND
 T:Naik   G33   8 ●  │                │  ○ 8   G19  (kosongkan, MISO)
Motor/RST G25   9 ●  │                │  ● 9   G18  T:TFT SCK
 T:Turun  G26  10 ●  │                │  ● 10  G5   T:TFT CS
Aduk/OK   G27  11 ●  │                │  ● 11  G17  T:HX711 SCK
 T:Tare   G14  12 ●  │                │  ● 12  G16  T:HX711 DT
          G12  13 ○  │                │  ● 13  G4   S:DS18B20 / T:TFT A0
          GND  14 ●  │                │  ○ 14  G0
          G13  15 ○  │                │  ○ 15  G2   (LED onboard, kalau ada)
          SD2  16 ○  │                │  ○ 16  G15
          SD3  17 ○  │                │  ○ 17  SD1
          CMD  18 ○  │   RST   BOOT   │  ○ 18  SD0
           V5  19 ●  └───── USB ──────┘  ○ 19  CLK

  ● = dipakai   ○ = biarkan kosong   S: = papan sel   T: = stasiun timbang
  G27 = tombol Aduk di papan sel, tombol OK di stasiun timbang
  G25 = motor di papan sel, TFT RESET di stasiun timbang
  G4  = DS18B20 di papan sel, TFT A0 di stasiun timbang
```

Ada 3 pin GND: kiri kaki 14, kanan kaki 1, dan kanan kaki 7. Ketiganya sama, pakai yang paling dekat.

## 2. Peta pin per papan

| Tulisan di papan | Letak                       | GPIO | Kontroler sel (A/B/C)                    | Stasiun timbang                                    |
| ---------------- | --------------------------- | ---- | ---------------------------------------- | -------------------------------------------------- |
| **V5**           | kiri 19                     | –    | 5 V dari LM2596                          | 5 V dari LM2596 (atau dari USB saja), juga VCC TFT |
| **3V3**          | kiri 1                      | –    | jalur 3V3: DS18B20, BMP280, pull-up 4,7k | jalur 3V3: HX711, RTC, LED (lampu latar) TFT       |
| **GND**          | kiri 14 / kanan 1 / kanan 7 | –    | jalur GND                                | jalur GND                                          |
| G34              | kiri 5                      | 34   | pH: titik tengah pembagi tegangan        | –                                                  |
| G32              | kiri 7                      | 32   | –                                        | tombol MENU / KEMBALI                              |
| G33              | kiri 8                      | 33   | –                                        | tombol NAIK                                        |
| G25              | kiri 9                      | 25   | D4184 PWM/SIG (motor aduk)               | TFT RESET                                          |
| G26              | kiri 10                     | 26   | –                                        | tombol TURUN                                       |
| G27              | kiri 11                     | 27   | tombol aduk manual (opsional)            | tombol OK                                          |
| G14              | kiri 12                     | 14   | –                                        | tombol TARE                                        |
| G13              | kiri 15                     | 13   | –                                        | tidak dipakai (dulu TARE)                          |
| G23              | kanan 2                     | 23   | –                                        | TFT SDA (data SPI)                                 |
| G22              | kanan 3                     | 22   | I2C SCL: BMP280                          | I2C SCL: RTC                                       |
| G21              | kanan 6                     | 21   | I2C SDA: BMP280                          | I2C SDA: RTC                                       |
| G19              | kanan 8                     | 19   | –                                        | **kosongkan** (dipakai SPI sebagai MISO)           |
| G18              | kanan 9                     | 18   | –                                        | TFT SCK                                            |
| G5               | kanan 10                    | 5    | –                                        | TFT CS                                             |
| G17              | kanan 11                    | 17   | –                                        | HX711 SCK                                          |
| G16              | kanan 12                    | 16   | –                                        | HX711 DT                                           |
| G4               | kanan 13                    | 4    | DS18B20 data (kuning)                    | TFT A0 (DC)                                        |
| G2               | kanan 15                    | 2    | tidak disolder (lampu status MQTT)       | tidak disolder (lampu status MQTT)                 |

**G27, G25, dan G4 dipakai dua kali, dan itu disengaja.** Fungsinya di papan sel dan di stasiun timbang
berbeda (lihat tabel), dan papannya juga berbeda, jadi tidak bentrok. Jangan "dibetulkan".

**G2:** firmware mengedipkan G2 sebagai tanda MQTT (nyala = tersambung). Kalau papan ini tidak punya LED
biru onboard, status cukup dilihat di Serial. Mau lampu? Pasang LED + resistor 330 Ω dari G2 ke GND.

Pin yang **jangan** dipakai kalau ada tambahan:

- **SD2, SD3, CMD, SD0, SD1, CLK** (GPIO6–11): tersambung ke flash. Disolder sedikit saja, ESP32 tidak mau jalan.
- **G0, G2, G5, G12, G15**: pin strapping, bisa bikin gagal boot atau gagal flash. Pengecualian: G5 dipakai
  untuk TFT CS. Itu aman karena kaki CS di modul hanya masukan, jadi G5 tidak ditarik LOW saat boot.
- **TXD, RXD**: jalur USB-Serial, dipakai untuk flash dan monitor.
- **SP, SN, G34, G35**: hanya masukan, tanpa pull-up, jadi tidak bisa untuk tombol.
- Sensor analog hanya di G32–G39 (ADC1). ADC2 (G4, G13, G14, G25–G27, dll.) mati saat WiFi menyala.

## 3. Daya (sama untuk semua papan sel)

```
Adaptor 12 V (+) ──┬──> LM2596 IN+ ──> LM2596 OUT+ (5,0 V) ──┬──> ESP32 V5 (kiri 19)
                   │                                         └──> PH-4502C V+
                   └──> D4184 VIN+
Adaptor 12 V (−) ────> jalur GND (LM2596 IN− & OUT−, ESP32 GND, D4184 VIN−, semua sensor)

ESP32 3V3 (kiri 1) ──> jalur 3V3 (DS18B20, BMP280, resistor pull-up 4,7k)
```

- Stasiun timbang tidak punya motor, jadi boleh langsung dari USB (5 V) tanpa adaptor 12 V.
- Colok USB laptop saat 12 V juga tersambung umumnya aman, **asal LM2596 sudah 5,0 V**.
- **3V3 adalah keluaran** regulator AMS1117 di papan. Jangan memasukkan 5 V ke pin 3V3.

## 4. Kontroler sel (buat 3 papan yang sama)

| Komponen               | Kaki modul           | Disolder ke                         | Catatan                                                |
| ---------------------- | -------------------- | ----------------------------------- | ------------------------------------------------------ |
| PH-4502C               | V+                   | jalur 5 V                           | modul ini butuh 5 V                                    |
| PH-4502C               | G                    | GND                                 |                                                        |
| PH-4502C               | **Po**               | **pembagi tegangan → G34** (kiri 5) | lihat gambar di bawah. **Wajib**, Po bisa > 3,3 V      |
| PH-4502C               | Do, To               | tidak disambung                     |                                                        |
| DS18B20                | merah                | 3V3                                 | warna kabel bisa beda per pabrik, cek datasheet/label  |
| DS18B20                | hitam                | GND                                 |                                                        |
| DS18B20                | kuning (data)        | G4 (kanan 13)                       | **plus resistor 4,7k dari G4 ke 3V3**, disolder di PCB |
| BMP280 (GY-BMP280)     | VCC                  | 3V3                                 | modul 3,3 V, jangan ke 5 V                             |
| BMP280                 | GND                  | GND                                 |                                                        |
| BMP280                 | SDA                  | G21 (kanan 6)                       |                                                        |
| BMP280                 | SCL                  | G22 (kanan 3)                       |                                                        |
| BMP280                 | CSB, SDO             | tidak disambung                     | firmware mencoba alamat 0x76 dan 0x77 sendiri          |
| D4184                  | VIN+ / VIN−          | 12 V / GND                          |                                                        |
| D4184                  | OUT+ / OUT−          | motor DC 12 V                       |                                                        |
| D4184                  | PWM (SIG/TRIG)       | G25 (kiri 9)                        |                                                        |
| D4184                  | GND (di sebelah PWM) | GND ESP32                           | tanpa GND bersama motor tidak mau jalan                |
| Tombol aduk (opsional) | kaki 1 / kaki 2      | G27 (kiri 11) / GND                 | tanpa resistor, firmware pakai pull-up internal        |
| Pemanas akuarium       | –                    | **tidak disambung ke ESP32**        | termostat bawaannya bekerja sendiri                    |

### Pembagi tegangan pH (jangan terbalik)

```
PH-4502C Po ──[ 10k ]──●──[ 20k ]── GND
                       │
                       └──> G34 (kiri 5)
```

Resistor **10k di sisi Po**, **20k di sisi GND**. Hasilnya 2/3 Po, jadi 5 V menjadi 3,3 V. Kalau
tertukar (20k di atas), tegangan di G34 cuma 1/3 Po. GPIO tetap aman, tapi resolusi pH berkurang.
Rasionya tidak perlu presisi karena kalibrasi dilakukan pada tegangan di pin.

### Motor dan D4184

- **Cek apakah modul D4184 punya dioda flyback.** Kalau tidak ada, pasang dioda (1N5819 atau 1N4007)
  **paralel terbalik** di terminal motor: garis/katoda ke OUT+, anoda ke OUT−.
- Kabel motor dijauhkan dari kabel sensor. Kalau ESP32 restart saat motor nyala, tambah kapasitor
  470 µF di input LM2596.

## 5. Stasiun timbang (1 papan)

| Komponen              | Kaki modul      | Disolder ke                   | Catatan                                                           |
| --------------------- | --------------- | ----------------------------- | ----------------------------------------------------------------- |
| Load cell 60 kg       | merah           | HX711 E+                      |                                                                   |
| Load cell             | hitam           | HX711 E−                      |                                                                   |
| Load cell             | putih           | HX711 A−                      | kalau berat jadi negatif saat diberi beban, tukar putih dan hijau |
| Load cell             | hijau           | HX711 A+                      |                                                                   |
| HX711                 | VCC             | 3V3                           | papan dengan VCC dan VDD terpisah: VCC ke 5 V, VDD ke 3V3         |
| HX711                 | GND             | GND                           |                                                                   |
| HX711                 | DT (DOUT)       | G16 (kanan 12)                |                                                                   |
| HX711                 | SCK (CLK)       | G17 (kanan 11)                |                                                                   |
| RTC DS3231            | VCC / GND       | 3V3 / GND                     | pasang baterai CR2032                                             |
| RTC DS3231            | SDA / SCL       | G21 / G22 (kanan 6 / kanan 3) | SQW dan 32K tidak disambung                                       |
| Tombol MENU / KEMBALI | kaki 1 / kaki 2 | G32 (kiri 7) / GND            |                                                                   |
| Tombol NAIK           | kaki 1 / kaki 2 | G33 (kiri 8) / GND            |                                                                   |
| Tombol TURUN          | kaki 1 / kaki 2 | G26 (kiri 10) / GND           |                                                                   |
| Tombol OK             | kaki 1 / kaki 2 | G27 (kiri 11) / GND           |                                                                   |
| Tombol TARE           | kaki 1 / kaki 2 | G14 (kiri 12) / GND           |                                                                   |

- Semua tombol ada di **sisi kiri** papan (kiri 7, 8, 10, 11, 12), jadi kabel tombol bisa dikumpulkan di satu sisi.

- **RTC sendirian di I2C** (G21/G22). Modulnya sudah punya resistor pull-up, jadi **tidak perlu menambah resistor**.

- **Semua tombol tanpa resistor.** Satu kaki ke GPIO, kaki lain ke jalur GND (firmware memakai
  `INPUT_PULLUP`, tombol aktif saat ditekan = LOW). Tombol mikro 4 kaki: pakai dua kaki yang **diagonal**,
  supaya pasti melewati saklarnya.

- **Tombol arcade punya 3 kaki: pakai COM + NO, jangan NC.** Kalau terpasang di NC, tombol terbaca ditekan terus dan
  pilihan di layar jalan sendiri. Cek dengan `diag`: saat tidak ditekan, kelima tombol harus **lepas**.

- **16 Des: tombol sekarang untuk menu di layar, bukan per kategori.** GPIO-nya sama (G32, G33, G26, G27, G14), jadi
  tombol yang sudah disolder **tidak perlu diubah**; cuma fungsinya yang beda. G13 tidak dipakai lagi. Urutan di
  tutup box dari kiri: MENU/KEMBALI, ▲, ▼, OK, TARE.
  
  ### Layar TFT ST7735S 1,8" 128×160 (SPI)

Urutan kaki di modul merah 1,8" yang umum, dari kiri: **VCC, GND, CS, RESET, A0, SDA, SCK, LED**.
Di modul lain namanya bisa beda; padanannya ada di kolom kedua.

| Kaki modul | Nama lain | Disolder ke             | Catatan                                                                                        |
| ---------- | --------- | ----------------------- | ---------------------------------------------------------------------------------------------- |
| VCC        | VDD       | jalur 5 V (V5, kiri 19) | modul punya regulator 3,3 V sendiri. Jumper **J1 jangan disolder** (J1 hanya untuk catu 3,3 V) |
| GND        |           | GND                     |                                                                                                |
| CS         | SS        | G5 (kanan 10)           |                                                                                                |
| RESET      | RST, RES  | G25 (kiri 9)            |                                                                                                |
| A0         | DC, RS    | G4 (kanan 13)           |                                                                                                |
| SDA        | DIN, MOSI | G23 (kanan 2)           | ini **bukan** I2C, walau namanya SDA. Jangan ke G21                                            |
| SCK        | SCL, CLK  | G18 (kanan 9)           | ini **bukan** I2C, walau namanya SCL. Jangan ke G22                                            |
| LED        | BL, BLK   | jalur 3V3               | lampu latar. Tanpa ini layar gelap walau sudah tampil                                          |

- Slot microSD di belakang modul (kaki SD_CS, MOSI, MISO, SCK di sisi lain) **tidak dipakai**.

- Kabel SPI usahakan pendek (di bawah ±20 cm). Kalau gambar acak/bergaris, pendekkan kabel dulu.

- Setelah flash, ketik `layar uji` di Serial. Layar harus menampilkan 4 kotak **MERAH, HIJAU, BIRU, PUTIH**
  dari kiri, dengan bingkai putih utuh. Kalau merah dan biru tertukar, atau ada garis acak di tepi, coba
  `layar hijau` lalu `layar merah` (varian modul). Pilihan disimpan, tidak perlu flash ulang.

- Isi layar: berat besar di atas (merah = bermasalah, kuning = menunggu diam, hijau = siap), daftar kategori yang
  dipilih dengan tombol, fungsi tombol kiri saat itu (MENU atau KEMBALI), jam, dan bulatan W (WiFi) / M (MQTT). Gambar semua menu: `firmware/pratinjau_menu.png`.

- **Cek modul RTC.** Banyak modul DS3231 (ZS-042) punya rangkaian pengisi baterai untuk LIR2032. Dengan
  CR2032 dan catu 3V3 risikonya kecil, tapi kalau baterai menggembung, lepas dioda/resistor pengisinya.

## 6. Setelah menyolder, sebelum dinyalakan

1. **ESP32 dicabut dulu dari header.**
2. Multimeter mode bunyi (continuity):
   - [ ] **3V3 ke GND tidak boleh bunyi.** 5 V ke GND dan 12 V ke GND juga tidak boleh bunyi.
   - [ ] Tiap sinyal di tabel nyambung dari header ESP32 ke kaki modulnya.
   - [ ] Tidak ada dua pin header yang tersambung (jembatan timah).
3. Nyalakan adaptor tanpa ESP32. Ukur: **lubang header V5 (kiri 19) = 5,0 V**, PH-4502C V+ = 5,0 V.
4. Matikan, pasang ESP32 (**antena ke arah yang sama dengan saat menyolder**, kalau terbalik V5 kena
   pin lain), nyalakan. Flash firmware sesuai papan (`sel_a`, `sel_b`, `sel_c`, `timbang`), buka
   monitor Serial, ketik **`diag`**. Semua sensor harus terbaca.
5. Papan sel: `diag` menampilkan mV di pin pH. Kalau **lebih dari 3.000 mV**, pembagi tegangan belum
   terpasang atau salah. Cabut segera.
6. Kalau ada yang tidak terbaca, lihat tabel "Kalau bermasalah" di `firmware/README.md` bagian 9.

Langkah flash, setelan WiFi, dan kalibrasi: `firmware/README.md` bagian 2, 4, dan 5.
