"""Peta kerja AI DIGESTRA (gaya figur ikhtisar jurnal: panel data, metode, keputusan).

Jalankan: python -I proposal_v2/build/gambar_peta_ai.py
Keluaran: proposal_v2/build/gambar_peta_ai.png (300 dpi, lebar 16 cm).
Contoh resep pada panel kanan adalah ilustrasi format, bukan hasil pengukuran.
"""
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch

OUT = Path(__file__).with_name("gambar_peta_ai.png")
W, H = 16.0, 8.2  # cm
FS = 5.7

plt.rcParams.update({"font.family": "Arial", "font.size": FS, "mathtext.fontset": "custom",
                     "mathtext.rm": "Arial", "mathtext.it": "Arial:italic",
                     "mathtext.bf": "Arial:bold"})
Y0 = 0.38
fig = plt.figure(figsize=(W / 2.54, (H - Y0) / 2.54), dpi=300)
ax = fig.add_axes([0, 0, 1, 1])
ax.set_xlim(0, W)
ax.set_ylim(Y0, H)
ax.axis("off")

INK = "#1f2a2e"
AI = "#1f6f5c"        # aksen hijau tua (AI)
AI_BG = "#eaf4f0"
DATA = "#3d5a80"
DATA_BG = "#edf2f8"
OUTC = "#7a5a1e"
OUT_BG = "#fbf5e9"
SAFE = "#b3261e"
SAFE_BG = "#fdeceb"
PANEL_EDGE = "#9fb3ad"
DASH = (0, (4, 2))


def box(x, y, w, h, fc, ec, lw=0.8, r=0.12, ls="-"):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle=f"round,pad=0,rounding_size={r}",
                                fc=fc, ec=ec, lw=lw, ls=ls))


def txt(x, y, s, size=FS, color=INK, weight="normal", ha="left", va="top", style="normal"):
    ax.text(x, y, s, fontsize=size, color=color, fontweight=weight, ha=ha, va=va,
            fontstyle=style, linespacing=1.3)


def arrow(p, q, color=INK, lw=0.9, ls="-"):
    ax.add_patch(FancyArrowPatch(p, q, arrowstyle="-|>,head_length=0.3,head_width=0.2",
                                 color=color, lw=lw, ls=ls, mutation_scale=10,
                                 shrinkA=0, shrinkB=0))


# ---------------- bingkai panel ----------------
PY0, PY1 = 1.25, 7.95
for x, w, title, col in [(0.12, 3.55, "Data masuk setiap hari", DATA),
                         (3.85, 7.95, "AI pembagi umpan di Raspberry Pi (Python, lokal tanpa internet)", AI),
                         (12.0, 3.72, "Keputusan dan tindakan", OUTC)]:
    box(x, PY0, w, PY1 - PY0, "white", PANEL_EDGE, lw=0.8, r=0.15)
    txt(x + 0.15, PY1 - 0.14, title, size=6.6, weight="bold", color=col)

# ---------------- panel A: data ----------------
data_items = [
    ("Rencana menu dan porsi", "dari SPPG pada H-1,\nsebelum makanan dimasak"),
    ("Timbangan per kategori", "kg sisa per kategori\ndari setiap ember"),
    ("Sensor tiap modul", "pH, suhu, tekanan,\nvolume biogas"),
    ("Catatan operator", "umpan aktual, tahan umpan,\ngangguan"),
]
ay = 7.35
A_CENTERS = []
for t, s in data_items:
    box(0.3, ay - 1.12, 3.1, 1.0, DATA_BG, DATA, lw=0.7)
    txt(0.45, ay - 0.2, t, weight="bold", color=DATA, size=6.0)
    txt(0.45, ay - 0.5, s)
    A_CENTERS.append(ay - 0.62)
    ay -= 1.27

# ---------------- panel B: pipeline AI ----------------
bw, bh = 3.55, 2.2
bx1, bx2 = 4.05, 8.2
by1, by2 = 4.95, 2.45


def step(x, y, num, title, method, lines, formula):
    box(x, y, bw, bh, AI_BG, AI, lw=0.9)
    ax.add_patch(plt.Circle((x + 0.3, y + bh - 0.3), 0.18, color=AI))
    txt(x + 0.3, y + bh - 0.3, num, size=6.3, color="white", weight="bold", ha="center", va="center")
    txt(x + 0.58, y + bh - 0.2, title, size=6.3, weight="bold", color=AI)
    ax.add_patch(FancyBboxPatch((x + 0.15, y + bh - 0.86), bw - 0.3, 0.3, boxstyle="round,pad=0,rounding_size=0.06",
                                fc=AI, ec="none"))
    txt(x + bw / 2, y + bh - 0.71, method, size=5.9, weight="bold", color="white", ha="center", va="center")
    txt(x + 0.18, y + bh - 0.98, "\n".join(lines))
    txt(x + bw / 2, y + 0.14, formula, size=6.0, ha="center", va="bottom")


step(bx1, by1, "1", "Prediksi sisa pangan H+1", "Regresi kuantil LightGBM",
     ["Fitur: jenis menu, jumlah porsi,", "hari, sisa kemarin. Keluaran", "P10, P50, P90 per kategori."],
     r"$\hat{W}$ = kg sisa besok $\pm$ rentang")
step(bx1, by2, "2", "Model biogas tiap reaktor", "Grey-box: kinetika + GPR",
     ["Kinetika orde satu sebagai dasar;", "Gaussian Process mengoreksi", "selisihnya dengan data sensor."],
     r"$\hat{y}_i$ = biogas 24 jam $\pm$ ketidakpastian")
step(bx2, by1, "3", "Optimasi resep umpan", "Linear programming (HiGHS)",
     ["Membagi sisa ke tiap modul agar", "biogas maksimal tanpa beban", "berlebih; serat ke komposter."],
     r"maks $\Sigma\,\hat{y}_i x_i$, OLR$_i\leq$ batas, $r_i\leq r_{maks}$")
step(bx2, by2, "4", "Deteksi dini pengasaman", "CUSUM + regresi logistik",
     ["CUSUM pada selisih produksi dan", "kemiringan pH 48 jam diolah", "menjadi skor risiko 0 sampai 1."],
     r"$r_i$ tinggi: tahan umpan/penyangga")

arrow((bx1 + bw, by1 + bh / 2), (bx2, by1 + bh / 2), color=AI, lw=1.0)
ax.text((bx1 + bw + bx2) / 2, by1 + bh / 2 + 0.07, r"$\hat{W}$", color=AI, fontsize=6.3, ha="center", va="bottom")
arrow((bx1 + bw, by2 + bh / 2), (bx2, by2 + bh / 2), color=AI, lw=1.0)
ax.text((bx1 + bw + bx2) / 2, by2 + bh / 2 + 0.07, "selisih", color=AI, fontsize=5.3, ha="center", va="bottom")
arrow((bx1 + bw - 0.3, by2 + bh), (bx2 + 0.3, by1), color=AI, lw=1.0)
ax.text(bx1 + bw - 0.4, (by2 + bh + by1) / 2, r"$\hat{y}_i$", color=AI, fontsize=6.3,
        ha="right", va="center")
arrow((bx2 + bw / 2, by2 + bh), (bx2 + bw / 2, by1), color=AI, lw=1.0)
ax.text(bx2 + bw / 2 + 0.1, (by2 + bh + by1) / 2, r"$r_i$", color=AI, fontsize=6.3, ha="left", va="center")

box(4.05, 1.42, 7.7, 0.82, "white", AI, lw=0.8, ls=(0, (3, 2)))
txt(4.2, 2.12, "Model bersama lintas modul: transfer learning hierarkis", weight="bold", color=AI, size=6.0)
txt(4.2, 1.8, "Parameter jaringan + koreksi per modul; modul baru langsung memakainya.")

for yc in A_CENTERS:
    ax.plot([3.4, 3.72], [yc, yc], color=DATA, lw=0.8)
ax.plot([3.72, 3.72], [A_CENTERS[-1], A_CENTERS[0]], color=DATA, lw=0.8)
arrow((3.72, by1 + bh / 2), (bx1, by1 + bh / 2), color=DATA, lw=0.9)
arrow((3.72, by2 + bh / 2), (bx1, by2 + bh / 2), color=DATA, lw=0.9)

# ---------------- panel C: keputusan ----------------
cx, cw = 12.15, 3.42
box(cx, 5.62, cw, 1.8, OUT_BG, OUTC, lw=0.8)
txt(cx + 0.15, 7.28, "Resep harian (contoh format)", weight="bold", color=OUTC, size=6.0)
ry = 6.92
for k, v in [("Tote", "7,0 kg, kategori 1-2"), ("Drum-03", "tahan umpan hari ini"),
             ("Drum-01", "1,5 kg + penyangga"), ("Komposter", "1,4 kg serat")]:
    txt(cx + 0.18, ry, k, weight="bold")
    txt(cx + 1.38, ry, v)
    ry -= 0.33
arrow((bx2 + bw, by1 + bh / 2), (cx, 6.5), color=AI, lw=1.0)

# asisten bahasa: LLM lokal
box(cx, 4.02, cw, 1.36, AI_BG, AI, lw=0.9)
txt(cx + 0.15, 5.26, "5  Asisten bahasa (LLM lokal)", weight="bold", color=AI, size=6.0)
ax.add_patch(FancyBboxPatch((cx + 0.15, 4.66), cw - 0.3, 0.29, boxstyle="round,pad=0,rounding_size=0.06",
                            fc=AI, ec="none"))
txt(cx + cw / 2, 4.805, "Gemma 3 1B, 4-bit (llama.cpp)", size=5.9, weight="bold", color="white",
    ha="center", va="center")
txt(cx + 0.15, 4.56, "Resep jadi pesan WhatsApp, jawab" + chr(10) + "\"kenapa?\"; angka tidak diubah.", size=5.4)
arrow((cx + cw / 2, 5.62), (cx + cw / 2, 5.38), color=OUTC, lw=0.9)

box(cx, 2.78, cw, 1.0, DATA_BG, DATA, lw=0.7)
txt(cx + 0.15, 3.66, "Operator dan warga", weight="bold", color=DATA, size=6.0)
txt(cx + 0.15, 3.36, "Keputusan akhir tetap di tangan\nmanusia; catatan dibaca LLM.", size=5.5)
arrow((cx + cw / 2, 4.02), (cx + cw / 2, 3.78), color=AI, lw=0.9)

box(cx, 1.42, cw, 1.14, SAFE_BG, SAFE, lw=0.8)
txt(cx + 0.15, 2.44, "Pengaman tanpa AI", weight="bold", color=SAFE, size=6.0)
txt(cx + 0.15, 2.13, "Katup NC, water seal, termostat,\npemutus api: terpisah dari AI.", size=5.5)

# ---------------- loop umpan balik ----------------
loop_y, LX = 0.82, 15.86
ax.plot([cx + cw, LX], [3.25, 3.25], color=AI, lw=1.0, ls=DASH)
ax.plot([LX, LX], [3.25, loop_y], color=AI, lw=1.0, ls=DASH)
ax.plot([LX, 1.9], [loop_y, loop_y], color=AI, lw=1.0, ls=DASH)
arrow((1.9, loop_y), (1.9, PY0 + 0.12), color=AI, lw=1.0, ls=DASH)
ax.text(8.8, loop_y - 0.09,
        "Umpan balik harian: setelah resep dijalankan, kg sisa, liter biogas, dan pH aktual keesokan harinya menjadi data latih baru",
        color=AI, fontsize=5.9, ha="center", va="top", fontstyle="italic")

fig.savefig(OUT, dpi=300)
print(OUT)
