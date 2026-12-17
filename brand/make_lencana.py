"""Lencana fitur DIGESTRA (bukan tanda sertifikasi), di-trace dari konsep Gemini (11 Des 2026).

    python brand/make_lencana.py            # -> brand/lencana/lencana-<kunci>.svg + preview.png

Sumber: brand/sumber/lencana_gemini.jpg, Alternatif A (segel bulat, biru di atas putih), baris pertama.
Trace potrace (pip install potracer) dari kanal "kebiruan" (B - R), satu path evenodd, satu warna,
sama caranya dengan make_logo.py. Prompt-nya: brand/sumber/prompt_lencana_chatgpt.txt.
"""
from pathlib import Path

import numpy as np
import potrace
from PIL import Image, ImageFilter

B = Path(__file__).parent
SRC = B / 'sumber/lencana_gemini.jpg'
OUT = B / 'lencana'
INK = '#111111'          # hitam: biru di latar pelat terang terlihat samar (permintaan user 11 Des)

ROW_Y = (378, 694)                                   # baris Alternatif A biru-di-atas-putih (px sumber)
BADGES = [('edge-ai', 143, 458), ('iot', 518, 834), ('fail-safe', 894, 1210), ('waste-to-energy', 1270, 1586)]
PAD, UP, BLUR, THRESH = 6, 4, 1.0, 65
GROW = 5                 # MaxFilter (px pada skala x4): tebalkan garis supaya kuat saat dicetak ~12 mm
TRACE = dict(turdsize=30, alphamax=1.0, opticurve=True, opttolerance=0.2)


def trace(x0, x1):
    y0, y1 = ROW_Y
    box = (x0 - PAD, y0 - PAD, x1 + PAD, y1 + PAD)
    im = Image.open(SRC).convert('RGB').crop(box)
    big = im.resize((im.width * UP, im.height * UP), Image.LANCZOS).filter(ImageFilter.GaussianBlur(BLUR))
    a = np.asarray(big).astype(int)
    m = (a[..., 2] - a[..., 0]) > THRESH              # piksel biru
    if GROW:
        m = np.asarray(Image.fromarray(m).filter(ImageFilter.MaxFilter(GROW)))
    curves = potrace.Bitmap(~m).trace(**TRACE)        # potracer: True = latar
    k = 1 / UP

    def p(pt):
        return f'{pt.x * k:.2f},{pt.y * k:.2f}'
    d = []
    for c in curves:
        d.append('M' + p(c.start_point))
        for s in c.segments:
            d.append(f'L{p(s.c)}L{p(s.end_point)}' if s.is_corner else f'C{p(s.c1)} {p(s.c2)} {p(s.end_point)}')
        d.append('Z')
    return ''.join(d), im.width, im.height


def main():
    OUT.mkdir(exist_ok=True)
    for key, x0, x1 in BADGES:
        d, w, h = trace(x0, x1)
        (OUT / f'lencana-{key}.svg').write_text(
            f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}"><title>DIGESTRA</title>'
            f'<path fill="{INK}" fill-rule="evenodd" d="{d}"/></svg>\n', encoding='utf-8')
        print(f'lencana-{key}.svg  {w}x{h}  {len(d) // 1000} kB path')


if __name__ == '__main__':
    main()
