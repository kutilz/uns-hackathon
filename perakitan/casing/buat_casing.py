# -*- coding: utf-8 -*-
"""Casing cetak 3D: (1) box stasiun timbang, PCB lubang 18x13 cm, (2) casing modul pH HW-828.

Ubah angka di blok UKURAN, lalu jalankan:
    "C:/Program Files/FreeCAD 1.1/bin/freecadcmd.exe" buat_casing.py
Hasil: stl/*.stl (sudah dalam posisi cetak), casing.FCStd dan casing.step (posisi terpasang).
Skrip juga mengecek mesh tertutup, muat di P2S, dan tidak ada tabrakan dengan komponen.

Sumbu box: X = lebar, Y = depan (0) ke belakang, Z = ke atas. Satuan mm.
"""
import os
import sys
import FreeCAD as App
import Part
import MeshPart
from FreeCAD import Vector as V

OUT = os.path.dirname(os.path.abspath(__file__))
FONT_DIR = os.path.normpath(os.path.join(OUT, "..", "..", "brand", "fonts")).replace("\\", "/") + "/"
FONT = "Montserrat-ExtraBold.ttf"

# ======================== UKURAN (ubah di sini) ========================
T = 1.2             # tebal dinding, alas, tutup
PILOT = 2.6         # lubang untuk baut M3 yang menggigit plastik
M3 = 3.4            # lubang lewat baut M3

# --- Box stasiun timbang ---
PCB_X, PCB_Y = 180.0, 130.0   # PCB lubang (dari user)
PCB_T = 1.6
KAKI_PCB = 5.0                # ruang kaki solder di bawah PCB
TINGGI_KOMP = 20.0            # komponen tertinggi di atas PCB (ESP32 di header) [ESTIMASI]
DALAM_TOMBOL = 41.0           # tombol arcade di bawah panel + kaki kabel [ESTIMASI]
D_TOMBOL = 30.3               # lubang tombol arcade 30 mm snap-in
T_PANEL_TOMBOL = 2.6          # tebal panel di sekitar tombol (klip snap-in butuh 2-4 mm)
JARAK_TOMBOL = 36.0
Y_TOMBOL = 36.0
LABEL = ["=MENU <KEMBALI", "^", "v", "OK", "TARE"]   # spasi = ganti baris; ikon: = menu, < ^ v panah; urutan = pins.h
TFT_X, TFT_Y = -46.0, 100.0   # pusat layar di tutup
TFT_JENDELA = (36.4, 29.4)    # area aktif 35,0 x 28,0 + sisa
TFT_MODUL = (58.5, 36.5)      # ruang untuk papan modul, mendatar [ESTIMASI]
# panel belakang (kalau salah, cetak ulang panelnya saja)
USB_X, USB_Z = 0.0, 22.5      # pusat lubang USB (Z dari bawah box)
USB_UKURAN = (26.0, 13.0)
JACK_X, ATAS_Z = 55.0, 46.0
D_JACK = 12.2
JACK_BADAN = (15.0, 12.6, 24.0)   # varian A: badan jack DC terminal sekrup (lebar, tinggi, dudukan)
KABEL = [(-45.0, 8.0), (-62.0, 8.0)]   # (X, diameter) lubang kabel bulat

# --- Casing pH (diukur dari foto, skala papan 42 x 32) ---
PH_X, PH_Y = 32.0, 42.0
PH_KAKI = 4.0
PH_TINGGI = 15.5              # ruang di atas papan (rumah BNC +-14)
BNC_X = -2.1                  # pusat BNC dari tengah papan
BNC_Z = 7.0                   # sumbu BNC di atas permukaan papan [ESTIMASI]
BNC_SLOT = 13.8               # ulir BNC 12,7
BNC_TOL = 1.2                 # toleransi naik-turun sumbu BNC
PH_DEPAN = 2.7                # tepi papan ke dinding depan (flens BNC +-2,3)
PH_BELAKANG = 20.0            # ruang header + kabel
PH_KABEL = 6.0                # lubang kabel
PH_LABEL = ["A", "B", "C"]
# =======================================================================

EPS = 0.01
masalah = []


def kotak(x0, x1, y0, y1, z0, z1):
    return Part.makeBox(x1 - x0, y1 - y0, z1 - z0, V(x0, y0, z0))


def sil(x, y, z, r, h, arah=V(0, 0, 1)):
    return Part.makeCylinder(r, h, V(x, y, z), arah)


def bulat(x0, x1, y0, y1, z0, z1, r):
    """Kotak dengan sudut tegak membulat."""
    b = kotak(x0, x1, y0, y1, z0, z1)
    tepi = [e for e in b.Edges if abs(e.tangentAt(e.FirstParameter).z) > 0.99]
    return b.makeFillet(r, tepi)


def gabung(a, *lain):
    s = a.multiFuse([k for k in lain]) if lain else a
    return s.removeSplitter()


def potong(a, *alat):
    return a.cut(list(alat)).removeSplitter()


def teks(s, tinggi, cx, cy, z0, dalam):
    """Teks padat setebal 'dalam' mulai z0, terpusat di (cx, cy). Tinggi = tinggi huruf kapital."""
    def buat(isi, size):
        return Part.makeCompound([Part.makeFace(h, "Part::FaceMakerBullseye")
                                  for h in Part.makeWireString(isi, FONT_DIR, FONT, size, 0) if h])
    skala = 10.0 / buat("H", 10).BoundBox.YLength      # ukuran font -> tinggi kapital
    c = buat(s, tinggi * skala)
    bb = c.BoundBox
    c.translate(V(cx - bb.Center.x, cy - bb.Center.y, z0 - bb.ZMin))
    print("  teks %-16s %.1f x %.1f mm" % (s, bb.XLength, bb.YLength))
    return c.extrude(V(0, 0, dalam))


def panah(naik, cx, cy, z0, dalam, lebar=10.0, tinggi=7.0):
    """Segitiga padat (font tidak punya huruf panah)."""
    a = 1 if naik else -1
    p = [V(cx - lebar / 2, cy - a * tinggi / 2, z0), V(cx + lebar / 2, cy - a * tinggi / 2, z0),
         V(cx, cy + a * tinggi / 2, z0)]
    return Part.Face(Part.makePolygon(p + p[:1])).extrude(V(0, 0, dalam))


# ----------------------------------------------------------------- box timbang
IX = PCB_X / 2 + 3.0                       # setengah lebar dalam; rusuk samping = pemandu PCB
Y_PCB = 9.0                                # tepi depan PCB
Y1 = Y_PCB + PCB_Y + 10.5                  # muka dalam panel belakang
CEL_PANEL = 1.6                            # alur panel 1,2 mm
Y2 = Y1 + CEL_PANEL + T                    # sisi luar belakang
Z_PCB = T + KAKI_PCB
H = round(Z_PCB + PCB_T + TINGGI_KOMP + DALAM_TOMBOL, 1)   # tinggi dinding
KOL = 7.6                                  # tiang baut tutup
X_KOL, Y_KOL = IX - KOL / 2, (KOL / 2, Y1 - KOL / 2)
KLEM_X = 45.0
KLEM_Y = (4.2, Y_PCB + PCB_Y + 4.8)
LIP = 3.0


def badan():
    luar = bulat(-IX - T, IX + T, -T, Y2, 0, H, 3)
    b = luar.cut(kotak(-IX, IX, 0, Y1 + CEL_PANEL, T, H + 1))
    b = b.cut(kotak(-IX + 5, IX - 5, Y1, Y2 + 1, 6, H + 1))            # bukaan belakang
    tambah, lubang = [], []
    for sx in (-1, 1):
        for y in Y_KOL:                                               # tiang baut tutup
            x = sx * X_KOL
            tambah.append(kotak(x - KOL / 2, x + KOL / 2, y - KOL / 2, y + KOL / 2, T - .2, H))
            lubang.append(sil(x, y, H - 13, PILOT / 2, 14))
            tambah.append(kotak(min(sx * IX, sx * (IX - 9)), max(sx * IX, sx * (IX - 9)),
                                *((Y_PCB - 2, Y_PCB + 6) if y < 50 else
                                  (Y_PCB + PCB_Y - 6, Y_PCB + PCB_Y + 3)), T - .2, Z_PCB))
        for y in (38, 74, 110):                                       # rusuk samping
            x0, x1 = sorted((sx * (IX + .2), sx * (IX - 2.4)))
            tambah.append(kotak(x0, x1, y - .8, y + .8, T - .2, H - LIP - 1))
    for x in (-67.5, -22.5, 22.5, 67.5):                              # rusuk depan
        tambah.append(kotak(x - .8, x + .8, -.2, 4.5, T - .2, H - LIP - 1))
    for sx in (-1, 1):                                                # tiang klem PCB
        x = sx * KLEM_X
        zt = Z_PCB + PCB_T - .4
        tambah.append(kotak(x - 3.8, x + 3.8, -.2, 8, T - .2, zt))
        tambah.append(kotak(x - 3.8, x + 3.8, Y_PCB + PCB_Y + 1, Y1 - 1.6, T - .2, zt))
        for y in KLEM_Y:
            lubang.append(sil(x, y, .8, PILOT / 2, 20))
        # penyangga tengah PCB + penahan bawah panel belakang
        tambah.append(kotak(x - 4, x + 4, Y_PCB - 1.2, Y_PCB + 3, T - .2, Z_PCB))
        tambah.append(kotak(x - 4, x + 4, Y_PCB + PCB_Y - 3, Y_PCB + PCB_Y + 1.2, T - .2, Z_PCB))
        tambah.append(kotak(x - 4, x + 4, Y1 - 1.8, Y1, T - .2, Z_PCB))
    tambah.append(kotak(-4, 4, 70, 78, T - .2, Z_PCB))                # penyangga pusat PCB
    for x in (-67.5, -22.5, 22.5, 67.5):                              # rusuk alas
        tambah.append(kotak(x - .8, x + .8, 0, Y1 - .5, T - .2, T + 1.8))
    for y in (38, 74, 110):
        tambah.append(kotak(-IX, IX, y - .8, y + .8, T - .2, T + 1.8))
    b = gabung(b, *tambah)
    return potong(b, *lubang)


def xt():
    return [(i - 2) * JARAK_TOMBOL for i in range(5)]


def tutup():
    """Z = H di sisi bawah tutup; permukaan luar di H + T."""
    z0, z1 = H, H + T
    p = bulat(-IX - T, IX + T, -T, Y2, z0, z1, 3)
    c = .35
    zt = z1 - T_PANEL_TOMBOL
    tambah = [kotak(-IX + 1.8, IX - 1.8, Y_TOMBOL - 18, Y_TOMBOL + 18, zt, z0 + .2)]
    # bibir dalam mengelilingi dinding, dan penjepit atas panel belakang
    ring = kotak(-IX + c, IX - c, c, Y1 - c, z0 - LIP, z0 + .2).cut(
        kotak(-IX + c + T, IX - c - T, c + T, Y1 - c - T, z0 - LIP - 1, z0 + 1))
    ring = ring.cut([kotak(sx * X_KOL - KOL / 2 - .5, sx * X_KOL + KOL / 2 + .5, y - KOL / 2 - 1,
                           y + KOL / 2 + 1, z0 - 9, z0) for sx in (-1, 1) for y in Y_KOL])
    tambah.append(ring)
    tambah.append(kotak(-IX + 5.5, IX - 5.5, Y1 + T + .25, Y2, z0 - LIP, z0 + .2))
    # rusuk: melintang di antara tombol, memanjang di depan/belakang baris tombol
    zr = z0 - 5
    for x in (-54, -18, 18, 54):
        tambah.append(kotak(x - .8, x + .8, c, Y_TOMBOL + 21, zr, z0 + .2))
    for y in (Y_TOMBOL - 18.8, Y_TOMBOL + 20.2):
        tambah.append(kotak(-IX + c, IX - c, y - .8, y + .8, zr, z0 + .2))
    fx, fy = TFT_MODUL[0] / 2, TFT_MODUL[1] / 2
    y_a = Y_TOMBOL + 20.2
    for x in (TFT_X - fx - .8, TFT_X + fx + .8, 80):
        tambah.append(kotak(x - .8, x + .8, y_a, Y1 - c, zr, z0 + .2))
    for y in (TFT_Y - fy - .8, TFT_Y + fy + .8):                      # bingkai modul TFT
        tambah.append(kotak(TFT_X - fx - 1.6, TFT_X + fx + 1.6, y - .8, y + .8, zr, z0 + .2))
    tambah.append(kotak(TFT_X + fx + .8, 80, TFT_Y - 12.8, TFT_Y - 11.2, zr, z0 + .2))
    for s in (-1, 1):                                                 # tiang penahan TFT
        tambah.append(sil(TFT_X, TFT_Y + s * 23, z0 - 6.5, 3.8, 6.7))
    p = gabung(p, *tambah)
    lubang = [sil(x, Y_TOMBOL, z0 - 9, D_TOMBOL / 2, 20) for x in xt()]
    w, h = TFT_JENDELA
    lubang.append(kotak(TFT_X - w / 2, TFT_X + w / 2, TFT_Y - h / 2, TFT_Y + h / 2, z0 - 1, z1 + 1))
    lubang += [sil(TFT_X, TFT_Y + s * 23, z0 - 7, PILOT / 2, 7.4) for s in (-1, 1)]
    lubang += [sil(sx * X_KOL, y, z0 - 9, M3 / 2, 20) for sx in (-1, 1) for y in Y_KOL]
    for x, s in zip(xt(), LABEL):
        if s in "^v":
            lubang.append(panah(s == "^", x, 12.6, z1 - .4, 1))
            continue
        for i, baris in enumerate(s.split()):
            y, z = 14.6 - 5.8 * i, z1 - .4
            if baris[0] not in "=<":
                lubang.append(teks(baris, 4.0, x, y, z, 1))
                continue
            t = teks(baris[1:], 4.0, x + 2.9, y, z, 1)                # ikon 4,2 mm + celah di kiri teks
            xi = t.BoundBox.XMin - 5.8
            lubang.append(t)
            if baris[0] == "=":
                lubang += [kotak(xi, xi + 4.2, y + d - .45, y + d + .45, z, z + 1) for d in (-1.6, 0, 1.6)]
            else:
                lubang.append(Part.Face(Part.makePolygon([V(xi, y, z), V(xi + 4.2, y - 2.3, z), V(xi + 4.2, y + 2.3, z),
                                                          V(xi, y, z)])).extrude(V(0, 0, 1)))
    lubang.append(teks("DIGESTRA", 10, 46, 116, z1 - .4, 1))
    lubang.append(teks("STASIUN TIMBANG", 5, 46, 102, z1 - .4, 1))
    return potong(p, *lubang)


def panel_belakang(jack_adaptor=True):
    y0, y1 = Y1 + .2, Y1 + .2 + T
    z0, z1 = T + .2, H - .3
    p = kotak(-IX + .4, IX - .4, y0, y1, z0, z1)
    yr = y0 - 3
    tambah = [kotak(-IX + 12, IX - 12, yr, y0 + .2, z - .8, z + .8) for z in (33.0, H - 6.5)]
    for x in (-75, -30, 30, 75):
        tambah.append(kotak(x - .8, x + .8, yr, y0 + .2, 9, H - 6.5))
    w, h, d = JACK_BADAN
    if jack_adaptor:                                                  # baki penjepit badan jack
        zb = ATAS_Z - h / 2
        t = 2.0
        baki = kotak(JACK_X - w / 2 - t, JACK_X + w / 2 + t, y0 - d, y0 + .2, zb - t, zb + h - 2)
        baki = baki.cut([kotak(JACK_X - w / 2, JACK_X + w / 2, y0 - d - 1, y0, zb, zb + h),
                         # alur zip tie keliling baki
                         kotak(JACK_X - w / 2 - t, JACK_X - w / 2 - t + .8, y0 - 18, y0 - 14, 0, H),
                         kotak(JACK_X + w / 2 + t - .8, JACK_X + w / 2 + t, y0 - 18, y0 - 14, 0, H),
                         kotak(-IX, IX, y0 - 18, y0 - 14, zb - t, zb - t + .8)])
        tambah.append(baki)
    p = gabung(p, *tambah)
    uw, uh = USB_UKURAN
    lub = [kotak(USB_X - uw / 2, USB_X + uw / 2, yr - 1, y1 + 1, USB_Z - uh / 2, USB_Z + uh / 2),
           sil(JACK_X, y0 - .5, ATAS_Z, D_JACK / 2, 5, V(0, 1, 0))]
    lub += [sil(x, yr - 1, ATAS_Z, d / 2, 8, V(0, 1, 0)) for x, d in KABEL]
    return potong(p, *lub)


def klem_pcb(x, depan):
    z = Z_PCB + PCB_T
    y = KLEM_Y[0] if depan else KLEM_Y[1]
    a, b = (y - 3.8, Y_PCB + 4.5) if depan else (Y_PCB + PCB_Y - 4.5, y + 3.8)
    return potong(kotak(x - 4, x + 4, a, b, z, z + 2.4), sil(x, y, z - 1, M3 / 2, 5))


def penahan_tft():
    z = H - 6.5
    b = kotak(TFT_X - 5, TFT_X + 5, TFT_Y - 27, TFT_Y + 27, z - 2.4, z)
    return potong(b, *[sil(TFT_X, TFT_Y + s * 23, z - 4, M3 / 2, 6) for s in (-1, 1)])


# ----------------------------------------------------------------- casing pH
PX = 19.5
PY0, PY1 = -PH_DEPAN, PH_Y + PH_BELAKANG
PZ = T + PH_KAKI
PH = round(PZ + PCB_T + PH_TINGGI, 1)
Z_BNC = PZ + PCB_T + BNC_Z
LUG_X, LUG_Y = PX + T + 3.0, (6.0, PY1 - 8)
T_BNC = 2.0


def ph_badan():
    b = bulat(-PX - T, PX + T, PY0 - T, PY1 + T, 0, PH, 2)
    b = gabung(b, kotak(BNC_X - 11, BNC_X + 11, PY0 - T_BNC, PY0, 0, PH),
               *[sil(s * LUG_X, y, 0, 3.8, PH) for s in (-1, 1) for y in LUG_Y])
    for s in (-1, 1):                                                 # sirip dudukan
        x0, x1 = sorted((s * PX, s * (PX + T + 9)))
        b = b.fuse(bulat(x0, x1, LUG_Y[0] - 5, LUG_Y[1] + 5, 0, 2.4, 2))
        for y in LUG_Y:
            xa, xb = sorted((s * PX, s * LUG_X))
            b = b.fuse(kotak(xa, xb, y - 3.6, y + 3.6, 0, PH))
    b = b.cut(kotak(-PX, PX, PY0, PY1, T, PH + 1))
    tambah = []
    ux, uy = PH_X / 2, PH_Y
    for sx in (-1, 1):
        for y0, y1 in ((-1.6, 5.5), (uy - 5.5, uy + 1.6)):            # tiang sudut + pemandu
            x0, x1 = sorted((sx * (ux - 5.5), sx * (ux + 1.8)))
            ya, yb = (0 - .4, y1) if y0 < 0 else (y0, uy + .4)
            xa, xb = sorted((sx * (ux - 6), sx * (ux + .4)))
            s = kotak(x0, x1, max(y0, PY0), y1, T - .2, PZ + 1.2)
            tambah.append(s.cut(kotak(xa, xb, ya - (0 if y0 < 0 else 1), yb + (1 if y0 < 0 else 0), PZ, PZ + 5)))
    tambah.append(kotak(-PX, PX, 21 - .6, 21 + .6, T - .2, T + 1.6))
    b = gabung(b, *tambah)
    r = BNC_SLOT / 2
    zc = Z_BNC - BNC_TOL
    lub = [sil(BNC_X, PY0 - 5, zc, r, 5 + .0, V(0, 1, 0)), kotak(BNC_X - r, BNC_X + r, PY0 - 5, PY0, zc, PH + 1),
           sil(0, PY1 - 1, 9, PH_KABEL / 2, 5, V(0, 1, 0)),
           kotak(-PH_KABEL / 2, PH_KABEL / 2, PY1 - 1, PY1 + 4, 9, PH + 1)]
    for s in (-1, 1):
        lub += [sil(s * LUG_X, y, PH - 12, PILOT / 2, 13) for y in LUG_Y]
        for y in (LUG_Y[0] + 13, LUG_Y[1] - 13):                      # slot zip tie
            x = s * (PX + T + 5)
            lub.append(kotak(x - 1.3, x + 1.3, y - 3, y + 3, -1, 4))
    return potong(b, *lub)


def ph_tutup(label):
    z0, z1 = PH, PH + T
    p = bulat(-PX - T, PX + T, PY0 - T, PY1 + T, z0, z1, 2)
    p = gabung(p, kotak(BNC_X - 11, BNC_X + 11, PY0 - T_BNC, PY0, z0, z1),
               *[sil(s * LUG_X, y, z0, 3.8, T) for s in (-1, 1) for y in LUG_Y],
               *[kotak(*sorted((s * PX, s * LUG_X)), y - 3.6, y + 3.6, z0, z1) for s in (-1, 1) for y in LUG_Y])
    c = .3
    ring = kotak(-PX + c, PX - c, PY0 + c, PY1 - c, z0 - 2, z0 + .2).cut(
        kotak(-PX + c + T, PX - c - T, PY0 + c + T, PY1 - c - T, z0 - 3, z0 + 1))
    ring = ring.cut(kotak(BNC_X - 9, BNC_X + 9, PY0, PY0 + 3, z0 - 3, z0))
    r = BNC_SLOT / 2
    lidah = kotak(BNC_X - r + .3, BNC_X + r - .3, PY0 - T_BNC, PY0 - .1, Z_BNC + BNC_TOL, z0 + .2).cut(
        sil(BNC_X, PY0 - 5, Z_BNC + BNC_TOL, r - .2, 10, V(0, 1, 0)))
    k = PH_KABEL / 2
    lidah2 = kotak(-k + .25, k - .25, PY1 - 1.2, PY1 + T, 9 + .5, z0 + .2).cut(
        sil(0, PY1 - 3, 9, k, 8, V(0, 1, 0)))
    tiang = [sil(sx * (PH_X / 2 - 3.2), y, PZ + PCB_T + .2, 2.3, z0 - PZ - PCB_T)   # penekan papan
             for sx in (-1, 1) for y in (3.6, PH_Y - 3.6)]
    p = gabung(p, ring, lidah, lidah2, *tiang)
    lub = [sil(s * LUG_X, y, z0 - 1, M3 / 2, 5) for s in (-1, 1) for y in LUG_Y]
    lub.append(teks("pH", 9, 0, 40, z1 - .4, 1))
    lub.append(teks(label, 15, 0, 19, z1 - .4, 1))
    return potong(p, *lub)


# ----------------------------------------------------------------- kupon uji
def kupon_tombol():
    """Pelat uji: lubang tombol arcade 30,3 (tebal panel asli) dan lubang jack DC 12,2 / 8,2."""
    p = kotak(0, 58, 0, 36, 0, T_PANEL_TOMBOL)
    p = p.cut(kotak(37, 56, 2, 34, T, 9))
    return potong(p, sil(18, 18, -1, D_TOMBOL / 2, 9), sil(46.5, 10.5, -1, D_JACK / 2, 9),
                  sil(46.5, 26, -1, 4.1, 9))


# ----------------------------------------------------------------- pengecekan
def dummy_timbang():
    d = {"PCB 180x130": kotak(-90, 90, Y_PCB, Y_PCB + PCB_Y, Z_PCB + EPS, Z_PCB + PCB_T - EPS),
         # 6 mm tepi depan/belakang PCB dekat klem memang harus kosong
         "komponen PCB": kotak(-89, 89, Y_PCB + 6, Y_PCB + PCB_Y - 6, Z_PCB + PCB_T + EPS,
                               Z_PCB + PCB_T + TINGGI_KOMP)}
    for i, x in enumerate(xt()):
        d["tombol %d" % (i + 1)] = gabung(
            sil(x, Y_TOMBOL, H + T + EPS, 16.6, 4),
            sil(x, Y_TOMBOL, H + T - DALAM_TOMBOL, 15, DALAM_TOMBOL + 1),
            sil(x, Y_TOMBOL, H + T - T_PANEL_TOMBOL - 6, 15.8, 5.9))
    d["modul TFT"] = gabung(kotak(TFT_X - 28.3, TFT_X + 28.3, TFT_Y - 17, TFT_Y + 17, H - 4.5, H - 2.9),
                            kotak(TFT_X - 23, TFT_X + 23, TFT_Y - 17, TFT_Y + 17, H - 3, H - EPS),
                            kotak(TFT_X - 12, TFT_X + 12, TFT_Y - 13, TFT_Y + 13, H - 6.4, H - 4.4))
    d["colokan USB"] = kotak(USB_X - 5.5, USB_X + 5.5, Y_PCB + PCB_Y - 1, Y2 + 20, USB_Z - 4, USB_Z + 4)
    return d


def dummy_ph():
    z = PZ + PCB_T
    papan = kotak(-16, 16, 0, 42, PZ + EPS, z - EPS)
    for sx in (-1, 1):
        for y in (3.7, 38.3):
            papan = papan.cut(sil(sx * 12.7, y, 0, 1.75, 20))
    return {"papan pH": papan,
            "BNC": gabung(kotak(BNC_X - 6.2, BNC_X + 6.2, -1, 10.5, z + EPS, z + 14),
                          sil(BNC_X, -2.4, Z_BNC, 7.1, 1.6, V(0, 1, 0)),
                          sil(BNC_X, -10.3, Z_BNC, 6.35, 10, V(0, 1, 0))),
            "trimpot + transistor": kotak(-18.2, -11, 8.2, 34.3, z + .5, z + 12),
            "header + kabel": kotak(-10.5, 9.5, 39.5, 56, z + EPS, z + 6)}


def tabrakan(nama, cetakan, dummy):
    items = list(cetakan.items())
    for dn, ds in dummy.items():
        for cn, cs in items:
            v = cs.common(ds).Volume
            if v > .05:
                masalah.append("%s: %s menabrak %s (%.1f mm3)" % (nama, dn, cn, v))
    for i in range(len(items)):
        for j in range(i + 1, len(items)):
            v = items[i][1].common(items[j][1]).Volume
            if v > .05:
                masalah.append("%s: %s menabrak %s (%.1f mm3)" % (nama, items[i][0], items[j][0], v))


def simpan_stl(shape, nama, rot=None):
    s = shape.copy()
    if rot:
        s.rotate(V(0, 0, 0), *rot)
    bb = s.BoundBox
    s.translate(V(-bb.XMin, -bb.YMin, -bb.ZMin))
    m = MeshPart.meshFromShape(Shape=s, LinearDeflection=.03, AngularDeflection=.2, Relative=False)
    ok = m.isSolid() and not m.hasNonManifolds() and s.isValid() and len(s.Solids) == 1
    bb = s.BoundBox
    if max(bb.XLength, bb.YLength, bb.ZLength) > 250:
        ok = False
    m.write(os.path.join(OUT, "stl", nama + ".stl"))
    print("%-34s %6.1f x %6.1f x %5.1f mm  %6.1f cm3  solid=%d  %s" % (
        nama, bb.XLength, bb.YLength, bb.ZLength, s.Volume / 1000, len(s.Solids), "OK" if ok else "BERMASALAH"))
    if not ok:
        masalah.append("mesh " + nama)


def utama():
    os.makedirs(os.path.join(OUT, "stl"), exist_ok=True)
    balik = (V(1, 0, 0), 180)
    box = {"badan": badan(), "tutup": tutup(), "panel A": panel_belakang(True), "penahan TFT": penahan_tft()}
    for i, (x, d) in enumerate(((-KLEM_X, True), (KLEM_X, True), (-KLEM_X, False), (KLEM_X, False))):
        box["klem %d" % (i + 1)] = klem_pcb(x, d)
    ph = {"badan pH": ph_badan(), "tutup pH": ph_tutup("A")}
    print("Box timbang luar %.1f x %.1f x %.1f mm | casing pH tinggi %.1f mm" % (
        2 * (IX + T), Y2 + T, H + T, PH + T))
    simpan_stl(box["badan"], "timbang_1_badan")
    simpan_stl(box["tutup"], "timbang_2_tutup", balik)
    simpan_stl(box["panel A"], "timbang_3_panel_A_jack_adaptor", (V(1, 0, 0), -90))
    simpan_stl(panel_belakang(False), "timbang_3_panel_B_jack_panel", (V(1, 0, 0), -90))
    simpan_stl(box["klem 1"], "timbang_4_klem_pcb_x4")
    simpan_stl(box["penahan TFT"], "timbang_5_penahan_tft")
    simpan_stl(ph["badan pH"], "ph_1_badan_x3")
    for l in PH_LABEL:
        simpan_stl(ph_tutup(l), "ph_2_tutup_" + l, balik)
    simpan_stl(kupon_tombol(), "kupon_1_tombol_jack")
    w = TFT_MODUL[0] / 2 + 2, TFT_MODUL[1] / 2 + 9
    simpan_stl(box["tutup"].common(kotak(TFT_X - w[0], TFT_X + w[0], TFT_Y - w[1], TFT_Y + w[1], 0, 99)),
               "kupon_2_layar", balik)
    tabrakan("box", box, dummy_timbang())
    tabrakan("pH", ph, dummy_ph())

    doc = App.newDocument("casing")
    objs = []
    for grp, dx in ((box, 0), (ph, IX + 60)):
        for n, s in grp.items():
            s = s.copy()
            s.translate(V(dx, 0, 0))
            o = doc.addObject("Part::Feature", n.replace(" ", "_"))
            o.Shape = s
            objs.append(o)
    doc.recompute()
    fc = os.path.join(OUT, "casing.FCStd")
    if os.path.exists(fc):
        os.remove(fc)                # supaya FreeCAD tidak menumpuk berkas .FCBak
    doc.saveAs(fc)
    Part.export(objs, os.path.join(OUT, "casing.step"))
    print("SEMUA CEK LULUS" if not masalah else "MASALAH:\n  " + "\n  ".join(masalah))


# freecadcmd mengimpor skrip sebagai modul, jadi __name__ tidak bisa dipakai
if any(os.path.basename(a) == "buat_casing.py" for a in sys.argv):
    utama()
