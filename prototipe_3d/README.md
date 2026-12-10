# Model 3D prototipe hackathon (Three.js)

Buka `digestra_prototipe_3d.html` dengan klik dua kali. Halaman ini satu file mandiri (three.js ikut
dibundel), jadi tetap jalan tanpa internet.

Isinya hanya barang yang dibawa ke Hackathon 11 sampai 13 Des (RAB Lembar 5): 3 sel uji 30 L (drum, isolasi foil,
motor pengaduk, pemanas 300 W, probe pH/suhu, katup PVC, selang, jerigen 5 L, gelas ukur 1.000 ml, casing
kontroler, adaptor), stasiun timbang (platform akrilik 40×40, load cell, panel 5 tombol + OLED), 5 ember 20 L,
laptop dasbor, dan Raspberry Pi. Tangki 1.000 L dan drum 220 L tidak dimodelkan.

- Semua ukuran bisa diubah di panel kiri. Label oranye berarti estimasi dan perlu diukur ulang.
- Total P × L × T dihitung dari geometri (`Box3`), bukan diketik manual.
- Tiga tata letak: sel di depan meja (ember di kolong meja), sel di samping meja, dan dikemas untuk diangkut.
- Drum mengikuti foto listing tong 30 L: tinggi 54, mulut 28, alas 23 cm. Diameter perut 33 cm masih
  ditaksir dari proporsi foto.

## Build ulang setelah mengubah `src/`

```
npm install
npm run build
```
