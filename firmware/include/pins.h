// Peta pin DIGESTRA. SEMUA pin ada di file ini saja.
// Kalau rangkaian di PCB lubang / CP-101 berbeda, ubah di sini, lalu build ulang.
//
// Aturan yang dipakai (ESP32-WROOM-32, DOIT DevKit V1):
// - Analog hanya di ADC1 (GPIO32-39). ADC2 mati selama WiFi menyala.
// - Hindari strapping pin 0, 2, 5, 12, 15 untuk masukan, dan GPIO6-11 (flash).
// - GPIO34-39 hanya masukan dan tanpa pull-up internal: jangan untuk tombol.
// - Motor di GPIO25: pin ini diam saat boot, jadi pengaduk tidak menyentak saat reset.
#pragma once

// I2C bersama (BMP280 di sel; OLED + RTC di stasiun timbang)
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
// 5 tombol kategori ke GND, pull-up internal. Urutan = nomor kategori 1..5.
#define PIN_BTN_KARBO 32
#define PIN_BTN_PROTEIN 33
#define PIN_BTN_SAYUR 26
#define PIN_BTN_BUAH 27
#define PIN_BTN_NONPANGAN 14
#define PIN_BTN_TARE 13       // tombol nol/tare (opsional)
