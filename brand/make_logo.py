"""Logo DIGESTRA sebagai kode: semua SVG di brand/ dibuat ulang dari skrip ini.

    python brand/make_logo.py          # trace tanda + outline wordmark -> SVG
    python brand/make_logo.py --cek    # + skor IoU terhadap gambar acuan (butuh png/preview-1280.png)
    node brand/render_png.js           # SVG -> PNG (Chromium headless, gambar statis)

Tanda (kubah + api + daun + tanah + sinyal) di-TRACE dari gambar konsep ChatGPT
brand/sumber/logo_chatgpt.png dengan potrace (pip install potracer), jadi bentuknya mengikuti
konsep, bukan digambar ulang. Hasil trace: satu path, fill-rule evenodd, satu warna.

Wordmark DIGESTRA di-outline dari Montserrat Bold (OFL, brand/fonts/) jadi path; posisi dan lebar
tiap huruf diukur dari brand/sumber/lockup_chatgpt.png. Satuan u: 1 u = 2,5 px pada gambar lockup 1280x640, asal (130,180).
"""
import sys
from pathlib import Path

import numpy as np
import potrace
from fontTools.pens.boundsPen import BoundsPen
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont
from PIL import Image, ImageFilter

OUT = Path(__file__).parent
SRC_MARK = OUT / 'sumber/logo_chatgpt.png'       # tanda resolusi tertinggi (323x285)
SRC_LOCKUP = OUT / 'sumber/lockup_chatgpt.png'   # lockup 1280x640, acuan posisi
BLUE = '#2358A4'        # latar gambar acuan
BLUE_DEEP = '#17579F'   # kepala pelat nama
WHITE = '#FFFFFF'


# ---------------------------------------------------------------- trace tanda
UP, BLUR, THRESH = 4, 1.2, 145          # perbesar 4x, haluskan, ambang kanal R (latar 35, putih 255)
TRACE = dict(turdsize=40, alphamax=1.0, opticurve=True, opttolerance=0.2)
U_PER_PX, ORIGIN = 1 / 2.5, (130, 180)  # px gambar lockup -> u


def white_mask(img, region=None):
    r = np.asarray(img.convert('RGB'))[..., 0]
    m = r > THRESH
    if region:
        x0, y0, x1, y1 = region
        z = np.zeros_like(m); z[y0:y1, x0:x1] = m[y0:y1, x0:x1]; m = z
    return m


def bbox(m):
    ys, xs = np.nonzero(m)
    return xs.min(), ys.min(), xs.max() + 1, ys.max() + 1


def trace_mark():
    """Trace tanda dari SRC_MARK, petakan ke satuan u (posisi tanda pada SRC_LOCKUP)."""
    src = Image.open(SRC_MARK).convert('RGB')
    big = src.resize((src.width * UP, src.height * UP), Image.LANCZOS).filter(ImageFilter.GaussianBlur(BLUR))
    m = white_mask(big)
    # potracer: piksel True = latar, jadi kirim kebalikannya
    curves = potrace.Bitmap(~m).trace(**TRACE)
    # pemetaan: kotak batas tanda di SRC_MARK (px x UP) -> kotak batas tanda di SRC_LOCKUP (u)
    sx0, sy0, sx1, sy1 = bbox(m)
    lx0, ly0, lx1, ly1 = bbox(white_mask(Image.open(SRC_LOCKUP), region=(0, 0, 440, 640)))
    k = ((lx1 - lx0) / (sx1 - sx0) + (ly1 - ly0) / (sy1 - sy0)) / 2 * U_PER_PX
    ox = (lx0 - ORIGIN[0]) * U_PER_PX - sx0 * k
    oy = (ly0 - ORIGIN[1]) * U_PER_PX - sy0 * k

    def p(pt):
        return f'{pt.x * k + ox:.2f},{pt.y * k + oy:.2f}'
    d = []
    for c in curves:
        d.append('M' + p(c.start_point))
        for s in c.segments:
            d.append(f'L{p(s.c)}L{p(s.end_point)}' if s.is_corner else f'C{p(s.c1)} {p(s.c2)} {p(s.end_point)}')
        d.append('Z')
    box = (sx0 * k + ox, sy0 * k + oy, sx1 * k + ox, sy1 * k + oy)
    return ''.join(d), box, (k, (sx1 - sx0) / (sy1 - sy0), (lx1 - lx0) / (ly1 - ly0))


def square_viewbox(box, pad=4):
    x0, y0, x1, y1 = box
    side = max(x1 - x0, y1 - y0) + 2 * pad
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    return f'{cx - side / 2:.2f} {cy - side / 2:.2f} {side:.2f} {side:.2f}'


# ---------------------------------------------------------------- wordmark
WORD = 'DIGESTRA'
WORD_FONT = OUT / 'fonts/Montserrat-Bold.ttf'   # OFL, brand/fonts/OFL.txt


def word_layout():
    """Ukur posisi tiap huruf di SRC_LOCKUP: (x0, x1) per huruf dan garis atas/bawah huruf kapital (px)."""
    m = white_mask(Image.open(SRC_LOCKUP), region=(440, 0, 1280, 640))
    cols = m.any(0)
    runs, i = [], 0
    while i < len(cols):
        if cols[i]:
            j = i
            while j < len(cols) and cols[j]: j += 1
            runs.append((i, j)); i = j
        else:
            i += 1
    if len(runs) != len(WORD):
        raise SystemExit(f'ukur wordmark: {len(runs)} huruf terdeteksi, harusnya {len(WORD)}')
    rows = np.nonzero(m[:, runs[0][0]:runs[0][1]].any(1))[0]   # huruf D: tanpa overshoot
    return runs, rows.min(), rows.max() + 1


def wordmark_path():
    """Montserrat Bold; tiap huruf diskalakan mendatar supaya menempati lebar yang sama dengan acuan."""
    runs, top, base = word_layout()
    f = TTFont(WORD_FONT)
    gs, cmap = f.getGlyphSet(), f.getBestCmap()
    s = (base - top) * U_PER_PX / f['OS/2'].sCapHeight
    yb = (base - ORIGIN[1]) * U_PER_PX
    pen = SVGPathPen(gs, ntos=lambda v: f'{v:.2f}')
    for ch, (r0, r1) in zip(WORD, runs):
        n = cmap[ord(ch)]
        bp = BoundsPen(gs); gs[n].draw(bp); gx0, _, gx1, _ = bp.bounds
        x0, x1 = (r0 - ORIGIN[0]) * U_PER_PX, (r1 - ORIGIN[0]) * U_PER_PX
        sx = (x1 - x0) / (gx1 - gx0)
        gs[n].draw(TransformPen(pen, (sx, 0, 0, -s, x0 - gx0 * sx, yb)))
    return pen.getCommands(), (runs[-1][1] - ORIGIN[0]) * U_PER_PX


# ---------------------------------------------------------------- tulis berkas
def svg(viewbox, body, w=None, h=None, title='DIGESTRA'):
    size = f' width="{w}" height="{h}"' if w else ''
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{viewbox}"{size} role="img">'
            f'<title>{title}</title>\n{body}\n</svg>\n')


def cek():
    """IoU putih: preview-1280.png (hasil kode) vs gambar lockup ChatGPT, per bagian."""
    ref = Image.open(SRC_LOCKUP); new = Image.open(OUT / 'png/preview-1280.png')
    for nama, reg in (('tanda', (0, 0, 440, 640)), ('wordmark', (440, 0, 1280, 640)), ('semua', None)):
        a, b = white_mask(ref, reg), white_mask(new, reg)
        print(f'IoU {nama:9s} {(a & b).sum() / (a | b).sum():.3f}')


def main():
    mark, box, (k, ar_src, ar_lock) = trace_mark()
    word, word_x1 = wordmark_path()
    print(f'trace: skala {k:.4f} u/px, rasio tanda sumber {ar_src:.3f} vs lockup {ar_lock:.3f}, '
          f'batas u ({", ".join(f"{v:.1f}" for v in box)})')
    vb_mark = square_viewbox(box)
    lock_vb = f'{box[0] - 6:.1f} {box[1] - 6:.1f} {word_x1 - box[0] + 12:.1f} {box[3] - box[1] + 12:.1f}'

    def g(col):
        return f'<path d="{mark}" fill="{col}" fill-rule="evenodd"/>'
    files = {}
    for name, col in (('', BLUE), ('-white', WHITE)):
        files[f'digestra-mark{name}.svg'] = svg(vb_mark, g(col))
        files[f'digestra-mark-small{name}.svg'] = svg(vb_mark, g(col))   # nama lama dipertahankan untuk pemakai
        files[f'digestra-lockup{name}.svg'] = svg(lock_vb, g(col) + f'\n<path d="{word}" fill="{col}"/>')
    x, y, side, _ = [float(v) for v in vb_mark.split()]
    cx, cy = x + side / 2, y + side / 2
    files['digestra-icon.svg'] = svg(
        vb_mark, f'<rect x="{x}" y="{y}" width="{side}" height="{side}" rx="{side * .22:.1f}" fill="{BLUE}"/>\n'
        f'<g transform="translate({cx:.2f} {cy:.2f}) scale(.78) translate({-cx:.2f} {-cy:.2f})">{g(WHITE)}</g>')
    # pratinjau di posisi yang sama dengan lockup_chatgpt.png (1280x640, 2,5 px/u, asal (130,180))
    files['preview-1280.svg'] = svg(
        '-52 -72 512 256', f'<rect x="-52" y="-72" width="512" height="256" fill="{BLUE}"/>\n'
        + g(WHITE) + f'\n<path d="{word}" fill="{WHITE}"/>', 1280, 640)
    for n, t in files.items():
        (OUT / n).write_text(t, encoding='utf-8')
    print(f'{len(files)} SVG ditulis ke {OUT}')
    if '--cek' in sys.argv:
        cek()


if __name__ == '__main__':
    main()
