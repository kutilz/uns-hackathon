# Logbook Digestra (contoh struktur)

Isi folder ini **sama dengan folder Drive "Logbook Digestra"** yang ditautkan di Lembar 4,
baris TKT 3b. Semua isi folder di sini adalah **contoh format**. Angka di dalamnya bukan
data uji. Ganti dengan data asli sebelum diunggah.

## Struktur

| Berkas                | Isi                                                                                                                                      | Format  |
| --------------------- | ---------------------------------------------------------------------------------------------------------------------------------------- | ------- |
| `Logbook_SelABC.xlsx` | Logbook utama, 5 sheet (lihat di bawah)                                                                                                  | Excel   |
| `Logbook_SelABC.pdf`  | Ekspor PDF dari xlsx (File → Save As → PDF, "Entire workbook"). Nomor halaman di footer. Halaman PDF inilah yang dirujuk di Lembar Kerja | PDF     |
| `log_esp32/`          | Log mentah sensor, 1 file per sel per hari: `SelA_2026-11-21.csv`                                                                        | CSV     |
| `foto/`               | Foto rangkaian, inokulasi, botol gas, tangkapan layar WhatsApp. Aturan nama di `foto/BACA.txt`                                           | JPG/PNG |

## Isi `Logbook_SelABC.xlsx`

1. **1_Kondisi_Uji**: volume kerja, inokulum, rasio I:S, suhu, pengadukan, perlakuan Sel A/B/C.
   Sheet ini yang membuat indikator TKT 3b sah ("data uji tersimpan **beserta kondisi ujinya**").
2. **2_Harian**: satu baris per sel per hari: umpan, pH, suhu, volume gas. Kolom "Gas normal"
   terisi otomatis (koreksi suhu, tekanan, dan uap air).
3. **3_Umpan**: berat sisa per 4 kategori Perban + non-pangan, pembagian ke tiap sel dan komposter.
4. **4_Kalibrasi**: kalibrasi pH, suhu, dan timbangan sebelum uji (target galat timbang ≤2%).
5. **5_Kejadian**: alarm, peringatan dini, listrik padam, bocor, dan tindakannya. Bukti untuk
   klaim peringatan dini ≥24 jam.

## Sebelum diunggah ke Drive

- Hapus baris contoh (abu-abu miring) dan file `CONTOH_...csv`.
- Jangan masukkan NIK, nomor HP, atau wajah orang. Folder bisa dibuka siapa saja yang punya tautan.
- Kalau mengubah halaman PDF, cek ulang rujukan halaman di Lembar 4.
