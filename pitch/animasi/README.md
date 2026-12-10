# Animasi DIGESTRA v2 (60 dtk, 1080p30)

Hasil: `DIGESTRA_animasi_v2.mp4` (fokus gerak 3D, teks hanya label 1-3 kata). Pratinjau: `sheet_v2.jpg`.
Sumber 3D: `biodigester 1 tote.glb` (di PC disalin sebagai `tote.glb`). Dirender di PC
(`C:\Users\User\digestra_anim`, Blender 5.0 Eevee).

- `story2.py`: timeline v2 (kamera, gerak, label). Edit di sini dulu.
- `render2.py`: bangun adegan dari GLB + animasi prosedural per frame. `blender -b --python render2.py -- <awal> <akhir> [step] [samples] [skala%]`
- `overlay2.py`: label dan judul (PIL). Memakai fungsi bantu dari `overlay.py`, yang memuat `story.py`; jangan hapus keduanya.
- `phone.py`: gambar layar HP peringatan WhatsApp.
- `run_all2.ps1`: worker render paralel, overlay, lalu ffmpeg jadi `DIGESTRA_animasi_v2.mp4`.
- Logo (9 Des): overlay dan `phone.py` memakai PNG dari `brand/png/` (lihat `brand/README.md`). Di PC salin dulu ke
  subfolder `brand\`: `ssh pc "mkdir digestra_anim\brand"` lalu
  `scp brand/png/digestra-lockup-2000.png brand/png/digestra-lockup-white-2000.png brand/png/digestra-mark-small-1024.png brand/png/digestra-mark-small-white-1024.png pc:digestra_anim/brand/`,
  juga `overlay.py overlay2.py phone.py`. Jalankan `py -3.12 phone.py` sebelum `run_all2.ps1` supaya layar HP ikut baru.

Uji cepat: render beberapa frame di 50%/16 sampel, lalu `overlay2.py` dengan daftar frame yang sama.
