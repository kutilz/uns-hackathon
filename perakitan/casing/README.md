# Casing cetak 3D (box stasiun timbang + casing modul pH)

Dibuat 16 Des 2026. Dinding 1,2 mm + rusuk, untuk Bambu Lab P2S. Gambar: `pratinjau.jpg`.
Sumber semua STL: `buat_casing.py` (ukuran ada di blok UKURAN paling atas).

## Urutan cetak

Berkas di `stl/` sudah dalam posisi cetak. **Tanpa support.** Waktu hasil slice Bambu Studio:
P2S nozzle 0,4, 0,20 mm Standard, PETG HF, tiap berkas dicetak sendiri (sudah termasuk persiapan mesin).

| Berkas | Jumlah | Waktu | Berat |
| --- | --- | --- | --- |
| `kupon_1_tombol_jack` (**cetak dulu**) | 1 | 13 mnt | 3 g |
| `kupon_2_layar` (**cetak dulu**) | 1 | 20 mnt | 6 g |
| `timbang_1_badan` | 1 | 2 j 53 mnt | 107 g |
| `timbang_2_tutup` | 1 | 1 j 21 mnt | 51 g |
| `timbang_3_panel_A...` **atau** `..._B...` | 1 | 49 mnt | 22 g |
| `timbang_4_klem_pcb_x4` | 4 | 9 mnt | 1 g |
| `timbang_5_penahan_tft` | 1 | 11 mnt | 1 g |
| `ph_1_badan_x3` | 3 (cetak 1 dulu) | 44 mnt | 16 g |
| `ph_2_tutup_A` / `_B` / `_C` | 1 per sel | 30 mnt | 6 g |

Panel A = jack DC adaptor bersekrup (yang ada di RAB), badannya ditaruh di baki lalu diikat zip tie.
Panel B = jack DC panel bermur, lubang 12,2 mm.
Casing pH pakai PETG (lembap dan hangat di atas tong). Box timbang boleh PLA.

## Cocokkan dulu sebelum mencetak yang besar

**Wajib sebelum `timbang_1_badan` (hampir 3 jam), karena kupon tidak menguji tinggi box:**

- (a) tombol arcade: dari bawah bibirnya sampai ujung kaki **beserta konektor/kabelnya**
- (b) komponen tertinggi di PCB, diukur dari muka PCB (biasanya ESP32 di atas header)

**a + b harus ≤ 60 mm.** Kalau lebih, naikkan `DALAM_TOMBOL` / `TINGGI_KOMP` lalu jalankan ulang skrip.
Cek tabrakan di skrip memakai dua angka perkiraan yang sama, jadi tidak bisa menggantikan pengukuran ini.

| Cek | Nilai di model | Parameter |
| --- | --- | --- |
| Tombol arcade masuk dan mengunci di kupon 1 | lubang 30,3 mm, panel 2,6 mm | `D_TOMBOL`, `T_PANEL_TOMBOL` |
| Panjang tombol di bawah panel, termasuk kaki + kabel | maks 41 mm (estimasi) | `DALAM_TOMBOL` |
| Komponen tertinggi di PCB, dari muka PCB (ESP32 di header) | maks 20 mm (estimasi) | `TINGGI_KOMP` |
| Layar TFT pas di kupon 2, gambar tidak terpotong | papan maks 58,5 x 36,5 mm (estimasi) | `TFT_MODUL`, `TFT_JENDELA` |
| Ukuran PCB lubang | 180 x 130 mm, longgar ±0,6 mm per sisi | `PCB_X`, `PCB_Y` |
| **USB ESP32 di tengah sisi 18 cm, menghadap belakang** | lubang 26 x 13 mm, pusat 22,5 mm dari bawah box | `USB_X`, `USB_Z` |
| Badan jack DC adaptor | lebar maks 15 mm | `JACK_BADAN` |
| Casing pH: tinggi sumbu BNC dari papan | 7 mm ±1,2 (estimasi) | `BNC_Z` |

Posisi USB, jack, dan kabel hanya ada di panel belakang. Kalau meleset, cukup cetak ulang panel.

Setelah mengubah angka:

```
"C:/Program Files/FreeCAD 1.1/bin/freecadcmd.exe" buat_casing.py
```

Baris terakhir harus `SEMUA CEK LULUS` (mesh tertutup, muat di P2S, tidak menabrak komponen tiruan).
`casing.FCStd` dan `casing.step` hanya hasil ekspor; mengubahnya tidak mengubah STL.

## Merakit box timbang

Baut: **M3 x 8–10 mm, 10 buah** (4 tutup, 4 klem PCB, 2 penahan layar). Baut langsung menggigit plastik,
tidak perlu mur. Jangan dikencangkan berlebihan.

1. PCB diletakkan di penyangga, lalu dijepit 4 klem. Sisakan **±5 mm tepi PCB kosong** di 4 titik klem
   (45 mm kiri/kanan dari tengah, sisi depan dan belakang). PCB tidak perlu dibor.
2. Masukkan kabel load cell lewat lubang bulat 8 mm di panel belakang **sebelum disolder**. Pasang zip tie di
   kabel bagian dalam sebagai penahan tarikan.
3. Geser panel belakang dari atas ke alurnya.
4. Di tutup: pasang 5 tombol, layar menghadap jendela, lalu penahan layar. Kalau layar masih goyang,
   ganjal dengan busa/double tape.
5. Urutan tombol dari kiri: **☰ MENU / ◄ KEMBALI (G32), ▲ (G33), ▼ (G26), OK (G27), TARE (G14)**. Kategori sampah dipilih
   di layar, jadi tidak ada label kategori di tutup. Gambar menunya: `firmware/pratinjau_menu.png`.

## Merakit casing pH

1. Masukkan papan dari atas, BNC ke slot depan. Papan ditahan pemandu sudut dan 4 tiang di tutup, tanpa baut.
2. Kabel yang sudah disolder tinggal ditaruh di slot belakang, tidak perlu dilepas.
3. **Setel trimpot sebelum tutup dipasang.** Tutup sengaja tidak berlubang supaya tetesan air tidak masuk.
4. Tutup dengan 4 baut M3 x 8–10.
5. Pasang di tong: zip tie lewat 4 slot di sirip, dilingkarkan ke benda yang **sudah ada** di tutup (dudukan motor,
   pipa/fitting, gagang, atau ring pengunci). Kalau tidak ada yang bisa dilingkari, pakai double tape busa dan
   ikat kabelnya supaya casing tidak menggantung. **Jangan mengebor tutup tong** (bocor gas). HDPE sulit
   ditempel, jadi double tape hanya cukup untuk demo.

Casing ini tahan percikan, bukan kedap air.
