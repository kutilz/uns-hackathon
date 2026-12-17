# -*- coding: utf-8 -*-
"""Buka pengaduk.FCStd, recompute, lalu ekspor STL + cek mesh dan tabrakan.

    "C:/Program Files/FreeCAD 1.1/bin/freecadcmd.exe" ekspor_stl.py

Dari GUI FreeCAD bisa juga: pilih objek Hub / Bilah / Kupon_uji, File > Export > STL.
"""
import os
import FreeCAD as App
import Part
import MeshPart

OUT = os.path.dirname(os.path.abspath(__file__))


def simpan_stl(shape, nama):
    mesh = MeshPart.meshFromShape(Shape=shape, LinearDeflection=0.02,
                                  AngularDeflection=0.15, Relative=False)
    mesh.write(os.path.join(OUT, nama))
    bb = shape.BoundBox
    ok = mesh.isSolid() and not mesh.hasNonManifolds() and shape.isValid()
    print("%-14s vol %6.1f cm3  bbox %5.1f x %5.1f x %5.1f mm  %s" % (
        nama, shape.Volume / 1000, bb.XLength, bb.YLength, bb.ZLength, "OK" if ok else "BERMASALAH"))
    if max(bb.XLength, bb.YLength, bb.ZLength) > 240:
        print("  PERINGATAN: lebih dari 240 mm, tidak muat di P2S")


def main():
    doc = App.openDocument(os.path.join(OUT, "pengaduk.FCStd"))
    doc.recompute()
    bad = [o.Name for o in doc.Objects if "Invalid" in o.State or "Error" in o.State]
    if bad:
        print("PERINGATAN, objek error:", bad)
    sh = doc.getObject("Parameter")
    print("D %.0f mm, sudut %.0f deg, celah %.2f mm, panjang akar %.1f mm" % (
        sh.D_PENGADUK, sh.SUDUT_BILAH, sh.CELAH, sh.panjang_akar))
    hub = doc.getObject("Hub").Shape
    bilah = doc.getObject("Bilah").Shape
    pasang = [Part.getShape(doc.getObject(n)) for n in ("Bilah_rakit_1", "Bilah_rakit_2")]
    simpan_stl(hub, "hub.stl")
    simpan_stl(bilah, "bilah.stl")
    simpan_stl(doc.getObject("Kupon_uji").Shape, "kupon_uji.stl")
    simpan_stl(Part.makeCompound([hub] + pasang), "rakitan.stl")
    for i, b in enumerate(pasang, 1):
        print("tumpang tindih bilah %d vs hub: %.3f mm3 (harus 0)" % (i, hub.common(b).Volume))
    App.closeDocument(doc.Name)


if __name__ != "ekspor_stl":  # dijalankan langsung, bukan diimpor
    main()
