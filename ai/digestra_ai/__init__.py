"""Lapisan AI DIGESTRA (prototipe hackathon, Des 2026).

Mengikuti Tabel 13 Dokumen Teknis, kolom "Des 2026 (sel Mini)":
  a. prediksi sisa H+1   -> prediksi.py   (rata-rata per menu; pembanding: sama dengan kemarin)
  b. model per reaktor   -> reaktor.py    (kinetika orde satu, parameter literatur, k dikalibrasi di Sel A)
  c. resep umpan         -> resep.py      (linear programming, SciPy HiGHS; dipakai Sel B)
  d. peringatan dini     -> peringatan.py (CUSUM selisih gas + kemiringan pH 48 jam; diuji di Sel C)
  e. laporan otomatis    -> laporan.py    (rekap timbang 4 kategori Perban + non-pangan)
  g. asisten bahasa      -> asisten.py    (templat; LLM lokal opsional, angka dijaga)
Model 2027 (GPR, LightGBM, regresi logistik) ada di lanjutan.py dan menolak jalan sebelum data uji cukup.

AI hanya memberi saran. Tidak ada kode di sini yang mengirim perintah ke ESP32 atau aktuator.
"""

__version__ = "0.1.0"
