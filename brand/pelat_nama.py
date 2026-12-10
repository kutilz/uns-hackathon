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
    ('SUPPLY', '12 V DC (controller, mixer) · heater [ ___ ] V AC'),
    ('SENSORS', 'pH, temperature, pressure'),                          # PH-4502C, DS18B20, BMP280
    ('CONTROLLER', 'ESP32 + AI monitoring (Raspberry Pi)'),
    ('MAX. GAS PRESSURE', '[ ___ ] kPa'),
    ('WEIGHT (EMPTY)', '[ ___ ] kg'),
]
QR_URL = None   # isi URL manual/data kalau sudah ada; selama None, QR berisi teks model + SN
FOOTER = 'Developed in Indonesia  ·  Batch 2026'
WARNING = 'Keep away from open flame'

PW, PH, M = 160, 117, 6          # halaman (mm) dan margin tanda potong
CW, CH, R = 148, 105, 4          # kartu A6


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


def hazard(cx, top, kind):
    """Rambu segitiga kuning ala ISO 7010 (W021 mudah terbakar, W017 permukaan panas, W012 listrik)."""
    w, h = 15.5, 13.6
    tri = f'M{cx},{top} L{cx + w / 2},{top + h} L{cx - w / 2},{top + h} Z'
    inner = f'M{cx},{top + 2.5} L{cx + w / 2 - 2.1},{top + h - 1.05} L{cx - w / 2 + 2.1},{top + h - 1.05} Z'
    g = (f'<path d="{tri}" fill="{BLACK}" stroke="{BLACK}" stroke-width="1.2" stroke-linejoin="round"/>'
         f'<path d="{inner}" fill="{YELLOW}"/>')
    sy = top + h * 0.64      # pusat simbol
    if kind == 'flame':
        # api dari geometri logo (FLAME di make_logo.py), diskalakan, plus alas
        g += (f'<g transform="translate({cx - 0.85} {sy - 0.6}) scale(0.155) translate(-56 -60)">'
              '<path fill-rule="evenodd" fill="#111" d="M58.5,40.5 C61,45 62.6,49.5 62.3,55.5 C63.2,54.5 64,53.4 64.6,51.6 '
              'C67.6,55 69.6,59 69.6,63.6 C69.6,70 63.6,75 56.2,75 C48.8,75 43,70.4 43,64 C43,54 54,47.2 58.5,40.5 Z"/></g>'
              f'<rect x="{cx - 3.4}" y="{sy + 2.6}" width="6.8" height="0.9" fill="{BLACK}"/>')
    elif kind == 'hot':
        for dx in (-2.1, 0, 2.1):
            x0 = cx + dx
            g += (f'<path d="M{x0},{sy + 1.6} c-0.9,-0.9 0.9,-1.6 0,-2.5 c-0.9,-0.9 0.9,-1.6 0,-2.5" '
                  f'fill="none" stroke="{BLACK}" stroke-width="0.6" stroke-linecap="round"/>')
        g += f'<rect x="{cx - 3.6}" y="{sy + 2.4}" width="7.2" height="0.9" fill="{BLACK}"/>'
    elif kind == 'elec':
        pts = [(1.6, -4.6), (-1.9, 0.7), (0.0, 0.7), (-1.6, 4.7), (2.0, -0.6), (0.1, -0.6), (1.6, -4.6)]
        g += '<path d="M' + ' L'.join(f'{cx + px:.2f},{sy + py:.2f}' for px, py in pts) + f' Z" fill="{BLACK}"/>'
    return g


def label(sn, uid):
    x0, y0 = M, M
    lab = 'font-family:Bahnschrift,\'DIN Alternate\',\'Arial Narrow\',sans-serif;font-weight:700'
    mono = 'font-family:Consolas,\'Cascadia Mono\',monospace'
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{PW}mm" height="{PH}mm" viewBox="0 0 {PW} {PH}">',
         f'<title>DIGESTRA {MODEL} {sn}</title>',
         f'<defs><clipPath id="card-{uid}"><rect x="{x0}" y="{y0}" width="{CW}" height="{CH}" rx="{R}"/></clipPath>',
         f'<pattern id="stripe-{uid}" width="5" height="5" patternUnits="userSpaceOnUse" patternTransform="rotate(45)">',
         f'<rect width="5" height="5" fill="{YELLOW}"/><rect width="2.5" height="5" fill="{BLACK}"/></pattern></defs>',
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
    ty, rh, cx_div = y0 + hh + 2.2, 5.0, x0 + 45
    for i, (k, v) in enumerate(SPECS):
        y = ty + i * rh
        o.append(f'<text x="{x0 + 6}" y="{y + 3.55}" fill="{BLUE_DEEP}" style="{lab};font-size:3.15px;'
                 f'font-stretch:condensed">{esc(k)}</text>')
        o.append(f'<text x="{cx_div + 4}" y="{y + 3.55}" fill="{INK}" style="{mono};font-size:2.9px">{esc(v)}</text>')
        o.append(f'<rect x="{x0 + 5}" y="{y + rh - 0.1}" width="{CW - 10}" height="0.2" fill="{RULE}"/>')
    o.append(f'<rect x="{cx_div}" y="{ty + 0.6}" width="0.2" height="{rh * len(SPECS) - 1.2}" fill="{RULE}"/>')
    # QR, barcode, SN
    by = ty + rh * len(SPECS) + 2.4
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
    hx = x0 + 76 + (CW - 76) / 2
    for k, dxh in (('flame', -21), ('hot', 0), ('elec', 21)):
        o.append(hazard(hx + dxh, by + 0.6, k))
    o.append(f'<text x="{hx}" y="{by + 19.8}" text-anchor="middle" fill="{BLACK}" '
             f'style="font-family:\'Segoe UI\',Arial,sans-serif;font-weight:700;font-size:3.5px">{WARNING}</text>')
    # kaki + garis bahaya
    fy = y0 + CH - 13.2
    o.append(f'<rect x="{x0}" y="{fy}" width="{CW}" height="6" fill="{BLUE_DEEP}"/>')
    o.append(f'<text x="{x0 + CW / 2}" y="{fy + 3.95}" text-anchor="middle" fill="#fff" '
             f'style="font-family:\'Segoe UI\',Arial,sans-serif;font-weight:600;font-size:2.6px">{esc(FOOTER)}</text>')
    o.append(f'<rect x="{x0}" y="{fy + 6}" width="{CW}" height="{CH - (fy + 6 - y0)}" fill="url(#stripe-{uid})"/>')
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
    print(f'{len(sns)} pelat ditulis ke {OUT}')


if __name__ == '__main__':
    main()
