// Peta pin DIGESTRA. SEMUA pin ada di file ini saja.
// Kalau rangkaian di PCB lubang / CP-101 berbeda, ubah di sini, lalu build ulang.
//
// Aturan yang dipakai (ESP32-WROOM-32, DOIT DevKit V1):
// - Analog hanya di ADC1 (GPIO32-39). ADC2 mati selama WiFi menyala.
// - Hindari strapping pin 0, 2, 5, 12, 15 untuk masukan, dan GPIO6-11 (flash).
// - GPIO34-39 hanya masukan dan tanpa pull-up internal: jangan untuk tombol.
// - Motor di GPIO25: pin ini diam saat boot, jadi pengaduk tidak menyentak saat reset.
#pragma once

// I2C bersama (BMP280 di sel; RTC di stasiun timbang)
#define PIN_I2C_SDA 21
#define PIN_I2C_SCL 22

#define PIN_LED 2  // LED biru onboard: nyala = MQTT tersambung, kedip = belum

// ---------- Kontroler sel (Sel A/B/C) ----------
// PH-4502C keluaran Po bisa >3,3 V (sisi asam). WAJIB lewat pembagi tegangan:
//   Po --[10k]--+--[20k]-- GND      titik tengah (+) ke GPIO34
// Kalibrasi pH dilakukan pada mV di pin, jadi rasio pembagi tidak perlu presisi.
#define PIN_PH_ADC 34         // ADC1_CH6
#define PH_DIVIDER_RATIO 1.5f // (10k+20k)/20k, hanya untuk tampilan mV Po di 'diag'

#define PIN_DS18B20 4         // data DS18B20 + pull-up 4,7k ke 3V3
#define PIN_MOTOR_PWM 25      // ke masukan PWM/SIG modul MOSFET D4184 (GND bersama)
#define PIN_BTN_ADUK 27       // tombol aduk manual ke GND (opsional), pull-up internal

// ---------- Stasiun timbang-pilah ----------
#define PIN_HX711_DT 16
#define PIN_HX711_SCK 17
// 5 tombol navigasi menu ke GND, pull-up internal. Urutan di tutup box dari kiri.
// (GPIO sama dengan tombol kategori versi lama, jadi solderan tidak berubah.)
#define PIN_BTN_KEMBALI 32    // MENU / KEMBALI
#define PIN_BTN_NAIK 33
#define PIN_BTN_TURUN 26
#define PIN_BTN_OK 27
#define PIN_BTN_TARE 14       // nol-kan timbangan

// Layar TFT ST7735S 1,8" 128x160 RGB, SPI (VSPI hardware). Nama kaki di modul dalam kurung.
// G19 (MISO VSPI) dibiarkan kosong: SPI.begin() tetap memasangnya sebagai masukan.
// G5 pin strapping, tapi aman untuk CS karena kaki CS modul hanya masukan (tidak menarik LOW saat boot).
#define PIN_TFT_SCK 18   // (SCK / SCL / CLK)
#define PIN_TFT_MOSI 23  // (SDA / DIN / MOSI)
#define PIN_TFT_CS 5     // (CS)
#define PIN_TFT_DC 4     // (A0 / DC / RS)
#define PIN_TFT_RST 25   // (RESET / RST)
// LED (lampu latar) modul ke 3V3, VCC ke 5 V, GND ke GND: tidak lewat GPIO.
