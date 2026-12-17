# Firmware dan logger DIGESTRA (ESP32)

Dibuat 9 Des 2026 untuk prototipe hackathon: 3 sel uji 30 L (Sel A/B/C) dan 1 stasiun timbang-pilah.
Semua sudah lolos compile (PlatformIO, Arduino core 2.0.17). **Belum diuji di papan asli**:
pin di `include/pins.h` adalah usulan, cocokkan dengan rangkaian sebelum menyolder.

```
firmware/
  platformio.ini          4 target: sel_a, sel_b, sel_c, timbang
  include/pins.h          SEMUA pin GPIO (ubah di sini saja)
  include/secrets.example.h  WiFi/broker awal (salin ke secrets.h kalau perlu, tidak ikut git)
  src/common/net.cpp      WiFi + MQTT tanpa blocking, jam NTP, konsol Serial
  src/sel/main.cpp        kontroler sel: pH, DS18B20, BMP280, motor aduk
  src/timbang/main.cpp    stasiun timbang: HX711, menu di TFT ST7735S + 5 tombol navigasi, RTC, simpan di flash
  logger/digestra_logger.py  MQTT/Serial -> CSV format logbook
  pi/                     konfigurasi Mosquitto + service logger untuk Raspberry Pi
```

## 1. Software yang perlu dipasang

Laptop (Windows):
1. **VS Code + ekstensi PlatformIO IDE**, atau PlatformIO Core saja (`pip install platformio`).
   Di laptop Ilyas sudah terpasang (PlatformIO 6.1.18, platform espressif32 6.9.0).
2. **Driver CP210x** (ESP32 DOIT memakai CP2102): <https://www.silabs.com/developer-tools/usb-to-uart-bridge-vcp-drivers>.
   Kalau ESP32 dicolok tapi tidak muncul COM baru di Device Manager, driver belum ada atau
   **kabelnya kabel charge saja**.
3. **Python 3** + `pip install -r logger/requirements.txt` (paho-mqtt, pyserial).

Raspberry Pi: lihat bagian 6.

## 2. Build dan flash

```powershell
cd firmware
pio run                                   # compile keempat target
pio run -e sel_a -t upload --upload-port COM3
pio run -e timbang -t upload --upload-port COM4
pio device monitor -p COM3                # lihat keluaran, ketik perintah (help)
```

- ID sel ditanam saat build (`sel_a` -> Sel A). Flash tiap sel dengan target yang sesuai,
  lalu **tempel label A/B/C di casing**.
- Macet di `Connecting.....`: tahan tombol **BOOT** di ESP32 sampai upload mulai.
- Membuka monitor **tidak** me-reset ESP32 (supaya uji sel tidak terputus). Untuk melihat pesan
  awal boot, tekan tombol **EN** di ESP32 saat monitor terbuka.
- Build pertama mengunduh library (butuh internet sekali, ±2 menit per target).

## 3. Rangkaian (usulan pin)

Daya: adaptor 12 V -> **LM2596 disetel 5,0 V pakai multimeter dulu** -> pin **VIN** ESP32
(dan VCC modul PH-4502C). Sensor 3,3 V ambil dari pin **3V3** ESP32. Semua GND disatukan.

### Kontroler sel (Sel A/B/C)

| Komponen | Pin modul | Ke | Catatan |
|---|---|---|---|
| PH-4502C | V+ / G | 5 V / GND | |
| PH-4502C | Po | **pembagi 10k/20k** -> GPIO34 | Po bisa >3,3 V di sisi asam. Po -10k- titik -20k- GND, titik ke GPIO34 |
| PH-4502C | Do, To | tidak dipakai | |
| DS18B20 | merah / hitam | 3V3 / GND | |
| DS18B20 | kuning (data) | GPIO4 + **resistor 4,7k ke 3V3** | tanpa pull-up sensor tidak terbaca |
| BMP280 (GY) | VCC / GND | 3V3 / GND | modul 3,3 V |
| BMP280 | SDA / SCL | GPIO21 / GPIO22 | alamat 0x76 atau 0x77 (dicoba otomatis) |
| D4184 | VIN+ / VIN- | 12 V / GND | |
| D4184 | OUT+ / OUT- | motor DC 12 V | |
| D4184 | PWM/SIG + GND | GPIO25 + GND ESP32 | |
| Tombol aduk (opsional) | 2 kaki | GPIO27 dan GND | tekan = aduk / hentikan |

Pemanas akuarium 300 W **tidak** disambung ke ESP32. Termostat bawaannya bekerja sendiri.

### Stasiun timbang

| Komponen | Pin modul | Ke | Catatan |
|---|---|---|---|
| Load cell 60 kg | merah/hitam/putih/hijau | E+/E-/A-/A+ HX711 | kalau angka naik saat beban diangkat, tukar A+ dan A- |
| HX711 | VCC / GND | 3V3 / GND | kalau papan punya VCC dan VDD terpisah: VCC 5 V, VDD 3V3 |
| HX711 | DT / SCK | GPIO16 / GPIO17 | |
| TFT ST7735S 1,8" 128x160 | VCC / GND / LED | 5 V / GND / 3V3 | SPI; jumper J1 modul jangan disolder (VCC 5 V). LED = lampu latar |
| TFT ST7735S | CS / RESET / A0 | GPIO5 / GPIO25 / GPIO4 | A0 kadang ditulis DC atau RS |
| TFT ST7735S | SDA / SCK | GPIO23 / GPIO18 | SPI, **bukan** I2C walau namanya SDA/SCL. GPIO19 dibiarkan kosong (MISO) |
| RTC DS3231 | VCC/GND/SDA/SCL | 3V3/GND/GPIO21/GPIO22 | pasang baterai CR2032 |
| Tombol MENU / KEMBALI | | GPIO32 dan GND | urutan di tutup box dari kiri |
| Tombol NAIK (▲) | | GPIO33 dan GND | ditahan = jalan terus |
| Tombol TURUN (▼) | | GPIO26 dan GND | ditahan = jalan terus |
| Tombol OK | | GPIO27 dan GND | |
| Tombol TARE | | GPIO14 dan GND | nol-kan; juga bisa lewat Serial `tare` |

**Menu di layar** (16 Des; gambar: `pratinjau_menu.png`, hasil simulasi firmware di komputer, bukan foto):

- **Layar utama:** berat besar di atas (merah = bermasalah, kuning = masih goyang, hijau = siap), di bawahnya
  daftar 5 isi ember. Pilih dengan ▲▼, tekan **OK**. Berat dicatat begitu angka diam (maks 3 detik);
  KEMBALI membatalkan. OK saat pesan "Tercatat" masih tampil hanya menutup pesan, jadi tidak tercatat dua kali.
- **Tombol kiri punya dua fungsi**, dan pojok kiri atas layar selalu menunjukkan yang berlaku: **☰ MENU** di layar
  utama (membuka menu), **◄ KEMBALI** di layar lain (mundur satu layar) atau saat menunggu angka diam (batal).
- **Isi MENU:** Timbang, Ember kosong, Rekap (total hari ini), Status alat (WiFi, server data, jam, sensor, kalibrasi,
  antrean). Tanpa tombol 60 detik, layar kembali ke layar utama.
- Uji menu tanpa tombol: ketik `tekan naik`, `tekan turun`, `tekan ok`, `tekan kembali`, `tekan tare` di Serial.

## 4. Pengaturan pertama lewat Serial

Buka `pio device monitor`, ketik `help`. WiFi dan broker disimpan di flash, tidak perlu flash ulang:

```
ssid DIGESTRA            (hotspot HP harus 2,4 GHz)
pass digestra123
broker 192.168.43.10     (IP Raspberry Pi / laptop yang menjalankan Mosquitto)
net                      (cek: WiFi OK, MQTT OK)
diag                     (cek semua sensor)
```

Tips: beri hotspot HP nama `DIGESTRA` password `digestra123` (nilai bawaan firmware), jadi yang
perlu disetel hanya `broker`. IP Pi di hotspot bisa berubah; cek di daftar perangkat hotspot.

## 5. Kalibrasi (hasilnya disalin ke sheet `4_Kalibrasi`)

**pH (tiap sel):** probe dibilas aquades, celup di buffer 6,86, tunggu 1-2 menit, ketik
`phcal 6.86`. Bilas, celup buffer 4,00, tunggu, `phcal 4.00`. Firmware mencetak baris
`KALIBRASI pH ...` dan kemiringan mV/pH. Kalau ada peringatan kemiringan tidak wajar, ulangi.
Sebelum dikalibrasi, setiap baris log diberi catatan `pH belum dikalibrasi`.

**Timbangan:** platform kosong -> `tare`. Taruh batu timbang 5 kg -> tunggu `status` stabil ->
`cal 5000`. Uji dengan beban lain (mis. galon/timbangan dapur) dan catat galatnya (target <=2%).
Berat ember kosong per kategori: taruh ember kosong, **MENU -> Ember kosong -> pilih kategorinya -> OK**
(atau `ember 2 850`). Jam: otomatis dari internet kalau hotspot punya kuota; kalau tidak,
`waktu 2026-12-11 08:30:00`. RTC menyimpan jam walau listrik mati.

**Suhu/tekanan:** bandingkan DS18B20 dengan termometer acuan; BMP280 dengan data tekanan
BMKG/aplikasi cuaca (hanya cek kewajaran, ±936 hPa di Bandung).

## 6. Raspberry Pi (broker + logger)

```bash
sudo apt update && sudo apt install -y mosquitto mosquitto-clients python3-paho-mqtt python3-serial
sudo cp pi/mosquitto-digestra.conf /etc/mosquitto/conf.d/digestra.conf
sudo systemctl restart mosquitto
mosquitto_sub -h localhost -t 'digestra/#' -v          # data ESP32 harus muncul di sini
python3 logger/digestra_logger.py --mqtt 127.0.0.1 --out ~/digestra/data_digestra
```

Supaya logger jalan otomatis saat Pi menyala: `pi/digestra-logger.service` (petunjuk di dalam file).
**Pi tidak punya RTC.** Kalau tidak ada internet, setel jam dulu: `sudo date -s '2026-12-11 08:00:00'`.
Logger memperingatkan kalau tahunnya masih salah.

Tanpa Pi/WiFi: colok ESP32 ke laptop dan pakai
`python logger/digestra_logger.py --serial COM3 --serial COM5 --echo`.

**Cadangan kalau Pi bermasalah: laptop Windows jadi broker.**
1. `winget install EclipseFoundation.Mosquitto` (atau installer dari mosquitto.org).
2. Mosquitto Windows juga hanya mendengar localhost. Tambahkan isi `pi/mosquitto-digestra.conf`
   ke `C:\Program Files\mosquitto\mosquitto.conf`, lalu restart service Mosquitto.
3. Hotspot HP masuk sebagai jaringan "Public", jadi firewall memblokir port 1883. Buka (PowerShell admin):
   `New-NetFirewallRule -DisplayName "MQTT DIGESTRA" -Direction Inbound -Protocol TCP -LocalPort 1883 -Action Allow`
4. Di tiap ESP32: `broker <IP laptop>` (lihat `ipconfig`). Logger: `python logger\digestra_logger.py --mqtt 127.0.0.1`.

## 7. Data yang dikirim (untuk dasbor, CUSUM, WhatsApp)

| Topik MQTT | Kapan | Isi JSON |
|---|---|---|
| `digestra/sel/A/live` | tiap 10 s | `ph, ph_mv, suhu_c, tekanan_hpa, pengaduk_on, ph_kal, catatan, rssi, up_s` (rata-rata 10 s) |
| `digestra/sel/A/log` | tiap 5 menit | `boot, seq, age_s, ts, ph, suhu_c, tekanan_hpa, pemanas_on(null), pengaduk_on, catatan` (rata-rata 5 menit) |
| `digestra/sel/A/status` | retained | `online` / `offline` (LWT) |
| `digestra/timbang/rekaman` | tiap OK (tercatat) | `seq, ts, age_s, kategori, netto_g, ember_g, bruto_g, kal` |
| `digestra/timbang/live` | tiap 2 s | `berat_g, stabil, kal, antre` |

Kategori: `karbohidrat, protein, sayur, buah, non_pangan` (4 kategori Perban BGN + non-pangan).
Nilai yang tidak terbaca dikirim `null`. Baris `log` dan `rekaman` yang gagal terkirim disimpan
(sel: 24 jam di RAM; timbang: di flash) dan dikirim ulang begitu MQTT tersambung.
Keluaran logger: `log_esp32/SelA_YYYY-MM-DD.csv` (header sama dengan logbook), `live/`, `timbang/`.

**Ke dasbor (`dashboard/`):** folder `log_esp32/` keluaran logger langsung bisa dibaca builder dasbor:
`python dashboard/tools/build_dataset.py --label uji --log data_digestra/log_esp32 --watch 60`.
Pakai `--label uji` hanya untuk data dari sel yang benar-benar berjalan. `timbang/Timbang_*.csv` ikut
terbaca otomatis (rekap Laporan + chip di layar Timbang). Detektor CUSUM ada di `ai/` (opsi
`--kejadian-ai`); pengirim WhatsApp sungguhan belum ada.

**Uji jalur data tanpa papan:** `python firmware/logger/uji_ujung_ke_ujung.py` mengubah log contoh +
timbang sintetis menjadi baris `@topik json` persis seperti firmware, melewatkannya ke logger, lalu
ke `ai/` (evaluasi, laporan) dan `build_dataset.py`, dan membandingkan hasilnya dengan jalur langsung.
Ikut diuji: kiriman ulang terbuang, baris tanpa jam (`age_s`), pH `null`, timbangan belum dikalibrasi.
Keluaran di `out/uji_e2e/` (di-ignore). Lulus berarti kabel datanya nyambung, bukan bukti alat bekerja.

## 7b. Mode booth (`timbang_booth`, 17 Des)

`pio run -e timbang_booth -t upload` mengganti isi ESP32 stasiun timbang dengan layar pameran: angka **simulasi**,
mengikuti panel HP lewat `booth/server.js` di laptop, dan memutar skenario sendiri kalau laptop tidak ada. Gambar:
`pratinjau_booth.png` (simulasi di komputer, bukan foto). Sensor tidak dibaca, kalibrasi dan rekaman alat asli tidak
tersentuh. Kembali ke alat asli: `pio run -e timbang -t upload`. Panduan: `../booth/README.md`.

Env ini satu-satunya yang menerima perintah dari jaringan (hanya untuk tampilan, tidak ada aktuator). Aturan bagian 8
tetap berlaku untuk `sel_a/b/c` dan `timbang`.

## 8. Batas peran firmware (jangan diubah tanpa diskusi)

- Firmware **tidak** mengendalikan pemanas; kolom `pemanas_on` selalu kosong.
- ESP32 **tidak berlangganan** topik MQTT apa pun, jadi Pi/AI tidak bisa menyalakan motor.
  Aduk hanya dari jadwal lokal, tombol, atau Serial; satu kali aduk maks 300 s, jeda min 60 s.
- Catatan alarm (`pH di bawah 6,5`, `suhu di luar 30-40 C`, sensor tidak terbaca) hanya data.
  Pengaman gas tetap pasif: water seal, katup NC, termostat.

## 9. Kalau bermasalah

`hapuslog ya` di stasiun timbang hanya mengosongkan flash; nomor rekaman tetap lanjut, jadi data
uji coba dan data asli tidak bentrok di logger. Hapus CSV uji coba di folder logger sebelum hari H.

| Gejala | Cek |
|---|---|
| Tidak ada COM port | kabel data (bukan charge), driver CP210x |
| `DS18B20 tidak terbaca` | resistor 4,7k data ke 3V3, kabel kuning di GPIO4 |
| BMP280/RTC tidak ada di `diag` (I2C kosong) | SDA 21, SCL 22, 3V3, GND; kabel tertukar |
| pH selalu ~0 mV | Po putus atau modul PH-4502C tidak dapat 5 V |
| pH >3000 mV di pin | pembagi tegangan belum dipasang (bahaya untuk GPIO) |
| Layar TFT putih/gelap | LED ke 3V3, VCC ke 5 V, CS/A0/RESET tidak tertukar. Ketik `layar uji` |
| Warna TFT tertukar (merah jadi biru) atau tepi bergaris | `layar hijau` atau `layar merah` (varian modul), lalu `layar uji` |
| Layar merah "Sensor berat tidak terbaca" | DT/SCK tertukar, VCC |
| Berat negatif saat diberi beban | tukar kabel A+ dan A- load cell, lalu `tare` dan `cal` ulang |
| WiFi tidak tersambung | hotspot 5 GHz (ESP32 hanya 2,4 GHz), SSID/password salah ketik |
| MQTT gagal (state -2) | IP broker salah, Mosquitto belum dibuka ke jaringan (`pi/mosquitto-digestra.conf`) |
| ESP32 restart terus saat motor nyala | catu 12 V drop: pisahkan kabel motor, tambah kapasitor 470 uF di input LM2596 |
