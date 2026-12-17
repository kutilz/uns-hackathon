# Pengaduk (impeller) cetak 3D

Hub "donat" + 2 bilah terpisah dengan akar ekor burung (dovetail), seperti cakram turbin jet.
Alur di hub dibuat miring 45°, jadi bilah otomatis bersudut (pitched blade turbine).

## Mengubah ukuran (di FreeCAD)

`pengaduk.FCStd` parametrik. Semua ukuran ada di Spreadsheet **Parameter** (blok "UBAH DI SINI").

1. Buka `pengaduk.FCStd`, klik dua kali **Parameter** di tree, ubah angka di kolom B.
   Baris "TURUNAN" dihitung otomatis, jangan diubah.
2. Recompute (Ctrl+R). Hub, bilah, kupon, dan rakitan (grup **Rakitan**) ikut berubah.
3. Simpan (Ctrl+S), lalu ekspor STL dengan salah satu cara:
   - pilih **Hub** / **Bilah** / **Kupon_uji** di tree, File > Export > STL, atau
   - jalankan `"C:/Program Files/FreeCAD 1.1/bin/freecadcmd.exe" ekspor_stl.py`
     (sekalian mengecek mesh solid, ukuran ≤ 240 mm, dan bilah tidak menabrak hub).

| Kalau... | Ubah | Cetak ulang |
| --- | --- | --- |
| akar bilah seret / goyang di alur | `CELAH` (naik = longgar) | bilah saja |
| ketiga kupon sama-sama seret / goyang | `CELAH_UJI_1..3` | kupon saja |
| pengaduk terlalu besar / kecil untuk drum | `D_PENGADUK` | bilah saja |
| poros tidak masuk | tidak usah, bor lubangnya 5 mm | – |
| poros longgar | `LUBANG_POROS` (5,1–5,2) atau pakai epoksi / baut set M3 | hub |
| ganti sudut bilah, tinggi hub | `SUDUT_BILAH`, `T_HUB` | hub + bilah |

`buat_pengaduk.py` membuat `pengaduk.FCStd` dari nol dan **menimpa** angka yang sudah diubah.
Jalankan hanya kalau file FCStd rusak atau hilang.

| Berkas | Jumlah | Orientasi cetak |
| --- | --- | --- |
| `kupon_uji.stl` | 1 | 3 potongan akar bilah (berdiri), dicoba langsung ke alur hub hasil cetak |
| `hub.stl` | 1 | tegak, kerah di atas, tanpa support |
| `bilah.stl` | 2 | berdiri (profil ekor burung di bed), tanpa support, brim opsional |
| `rakitan.stl` | – | hanya untuk dilihat, jangan dicetak |
| `pengaduk.FCStd` | – | model parametrik FreeCAD (sumber semua STL) |

Ukuran bawaan: diameter 160 mm, hub Ø58 × 30 mm + kerah Ø18 × 20 mm, lubang poros 5,3 mm,
bilah 5 mm, celah akar 0,2 mm per sisi. Diameter 160 mm adalah **asumsi** (mulut drum ±25 cm,
alas ±23 cm, dinding menyempit ke bawah). Ukur dulu ruang di dalam drum.

Urutan cetak: `hub.stl`, lalu `kupon_uji.stl`. Selipkan potongan akar ke alur hub dari bawah.
Pelat pendek = celah 0,15, sedang = 0,20, panjang = 0,25 mm per sisi. Pilih yang masuk dengan
dorongan ringan tanpa goyang, isi `CELAH` di spreadsheet dengan angka itu, recompute + ekspor, baru cetak
`bilah.stl`. Celah cuma ada di sisi bilah, jadi hub tidak perlu dicetak ulang.

Rakit:
1. Kerah hub menghadap **atas** (ke tutup/motor). Kalau terbalik, mulut alur menghadap atas dan
   bilah bisa terdorong keluar. Selipkan bilah dari **bawah** hub sampai mentok di ujung alur, lalu lem.
2. Masukkan poros 5 mm (amplas dulu) dan lem sepanjang hub + kerah. Lubang M3 + kantong mur di
   kerah adalah cadangan, dipakai sebagai baut set kalau lem lepas.
3. Putar **berlawanan jarum jam dilihat dari atas**. Pada arah ini cairan terdorong ke bawah,
   dan gaya baliknya menekan bilah ke ujung alur. Kalau motor berputar sebaliknya, tukar kabel
   motor.

Setelan: PETG, bilah minimal 4 dinding (leher ekor burung cuma ±5,6 mm), hub infill ≥ 40 %.
Bahan: PETG lebih tahan daripada PLA di cairan hangat ±35 °C. Lem super melemah kalau terus
basah. Untuk demo masih cukup, tetapi untuk pemakaian lama pakai epoksi.
