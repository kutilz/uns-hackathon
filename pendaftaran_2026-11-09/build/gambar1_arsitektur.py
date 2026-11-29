"""Gambar 1 proposal DIGESTRA v2: arsitektur jaringan digester modular.

Jalankan: python -I proposal_v2/build/gambar1_arsitektur.py
Keluaran: proposal_v2/build/gambar1_arsitektur.png (300 dpi, lebar 16 cm).
Dengan argumen --teknis: gambar1_arsitektur_teknis.png, nomor sitasi mengikuti
daftar pustaka dokumen teknis.
Angka produksi = hasil simulasi (Tabel 3 dokumen teknis), diskalakan linear dari
8,3 kg/hari -> 0,97 m3/hari.
"""
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch

TEKNIS = "--teknis" in sys.argv
OUT = Path(__file__).with_name(
    "gambar1_arsitektur_teknis.png" if TEKNIS else "gambar1_arsitektur.png")
# nomor sitasi: proposal vs dokumen teknis
REF_PERBAN = "[26]" if TEKNIS else "[2]"
DAPUR_LINES = (["±25 kg/hari sisa pangan", "(persiapan + ompreng) [4].",
                "Sisa layak makan disalurkan", f"lebih dulu (Pasal 7 {REF_PERBAN})"] if TEKNIS else
               ["±25 kg/hari sisa pangan", "(persiapan + ompreng) [4];", "20–30 kg/SPPG/hari [3].",
                "Sisa layak makan disalurkan", "lebih dulu (Pasal 7 [2])"])
W, H = 16.0, 7.35  # cm

plt.rcParams.update({"font.family": "Arial", "font.size": 7, "mathtext.fontset": "custom",
                     "mathtext.rm": "Arial", "mathtext.it": "Arial:italic",
                     "mathtext.bf": "Arial:bold"})
fig = plt.figure(figsize=(W / 2.54, H / 2.54), dpi=300)
ax = fig.add_axes([0, 0, 1, 1])
ax.set_xlim(0, W)
ax.set_ylim(0, H)
ax.axis("off")

INK = "#222222"
MAT = "#4a4a4a"   # aliran bahan / produk
DATA = "#1f5fa8"  # aliran data / rekomendasi
SAFE = "#b0302f"

PAL = {
    "src": ("#fdf1e3", "#b9772c"),
    "ai": ("#e7f0fb", DATA),
    "sta": ("#eef3f8", "#5b7896"),
    "rx": ("#e9f5ec", "#2f7d46"),
    "kom": ("#f3efe8", "#8a7454"),
    "out": ("#f4f4f4", "#7a7a7a"),
}
TS, LS = 7.0, 6.2  # ukuran judul dan isi (pt)
WHITE_BG = dict(fc="white", ec="none", pad=0.4)


def box(x, y, w, h, kind, title=None, lines=(), title_color=INK, lw=0.9):
    fc, ec = PAL[kind]
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0,rounding_size=0.12",
                                fc=fc, ec=ec, lw=lw))
    ty = y + h - 0.15
    if title:
        ax.text(x + 0.12, ty, title, ha="left", va="top", fontsize=TS, fontweight="bold",
                color=title_color)
        ty -= 0.34
    for ln in lines:
        ax.text(x + 0.12, ty, ln, ha="left", va="top", fontsize=LS, color=INK)
        ty -= 0.27
    return x, y, w, h


def arrow(p0, p1, color=MAT, ls="-", lw=1.0):
    ax.add_patch(FancyArrowPatch(p0, p1, arrowstyle="-|>,head_length=0.3,head_width=0.17",
                                 color=color, lw=lw, ls=ls, shrinkA=0, shrinkB=0,
                                 mutation_scale=10))


def line(xs, ys, color=MAT, ls="-", lw=1.0):
    ax.plot(xs, ys, color=color, ls=ls, lw=lw, solid_capstyle="butt")


def safety_strip(x, y, w):
    ax.add_patch(FancyBboxPatch((x, y), w, 0.25, boxstyle="round,pad=0,rounding_size=0.05",
                                fc="#fbeaea", ec=SAFE, lw=0.6))
    ax.text(x + w / 2, y + 0.125, "pengaman deterministik, terpisah dari AI", ha="center",
            va="center", fontsize=5.4, color=SAFE)


# ---------------- Kolom 1: sumber ----------------
c1x, c1w = 0.1, 3.0
box(c1x, 4.9, c1w, 1.95, "src", "Dapur SPPG",
    DAPUR_LINES)
box(c1x, 3.1, c1w, 1.35, "src", "Rencana menu MBG",
    ["menu, porsi, hari →", "diketahui sebelum masak"])

# ---------------- Kolom 2: stasiun timbang + AI ----------------
c2x, c2w = 3.5, 3.3
box(c2x, 5.1, c2w, 1.75, "sta", "1  Stasiun timbang-pilah",
    ["load cell + pilihan kategori", "→ kg per kategori,", f"format Perban BGN {REF_PERBAN}"])
box(c2x, 1.0, c2w, 3.75, "ai", "2  AI pembagi umpan",
    ["di lokasi, tanpa internet",
     "a. prakiraan sisa pangan H+1",
     "    dari menu dan porsi",
     "b. model grey-box per reaktor",
     "    (kinetika + koreksi ML)",
     "c. resep umpan per modul",
     "    (batas OLR & skor risiko)",
     "d. peringatan dini asidifikasi",
     "e. laporan sisa pangan otomatis",
     "f. model bersama lintas modul"],
    title_color=DATA)

# ---------------- Kolom 3: jaringan modul ----------------
c3x, c3w = 7.8, 3.8
ax.add_patch(FancyBboxPatch((c3x - 0.14, 1.76), c3w + 0.28, 5.47,
                            boxstyle="round,pad=0,rounding_size=0.15", fc="none", ec=DATA,
                            lw=0.8, ls="--"))
ax.text(c3x - 0.02, 7.11, "Jaringan modul, satu kontroler", ha="left", va="center",
        fontsize=5.8, color=DATA, fontweight="bold", bbox=WHITE_BG)
rows = {"tote": 5.3, "drum": 3.6, "mini": 1.9}
rh = 1.55
box(c3x, rows["tote"], c3w, rh, "rx", "Tote 1.000 L — di SPPG",
    ["35 °C, sensor lengkap", "8,3 kg/hari → ±0,97 m³/hari*"])
box(c3x, rows["drum"], c3w, rh, "rx", "Drum 220 L — rumah/warung",
    ["suhu ambien, sensor dasar", "1,5 kg/hari → ±0,18 m³/hari*"])
box(c3x, rows["mini"], c3w, rh, "rx", "Mini 30 L — sel uji, portabel",
    ["3 sel paralel untuk uji perlakuan", "0,2 kg/hari → ±23 L/hari*"])
for y in rows.values():
    safety_strip(c3x + 0.1, y + 0.1, c3w - 0.2)
box(c3x, 0.98, c3w, 0.6, "kom", None, [])
ax.text(c3x + 0.12, 0.98 + 0.3, "Komposter wajib: fraksi berserat", ha="left",
        va="center", fontsize=LS, color=INK)

# ---------------- Kolom 4: keluaran ----------------
c4x, c4w = 12.15, 3.75
box(c4x, rows["tote"], c4w, rh, "out", "Biogas",
    ["kompor SPPG dan dapur warga", "(pengganti LPG nonsubsidi", "dan LPG 3 kg)"])
box(c4x, rows["drum"], c4w, rh, "out", "Digestat",
    ["pupuk cair untuk kebun", "warga / KWT sekitar"])
box(c4x, rows["mini"], c4w, rh, "out", "Laporan dan data",
    ["kg per kategori & tujuan olah,", "biogas → SPPG, DLH/pemda;", "data untuk melatih model"])

# ---------------- Aliran bahan (solid) ----------------
arrow((c1x + c1w, 5.85), (c2x, 5.85))                 # SPPG -> stasiun
fx = 7.2
line([c2x + c2w, fx], [5.6, 5.6])
line([fx, fx], [1.28, 6.3])
for yy in (6.3, 4.6, 2.9, 1.28):                      # stasiun -> modul & komposter
    arrow((fx, yy), (c3x, yy))
gx = c3x + c3w + 0.32                                 # kolektor produk
line([c3x + c3w, gx], [6.08, 6.08])
line([c3x + c3w, gx], [4.38, 4.38])
line([gx, gx], [4.38, 6.08])
arrow((gx, 6.08), (c4x, 6.08))
arrow((gx, 4.38), (c4x, 4.38))

# ---------------- Aliran data (putus-putus) ----------------
arrow((c1x + c1w, 3.75), (c2x, 3.75), color=DATA, ls="--", lw=0.9)    # menu -> AI
arrow((5.15, 5.1), (5.15, 4.75), color=DATA, ls="--", lw=0.9)         # stasiun -> AI
arrow((c2x + c2w, 3.25), (c3x - 0.14, 3.25), color=DATA, ls="--", lw=0.9)  # resep
ax.text(7.26, 3.36, "resep", ha="center", va="bottom", fontsize=5.4, color=DATA, bbox=WHITE_BG)
arrow((c3x - 0.14, 2.45), (c2x + c2w, 2.45), color=DATA, ls="--", lw=0.9)  # sensor
ax.text(7.26, 2.34, "sensor", ha="center", va="top", fontsize=5.4, color=DATA, bbox=WHITE_BG)
line([5.15, 5.15], [1.0, 0.62], color=DATA, ls="--", lw=0.9)          # AI -> laporan
line([5.15, 14.0], [0.62, 0.62], color=DATA, ls="--", lw=0.9)
arrow((14.0, 0.62), (14.0, rows["mini"]), color=DATA, ls="--", lw=0.9)

# ---------------- Legenda ----------------
ly = 0.2
line([0.15, 0.75], [ly, ly])
ax.text(0.85, ly, "aliran bahan/produk", va="center", fontsize=5.8)
line([3.0, 3.6], [ly, ly], color=DATA, ls="--", lw=0.9)
ax.text(3.7, ly, "aliran data & rekomendasi (AI hanya memberi saran)", va="center", fontsize=5.8)
ax.text(W - 0.1, ly, "*hasil simulasi, belum diukur", ha="right", va="center", fontsize=5.8,
        style="italic")

fig.savefig(OUT, dpi=300)
print("saved", OUT)
