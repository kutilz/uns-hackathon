"""Tekstur layar HP (normal & peringatan) untuk animasi v2. py -3.12 phone.py"""
import os
from PIL import Image, ImageDraw, ImageFont

DIR = os.path.dirname(os.path.abspath(__file__))
W, H, S = 360, 740, 3
FD = "C:/Windows/Fonts/"
MARK = next(p for p in (os.path.join(DIR, "brand", "digestra-mark-small-1024.png"),
                        os.path.join(DIR, "..", "..", "brand", "png", "digestra-mark-small-1024.png")) if os.path.exists(p))

def f(name, size): return ImageFont.truetype(FD + name, size * S)

def screen(alert):
    im = Image.new("RGB", (W * S, H * S), (241, 245, 249))
    d = ImageDraw.Draw(im)
    head = (220, 38, 38) if alert else (35, 88, 164)   # biru DIGESTRA
    d.rectangle([0, 0, W * S, 120 * S], fill=head)
    d.ellipse([24 * S, 40 * S, 74 * S, 90 * S], fill=(255, 255, 255))
    m = Image.open(MARK).convert("RGBA").resize((40 * S, 40 * S), Image.LANCZOS)   # logo brand/make_logo.py
    im.paste(m, (29 * S, 45 * S), m)
    d.text((92 * S, 65 * S), "DIGESTRA", font=f("segoeuib.ttf", 30), fill=(255, 255, 255), anchor="lm")
    # kartu grafik
    d.rounded_rectangle([20 * S, 150 * S, 340 * S, 420 * S], 24 * S, fill=(255, 255, 255))
    x0, x1, y0, y1 = 44, 316, 190, 390
    d.rectangle([x0 * S, 250 * S, x1 * S, 310 * S], fill=(204, 238, 232))
    pts_ok = [0.50, 0.46, 0.52, 0.45, 0.49, 0.47, 0.50, 0.48, 0.46, 0.49]
    pts_al = [0.50, 0.46, 0.52, 0.47, 0.50, 0.55, 0.62, 0.72, 0.82, 0.90]
    pts = pts_al if alert else pts_ok
    xy = [((x0 + i / 9 * (x1 - x0)) * S, (y0 + p * (y1 - y0)) * S) for i, p in enumerate(pts)]
    col = (220, 38, 38) if alert else (15, 23, 42)
    d.line(xy, fill=col, width=7 * S, joint="curve")
    for px, py in xy: d.ellipse([px - 8 * S, py - 8 * S, px + 8 * S, py + 8 * S], fill=col)
    # ikon status
    cx, cy = 180, 560
    if alert:
        d.polygon([(cx * S, (cy - 90) * S), ((cx + 100) * S, (cy + 80) * S), ((cx - 100) * S, (cy + 80) * S)], fill=(245, 158, 11))
        d.rounded_rectangle([(cx - 9) * S, (cy - 40) * S, (cx + 9) * S, (cy + 30) * S], 6 * S, fill=(255, 255, 255))
        d.ellipse([(cx - 11) * S, (cy + 44) * S, (cx + 11) * S, (cy + 66) * S], fill=(255, 255, 255))
        label, lc = "Tahan umpan", (220, 38, 38)
    else:
        d.ellipse([(cx - 90) * S, (cy - 90) * S, (cx + 90) * S, (cy + 90) * S], fill=(5, 150, 105))
        d.line([((cx - 45) * S, cy * S), ((cx - 10) * S, (cy + 38) * S), ((cx + 50) * S, (cy - 36) * S)],
               fill=(255, 255, 255), width=22 * S, joint="curve")
        label, lc = "Normal", (5, 150, 105)
    d.text((cx * S, 690 * S), label, font=f("segoeuib.ttf", 40), fill=lc, anchor="mm")
    return im.resize((W, H), Image.LANCZOS)

screen(False).save(os.path.join(DIR, "phone_ok.png"))
screen(True).save(os.path.join(DIR, "phone_alert.png"))
print("phone ok")
