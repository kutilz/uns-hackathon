# Model 3D prototipe hackathon (Three.js)

Buka `digestra_prototipe_3d.html` dengan klik dua kali. Halaman ini satu file mandiri (three.js ikut
dibundel), jadi tetap jalan tanpa internet.

Isinya hanya barang yang dibawa ke Hackathon 18 sampai 20 Des (RAB Lembar 5): 3 sel uji 30 L (drum, isolasi foil,
motor pengaduk, pemanas 300 W, probe pH/suhu, katup PVC, selang, jerigen 5 L, gelas ukur 1.000 ml, casing
kontroler, adaptor), stasiun timbang (platform akrilik 40×40, load cell, panel 5 tombol + OLED), 5 ember 20 L,
laptop dasbor, dan Raspberry Pi. Tangki 1.000 L dan drum 220 L tidak dimodelkan.

- Semua ukuran bisa diubah di panel kiri. Label oranye berarti estimasi dan perlu diukur ulang.
- Total P × L × T dihitung dari geometri (`Box3`), bukan diketik manual.
- Dua tata letak booth (info panitia 12 Des: 150 × 150 cm, meja 120 × 51 × 80 cm, 2 kursi, stopkontak 2 A): 1 sel
  (saran) dan 3 sel (pembanding). Ukuran kursi estimasi; dinding belakang dan posisi stopkontak belum dipastikan
  panitia. Layar laptop = tangkapan `digestra.pages.dev/demo/` (data contoh). Tautan langsung:
  `digestra_prototipe_3d.html#layout=booth3&view=atas&bersih=1`.
- Tiga tata letak tanpa batas booth: sel di depan meja (ember di kolong meja), sel di samping meja, dan dikemas untuk diangkut.
- Drum mengikuti foto listing tong 30 L: tinggi 54, mulut 28, alas 23 cm. Diameter perut 33 cm masih
  ditaksir dari proporsi foto.

## Build ulang setelah mengubah `src/`

```
npm install
npm run build
```
