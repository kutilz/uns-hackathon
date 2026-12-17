"""Pelat nama alat (nameplate) DIGESTRA DGS-M30, konsep dari gambar ChatGPT (Des 2026).

    python brand/pelat_nama.py                 # SN bawaan: 3 sel uji (DGS-2026-001..003)
    python brand/pelat_nama.py DGS-2026-007    # SN tertentu
    node brand/render_png.js --pdf brand/pelat_nama/cetak.html brand/pelat_nama/pelat_nama.pdf

Keluaran: brand/pelat_nama/<SN>.svg (satu label, 160 x 117 mm termasuk tanda potong; kartu A6
148 x 105 mm) dan cetak.html (semua label, satu per halaman) untuk dicetak ke PDF.
Butuh: pip install qrcode python-barcode; font Windows Bahnschrift + Consolas.

Spek hanya yang ada dasarnya di repo (firmware/README.md, ai/konfig.json, prototipe_3d/README.md).
Yang belum diukur sengaja dibiarkan [ ___ ] untuk diisi tim; jangan diisi tebakan.
"""
import sys
from pathlib import Path

import barcode
import qrcode
from fontTools.ttLib import TTFont

B = Path(__file__).parent
OUT = B / 'pelat_nama'
BLUE, BLUE_DEEP, INK, BODY, RULE = '#2358A4', '#17579F', '#1F2A3A', '#F1F4F9', '#B9C7DB'
YELLOW, BLACK = '#F7D117', '#111111'

MODEL = 'DGS-M30'
TITLE = 'SMART ANAEROBIC DIGESTER'
SPECS = [
    ('CAPACITY', '30 L (working volume 24 L)'),                       # firmware/README, ai/konfig.json
    ('OPERATING TEMPERATURE', '30–40 °C (mesophilic)'),               # rentang alarm suhu firmware
    ('HEATER', '300 W, built-in thermostat (not ESP32-controlled)'),  # firmware/README baris 69
    ('SUPPLY', '12 V DC (controller, mixer) · heater 220 V AC'),     # asumsi generik*
    ('SENSORS', 'pH, temperature, pressure'),                          # PH-4502C, DS18B20, BMP280
    ('CONTROLLER', 'ESP32 + AI monitoring (Raspberry Pi)'),
    ('MAX. GAS PRESSURE', '1.5 kPa'),                                 # asumsi generik*
    ('WEIGHT (EMPTY)', '6.5 kg'),                                     # asumsi generik*
]
# * Asumsi generik (11 Des 2026) untuk cetak foto dokumentasi saja, BELUM diukur. Jangan dikutip
#   sebagai spek di proposal/pitch; ganti dengan hasil ukur (label pemanas, timbang drum kosong).
QR_URL = 'https://digestra.pages.dev'   # None -> QR berisi teks model + SN
FOOTER_A, FOOTER_B = 'Developed in Indonesia', '·  Batch 2026'   # bendera di depan, hati merah putih di antara
RED = '#E2231A'
WARNINGS = {'flame': ('FLAMMABLE', 'GAS'), 'hot': ('HOT', 'SURFACE'), 'elec': ('ELECTRIC', 'SHOCK')}  # 2 baris per ikon
# Baris standar: hanya rujukan simbol/material, BUKAN tanda sertifikasi (SNI/CE/TKDN tidak dipasang karena
# alat belum disertifikasi; memakai tanda SNI tanpa SPPT melanggar UU 20/2014).
STANDARDS = ['Safety signs: ISO 7010', 'Symbols: ISO 7000 / IEC 60417', 'Housing: HDPE (resin code 2)']
# Lencana fitur buatan sendiri (brand/make_lencana.py), bukan sertifikasi
BADGES = ['edge-ai', 'iot', 'fail-safe', 'waste-to-energy']

PW, PH, M = 160, 117, 6          # halaman (mm) dan margin tanda potong
CW, CH, R = 148, 105, 4          # kartu A6
A4_W = 202                       # lebar label (termasuk tanda potong) di cetak_A4 tegak: kartu ~187 x 133 mm


_FONTS = {}


def text_w(text, size, font='C:/Windows/Fonts/seguisb.ttf'):
    """Lebar teks (mm) dari metrik font, untuk menata ikon di samping teks."""
    f = _FONTS.get(font) or _FONTS.setdefault(font, TTFont(font))
    cmap, hm, upm = f.getBestCmap(), f['hmtx'], f['head'].unitsPerEm
    return sum(hm[cmap.get(ord(c), cmap[32])][0] for c in text) * size / upm


def flag_svg(x, y, w, h):
    return (f'<rect x="{x}" y="{y}" width="{w}" height="{h / 2}" fill="{RED}"/>'
            f'<rect x="{x}" y="{y + h / 2}" width="{w}" height="{h / 2}" fill="#fff"/>')


def heart_svg(cx, cy, s, uid):
    """Hati merah (atas) putih (bawah), lebar ~3,6*s."""
    d = ('M0,1.8 C-2.4,0.2 -1.9,-1.6 -0.8,-1.6 C-0.3,-1.6 0,-1.2 0,-0.9 '
         'C0,-1.2 0.3,-1.6 0.8,-1.6 C1.9,-1.6 2.4,0.2 0,1.8 Z')
    return (f'<g transform="translate({cx} {cy}) scale({s})"><clipPath id="hrt-{uid}"><path d="{d}"/></clipPath>'
            f'<g clip-path="url(#hrt-{uid})"><rect x="-2" y="-1.7" width="4" height="1.8" fill="{RED}"/>'
            f'<rect x="-2" y="0.1" width="4" height="1.8" fill="#fff"/></g>'
            f'<path d="{d}" fill="none" stroke="#fff" stroke-width="0.18"/></g>')


def manual_sign(cx, cy, r):
    """ISO 7010 M002 (baca buku petunjuk): lingkaran biru, buku putih."""
    k = r / 2.4
    pg = lambda sgn: (f'<path d="M{cx + sgn * 0.12 * k},{cy - 0.75 * k} L{cx + sgn * 1.45 * k},{cy - 1.05 * k} '
                      f'L{cx + sgn * 1.45 * k},{cy + 0.85 * k} L{cx + sgn * 0.12 * k},{cy + 1.1 * k} Z" fill="#fff"/>')
    return f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="#005387"/>' + pg(-1) + pg(1)


def dc_symbol(x, cy, w):
    """IEC 60417-5031 arus searah: garis penuh di atas garis putus-putus."""
    o = f'<rect x="{x}" y="{cy - 0.7}" width="{w}" height="0.4" fill="{INK}"/>'
    dw = (w - 2 * 0.5) / 3
    for i in range(3):
        o += f'<rect x="{x + i * (dw + 0.5)}" y="{cy + 0.3}" width="{dw}" height="0.4" fill="{INK}"/>'
    return o


def resin_code(cx, cy, s, num='2', name='HDPE'):
    """Kode identifikasi resin: segitiga panah daur ulang + angka, nama di bawah."""
    import math
    pts = [(cx + s * math.cos(math.radians(a)), cy - 0.5 + s * math.sin(math.radians(a))) for a in (-90, 30, 150)]   # pusat segitiga di (cx, cy-0.5)
    o = ''
    for i in range(3):
        (ax, ay), (bx, by) = pts[i], pts[(i + 1) % 3]
        ux, uy = (bx - ax), (by - ay); L = math.hypot(ux, uy); ux, uy = ux / L, uy / L
        sx, sy, ex, ey = ax + ux * 0.9, ay + uy * 0.9, bx - ux * 1.0, by - uy * 1.0
        o += (f'<path d="M{sx:.2f},{sy:.2f} L{ex:.2f},{ey:.2f}" stroke="{INK}" stroke-width="0.35" '
              'stroke-linecap="round"/>')
        nx, ny = -uy, ux
        o += (f'<path d="M{ex + ux * 0.7:.2f},{ey + uy * 0.7:.2f} L{ex + nx * 0.45:.2f},{ey + ny * 0.45:.2f} '
              f'L{ex - nx * 0.45:.2f},{ey - ny * 0.45:.2f} Z" fill="{INK}"/>')
    o += (f'<text x="{cx}" y="{cy - 0.5 + 0.62}" text-anchor="middle" fill="{INK}" '
          f'style="font-family:\'Segoe UI\',Arial,sans-serif;font-weight:700;font-size:1.75px">{num}</text>'
          f'<text x="{cx}" y="{cy - 0.5 + s / 2 + 1.75}" text-anchor="middle" fill="{INK}" '
          f'style="font-family:\'Segoe UI\',Arial,sans-serif;font-weight:700;font-size:1.35px">{name}</text>')
    return o


def esc(s):
    return s.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')


def inline_svg(name, uid, x, y, h, opacity=1.0):
    """Sisipkan SVG brand/ sebagai <svg> bersarang; id mask diberi akhiran unik."""
    t = (B / name).read_text(encoding='utf-8')
    head, body = t.split('>', 1)
    vb = head.split('viewBox="')[1].split('"')[0]
    w = h * float(vb.split()[2]) / float(vb.split()[3])
    body = body.rsplit('</svg>', 1)[0].replace('<title>DIGESTRA</title>', '')
    for i in ('dl-white', 'dm-white', 'ds-white'):
        body = body.replace(i, f'{i}-{uid}')
    return (f'<svg x="{x}" y="{y}" width="{w:.2f}" height="{h}" viewBox="{vb}" opacity="{opacity}">'
            f'{body}</svg>'), w


def qr_svg(data, x, y, size):
    q = qrcode.QRCode(border=0, error_correction=qrcode.constants.ERROR_CORRECT_M)
    q.add_data(data); q.make(fit=True)
    m = q.get_matrix(); n = len(m); s = size / n
    d = ''.join(f'M{x + c * s:.3f},{y + r * s:.3f}h{s:.3f}v{s:.3f}h{-s:.3f}z'
                for r, row in enumerate(m) for c, v in enumerate(row) if v)
    return f'<path d="{d}" fill="{BLACK}"/>'


def barcode_svg(data, x, y, w, h):
    bits = barcode.get('code128', data).build()[0]
    s = w / len(bits)
    d, i = '', 0
    while i < len(bits):
        if bits[i] == '1':
            j = i
            while j < len(bits) and bits[j] == '1': j += 1
            d += f'M{x + i * s:.3f},{y}h{(j - i) * s:.3f}v{h}h{-(j - i) * s:.3f}z'
            i = j
        else:
            i += 1
    return f'<path d="{d}" fill="{BLACK}"/>'


def hazard(cx, top, kind, scale=1.0):
    """Rambu peringatan gaya ISO 7010: segitiga kuning sudut membulat, bingkai hitam, simbol hitam
    (W021 mudah terbakar, W017 permukaan panas, W012 listrik)."""
    w, h = 15.5, 13.6
    A, L, Rr = (cx, top), (cx - w / 2, top + h), (cx + w / 2, top + h)
    side = (w * w / 4 + h * h) ** 0.5
    rin = (w * h / 2) / ((2 * side + w) / 2)                 # jari-jari lingkaran dalam
    ix, iy = cx, top + h - rin                               # pusat lingkaran dalam
    def tri(k):                                              # segitiga diperkecil ke pusat (inset seragam)
        return 'M' + ' L'.join(f'{ix + (x - ix) * k:.3f},{iy + (y - iy) * k:.3f}' for x, y in (A, Rr, L)) + ' Z'
    g = (f'<path d="{tri(1)}" fill="{BLACK}" stroke="{BLACK}" stroke-width="0.9" stroke-linejoin="round"/>'
         f'<path d="{tri((rin - 0.8) / rin)}" fill="{YELLOW}" stroke="{YELLOW}" stroke-width="0.5" '
         'stroke-linejoin="round"/>')
    sy = top + h * 0.655                                     # pusat simbol
    if kind == 'flame':
        # api klasik: siluet dengan lidah api + rongga api dalam (evenodd); satuan lokal, alas di y=0
        d = ('M0,0 C-18,0 -30,-11 -30,-27 C-30,-38 -25,-46 -20,-56 C-18,-47 -15,-42 -10,-39 '
             'C-12,-55 -6,-72 6,-90 C5,-74 10,-62 17,-54 C17,-60 18,-66 21,-72 C28,-60 30,-45 30,-30 '
             'C30,-12 18,0 0,0 Z '
             'M0,-7 C-10,-7 -16,-14 -16,-23 C-16,-31 -12,-36 -9,-42 C-7,-35 -4,-32 0,-30 '
             'C0,-38 4,-45 8,-50 C13,-41 16,-33 16,-24 C16,-14 10,-7 0,-7 Z '
             'M0,-13 C-5,-13 -8,-17 -8,-21 C-8,-25 -5,-27 -3,-32 C0,-27 8,-25 8,-20 C8,-16 5,-13 0,-13 Z')
        s = 0.081
        g += (f'<path transform="translate({cx - 0.1:.3f} {sy + 3.05:.3f}) scale({s})" fill="{BLACK}" '
              f'fill-rule="evenodd" d="{d}"/>')
    elif kind == 'hot':
        for dx in (-1.55, 0, 1.55):
            x0 = cx + dx
            g += (f'<path d="M{x0 - 0.15:.3f},{sy + 1.5:.3f} c-0.75,-0.7 0.75,-1.4 0,-2.1 c-0.75,-0.7 0.75,-1.4 0,-2.1" '
                  f'fill="none" stroke="{BLACK}" stroke-width="0.42" stroke-linecap="round"/>')
        g += f'<rect x="{cx - 3.0:.3f}" y="{sy + 2.3:.3f}" width="6.0" height="0.5" fill="{BLACK}"/>'
    elif kind == 'elec':
        # petir dengan ujung panah (W012)
        pts = [(-0.2, -4.0), (1.5, -4.0), (0.3, -0.8), (1.5, -0.5), (0.2, 2.45), (0.76, 2.76),
               (-1.13, 3.99), (-1.06, 1.74), (-0.5, 2.05), (0.7, 0.4), (-0.6, 0.1)]
        k, ox, oy = 0.92, cx - 0.15, sy - 0.6
        g += ('<path d="M' + ' L'.join(f'{ox + px * k:.3f},{oy + py * k:.3f}' for px, py in pts) +
              f' Z" fill="{BLACK}" stroke="{BLACK}" stroke-width="0.12" stroke-linejoin="round"/>')
    if scale != 1.0:
        g = f'<g transform="translate({cx} {top}) scale({scale}) translate({-cx} {-top})">{g}</g>'
    return g


def label(sn, uid):
    x0, y0 = M, M
    lab = 'font-family:Bahnschrift,\'DIN Alternate\',\'Arial Narrow\',sans-serif;font-weight:700'
    mono = 'font-family:Consolas,\'Cascadia Mono\',monospace'
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{PW}mm" height="{PH}mm" viewBox="0 0 {PW} {PH}">',
         f'<title>DIGESTRA {MODEL} {sn}</title>',
         f'<defs><clipPath id="card-{uid}"><rect x="{x0}" y="{y0}" width="{CW}" height="{CH}" rx="{R}"/></clipPath>',
         '</defs>',
         f'<rect width="{PW}" height="{PH}" fill="#fff"/>']
    # tanda potong
    for cx, cy in ((x0, y0), (x0 + CW, y0), (x0, y0 + CH), (x0 + CW, y0 + CH)):
        o.append(f'<path d="M{cx - 5},{cy}h3.5 M{cx + 1.5},{cy}h3.5 M{cx},{cy - 5}v3.5 M{cx},{cy + 1.5}v3.5" '
                 'stroke="#000" stroke-width="0.15"/>')
    o.append(f'<g clip-path="url(#card-{uid})">')
    o.append(f'<rect x="{x0}" y="{y0}" width="{CW}" height="{CH}" fill="{BODY}"/>')
    # kepala
    hh = 21
    o.append(f'<rect x="{x0}" y="{y0}" width="{CW}" height="{hh}" fill="{BLUE_DEEP}"/>')
    wm, _ = inline_svg('digestra-mark-white.svg', f'w{uid}', x0 + 118, y0 - 1, 27, opacity=0.13)
    o.append(wm)
    lk, lw = inline_svg('digestra-lockup-white.svg', f'l{uid}', x0 + 5, y0 + 4.3, 12.4)
    o.append(lk)
    dx = x0 + 5 + lw + 4.5
    o.append(f'<rect x="{dx}" y="{y0 + 4}" width="0.45" height="{hh - 8}" fill="#fff"/>')
    o.append(f'<text x="{dx + 4.5}" y="{y0 + 9.6}" fill="#fff" style="{lab};font-size:4.6px;letter-spacing:.12px">{TITLE}</text>')
    o.append(f'<text x="{dx + 4.5}" y="{y0 + 16.4}" fill="#fff" style="{lab};font-size:4.6px;letter-spacing:.12px">{MODEL}</text>')
    # tabel spek
    ty, rh, cx_div = y0 + hh + 1.8, 4.2, x0 + 45
    for i, (k, v) in enumerate(SPECS):
        y = ty + i * rh
        o.append(f'<text x="{x0 + 6}" y="{y + 3.2}" fill="{BLUE_DEEP}" style="{lab};font-size:3.0px;'
                 f'font-stretch:condensed">{esc(k)}</text>')
        o.append(f'<text x="{cx_div + 4}" y="{y + 3.2}" fill="{INK}" style="{mono};font-size:2.75px">{esc(v)}</text>')
        o.append(f'<rect x="{x0 + 5}" y="{y + rh - 0.1}" width="{CW - 10}" height="0.2" fill="{RULE}"/>')
    o.append(f'<rect x="{cx_div}" y="{ty + 0.6}" width="0.2" height="{rh * len(SPECS) - 1.2}" fill="{RULE}"/>')
    # QR, barcode, SN
    by = ty + rh * len(SPECS) + 2.0
    qs = 21.5
    o.append(f'<rect x="{x0 + 5}" y="{by}" width="{qs}" height="{qs}" rx="1.4" fill="#fff" stroke="{BLUE_DEEP}" stroke-width="0.5"/>')
    o.append(qr_svg(QR_URL or f'DIGESTRA {MODEL} SN:{sn}', x0 + 7.2, by + 2.2, qs - 4.4))
    o.append(f'<rect x="{x0 + 29.5}" y="{by + 1}" width="0.3" height="{qs - 2}" fill="{RULE}"/>')
    tx = x0 + 33
    o.append(f'<text x="{tx}" y="{by + 4.6}" fill="{BLUE_DEEP}" style="{lab};font-size:3.6px">Scan for</text>')
    o.append(f'<text x="{tx}" y="{by + 8.6}" fill="{BLUE_DEEP}" style="{lab};font-size:3.6px">manual &amp; data</text>')
    o.append(barcode_svg(sn, tx, by + 10.4, 37, 6.4))
    o.append(f'<text x="{tx}" y="{by + 20.6}" fill="{INK}" style="{mono};font-size:2.9px">SN: {sn}</text>')
    o.append(f'<rect x="{x0 + 76}" y="{by + 1}" width="0.3" height="{qs - 2}" fill="{RULE}"/>')
    hx0, hx1 = x0 + 76.3, x0 + CW - 4
    colw = (hx1 - hx0) / 3
    for i, k in enumerate(('flame', 'hot', 'elec')):
        cxh = hx0 + colw * (i + 0.5)
        o.append(hazard(cxh, by + 1.0, k, 0.86))
        for j, line in enumerate(WARNINGS[k]):
            o.append(f'<text x="{cxh}" y="{by + 16.7 + j * 2.8}" text-anchor="middle" fill="{BLACK}" '
                     f'style="font-family:\'Segoe UI\',Arial,sans-serif;font-weight:700;font-size:2.35px;'
                     f'letter-spacing:.08px">{line}</text>')
    # baris lencana fitur + rujukan standar (bukan sertifikasi)
    fy = y0 + CH - 10.6
    sy0 = by + qs + 0.9
    sc = (sy0 + fy) / 2
    o.append(f'<rect x="{x0 + 5}" y="{sy0}" width="{CW - 10}" height="0.2" fill="{RULE}"/>')
    bd, bg = min(12.0, fy - sy0 - 1.2), 2.0
    for i, key in enumerate(BADGES):
        s, _ = inline_svg(f'lencana/lencana-{key}.svg', f'b{uid}{i}', x0 + 6 + i * (bd + bg), sc - bd / 2, bd)
        o.append(s)
    vx = x0 + 6 + len(BADGES) * (bd + bg) + 1.0
    o.append(f'<rect x="{vx}" y="{sy0 + 1.6}" width="0.2" height="{fy - sy0 - 3.2}" fill="{RULE}"/>')
    ls = 2.9
    for j, line in enumerate(STANDARDS):
        o.append(f'<text x="{vx + 3}" y="{sc + 0.8 + (j - 1) * ls}" fill="{BLUE_DEEP}" '
                 f'style="font-family:\'Segoe UI\',Arial,sans-serif;font-weight:600;font-size:2.2px">{esc(line)}</text>')
    rx = x0 + CW - 8
    assert vx + 3 + max(text_w(s_, 2.2) for s_ in STANDARDS) < rx - 22.5, 'teks standar menabrak ikon'
    o.append(resin_code(rx, sc - 0.2, 2.5))
    o.append(dc_symbol(rx - 8.4, sc, 3.2))
    o.append(f'<text x="{rx - 9.2}" y="{sc + 0.75}" text-anchor="end" fill="{INK}" '
             f'style="font-family:\'Segoe UI\',Arial,sans-serif;font-weight:700;font-size:2.2px">12 V</text>')
    o.append(manual_sign(rx - 19.6, sc, 2.2))
    # kaki + garis bahaya
    o.append(f'<rect x="{x0}" y="{fy}" width="{CW}" height="6" fill="{BLUE_DEEP}"/>')
    o.append(f'<rect x="{x0}" y="{fy}" width="{CW}" height="0.7" fill="{RED}"/>')
    o.append(f'<rect x="{x0}" y="{fy + 0.7}" width="{CW}" height="0.6" fill="#fff"/>')
    fs, fw, fh, hw, g1, g2 = 2.6, 4.2, 2.8, 3.1, 1.6, 1.4
    wa, wb = text_w(FOOTER_A, fs), text_w(FOOTER_B, fs)
    tot = fw + g1 + wa + g2 + hw + g2 + wb
    cx0, cyc = x0 + (CW - tot) / 2, fy + 1.2 + 4.8 / 2
    o.append(flag_svg(cx0, cyc - fh / 2, fw, fh))
    st = "font-family:'Segoe UI',Arial,sans-serif;font-weight:600;font-size:2.6px"
    o.append(f'<text x="{cx0 + fw + g1}" y="{cyc + 0.9}" fill="#fff" style="{st}">{esc(FOOTER_A)}</text>')
    o.append(heart_svg(cx0 + fw + g1 + wa + g2 + hw / 2, cyc + 0.05, hw / 3.6, uid))
    o.append(f'<text x="{cx0 + fw + g1 + wa + g2 + hw + g2}" y="{cyc + 0.9}" fill="#fff" style="{st}">{esc(FOOTER_B)}</text>')
    # garis bahaya sebagai poligon vektor (<pattern> dirasterisasi Chrome saat cetak PDF -> pecah kalau di-zoom)
    sy, sh = fy + 6, CH - (fy + 6 - y0)
    per, bw = 5 * 2 ** 0.5, 2.5 * 2 ** 0.5          # periode & lebar hitam diukur mendatar (garis 45 derajat)
    o.append(f'<rect x="{x0}" y="{sy}" width="{CW}" height="{sh}" fill="{YELLOW}"/>')
    a = x0 - sh - per
    d = ''
    while a < x0 + CW:
        d += f'M{a:.3f},{sy + sh:.3f}L{a + bw:.3f},{sy + sh:.3f}L{a + bw + sh:.3f},{sy:.3f}L{a + sh:.3f},{sy:.3f}Z'
        a += per
    o.append(f'<path d="{d}" fill="{BLACK}"/>')
    o.append('</g>')
    o.append(f'<rect x="{x0}" y="{y0}" width="{CW}" height="{CH}" rx="{R}" fill="none" stroke="{BLUE_DEEP}" stroke-width="0.35"/>')
    o.append('</svg>\n')
    return '\n'.join(o)


def main():
    sns = sys.argv[1:] or ['DGS-2026-001', 'DGS-2026-002', 'DGS-2026-003']
    OUT.mkdir(exist_ok=True)
    for i, sn in enumerate(sns):
        (OUT / f'{sn}.svg').write_text(label(sn, i), encoding='utf-8')
    pages = ''.join(f'<img src="{sn}.svg">' for sn in sns)
    (OUT / 'cetak.html').write_text(
        '<!DOCTYPE html><meta charset="utf-8"><title>Pelat nama DIGESTRA</title>'
        f'<style>@page{{size:{PW}mm {PH}mm;margin:0}}body{{margin:0}}'
        f'img{{display:block;width:{PW}mm;height:{PH}mm;break-after:page}}</style>{pages}\n', encoding='utf-8')
    # A4 tegak, 2 pelat per halaman, dilebarkan maksimal ke samping (kartu ~187 x 133 mm);
    # cetak 100% / Actual size, jangan "fit to page"
    aw = A4_W; ah = aw * PH / PW
    assert 2 * ah <= 297, 'dua pelat tidak muat setinggi A4'
    a4 = ''
    for j in range(0, len(sns), 2):
        a4 += '<div class="pg">' + ''.join(f'<img src="{sn}.svg">' for sn in sns[j:j + 2]) + '</div>'
    (OUT / 'cetak_A4.html').write_text(
        '<!DOCTYPE html><meta charset="utf-8"><title>Pelat nama DIGESTRA A4</title>'
        '<style>@page{size:210mm 297mm;margin:0}body{margin:0}'
        '.pg{width:210mm;height:297mm;display:flex;flex-direction:column;align-items:center;'
        'justify-content:space-evenly;break-after:page;overflow:hidden}'
        f'img{{display:block;width:{aw:.2f}mm;height:{ah:.2f}mm}}</style>{a4}\n', encoding='utf-8')
    print(f'{len(sns)} pelat ditulis ke {OUT}')


if __name__ == '__main__':
    main()
