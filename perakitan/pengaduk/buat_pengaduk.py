# -*- coding: utf-8 -*-
"""Membuat pengaduk.FCStd yang PARAMETRIK: semua ukuran ada di Spreadsheet "Parameter".

Biasanya tidak perlu dijalankan lagi. Buka pengaduk.FCStd di FreeCAD, ubah angka di
Spreadsheet "Parameter", tekan Recompute (Ctrl+R), lalu ekspor STL (lihat README.md).

Jalankan ini hanya untuk membuat ulang file dari nol. PERINGATAN: menimpa pengaduk.FCStd
(angka yang sudah diubah di spreadsheet kembali ke bawaan):
    "C:/Program Files/FreeCAD 1.1/bin/freecadcmd.exe" buat_pengaduk.py

Konsep: seperti cakram turbin jet. Hub "donat" punya 2 bidang datar berseberangan, tiap
flat diberi alur ekor burung miring SUDUT_BILAH dari sumbu. Bilah = pelat datar dengan akar
ekor burung, diselipkan dari BAWAH hub sampai mentok, lalu dilem.

Frame lokal alur (dipakai Wedge, akar, dan pelat bilah): X = samping, Y = radial,
Z = sepanjang alur. Bilah dibuat di frame ini, jadi STL-nya sudah berdiri siap cetak.
"""
import os
import sys
import FreeCAD as App
import Part  # noqa: F401  (mendaftarkan tipe objek Part)

OUT = os.path.dirname(os.path.abspath(__file__))
FCSTD = os.path.join(OUT, "pengaduk.FCStd")

# (alias, nilai, keterangan). Alias tidak boleh mirip alamat sel (mis. X0, SA).
PARAM = [
    ("D_PENGADUK", 160, "diameter ujung ke ujung bilah. Cek ruang di dalam drum"),
    ("SUDUT_BILAH", 45, "derajat dari sumbu. 0 = dayung lurus, 45 = turbin bersudut"),
    ("LUBANG_POROS", 5.3, "lubang hub untuk poros 5 mm (lubang FDM keluar lebih kecil)"),
    ("CELAH", 0.2, "celah akar bilah vs alur, per sisi. Hanya mengubah bilah"),
    ("TEBAL_BILAH", 5, "tebal pelat bilah"),
    ("R_UJUNG", 6, "pembulatan sudut ujung bilah (minimal 0,5)"),
    ("R_HUB", 29, "jari-jari luar hub (donat)"),
    ("F_FLAT", 20, "jarak sumbu ke bidang datar tempat alur"),
    ("T_HUB", 30, "tinggi hub. Lebar bilah ikut nilai ini"),
    ("R_KERAH", 9, "jari-jari kerah di atas hub"),
    ("T_KERAH", 20, "tinggi kerah (menambah panjang lem ke poros)"),
    ("ALUR_DALAM", 5, "kedalaman alur ekor burung"),
    ("ALUR_DASAR", 10, "lebar alur di dasar"),
    ("ALUR_MULUT", 6, "lebar alur di mulut (permukaan flat)"),
    ("LANTAI_ATAS", 2.5, "tebal material di atas ujung alur (penahan)"),
    ("M3_LUBANG", 3.3, "lubang baut set M3 di kerah"),
    ("M3_MUR_AF", 5.8, "lebar kunci kantong mur M3"),
    ("M3_MUR_T", 2.8, "tebal kantong mur M3"),
    ("CELAH_UJI_1", 0.15, "kupon uji: pelat pendek"),
    ("CELAH_UJI_2", 0.20, "kupon uji: pelat sedang"),
    ("CELAH_UJI_3", 0.25, "kupon uji: pelat panjang"),
]
TURUNAN = [
    ("x_dasar", "=F_FLAT - ALUR_DALAM", "radial dasar alur"),
    ("kemiringan", "=(ALUR_MULUT - ALUR_DASAR) / 2 / ALUR_DALAM", "sisi ekor burung"),
    ("s_stop", "=(T_HUB / 2 - LANTAI_ATAS - ALUR_DASAR / 2 * sin(SUDUT_BILAH)) / cos(SUDUT_BILAH)",
     "ujung atas alur (sepanjang alur)"),
    ("s_bawah", "=-T_HUB / 2 / cos(SUDUT_BILAH)", "ujung bawah bilah"),
    ("panjang_akar", "=s_stop - s_bawah", "panjang bilah sepanjang alur"),
    ("y_geser", "=-(s_stop + s_bawah) / 2 * sin(SUDUT_BILAH)", "geser alur agar di tengah flat"),
    ("hw_alur_luar", "=ALUR_DASAR / 2 + kemiringan * (F_FLAT + 1 - x_dasar)", ""),
    ("r_ujung", "=D_PENGADUK / 2", ""),
    ("z_baut", "=T_HUB + T_KERAH / 2", ""),
    ("y_mur", "=LUBANG_POROS / 2 + 1.2", ""),
]

P = "Parameter."
ROT_ALUR = "rotationx(-Parameter.SUDUT_BILAH) * rotationz(-90)"
PL_ALUR = ["placement(vector(0; Parameter.y_geser; Parameter.T_HUB / 2); %s)" % ROT_ALUR,
           "placement(vector(0; -Parameter.y_geser; Parameter.T_HUB / 2); rotationz(180) * %s)" % ROT_ALUR]


def ex(obj, **kw):
    for prop, e in kw.items():
        obj.setExpression(prop, e)


def buat_spreadsheet(doc):
    sh = doc.addObject("Spreadsheet::Sheet", "Parameter")
    sh.set("A1", "UBAH DI SINI (mm / derajat), lalu Recompute (Ctrl+R)")
    baris = 2
    for alias, nilai, ket in PARAM:
        sh.set("A%d" % baris, alias)
        sh.set("B%d" % baris, str(nilai))
        sh.setAlias("B%d" % baris, alias)
        sh.set("C%d" % baris, ket)
        baris += 1
    baris += 1
    sh.set("A%d" % baris, "TURUNAN (dihitung otomatis, jangan diubah)")
    baris += 1
    for alias, rumus, ket in TURUNAN:
        sh.set("A%d" % baris, alias)
        sh.set("B%d" % baris, rumus)
        sh.setAlias("B%d" % baris, alias)
        sh.set("C%d" % baris, ket)
        baris += 1
    sh.setColumnWidth("A", 190)
    sh.setColumnWidth("C", 420)
    return sh


def akar(doc, nama, c, z0, z1):
    """Wedge ekor burung untuk akar bilah dengan celah c (expression), frame lokal alur."""
    w = doc.addObject("Part::Wedge", nama)
    off = "%s * sqrt(1 + Parameter.kemiringan ^ 2)" % c
    y_dalam = "(Parameter.x_dasar + %s)" % c
    y_luar = "(Parameter.F_FLAT + %s + 0.5)" % c
    hw = lambda y: "(Parameter.ALUR_DASAR / 2 + Parameter.kemiringan * (%s - Parameter.x_dasar) - %s)" % (y, off)
    ex(w, Ymin=y_dalam, Ymax=y_luar, Xmin="-" + hw(y_dalam), Xmax=hw(y_dalam),
       X2min="-" + hw(y_luar), X2max=hw(y_luar), Zmin=z0, Zmax=z1, Z2min=z0, Z2max=z1)
    return w


def kotak(doc, nama, x, y, z, dx, dy, dz):
    b = doc.addObject("Part::Box", nama)
    ex(b, Length=dx, Width=dy, Height=dz)
    b.setExpression(".Placement.Base", "vector(%s; %s; %s)" % (x, y, z))
    return b


def silinder(doc, nama, r, h, base, rot=None):
    c = doc.addObject("Part::Cylinder", nama)
    ex(c, Radius=r, Height=h)
    if rot:
        c.Placement.Rotation = rot
    c.setExpression(".Placement.Base", "vector(%s)" % base)
    return c


def buat_hub(doc):
    donat = silinder(doc, "Donat", P + "R_HUB", P + "T_HUB", "0; 0; 0")
    flat = kotak(doc, "Kotak_flat", "-" + P + "F_FLAT", "-2 * " + P + "R_HUB", "-1",
                 "2 * " + P + "F_FLAT", "4 * " + P + "R_HUB", P + "T_HUB + 2")
    badan = doc.addObject("Part::Common", "Donat_flat")
    badan.Base, badan.Tool = donat, flat
    kerah = silinder(doc, "Kerah", P + "R_KERAH", P + "T_KERAH + 1", "0; 0; Parameter.T_HUB - 1")
    hub0 = doc.addObject("Part::Fuse", "Donat_kerah")
    hub0.Base, hub0.Tool = badan, kerah

    alat = [silinder(doc, "Lubang_poros", P + "LUBANG_POROS / 2", P + "T_HUB + " + P + "T_KERAH + 2",
                     "0; 0; -1")]
    for i, pl in enumerate(PL_ALUR):
        w = doc.addObject("Part::Wedge", "Alur_%d" % (i + 1))
        ex(w, Ymin=P + "x_dasar", Ymax=P + "F_FLAT + 1",
           Xmin="-" + P + "ALUR_DASAR / 2", Xmax=P + "ALUR_DASAR / 2",
           X2min="-" + P + "hw_alur_luar", X2max=P + "hw_alur_luar",
           Zmin="-(" + P + "T_HUB + 60)", Zmax=P + "s_stop",
           Z2min="-(" + P + "T_HUB + 60)", Z2max=P + "s_stop")
        w.setExpression(".Placement", pl)
        alat.append(w)
    # baut set M3 arah +Y + kantong mur (sisi datar tegak, terbuka ke atas)
    alat.append(silinder(doc, "Lubang_M3", P + "M3_LUBANG / 2", P + "R_KERAH + 2",
                         "0; 0; Parameter.z_baut", App.Rotation(App.Vector(1, 0, 0), -90)))
    mur = doc.addObject("Part::Prism", "Kantong_mur")
    mur.Polygon = 6
    ex(mur, Circumradius=P + "M3_MUR_AF / sqrt(3)", Height=P + "M3_MUR_T")
    mur.Placement.Rotation = App.Rotation(App.Vector(1, 0, 0), -90).multiply(
        App.Rotation(App.Vector(0, 0, 1), 30))
    mur.setExpression(".Placement.Base", "vector(0; Parameter.y_mur; Parameter.z_baut)")
    alat.append(mur)
    alat.append(kotak(doc, "Celah_mur", "-" + P + "M3_MUR_AF / 2", P + "y_mur", P + "z_baut",
                      P + "M3_MUR_AF", P + "M3_MUR_T", P + "T_KERAH / 2 + 1"))
    tool = doc.addObject("Part::MultiFuse", "Potongan_hub")
    tool.Shapes = alat
    hub = doc.addObject("Part::Cut", "Hub")
    hub.Base, hub.Tool = hub0, tool
    hub.Refine = True
    return hub


def buat_bilah(doc):
    t, r, L = P + "TEBAL_BILAH", P + "R_UJUNG", P + "panjang_akar"
    sb, xp, ru = P + "s_bawah", "(Parameter.F_FLAT + Parameter.CELAH)", P + "r_ujung"
    bagian = [
        akar(doc, "Akar", P + "CELAH", sb, P + "s_stop"),
        kotak(doc, "Pelat", "-%s / 2" % t, xp, sb, t, "%s - %s - %s" % (ru, r, xp), L),
        kotak(doc, "Pelat_ujung", "-%s / 2" % t, "%s - %s" % (ru, r), "%s + %s" % (sb, r),
              t, r, "%s - 2 * %s" % (L, r)),
    ]
    sumbu_x = App.Rotation(App.Vector(0, 1, 0), 90)
    for nama, z in (("Sudut_bawah", "%s + %s" % (sb, r)), ("Sudut_atas", "Parameter.s_stop - %s" % r)):
        bagian.append(silinder(doc, nama, r, t, "-%s / 2; %s - %s; %s" % (t, ru, r, z), sumbu_x))
    bilah = doc.addObject("Part::MultiFuse", "Bilah")
    bilah.Shapes = bagian
    bilah.Refine = True
    return bilah


def buat_kupon(doc):
    potong = []
    for i in (1, 2, 3):
        c = P + "CELAH_UJI_%d" % i
        a = akar(doc, "Akar_uji_%d" % i, c, "0", "12")
        pl = kotak(doc, "Pelat_uji_%d" % i, "-" + P + "TEBAL_BILAH / 2", "(Parameter.F_FLAT + %s)" % c, "0",
                   P + "TEBAL_BILAH", str(2 + 4 * i), "12")
        f = doc.addObject("Part::MultiFuse", "Potongan_uji_%d" % i)
        f.Shapes = [a, pl]
        f.Refine = True
        f.Placement.Base = App.Vector(15 * (i - 1), 0, 0)
        potong.append(f)
    kupon = doc.addObject("Part::Compound", "Kupon_uji")
    kupon.Links = potong
    return kupon


def main():
    doc = App.newDocument("pengaduk")
    buat_spreadsheet(doc)
    doc.recompute()
    hub = buat_hub(doc)
    bilah = buat_bilah(doc)
    kupon = buat_kupon(doc)
    grup = doc.addObject("App::DocumentObjectGroup", "Rakitan")
    for i, pl in enumerate(PL_ALUR):
        ln = doc.addObject("App::Link", "Bilah_rakit_%d" % (i + 1))
        ln.LinkedObject = bilah
        ln.setExpression(".Placement", pl)
        grup.addObject(ln)
    doc.recompute()
    for o in doc.Objects:  # sembunyikan bahan antara
        if o.isDerivedFrom("Part::Feature") and o not in (hub, bilah, kupon):
            o.Visibility = False
    hub.Visibility = True
    bilah.Visibility = False  # bilah tampil lewat link di grup Rakitan
    kupon.Visibility = False
    bad = [o.Name for o in doc.Objects if "Invalid" in o.State or "Error" in o.State]
    if bad:
        print("PERINGATAN, objek error:", bad)
    doc.saveAs(FCSTD)
    print("tersimpan:", FCSTD)


main()
sys.path.insert(0, OUT)
import ekspor_stl  # noqa: E402
ekspor_stl.main()
